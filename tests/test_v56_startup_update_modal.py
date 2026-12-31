"""v5.6 tests: Startup auto-update prompt modal (Update / Skip) & download progress."""

from __future__ import annotations

import hashlib
import http.server
import re
import threading
import zipfile
from functools import partial
from pathlib import Path
from unittest.mock import patch

from core.bridge_api import AppCoordinator, BridgeApi
from core.updater import download_and_stage_update

ROOT = Path(__file__).resolve().parent.parent


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return


def _start_local_server(directory: Path):
    handler = partial(_QuietHandler, directory=str(directory))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, f"http://127.0.0.1:{port}"


def test_download_and_stage_reports_monotonic_progress(tmp_path: Path) -> None:
    srv_dir = tmp_path / "remote"
    srv_dir.mkdir()
    pkg = srv_dir / "LuminaWallpaperTank-v5.0.1-win64.zip"
    with zipfile.ZipFile(pkg, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("LuminaWallpaperTank/version.txt", "5.0.1\n")
        zf.writestr("LuminaWallpaperTank/payload.bin", b"X" * 300_000)
    sha = hashlib.sha256(pkg.read_bytes()).hexdigest()

    events: list[tuple[int, str]] = []
    server, base_url = _start_local_server(srv_dir)
    try:
        res = download_and_stage_update(
            f"{base_url}/{pkg.name}",
            sha,
            staging_root=tmp_path / "stage",
            on_progress=lambda pct, text: events.append((pct, text)),
        )
        assert res["ok"] is True
        assert len(events) >= 4
        pcts = [p for p, _ in events]
        assert pcts == sorted(pcts)
        assert pcts[-1] >= 95
    finally:
        server.shutdown()
        server.server_close()


def test_startup_update_prompt_auto_interactive_and_dismiss(tmp_path: Path) -> None:
    coord = AppCoordinator(
        ROOT,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    evals: list[str] = []
    modes: list[bool] = []
    coord._eval_js = lambda js: evals.append(js)  # type: ignore[method-assign]

    def fake_set_mode(target: bool, show_toast: bool = True) -> bool:
        coord._interactive = bool(target)
        modes.append(bool(target))
        return bool(target)

    coord.set_mode = fake_set_mode  # type: ignore[method-assign]

    fake_release = {
        "available": True,
        "offline": False,
        "local_version": "5.0.0",
        "remote_version": "5.0.1",
        "download_url": "https://example.invalid/update.zip",
        "sha256": "a" * 64,
        "changelog": "新版本測試說明",
    }
    with patch("core.bridge_api.check_latest_release", return_value=fake_release):
        coord._check_updates_on_startup()

    assert coord.pending_update == fake_release
    assert coord.is_interactive() is True
    assert modes == [True]
    assert any("LuminaBridge.onUpdateAvailable" in js for js in evals)

    api = BridgeApi(coord)
    info_before = api.get_app_info()
    assert info_before["pending_update"] == fake_release

    # Skip returns wallpaper cleanly to passthrough mode
    dres = api.dismiss_update_prompt()
    assert dres["ok"] is True
    assert coord.is_interactive() is False
    assert api.get_app_info()["pending_update"] is None


def test_frontend_update_modal_contracts() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (ROOT / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    assert 'id="update-modal"' in html
    assert 'id="btn-update-now"' in html
    assert 'id="btn-update-skip"' in html
    assert 'id="update-progress-wrap"' in html
    assert 'id="update-bar-fill"' in html
    assert "跳過更新" in html

    assert "body.mode-passthrough #update-modal" in css
    assert ".update-card" in css
    assert ".update-header" in css
    assert "#update-bar-fill" in css

    assert "function openUpdateModal(" in ui
    assert "function closeUpdateModal(" in ui
    assert "onUpdateAvailable(" in ui
    assert "onUpdateProgress(" in ui
    assert "dismiss_update_prompt" in ui

    assert "#000000" not in html.lower()
    assert "#000000" not in css.lower()
    assert "#000000" not in ui.lower()
    assert re.search(r"[\d\}\)](?:貝|珠)", ui) is None


def test_background_update_non_blocking_and_staged_restart(tmp_path: Path) -> None:
    import time

    srv_dir = tmp_path / "remote"
    srv_dir.mkdir()
    pkg = srv_dir / "LuminaWallpaperTank-v5.2.1-win64.zip"
    with zipfile.ZipFile(pkg, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("LuminaWallpaperTank/version.txt", "5.2.1\n")
        zf.writestr("LuminaWallpaperTank/payload.bin", b"Z" * 180_000)
    sha = hashlib.sha256(pkg.read_bytes()).hexdigest()

    coord = AppCoordinator(
        ROOT,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    evals: list[str] = []
    coord._eval_js = lambda js: evals.append(js)  # type: ignore[method-assign]
    coord.set_mode = lambda target, show_toast=True: setattr(coord, "_interactive", bool(target)) or bool(target)  # type: ignore[method-assign]
    coord.save_mgr.save = lambda _state: True  # type: ignore[method-assign]
    coord.save_mgr.backup_to_appdata = lambda _state: (True, "ok")  # type: ignore[method-assign]
    coord.shutdown = lambda: None  # type: ignore[method-assign]

    server, base_url = _start_local_server(srv_dir)
    try:
        fake_release = {
            "available": True,
            "offline": False,
            "local_version": "5.2.0",
            "remote_version": "5.2.1",
            "download_url": f"{base_url}/{pkg.name}",
            "sha256": sha,
            "changelog": "背景下載測試",
        }
        coord.pending_update = fake_release
        api = BridgeApi(coord)

        def _fake_download(url: str, expected_sha: str, on_progress=None):
            return download_and_stage_update(
                url,
                expected_sha,
                staging_root=tmp_path / "stage",
                on_progress=on_progress,
            )

        with patch("core.bridge_api.download_and_stage_update", side_effect=_fake_download):
            start_res = api.start_background_update()
            assert start_res["ok"] is True
            assert start_res["status"] == "downloading"

            # Wait up to 5s for background thread to finish staging
            deadline = time.monotonic() + 5.0
            while time.monotonic() < deadline:
                if coord.get_update_status()["status"] == "ready":
                    break
                time.sleep(0.05)

            st = coord.get_update_status()
            assert st["status"] == "ready"
            assert st["progress"] == 100
            assert Path(st["payload_dir"]).is_dir()
            assert any("LuminaBridge.onUpdateProgress" in js for js in evals)
            assert any("LuminaBridge.onUpdateReady" in js for js in evals)

            # Calling start_background_update again when ready re-notifies without re-downloading
            again = api.start_background_update()
            assert again["ok"] is True and again["status"] == "ready"

            # check_updates returns ready status immediately while staged
            chk = api.check_updates()
            assert chk["available"] is True and chk["status"] == "ready"

        # install_staged_update saves + launches trampoline with staged payload_dir
        tramp_calls: list[dict] = []
        with patch("core.bridge_api.launch_updater_trampoline", side_effect=lambda **kw: tramp_calls.append(kw) or True), \
             patch("core.bridge_api.threading.Thread") as mock_thread:
            mock_thread.return_value.start = lambda: None
            ires = api.install_staged_update()
            assert ires["ok"] is True
            assert len(tramp_calls) == 1
            assert str(tramp_calls[0]["payload_dir"]) == st["payload_dir"]
    finally:
        server.shutdown()
        server.server_close()


def test_background_update_frontend_pill_and_ready_theme() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (ROOT / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    # Floating background pill & ready banner markup
    for token in ('id="update-bg-pill"', 'id="ubp-title"', 'id="ubp-fill"', 'id="update-ready-banner"', 'id="update-header-title"'):
        assert token in html, f"Missing {token} in index.html"

    # Primary-monitor anchored pill & celebratory ready theme
    pill_match = re.search(r"#update-bg-pill\s*\{([^}]+)\}", css)
    assert pill_match, "#update-bg-pill missing in style.css"
    assert "var(--pm-top)" in pill_match.group(1)
    assert "var(--pm-left)" in pill_match.group(1)
    assert "#update-modal.is-ready .update-header" in css
    assert "#update-bg-pill.is-ready" in css
    assert ".shadowBlur" not in css

    # JS state machine, bridge callbacks, and Win11 24H2 onNativeMouse click support
    for token in ("start_background_update", "install_staged_update", "onUpdateReady(", "onUpdateError(", "renderUpdateBgPill(", "#update-bg-pill"):
        assert token in ui, f"Missing {token} in ui_overlay.js"
    assert "#000000" not in html.lower()
    assert "#000000" not in css.lower()
    assert "#000000" not in ui.lower()
    assert re.search(r"[\d\}\)](?:貝|珠)", ui) is None
