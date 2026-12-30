"""v5.5 tests: Real GitHub repo config, frozen .exe support, icon, and .gitignore safety."""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

from core.updater import GITHUB_RELEASE_REPO, is_repo_configured
from win32.startup_helper import _startup_command

ROOT = Path(__file__).resolve().parent.parent


def test_github_release_repo_configured() -> None:
    assert GITHUB_RELEASE_REPO == "a4099141169-sudo/Lumina-Wallpaper"
    assert is_repo_configured(GITHUB_RELEASE_REPO) is True


def test_main_supports_frozen_base_dir() -> None:
    main_src = (ROOT / "main.py").read_text(encoding="utf-8")
    assert 'getattr(sys, "frozen", False)' in main_src
    assert "Path(sys.executable).resolve().parent" in main_src


def test_startup_command_prefers_exe_when_present(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(sys, "frozen", False, raising=False)
    fake_exe = tmp_path / "LuminaWallpaperTank.exe"
    fake_exe.write_bytes(b"MZ")
    cmd = _startup_command(tmp_path)
    assert cmd == f'"{fake_exe.resolve()}"'


def test_app_icon_valid_ico() -> None:
    ico = ROOT / "assets" / "app_icon.ico"
    assert ico.is_file()
    with Image.open(ico) as im:
        assert im.format == "ICO"
        assert max(im.size) >= 128


def test_gitignore_excludes_sensitive_and_build_files() -> None:
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for entry in ("save.json", "save.bak", "config.json", ".env", "dist/", "_internal/", "LuminaWallpaperTank.exe"):
        assert entry in gi, f"Missing {entry} in .gitignore"
