"""v4.2 Regression tests: Win11 24H2 interactive mouse forwarding & offline modal UX."""

from __future__ import annotations

import time
from pathlib import Path
from unittest.mock import MagicMock

from pynput import mouse

import win32.wallpaper_window as ww
from core.input_engine import GlobalInputListener
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_forward_mouse_event_routing_guards(monkeypatch) -> None:
    ctrl = ww.WallpaperWindowController(4480, 1440, 0, 0)
    ctrl._hwnd = 100
    ctrl._render_hwnd = 200

    fake_user32 = MagicMock()
    fake_user32.IsWindow.return_value = True
    posted: list[tuple[int, int, int, int]] = []
    fake_user32.PostMessageW.side_effect = lambda h, m, w, l: posted.append((int(h.value or 0), int(m), int(w), int(l))) or True
    monkeypatch.setattr(ww, "USER32", fake_user32)

    # 1. Passthrough mode: never forward
    ctrl._interactive = False
    assert ctrl.forward_mouse_event("down", 500, 300) is False
    assert posted == []

    ctrl._interactive = True

    # 2. Native hit on own window: never double-fire
    fake_user32.WindowFromPoint.return_value = 200
    monkeypatch.setattr(ctrl, "_is_own_window_or_child", lambda h: h == 200)
    assert ctrl.forward_mouse_event("down", 500, 300) is False
    assert posted == []

    # 3. Cursor over another user app: never hijack
    fake_user32.WindowFromPoint.return_value = 999
    monkeypatch.setattr(ctrl, "_is_own_window_or_child", lambda _h: False)
    monkeypatch.setattr(ctrl, "_is_desktop_shell_hwnd", lambda _h: False)
    assert ctrl.forward_mouse_event("down", 500, 300) is False
    assert posted == []

    # 4. Cursor intercepted by Win11 24H2 SHELLDLL_DefView / SysListView32: forward to WebView2
    fake_user32.WindowFromPoint.return_value = 777
    monkeypatch.setattr(ctrl, "_is_desktop_shell_hwnd", lambda h: h == 777)
    assert ctrl.forward_mouse_event("move", 500, 300) is True
    assert ctrl.forward_mouse_event("down", 500, 300) is True
    assert ctrl.forward_mouse_event("up", 500, 300) is True
    assert ctrl.forward_mouse_event("wheel", 500, 300, 1) is True

    msgs = [m for (_h, m, _w, _l) in posted]
    assert ww.WM_MOUSEMOVE in msgs
    assert ww.WM_SETFOCUS in msgs
    assert ww.WM_LBUTTONDOWN in msgs
    assert ww.WM_LBUTTONUP in msgs
    assert ww.WM_MOUSEWHEEL in msgs


def test_input_listener_mouse_callback_forward() -> None:
    events: list[tuple[str, int, int, int]] = []
    listener = GlobalInputListener(
        on_toggle_mode=lambda: None,
        on_mouse_event=lambda k, x, y, w: events.append((k, x, y, w)),
    )
    listener._on_mouse_click(120, 45, mouse.Button.left, True)
    listener._on_mouse_click(120, 45, mouse.Button.left, False)
    listener._on_mouse_click(120, 45, mouse.Button.right, True)  # ignored for forward
    listener._on_mouse_scroll(120, 45, 0, 2)
    listener._on_mouse_move(200, 60)
    # Rapid second move within 16ms should be throttled
    listener._on_mouse_move(205, 62)

    assert events[0] == ("down", 120, 45, 0)
    assert events[1] == ("up", 120, 45, 0)
    assert events[2] == ("wheel", 120, 45, 2)
    assert events[3] == ("move", 200, 60, 0)
    assert len(events) == 4


def test_offline_summary_skips_short_zero_drop_restart() -> None:
    base = SimulationEngine(BASE_DIR, None)
    saved_short = dict(base.state)
    saved_short["last_saved_at"] = time.time() - 300  # 5 min, baby fish -> 0 drops
    sim_short = SimulationEngine(BASE_DIR, saved_short)
    assert sim_short.last_offline_summary is None

    saved_long = dict(base.state)
    saved_long["last_saved_at"] = time.time() - 7200  # 2 hours -> summary shown
    sim_long = SimulationEngine(BASE_DIR, saved_long)
    assert sim_long.last_offline_summary is not None
