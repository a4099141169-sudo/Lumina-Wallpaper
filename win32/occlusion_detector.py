"""Multi-monitor occlusion detector: throttles to 5 FPS only when ALL monitors are covered.

Filters out DWM-cloaked UWP windows and transparent/tool/noactivate overlays (such as
NVIDIA GeForce Overlay) so normal desktop wallpaper viewing stays at full 60FPS+.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import os
import threading
from typing import Any, Callable

SHELL_CLASSES = {
    "Progman",
    "WorkerW",
    "Shell_TrayWnd",
    "Shell_SecondaryTrayWnd",
    "Windows.UI.Core.CoreWindow",
    "CEF-OSC-WIDGET",
    "PopupHost",
}

GWL_EXSTYLE = -20
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_NOACTIVATE = 0x08000000
IGNORED_EXSTYLE_MASK = WS_EX_TRANSPARENT | WS_EX_TOOLWINDOW | WS_EX_NOACTIVATE
DWMWA_CLOAKED = 14

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def _setup_occlusion_apis() -> tuple[Any | None, Any | None]:
    if os.name != "nt":
        return None, None
    user32 = None
    dwmapi = None
    try:
        user32 = ctypes.windll.user32
        user32.EnumWindows.argtypes = [WNDENUMPROC, wintypes.LPARAM]
        user32.EnumWindows.restype = wintypes.BOOL

        user32.IsWindowVisible.argtypes = [wintypes.HWND]
        user32.IsWindowVisible.restype = wintypes.BOOL

        user32.IsIconic.argtypes = [wintypes.HWND]
        user32.IsIconic.restype = wintypes.BOOL

        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.GetWindowRect.restype = wintypes.BOOL

        user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetClassNameW.restype = ctypes.c_int

        user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.GetWindowLongW.restype = ctypes.c_long
    except Exception:
        user32 = None

    try:
        dwmapi = ctypes.windll.dwmapi
        dwmapi.DwmGetWindowAttribute.argtypes = [
            wintypes.HWND,
            wintypes.DWORD,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        dwmapi.DwmGetWindowAttribute.restype = ctypes.c_long
    except Exception:
        dwmapi = None

    return user32, dwmapi


USER32, DWMAPI = _setup_occlusion_apis()


class OcclusionDetector:
    """Returns True ONLY when every monitor is covered (>=90%) by opaque non-shell windows."""

    def __init__(
        self,
        screen_w: int,
        screen_h: int,
        ignore_hwnd_getter: Callable[[], int | None],
        monitors: list[dict[str, Any]] | None = None,
        coverage_threshold: float = 0.90,
    ) -> None:
        self._lock = threading.Lock()
        self._ignore_hwnd_getter = ignore_hwnd_getter
        self._coverage_threshold = float(coverage_threshold)
        self._monitors: list[tuple[int, int, int, int, float]] = []
        if monitors:
            self.update_monitors(monitors)
        else:
            w = max(1, int(screen_w))
            h = max(1, int(screen_h))
            self._monitors = [(0, 0, w, h, float(w * h))]

    def update_monitors(self, monitors: list[dict[str, Any]]) -> None:
        parsed: list[tuple[int, int, int, int, float]] = []
        for m in monitors or []:
            l = int(m.get("abs_left", m.get("left", 0)))
            t = int(m.get("abs_top", m.get("top", 0)))
            r = int(m.get("abs_right", m.get("right", l + int(m.get("width", 1920)))))
            b = int(m.get("abs_bottom", m.get("bottom", t + int(m.get("height", 1080)))))
            area = float(max(1, (r - l) * (b - t)))
            parsed.append((l, t, r, b, area))
        if parsed:
            with self._lock:
                self._monitors = parsed

    def _is_ignored_window(self, hwnd: Any) -> bool:
        if DWMAPI is not None:
            cloaked = wintypes.DWORD(0)
            res = DWMAPI.DwmGetWindowAttribute(
                hwnd, DWMWA_CLOAKED, ctypes.byref(cloaked), ctypes.sizeof(cloaked)
            )
            if res == 0 and cloaked.value != 0:
                return True

        ex_style = USER32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        if ex_style & IGNORED_EXSTYLE_MASK:
            return True
        return False

    def is_occluded(self) -> bool:
        if USER32 is None:
            return False
        with self._lock:
            monitors = list(self._monitors)
        if not monitors:
            return False

        own = self._ignore_hwnd_getter()
        own_int = int(own) if own else 0
        covered = [False] * len(monitors)

        def _enum_cb(hwnd: Any, _lp: Any) -> bool:
            if all(covered):
                return False
            if not hwnd:
                return True
            if own_int and int(hwnd) == own_int:
                return True
            if not USER32.IsWindowVisible(hwnd) or USER32.IsIconic(hwnd):
                return True

            buf = ctypes.create_unicode_buffer(128)
            if USER32.GetClassNameW(hwnd, buf, 128) > 0:
                if buf.value in SHELL_CLASSES:
                    return True

            if self._is_ignored_window(hwnd):
                return True

            rect = wintypes.RECT()
            if not USER32.GetWindowRect(hwnd, ctypes.byref(rect)):
                return True
            wl, wt, wr, wb = int(rect.left), int(rect.top), int(rect.right), int(rect.bottom)
            if wr <= wl or wb <= wt:
                return True

            for idx, (ml, mt, mr, mb, marea) in enumerate(monitors):
                if covered[idx]:
                    continue
                ix = min(wr, mr) - max(wl, ml)
                iy = min(wb, mb) - max(wt, mt)
                if ix > 0 and iy > 0:
                    if (float(ix * iy) / marea) >= self._coverage_threshold:
                        covered[idx] = True
            return True

        try:
            USER32.EnumWindows(WNDENUMPROC(_enum_cb), 0)
            return all(covered)
        except Exception:
            return False
