"""End-to-end local auto-updater, SHA-256 integrity, trampoline save-protection & release build tests.

Strictly isolated in tmp_path — NEVER modifies workspace save.json.
"""

from __future__ import annotations

import hashlib
import http.server
import json
import os
import subprocess
import threading
import zipfile
from functools import partial
from pathlib import Path

from core.updater import (
    check_latest_release,
    download_and_stage_update,
    is_protected_user_relpath,
    is_repo_configured,
    resolve_release_repo,
)
from tools.build_release import build_release

BASE_DIR = Path(__file__).resolve().parent.parent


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


def test_remote_version_json_500_to_501_and_unconfigured_guard(tmp_path: Path) -> None:
    # Unconfigured placeholder repo returns silently without network call
    assert is_repo_configured("YOUR_GITHUB_OWNER/LuminaWallpaperTank-Releases") is False
    assert is_repo_configured("alice/lumina-releases") is True
    (tmp_path / "version.txt").write_text("5.0.0\n", encoding="utf-8")

    unconf = check_latest_release(base_dir=tmp_path, repo="YOUR_GITHUB_OWNER/LuminaWallpaperTank-Releases")
    assert unconf["available"] is False
    assert unconf.get("unconfigured") is True
    assert unconf["local_version"] == "5.0.0"

    # config.json update_repo override works
    (tmp_path / "config.json").write_text(json.dumps({"update_repo": "alice/my-releases"}), encoding="utf-8")
    assert resolve_release_repo(base_dir=tmp_path) == "alice/my-releases"

    # Serve remote version.json advertising 5.0.1
    srv_dir = tmp_path / "remote"
    srv_dir.mkdir()
    fake_sha = "a" * 64
    (srv_dir / "version.json").write_text(
        json.dumps({
            "version": "5.0.1",
            "download_url": "https://example.invalid/update.zip",
            "sha256": fake_sha,
            "changelog": "Hotfix release 5.0.1",
            "published_at": "2026-12-30T00:00:00Z",
        }),
        encoding="utf-8",
    )
    server, base_url = _start_local_server(srv_dir)
    try:
        res = check_latest_release(
            base_dir=tmp_path,
            version_json_url=f"{base_url}/version.json",
            timeout_sec=2.0,
        )
        assert res["available"] is True
        assert res["offline"] is False
        assert res["local_version"] == "5.0.0"
        assert res["remote_version"] == "5.0.1"
        assert res["sha256"] == fake_sha
    finally:
        server.shutdown()
        server.server_close()

    # Closed port / unreachable server falls back silently to offline mode
    off = check_latest_release(
        base_dir=tmp_path,
        version_json_url="http://127.0.0.1:1/version.json",
        timeout_sec=0.6,
    )
    assert off["available"] is False
    assert off["offline"] is True


def test_download_and_stage_sha256_pass_and_tamper_rejection(tmp_path: Path) -> None:
    srv_dir = tmp_path / "remote"
    srv_dir.mkdir()
    pkg_path = srv_dir / "LuminaWallpaperTank-v5.0.1-win64.zip"
    with zipfile.ZipFile(pkg_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("LuminaWallpaperTank/version.txt", "5.0.1\n")
        zf.writestr("LuminaWallpaperTank/app_file.txt", "updated-v5.0.1")
        # Deliberately sneak forbidden user files inside ZIP to test defense-in-depth
        zf.writestr("LuminaWallpaperTank/save.json", '{"shells": 0}')
        zf.writestr("LuminaWallpaperTank/config.json", '{"bad": true}')
        zf.writestr("LuminaWallpaperTank/.env", "SECRET=BAD")
        zf.writestr("LuminaWallpaperTank/old.bak", "bad")

    good_sha = hashlib.sha256(pkg_path.read_bytes()).hexdigest()
    bad_sha = ("0" if good_sha[0] != "0" else "1") + good_sha[1:]
    assert is_protected_user_relpath("save.json") is True
    assert is_protected_user_relpath("sub/config.json") is True
    assert is_protected_user_relpath(".env.local") is True
    assert is_protected_user_relpath("core/updater.py") is False

    server, base_url = _start_local_server(srv_dir)
    try:
        # Tampered / mismatched SHA-256 MUST be rejected
        rej = download_and_stage_update(
            f"{base_url}/{pkg_path.name}",
            bad_sha,
            staging_root=tmp_path / "stage_bad",
        )
        assert rej["ok"] is False
        assert rej["reason"] == "sha256_mismatch"
        assert not (tmp_path / "stage_bad" / "update_package.zip").exists()

        # Valid SHA-256 succeeds and strips top wrapper + skips protected user files
        ok = download_and_stage_update(
            f"{base_url}/{pkg_path.name}",
            good_sha,
            staging_root=tmp_path / "stage_ok",
        )
        assert ok["ok"] is True
        payload = Path(ok["payload_dir"])
        assert (payload / "version.txt").read_text(encoding="utf-8").strip() == "5.0.1"
        assert (payload / "app_file.txt").read_text(encoding="utf-8") == "updated-v5.0.1"
        assert not (payload / "save.json").exists()
        assert not (payload / "config.json").exists()
        assert not (payload / ".env").exists()
        assert not (payload / "old.bak").exists()
    finally:
        server.shutdown()
        server.server_close()


def test_trampoline_bat_replaces_app_and_preserves_save_and_config(tmp_path: Path) -> None:
    if os.name != "nt":
        return

    target = tmp_path / "installed_app"
    payload = tmp_path / "payload"
    backup_dir = tmp_path / "backups"
    target.mkdir()
    payload.mkdir()

    # Existing player state & app files
    orig_save = '{"schema_version": 16, "shells": 99999, "fish": ["my_beloved_guppy"]}'
    orig_cfg = '{"update_repo": "alice/my-releases"}'
    orig_bak = "player-bak-data"
    orig_tmp = "player-tmp-data"
    orig_env = "PLAYER_SECRET=KEEP_ME"
    (target / "save.json").write_text(orig_save, encoding="utf-8")
    (target / "config.json").write_text(orig_cfg, encoding="utf-8")
    (target / "save.bak").write_text(orig_bak, encoding="utf-8")
    (target / "save.tmp").write_text(orig_tmp, encoding="utf-8")
    (target / ".env").write_text(orig_env, encoding="utf-8")
    (target / "version.txt").write_text("5.0.0\n", encoding="utf-8")
    (target / "app_module.py").write_text("VERSION = '5.0.0'\n", encoding="utf-8")

    # Payload intentionally includes poisoned save/config/.env/.bak/.tmp to prove robocopy /XF blocks them
    (payload / "version.txt").write_text("5.0.1\n", encoding="utf-8")
    (payload / "app_module.py").write_text("VERSION = '5.0.1'\n", encoding="utf-8")
    (payload / "save.json").write_text('{"poison": true}', encoding="utf-8")
    (payload / "config.json").write_text('{"poison": true}', encoding="utf-8")
    (payload / "save.bak").write_text("poison", encoding="utf-8")
    (payload / "save.tmp").write_text("poison", encoding="utf-8")
    (payload / ".env").write_text("POISON=1", encoding="utf-8")

    env = dict(os.environ)
    env["LUMINA_BACKUP_DIR"] = str(backup_dir)
    bat = BASE_DIR / "tools" / "updater_trampoline.bat"
    proc = subprocess.run(
        ["cmd.exe", "/c", str(bat), str(payload), str(target), "", "no_relaunch"],
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert proc.returncode == 0, f"trampoline failed: {proc.stdout}\n{proc.stderr}"

    # App files updated properly
    assert (target / "version.txt").read_text(encoding="utf-8").strip() == "5.0.1"
    assert (target / "app_module.py").read_text(encoding="utf-8").strip() == "VERSION = '5.0.1'"

    # Player save, config, bak, tmp, .env MUST be 100% untouched
    assert (target / "save.json").read_text(encoding="utf-8") == orig_save
    assert (target / "config.json").read_text(encoding="utf-8") == orig_cfg
    assert (target / "save.bak").read_text(encoding="utf-8") == orig_bak
    assert (target / "save.tmp").read_text(encoding="utf-8") == orig_tmp
    assert (target / ".env").read_text(encoding="utf-8") == orig_env

    # Pre-update backup created in backup_dir
    backups = list(backup_dir.glob("save_pre_update_*.json"))
    assert len(backups) == 1
    assert backups[0].read_text(encoding="utf-8") == orig_save


def test_build_release_excludes_sensitive_files_and_validates_sha256(tmp_path: Path) -> None:
    fake_proj = tmp_path / "proj"
    (fake_proj / "core").mkdir(parents=True)
    (fake_proj / "tests").mkdir(parents=True)
    (fake_proj / "__pycache__").mkdir(parents=True)
    (fake_proj / "version.txt").write_text("5.0.0\n", encoding="utf-8")
    (fake_proj / "main.py").write_text("print('hi')\n", encoding="utf-8")
    (fake_proj / "core" / "updater.py").write_text("# clean\n", encoding="utf-8")
    (fake_proj / "CHANGELOG.md").write_text("## v5.0.0\n- See [notes](file:///C:/Users/Alice/notes.md)\n", encoding="utf-8")
    # Forbidden files that MUST never enter dist ZIP
    (fake_proj / "save.json").write_text('{"shells": 123}', encoding="utf-8")
    (fake_proj / "save.bak").write_text("bak", encoding="utf-8")
    (fake_proj / "config.json").write_text('{"repo": "x"}', encoding="utf-8")
    (fake_proj / ".env").write_text("KEY=SECRET", encoding="utf-8")
    (fake_proj / "tests" / "test_dev.py").write_text("assert True\n", encoding="utf-8")
    (fake_proj / "__pycache__" / "main.cpython-312.pyc").write_bytes(b"pyc")

    out_dir = tmp_path / "dist"
    res = build_release(
        base_dir=fake_proj,
        output_dir=out_dir,
        repo="alice/lumina-releases",
        skip_tests=True,
    )
    assert res["ok"] is True
    assert res["audit_violations"] == []

    zip_path = Path(res["zip_path"])
    meta = json.loads(Path(res["version_json_path"]).read_text(encoding="utf-8"))
    assert meta["version"] == "5.0.0"
    assert meta["sha256"] == hashlib.sha256(zip_path.read_bytes()).hexdigest()
    assert meta["download_url"] == "https://github.com/alice/lumina-releases/releases/download/v5.0.0/LuminaWallpaperTank-v5.0.0-win64.zip"
    assert "file:///" not in meta["changelog"]

    with zipfile.ZipFile(zip_path, "r") as zf:
        names = set(zf.namelist())
        assert "LuminaWallpaperTank/main.py" in names
        assert "LuminaWallpaperTank/version.txt" in names
        assert not any("save.json" in n for n in names)
        assert not any("config.json" in n for n in names)
        assert not any(".env" in n for n in names)
        assert not any("tests/" in n for n in names)
        assert not any("__pycache__" in n for n in names)


def test_v511_silent_updater_temp_trampoline_and_guaranteed_exit(tmp_path: Path) -> None:
    import inspect
    from unittest.mock import patch
    import core.updater as upd

    src = inspect.getsource(upd.launch_updater_trampoline)
    assert "CREATE_NO_WINDOW" in src
    assert "DETACHED_PROCESS" not in src
    assert "STARTF_USESHOWWINDOW" in src
    assert "updater_trampoline_run.bat" in src

    bat = (BASE_DIR / "tools" / "updater_trampoline.bat").read_text(encoding="utf-8")
    assert 'findstr /C:",\\"%WAIT_PID%\\","' in bat
    assert "taskkill /PID %WAIT_PID% /T /F" in bat
    assert "taskkill /IM LuminaWallpaperTank.exe /T /F" in bat
    assert 'if /I not "%RELAUNCH_MODE%"=="no_relaunch"' in bat
    assert "/R:2 /W:1" in bat
    assert 'start "" /D "%TARGET_DIR%"' in bat
    for guarded in ("save.json", "config.json", "*.bak", "*.tmp", ".env"):
        assert guarded in bat

    bridge_src = (BASE_DIR / "core" / "bridge_api.py").read_text(encoding="utf-8")
    assert "def _finish_and_exit()" in bridge_src
    assert "os._exit(0)" in bridge_src

    # Verify launch_updater_trampoline prefers staged payload bat and copies outside base_dir
    base_dir = tmp_path / "app"
    stage_root = tmp_path / "stage"
    payload = stage_root / "payload"
    (base_dir / "tools").mkdir(parents=True)
    (payload / "tools").mkdir(parents=True)
    (base_dir / "tools" / "updater_trampoline.bat").write_text("@echo old\n", encoding="utf-8")
    (payload / "tools" / "updater_trampoline.bat").write_text("@echo new_staged\n", encoding="utf-8")

    captured: dict = {}

    def _fake_popen(args, **kwargs):
        captured["args"] = args
        captured["kwargs"] = kwargs
        return object()

    with patch.object(upd.subprocess, "Popen", side_effect=_fake_popen):
        ok = upd.launch_updater_trampoline(base_dir, payload, pid=12345, no_relaunch=True)
    assert ok is True
    ran_bat = Path(captured["args"][2])
    assert ran_bat == stage_root / "updater_trampoline_run.bat"
    assert ran_bat.read_text(encoding="utf-8") == "@echo new_staged\n"
    assert Path(captured["kwargs"]["cwd"]) == stage_root
    if os.name == "nt":
        flags = captured["kwargs"]["creationflags"]
        assert flags & subprocess.CREATE_NO_WINDOW
        assert not (flags & getattr(subprocess, "DETACHED_PROCESS", 0x00000008))


def test_v511_trampoline_handles_real_live_pid_and_updates(tmp_path: Path) -> None:
    if os.name != "nt":
        return

    import sys

    target = tmp_path / "installed_app"
    payload = tmp_path / "payload"
    backup_dir = tmp_path / "backups"
    log_file = tmp_path / "logs" / "updater.log"
    target.mkdir()
    payload.mkdir()

    orig_save = '{"schema_version": 17, "shells": 12345}'
    (target / "save.json").write_text(orig_save, encoding="utf-8")
    (target / "version.txt").write_text("5.0.1\n", encoding="utf-8")
    (payload / "version.txt").write_text("5.1.1\n", encoding="utf-8")

    # Spawn a real live sleeping subprocess to simulate a hung old exe PID
    dummy = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(60)"],
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    try:
        env = dict(os.environ)
        env["LUMINA_BACKUP_DIR"] = str(backup_dir)
        env["LUMINA_UPDATE_LOG"] = str(log_file)
        bat = BASE_DIR / "tools" / "updater_trampoline.bat"
        proc = subprocess.run(
            ["cmd.exe", "/c", str(bat), str(payload), str(target), str(dummy.pid), "no_relaunch"],
            env=env,
            creationflags=subprocess.CREATE_NO_WINDOW,
            capture_output=True,
            text=True,
            timeout=30,
        )
        assert proc.returncode == 0, f"trampoline failed: {proc.stdout}\n{proc.stderr}"
        assert dummy.poll() is not None, "Expected trampoline to terminate stuck PID"
        assert (target / "version.txt").read_text(encoding="utf-8").strip() == "5.1.1"
        assert (target / "save.json").read_text(encoding="utf-8") == orig_save
        assert log_file.is_file()
        log_text = log_file.read_text(encoding="utf-8", errors="ignore")
        assert "forcing termination" in log_text
        assert "Update complete - no_relaunch mode." in log_text
    finally:
        if dummy.poll() is None:
            dummy.kill()
            dummy.wait(timeout=5)
