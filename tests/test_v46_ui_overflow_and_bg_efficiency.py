"""Regression tests for v4.6 UI button overflow fixes & background 5 FPS efficiency."""

from __future__ import annotations

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _read(rel_path: str) -> str:
    return (BASE_DIR / rel_path).read_text(encoding="utf-8")


def test_card_buttons_have_no_fixed_height_overflow() -> None:
    css = _read("frontend/style.css")
    ui = _read("frontend/ui_overlay.js")

    card_btn_match = re.search(r"\n\.card-btn\s*\{([^}]*)\}", css)
    assert card_btn_match is not None, "Missing .card-btn rule in style.css"
    card_btn_body = card_btn_match.group(1)
    assert "height: auto;" in card_btn_body
    assert "min-height:" in card_btn_body
    assert "height: 26px;" not in card_btn_body

    btn_row_match = re.search(r"\n\.card-btn-row\s*\{([^}]*)\}", css)
    assert btn_row_match is not None
    assert "align-items: stretch;" in btn_row_match.group(1)

    btn_row_item = re.search(r"\n\.card-btn-row \.card-btn\s*\{([^}]*)\}", css)
    assert btn_row_item is not None
    assert "min-width: 0;" in btn_row_item.group(1)

    tank_exp_match = re.search(r"\n\.tank-expand-btn\s*\{([^}]*)\}", css)
    assert tank_exp_match is not None
    assert "height: auto;" in tank_exp_match.group(1)
    assert "white-space: normal;" in tank_exp_match.group(1)

    for block_match in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
        selector, body = block_match.group(1), block_match.group(2)
        if ".card-btn" in selector or ".tank-expand-btn" in selector:
            fixed_heights = re.findall(r"(?<![a-z-])height\s*:\s*\d+px", body)
            assert not fixed_heights, f"Fixed height found in {selector.strip()}: {fixed_heights}"

    inline_card_btns = re.findall(r'<button[^>]*class="[^"]*card-btn[^"]*"[^>]*style="([^"]*)"', ui)
    for style_attr in inline_card_btns:
        fixed_heights = re.findall(r"(?<![a-z-])height\s*:\s*\d+px", style_attr)
        assert not fixed_heights, f"Inline fixed height found on .card-btn: {style_attr}"

    assert "btn-main-txt" in ui
    assert "btn-sub-txt" in ui


def test_background_5fps_substepping_and_auto_feed_count() -> None:
    renderer = _read("frontend/renderer.js")

    tick_idx = renderer.index("_tick() {")
    tick_body = renderer[tick_idx : tick_idx + 3600]
    assert "Math.min(0.25, Math.max(0.001, deltaMS / 1000))" in tick_body
    assert "substeps = Math.max(1, Math.ceil(totalDt / 0.05))" in tick_body
    assert "for (let s = 0; s < substeps; s++)" in tick_body
    assert "_updateFishKinematics(ent, stepDt, nowSec, speedBoost, true, updateVisuals)" in tick_body

    auto_feed_idx = renderer.index('ev.type === "auto_feed"')
    auto_feed_block = renderer[auto_feed_idx : auto_feed_idx + 320]
    assert "ev.count" in auto_feed_block
    assert "* batches" in auto_feed_block


def test_interactive_mode_switch_refreshes_snapshot() -> None:
    ui = _read("frontend/ui_overlay.js")
    fn_idx = ui.index("function setInteractionMode(")
    fn_end = ui.index("\n    function ", fn_idx + 1)
    fn_body = ui[fn_idx:fn_end]
    assert "get_snapshot()" in fn_body
    assert "applySnapshot(snap)" in fn_body


def test_fish_swimming_phase_integration_and_smooth_turning() -> None:
    mesh = _read("frontend/pixi_mesh_animator.js")
    renderer = _read("frontend/renderer.js")

    assert "this.swimPhase = (this.swimPhase + dt * wagFreq)" in mesh
    assert "time * wagFreq" not in mesh
    assert "flipCooldown" in mesh
    assert "visualFacing" in mesh

    assert "Math.abs(ent.vx) > 18" in renderer
    assert "nearestIdx >= 0 ? 4.4 : 1.55" in renderer


def test_per_species_swim_profiles_and_depth_layering() -> None:
    mesh = _read("frontend/pixi_mesh_animator.js")
    renderer = _read("frontend/renderer.js")

    assert "SWIM_ARCHETYPES" in mesh
    for tpl in ("danio_stripe", "tetra_sleek", "guppy_fan", "clown_round", "angel_ribbon", "puffer_chubby"):
        assert f"{tpl}:" in mesh
    assert "resolveSwimProfile" in mesh
    assert "this.swimProfile = resolveSwimProfile(spec);" in mesh

    assert "ent.swimProfile" in renderer
    assert "ent.pauseTimer" in renderer
    assert "ent.burstTimer" in renderer
    assert "prof.depthMin" in renderer and "prof.depthMax" in renderer
    assert "stageSpeedMul" in renderer


def test_exp_comes_from_fish_drops_not_keyboard_or_feeding() -> None:
    import sys

    sys.path.insert(0, str(BASE_DIR))
    from core.simulation_engine import SimulationEngine

    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 1
    sim.state["exp"] = 0

    # Typing (including combo30 + fever), clicks, and feeding a baby fish give 0 EXP directly
    sim.input_proc.combo = 29
    sim.input_proc.last_key_time = 10.0
    sim.apply_input_event("key", 10.1)
    sim.input_proc.combo = 99
    sim.input_proc.last_key_time = 10.2
    sim.apply_input_event("key", 10.3)
    sim.apply_input_event("click", 10.4)

    baby = sim._active_bucket()["fish"][0]
    for _ in range(4):
        baby["feeding_cd_until"] = 0.0
        sim.feed_fish(baby["uid"], golden=False)
    assert baby["stage"] == 1
    assert sim.state["exp"] == 0
    assert sim.state["level"] == 1

    # Producing a drop awards EXP immediately, and collecting it does NOT double-award
    drops = sim._create_drop("tank01_reef", baby)
    assert len(drops) == 1
    drop = drops[0]
    assert drop["exp_awarded"] is True
    exp_after_drop = sim.state["exp"]
    assert exp_after_drop == drop["exp_reward"] and exp_after_drop > 0

    ok, _payload = sim.collect_drop(drop["drop_id"])
    assert ok is True
    assert sim.state["exp"] == exp_after_drop

    # Legacy pending drop without exp_awarded still awards EXP on pickup
    legacy = {
        "drop_id": "d_legacy_exp_test",
        "tank_id": "tank01_reef",
        "fish_uid": baby["uid"],
        "item_id": "pearl_silver_mini",
        "item_name": "銀白小珍珠",
        "is_star_pearl": False,
        "shell_value": 50,
        "exp_reward": 12,
        "x_norm": 0.5,
        "y_norm": 0.5,
    }
    sim._active_bucket()["pending_drops"].append(legacy)
    ok_l, _ = sim.collect_drop("d_legacy_exp_test")
    assert ok_l is True
    assert sim.state["exp"] == exp_after_drop + 12


def test_zero_flash_hidden_startup_mount_and_reveal() -> None:
    import sys

    main_src = _read("main.py")
    win_src = _read("win32/wallpaper_window.py")
    bridge_src = _read("core/bridge_api.py")
    ui_src = _read("frontend/ui_overlay.js")

    assert "hidden=True" in main_src
    assert "focus=False" in main_src
    assert "shadow=False" in main_src
    assert "coordinator.prepare_hidden_wallpaper()" in main_src

    assert "SWP_HIDEWINDOW = 0x0080" in win_src
    assert "def apply_mode(self, interactive: bool, show: bool = True)" in win_src

    assert "def prepare_hidden_wallpaper(" in bridge_src
    assert "def reveal_wallpaper(" in bridge_src
    assert "def notify_first_frame_ready(" in bridge_src

    assert "pixiApp.renderNow()" in ui_src
    assert "notify_first_frame_ready" in ui_src

    sys.path.insert(0, str(BASE_DIR))
    from core.bridge_api import AppCoordinator, BridgeApi

    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    api = BridgeApi(coord)
    coord.prepare_hidden_wallpaper()
    assert coord._revealed is False
    assert api.notify_first_frame_ready() is True
    assert coord._revealed is True
    assert api.notify_first_frame_ready() is True


def test_currency_labels_use_full_names_not_single_char() -> None:
    pattern = re.compile(r"[0-9}\)]\s?(?:貝|珠)(?![幣光母])")
    for rel in ("frontend/ui_overlay.js", "frontend/renderer.js", "core/simulation_engine.py"):
        text = _read(rel)
        hits = pattern.findall(text)
        assert not hits, f"Found standalone single-char currency label in {rel}: {hits}"


def test_wallpaper_detach_hides_and_refreshes_desktop(monkeypatch) -> None:
    import sys

    sys.path.insert(0, str(BASE_DIR))
    import win32.wallpaper_window as ww

    calls: list[tuple] = []

    class _FakeUser32:
        def ShowWindow(self, hwnd, cmd):
            calls.append(("ShowWindow", int(hwnd.value), int(cmd)))
            return 1

        def SetWindowPos(self, hwnd, z, x, y, w, h, flags):
            calls.append(("SetWindowPos", int(hwnd.value), int(flags)))
            return 1

        def SetParent(self, hwnd, parent):
            calls.append(("SetParent", int(hwnd.value), None if parent is None else int(parent.value)))
            return 1

        def FindWindowExW(self, parent, child_after, cls_name, win_name):
            calls.append(("FindWindowExW", cls_name))
            return 0

        def InvalidateRect(self, hwnd, rect, erase):
            calls.append(("InvalidateRect", int(hwnd.value), bool(erase)))
            return 1

        def RedrawWindow(self, hwnd, rect, rgn, flags):
            calls.append(("RedrawWindow", int(hwnd.value), int(flags)))
            return 1

        def SystemParametersInfoW(self, action, param, pv, fwin):
            calls.append(("SPI", int(action), int(fwin)))
            return 1

    monkeypatch.setattr(ww, "USER32", _FakeUser32())
    ctrl = ww.WallpaperWindowController(1920, 1080, 0, 0)
    ctrl._hwnd = 101
    ctrl._host_hwnd = 201
    ctrl._defview_hwnd = 202
    ctrl._progman_hwnd = 203
    ctrl.detach()

    names = [c[0] for c in calls]
    assert ("ShowWindow", 101, ww.SW_HIDE) in calls
    assert ("SetParent", 101, None) in calls
    assert "RedrawWindow" in names
    assert ("SPI", ww.SPI_GETDESKWALLPAPER, 0) in calls
    assert ("SPI", ww.SPI_SETDESKWALLPAPER, ww.SPIF_SENDCHANGE) in calls
    assert names.index("ShowWindow") < names.index("SetParent") < names.index("RedrawWindow")





