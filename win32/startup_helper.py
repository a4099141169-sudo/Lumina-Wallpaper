"""Optional Windows Startup toggle via HKCU Run registry key (OFF by default)."""

from __future__ import annotations

import os
import sys
from pathlib import Path

RUN_KEY_PATH = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_VALUE_NAME = "LuminaWallpaperTank"


def _startup_command(project_dir: Path) -> str:
    if getattr(sys, "frozen", False):
        return f'"{Path(sys.executable).resolve()}"'
    exe_path = (Path(project_dir) / "LuminaWallpaperTank.exe").resolve()
    if exe_path.is_file():
        return f'"{exe_path}"'
    py = Path(sys.executable)
    pyw = py.with_name("pythonw.exe")
    exe = str(pyw if pyw.is_file() else py)
    main_py = str((Path(project_dir) / "main.py").resolve())
    return f'"{exe}" "{main_py}"'


def is_startup_enabled() -> bool:
    if os.name != "nt":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_READ) as key:
            winreg.QueryValueEx(key, APP_VALUE_NAME)
            return True
    except OSError:
        return False


def set_startup_enabled(enabled: bool, project_dir: Path) -> bool:
    if os.name != "nt":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY_PATH, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                winreg.SetValueEx(key, APP_VALUE_NAME, 0, winreg.REG_SZ, _startup_command(project_dir))
            else:
                try:
                    winreg.DeleteValue(key, APP_VALUE_NAME)
                except FileNotFoundError:
                    pass
        return True
    except OSError:
        return False
