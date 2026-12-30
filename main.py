"""Entry point for Lumina Wallpaper Tank (single-canvas multi-monitor spanning)."""

from __future__ import annotations

import atexit
import ctypes
import json
import os
import sys
import tempfile
from pathlib import Path
from typing import Any

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent
FRONTEND_INDEX = BASE_DIR / "frontend" / "index.html"


def _show_friendly_error(title: str, message: str) -> None:
    """Show a friendly Traditional Chinese dialog on Windows instead of silent crash."""
    try:
        if os.name == "nt":
            ctypes.windll.user32.MessageBoxW(None, str(message), str(title), 0x10)
            return
    except Exception:
        pass
    print(f"[{title}] {message}", file=sys.stderr)


def _get_app_cache_dir() -> Path:
    base = Path(os.environ.get("LOCALAPPDATA") or tempfile.gettempdir())
    cache_dir = base / "LuminaWallpaperTank"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


NETFX_CONFIG_XML = """<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <runtime>
    <loadFromRemoteSources enabled="true"/>
  </runtime>
</configuration>
"""


def _unblock_runtime_dlls(base_dir: Path) -> int:
    """Strip Windows Mark-of-the-Web (Zone.Identifier) streams from runtime binaries."""
    if os.name != "nt":
        return 0
    removed = 0
    targets: list[Path] = []
    exts = {".dll", ".pyd", ".exe"}
    try:
        for child in base_dir.iterdir():
            if child.is_file() and child.suffix.lower() in exts:
                targets.append(child)
    except OSError:
        pass
    internal_dir = base_dir / "_internal"
    if internal_dir.is_dir():
        try:
            for item in internal_dir.rglob("*"):
                if item.is_file() and item.suffix.lower() in exts:
                    targets.append(item)
        except OSError:
            pass
    for path in targets:
        ads_path = f"{path}:Zone.Identifier"
        try:
            os.remove(ads_path)
            removed += 1
        except OSError:
            pass
    return removed


def _ensure_netfx_remote_sources_config(base_dir: Path, cache_dir: Path) -> Path:
    """Ensure a .NET Framework config enabling loadFromRemoteSources is active for pythonnet."""
    exe_cfg = Path(base_dir) / "LuminaWallpaperTank.exe.config"
    if exe_cfg.is_file():
        cfg_path = exe_cfg
    else:
        cfg_path = Path(cache_dir) / "netfx.config"
        try:
            cfg_path.parent.mkdir(parents=True, exist_ok=True)
            if not cfg_path.is_file() or "loadFromRemoteSources" not in cfg_path.read_text(encoding="utf-8", errors="ignore"):
                cfg_path.write_text(NETFX_CONFIG_XML, encoding="utf-8")
        except OSError:
            pass
    os.environ.setdefault("PYTHONNET_NETFX_CONFIG_FILE", str(cfg_path))
    return cfg_path


def _load_runtime_modules() -> tuple[Any, Any, Any, Any, Any, Any, Any]:
    try:
        import webview
        from core.asset_server import LocalAssetServer
        from core.bridge_api import AppCoordinator, BridgeApi
        from core.input_engine import GlobalInputListener
        from win32.tray_manager import TrayManager
        from win32.wallpaper_window import WINDOW_TITLE, get_virtual_screen_layout
    except ModuleNotFoundError as exc:
        missing = getattr(exc, "name", "") or str(exc)
        _show_friendly_error(
            "微光深海桌布 - 缺少執行環境元件",
            f"啟動時找不到必要套件：{missing}\n\n"
            "請在遊戲資料夾開啟終端機並執行：\n"
            "  pip install -r requirements.txt\n\n"
            "如尚未安裝 Microsoft Edge WebView2 Runtime，請至微軟官網免費下載安裝後再重開遊戲。",
        )
        raise SystemExit(1) from exc
    return webview, LocalAssetServer, AppCoordinator, BridgeApi, GlobalInputListener, TrayManager, (WINDOW_TITLE, get_virtual_screen_layout)


def main() -> None:
    if not FRONTEND_INDEX.is_file():
        _show_friendly_error(
            "微光深海桌布 - 檔案不完整",
            f"找不到前端入口檔案：{FRONTEND_INDEX}\n\n請確認已將發行壓縮檔完整解壓縮，而非在壓縮檔內直接執行。",
        )
        raise SystemExit(1)

    app_cache_dir = _get_app_cache_dir()
    _unblock_runtime_dlls(BASE_DIR)
    _ensure_netfx_remote_sources_config(BASE_DIR, app_cache_dir)

    webview, LocalAssetServer, AppCoordinator, BridgeApi, GlobalInputListener, TrayManager, win32_syms = _load_runtime_modules()
    WINDOW_TITLE, get_virtual_screen_layout = win32_syms

    webview_storage_dir = app_cache_dir / "webview2"
    webview_storage_dir.mkdir(parents=True, exist_ok=True)

    existing_args = os.environ.get("WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS", "")
    if "CalculateNativeWinOcclusion" not in existing_args:
        extra_args = (
            "--disable-features=ElasticOverscroll,CalculateNativeWinOcclusion "
            "--disable-backgrounding-occluded-windows "
            "--disable-renderer-backgrounding "
            "--disable-background-timer-throttling "
            "--allow-file-access-from-files"
        )
        os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = (
            f"{existing_args} {extra_args}".strip()
        )

    asset_server = LocalAssetServer(BASE_DIR, cache_dir=app_cache_dir / "asset_cache")
    asset_server.start()

    layout = get_virtual_screen_layout()
    vx = int(layout["vx"])
    vy = int(layout["vy"])
    vw = int(layout["vw"])
    vh = int(layout["vh"])

    coordinator = AppCoordinator(
        BASE_DIR,
        layout,
        asset_base_url=asset_server.base_url,
        asset_server=asset_server,
    )
    api = BridgeApi(coordinator)

    window = webview.create_window(
        title=WINDOW_TITLE,
        url=f"{asset_server.base_url}/frontend/index.html",
        js_api=api,
        width=vw,
        height=vh,
        x=vx,
        y=vy,
        resizable=False,
        hidden=True,
        frameless=True,
        easy_drag=False,
        shadow=False,
        focus=False,
        on_top=False,
        transparent=False,
        background_color="#0F294A",
    )

    input_listener = GlobalInputListener(on_toggle_mode=coordinator.toggle_mode)
    tray = TrayManager(
        is_interactive=coordinator.is_interactive,
        on_toggle_mode=coordinator.toggle_mode,
        on_rescan_assets=coordinator.rescan_assets_to_ui,
        on_reset_save=coordinator.reset_save,
        on_exit=coordinator.shutdown,
        get_tanks=coordinator.get_tank_menu_items,
        on_switch_tank=coordinator.switch_tank_from_tray,
        on_save_now=coordinator.save_now,
        on_collect_all=coordinator.collect_all_from_tray,
        on_toggle_clock=coordinator.toggle_clock_from_tray,
        is_clock_enabled=coordinator.is_clock_enabled,
    )
    coordinator.attach(window, input_listener, tray)

    def on_loaded() -> None:
        coordinator.wallpaper.resolve_hwnd(window)
        coordinator.prepare_hidden_wallpaper()
        env_json = json.dumps(coordinator.get_env_payload(), ensure_ascii=False)
        coordinator._eval_js(
            "if (window.LuminaBridge && window.LuminaBridge.setScreenLayout) "
            f"{{ window.LuminaBridge.setScreenLayout({env_json}); }}"
        )
        input_listener.start()
        tray.start()
        coordinator.start_background_loop()

    def on_closing() -> None:
        coordinator.shutdown()

    window.events.loaded += on_loaded
    window.events.closing += on_closing
    atexit.register(coordinator.shutdown)

    try:
        webview.start(
            debug=False,
            private_mode=False,
            storage_path=str(webview_storage_dir),
        )
    except Exception as exc:
        _show_friendly_error(
            "微光深海桌布 - 視窗引擎啟動失敗",
            "無法啟動桌面視窗渲染引擎（Microsoft Edge WebView2）。\n\n"
            "建議處理方式：\n"
            "1. 前往微軟官網下載並安裝「Edge WebView2 Runtime (Evergreen)」。\n"
            "2. 確認防毒軟體未攔截 LuminaWallpaperTank.exe、pythonw.exe 或 _internal 內的 DLL。\n"
            "3. 若解壓在 OneDrive 同步資料夾內，建議改移至 D:\\Games\\LuminaWallpaperTank\\ 後再啟動。\n\n"
            f"技術訊息：{exc}",
        )
        raise SystemExit(1) from exc
    finally:
        coordinator.shutdown()


if __name__ == "__main__":
    main()
