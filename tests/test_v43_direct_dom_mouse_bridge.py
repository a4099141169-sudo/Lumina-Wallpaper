"""v4.3 Regression tests: non-blocking direct DOM/Canvas mouse bridge for Win11 24H2."""

from __future__ import annotations

import ctypes.wintypes as wt
from pathlib import Path
from unittest.mock import MagicMock

from pynput import mouse

import win32.wallpaper_window as ww
from core.input_engine import GlobalInputListener

BASE_DIR = Path(__file__).resolve().parent.parent


def test_map_interactive_point_dpi_normalization_and_guards(monkeypatch) -> None:
    ctrl = ww.WallpaperWindowController(4480, 1440, 0, 0)
    ctrl._hwnd = 100

    fake_user32 = MagicMock()

    def _fill_rect(_hwnd, ptr):
        rect = ctypes_deref(ptr)
        rect.left = 0
        rect.top = 0
        rect.right = 4480
        rect.bottom = 1440
        return True

    def ctypes_deref(ptr):
        return ptr._obj

    fake_user32.GetWindowRect.side_effect = _fill_rect
    monkeypatch.setattr(ww, "USER32", fake_user32)

    # Passthrough mode -> blocked
    ctrl._interactive = False
    assert ctrl.map_interactive_point(1280, 90) == (False, 0.0, 0.0)

    ctrl._interactive = True

    # Over another app (Chrome/VSCode/Taskbar) -> blocked
    fake_user32.WindowFromPoint.return_value = 999
    monkeypatch.setattr(ctrl, "_is_own_window_or_child", lambda _h: False)
    monkeypatch.setattr(ctrl, "_is_desktop_shell_hwnd", lambda _h: False)
    assert ctrl.map_interactive_point(1280, 90) == (False, 0.0, 0.0)

    # Over desktop shell or own window -> normalized accurately
    fake_user32.WindowFromPoint.return_value = 777
    monkeypatch.setattr(ctrl, "_is_desktop_shell_hwnd", lambda h: h == 777)
    ok, rx, ry = ctrl.map_interactive_point(2240, 720)
    assert ok is True
    assert abs(rx - 0.5) < 1e-6
    assert abs(ry - 0.5) < 1e-6

    # Own child window also allowed (for native-hit but Chromium-unfocused cases)
    monkeypatch.setattr(ctrl, "_is_own_window_or_child", lambda h: h == 100)
    fake_user32.WindowFromPoint.return_value = 100
    ok2, rx2, ry2 = ctrl.map_interactive_point(4480, 0)
    assert ok2 is True and abs(rx2 - 1.0) < 1e-6 and abs(ry2 - 0.0) < 1e-6

    # Out of window rect -> blocked
    assert ctrl.map_interactive_point(5000, 100) == (False, 0.0, 0.0)
    assert isinstance(wt.RECT(), wt.RECT)


def test_input_listener_interactive_queue_coalesces_moves() -> None:
    listener = GlobalInputListener(on_toggle_mode=lambda: None)
    listener._on_mouse_move(100, 100)
    listener._last_queue_move_ts -= 0.05
    listener._on_mouse_move(150, 120)
    listener._on_mouse_click(150, 120, mouse.Button.left, True)   # down queued for Decor Mode drag
    listener._on_mouse_click(150, 120, mouse.Button.left, False)  # release queued as click
    listener._on_mouse_scroll(150, 120, 0, -2)

    items = listener.drain_interactive_mouse()
    assert items == [
        ("move", 150, 120, 0),
        ("down", 150, 120, 0),
        ("click", 150, 120, 0),
        ("wheel", 150, 120, -2),
    ]
    assert listener.drain_interactive_mouse() == []


def test_on_native_mouse_bridge_contract_and_dedup() -> None:
    bridge = (BASE_DIR / "core" / "bridge_api.py").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    assert "LuminaBridge.onNativeMouse" in bridge
    assert "drain_interactive_mouse" in bridge
    assert "onNativeMouse(kind, rx, ry, wheelDelta)" in ui
    assert "ev.isTrusted" in ui
    assert "lastNativeDomClickTs" in ui
    assert "clickable.click()" in ui
