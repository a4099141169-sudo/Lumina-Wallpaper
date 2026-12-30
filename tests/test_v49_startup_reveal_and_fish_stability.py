"""Regression tests for v4.9 startup blue-screen stall & disappearing fish bugs.

Strictly read-only on workspace save.json — uses tmp_path / mocks for all writes.
"""

from __future__ import annotations

from pathlib import Path

import win32.wallpaper_window as ww
from core.bridge_api import AppCoordinator

BASE_DIR = Path(__file__).resolve().parent.parent


def _read(rel_path: str) -> str:
    return (BASE_DIR / rel_path).read_text(encoding="utf-8")


def test_startup_reveal_calls_shownoactivate_and_nudges_compositor(monkeypatch) -> None:
    calls: list[tuple] = []

    class _FakeUser32:
        def GetWindowLongW(self, hwnd, idx):
            return 0

        def SetWindowLongW(self, hwnd, idx, val):
            calls.append(("SetWindowLongW", int(hwnd.value), int(val)))
            return 1

        def GetParent(self, hwnd):
            return 201

        def SetParent(self, hwnd, parent):
            calls.append(("SetParent", int(hwnd.value), int(parent.value)))
            return 1

        def GetWindowRect(self, hwnd, rect_ptr):
            return 1

        def ShowWindow(self, hwnd, cmd):
            calls.append(("ShowWindow", int(hwnd.value), int(cmd)))
            return 1

        def SetWindowPos(self, hwnd, z, x, y, w, h, flags):
            z_val = None if z is None else int(z.value)
            calls.append(("SetWindowPos", int(hwnd.value), z_val, int(flags)))
            return 1

        def RedrawWindow(self, hwnd, rect, rgn, flags):
            calls.append(("RedrawWindow", int(hwnd.value), int(flags)))
            return 1

        def InvalidateRect(self, hwnd, rect, erase):
            calls.append(("InvalidateRect", int(hwnd.value), bool(erase)))
            return 1

        def IsWindow(self, hwnd):
            return 1

        def PostMessageW(self, hwnd, msg, wp, lp):
            calls.append(("PostMessageW", int(hwnd.value), int(msg)))
            return 1

    monkeypatch.setattr(ww, "USER32", _FakeUser32())
    ctrl = ww.WallpaperWindowController(1920, 1080, 0, 0)
    ctrl._hwnd = 101
    ctrl._host_kind = "progman_24h2"
    ctrl._host_hwnd = 201
    ctrl._defview_hwnd = 202
    ctrl._progman_hwnd = 203
    ctrl._render_hwnd = 301

    assert ctrl.apply_mode(False, show=False) is True
    calls.clear()
    assert ctrl.apply_mode(False, show=True) is True

    # Must send WM_SHOWWINDOW(TRUE) via ShowWindow(SW_SHOWNOACTIVATE) without stealing focus
    assert ("ShowWindow", 101, ww.SW_SHOWNOACTIVATE) in calls
    # Keeps WS_EX_TRANSPARENT set in passthrough mode
    ex_calls = [c for c in calls if c[0] == "SetWindowLongW"]
    assert ex_calls and (ex_calls[0][2] & ww.WS_EX_TRANSPARENT) != 0
    # Keeps Z-order directly behind SHELLDLL_DefView
    pos_calls = [c for c in calls if c[0] == "SetWindowPos"]
    assert pos_calls and pos_calls[0][2] == 202
    # Wakes WebView2 render widget
    assert ("PostMessageW", 301, ww.WM_SETFOCUS) in calls

    calls.clear()
    assert ctrl.nudge_compositor() is True
    assert ("ShowWindow", 101, ww.SW_SHOWNOACTIVATE) in calls
    assert ("PostMessageW", 301, ww.WM_SETFOCUS) in calls


def test_coordinator_reveal_invokes_kick_render() -> None:
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    scripts: list[str] = []
    coord._eval_js = lambda js: scripts.append(js)  # type: ignore[method-assign]

    coord.prepare_hidden_wallpaper()
    assert coord.reveal_wallpaper(show_toast=True) is True
    assert any("LuminaBridge.kickRender" in s for s in scripts)
    assert any("LuminaBridge.setInteractionMode" in s for s in scripts)

    ui = _read("frontend/ui_overlay.js")
    assert "kickRender()" in ui


def test_texture_swap_before_destroy_and_mesh_safety() -> None:
    renderer = _read("frontend/renderer.js")
    mesh = _read("frontend/pixi_mesh_animator.js")

    # Verify ensureAssetLoaded swaps ALL live fish BEFORE destroying any old texture
    fn_start = renderer.index("ensureAssetLoaded(id)")
    fn_body = renderer[fn_start : renderer.index("reloadAssets(manifest", fn_start)]
    idx_swap = fn_body.index("ent.setTexture(tex)")
    idx_destroy = fn_body.index("oldTex.destroy(true)")
    assert idx_swap < idx_destroy, "ensureAssetLoaded must swap fish textures BEFORE destroying old textures"

    # reloadAssets must NOT destroy textures upfront when URL changes
    ra_start = renderer.index("reloadAssets(manifest")
    ra_body = renderer[ra_start : renderer.index("syncCatalogs(catalogs)", ra_start)]
    assert "if (!nextUrl || prevOverrides[assetId] !== nextUrl)" not in ra_body
    assert "this._isTextureReferenced(stale)" in ra_body

    # Texture usability guards, NaN self-heal, WebGL context recovery & safe SimpleRope setter
    assert "_isTextureUsable(" in renderer
    assert "webglcontextlost" in renderer and "webglcontextrestored" in renderer
    assert "Number.isFinite(ent.x)" in renderer
    assert "isTextureAlive(" in mesh
    assert "cur.baseTexture.destroyed" in mesh
    assert "this.rope.autoUpdate = !skipSpineUpdate;" in mesh
