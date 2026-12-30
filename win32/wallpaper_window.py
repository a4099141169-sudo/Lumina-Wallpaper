"""Win32 multi-monitor wallpaper layering behind desktop icons (Win11 24H2 & Win10/11 23H2).

Spans a SINGLE continuous extended canvas across all monitors using virtual screen bounds
(SM_XVIRTUALSCREEN..SM_CYVIRTUALSCREEN), never duplicating windows.
- Wallpaper Mode (default, Click-Through): mounts directly behind SHELLDLL_DefView inside
  Progman (Win11 24H2+) or background WorkerW (Win10/11 23H2).
- Interactive Mode (Alt+H): detaches to top-level HWND_BOTTOM spanning the virtual screen.
"""

from __future__ import annotations

import ctypes
import ctypes.wintypes as wintypes
import os
import threading
from typing import Any

WINDOW_TITLE = "Lumina Wallpaper Tank"

GWL_STYLE = -16
GWL_EXSTYLE = -20
GW_HWNDNEXT = 2
GW_HWNDPREV = 3
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_APPWINDOW = 0x00040000
WS_EX_LAYERED = 0x00080000
LWA_ALPHA = 0x00000002

HWND_TOP = 0
HWND_BOTTOM = 1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_FRAMECHANGED = 0x0020
SWP_SHOWWINDOW = 0x0040
SWP_HIDEWINDOW = 0x0080
SW_HIDE = 0
SW_SHOWNOACTIVATE = 4
RDW_INVALIDATE = 0x0001
RDW_ERASE = 0x0004
RDW_ALLCHILDREN = 0x0080
RDW_UPDATENOW = 0x0100
SPI_SETDESKWALLPAPER = 0x0014
SPI_GETWORKAREA = 0x0030
SPI_GETDESKWALLPAPER = 0x0073
SPIF_SENDCHANGE = 0x0002
SMTO_NORMAL = 0x0000
MSG_SPAWN_WORKERW = 0x052C

SM_CXSCREEN = 0
SM_CYSCREEN = 1
SM_XVIRTUALSCREEN = 76
SM_YVIRTUALSCREEN = 77
SM_CXVIRTUALSCREEN = 78
SM_CYVIRTUALSCREEN = 79

WM_SETFOCUS = 0x0007
WM_MOUSEMOVE = 0x0200
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_MOUSEWHEEL = 0x020A
MK_LBUTTON = 0x0001
GA_ROOT = 2

DESKTOP_SHELL_CLASSES = frozenset({"Progman", "WorkerW", "SHELLDLL_DefView", "SysListView32"})

ENUMCHILDPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

MONITORENUMPROC = ctypes.WINFUNCTYPE(
    wintypes.BOOL, wintypes.HMONITOR, wintypes.HDC, ctypes.POINTER(wintypes.RECT), wintypes.LPARAM
)


def _setup_user32() -> Any | None:
    """Configure 64-bit safe ctypes prototypes for user32.dll on Windows."""
    if os.name != "nt":
        return None
    try:
        user32 = ctypes.windll.user32
        user32.FindWindowW.argtypes = [wintypes.LPCWSTR, wintypes.LPCWSTR]
        user32.FindWindowW.restype = wintypes.HWND

        user32.FindWindowExW.argtypes = [
            wintypes.HWND,
            wintypes.HWND,
            wintypes.LPCWSTR,
            wintypes.LPCWSTR,
        ]
        user32.FindWindowExW.restype = wintypes.HWND

        user32.SendMessageTimeoutW.argtypes = [
            wintypes.HWND,
            wintypes.UINT,
            wintypes.WPARAM,
            wintypes.LPARAM,
            wintypes.UINT,
            wintypes.UINT,
            ctypes.POINTER(ctypes.c_size_t),
        ]
        user32.SendMessageTimeoutW.restype = wintypes.LPARAM

        user32.SetParent.argtypes = [wintypes.HWND, wintypes.HWND]
        user32.SetParent.restype = wintypes.HWND

        user32.GetParent.argtypes = [wintypes.HWND]
        user32.GetParent.restype = wintypes.HWND

        user32.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
        user32.GetWindow.restype = wintypes.HWND

        user32.GetAncestor.argtypes = [wintypes.HWND, wintypes.UINT]
        user32.GetAncestor.restype = wintypes.HWND

        user32.IsWindow.argtypes = [wintypes.HWND]
        user32.IsWindow.restype = wintypes.BOOL

        user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        user32.GetClassNameW.restype = ctypes.c_int

        user32.EnumChildWindows.argtypes = [wintypes.HWND, ENUMCHILDPROC, wintypes.LPARAM]
        user32.EnumChildWindows.restype = wintypes.BOOL

        user32.WindowFromPoint.argtypes = [wintypes.POINT]
        user32.WindowFromPoint.restype = wintypes.HWND

        user32.ScreenToClient.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
        user32.ScreenToClient.restype = wintypes.BOOL

        user32.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
        user32.PostMessageW.restype = wintypes.BOOL

        user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        user32.GetWindowRect.restype = wintypes.BOOL

        user32.InvalidateRect.argtypes = [wintypes.HWND, ctypes.c_void_p, wintypes.BOOL]
        user32.InvalidateRect.restype = wintypes.BOOL

        user32.RedrawWindow.argtypes = [
            wintypes.HWND,
            ctypes.c_void_p,
            wintypes.HANDLE,
            wintypes.UINT,
        ]
        user32.RedrawWindow.restype = wintypes.BOOL

        user32.GetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.GetWindowLongW.restype = ctypes.c_long

        user32.SetWindowLongW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
        user32.SetWindowLongW.restype = ctypes.c_long

        user32.SetWindowPos.argtypes = [
            wintypes.HWND,
            wintypes.HWND,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            ctypes.c_int,
            wintypes.UINT,
        ]
        user32.SetWindowPos.restype = wintypes.BOOL

        user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
        user32.ShowWindow.restype = wintypes.BOOL

        user32.SetLayeredWindowAttributes.argtypes = [
            wintypes.HWND,
            wintypes.COLORREF,
            wintypes.BYTE,
            wintypes.DWORD,
        ]
        user32.SetLayeredWindowAttributes.restype = wintypes.BOOL

        user32.GetSystemMetrics.argtypes = [ctypes.c_int]
        user32.GetSystemMetrics.restype = ctypes.c_int

        user32.EnumDisplayMonitors.argtypes = [
            wintypes.HDC,
            ctypes.c_void_p,
            MONITORENUMPROC,
            wintypes.LPARAM,
        ]
        user32.EnumDisplayMonitors.restype = wintypes.BOOL

        user32.SystemParametersInfoW.argtypes = [
            wintypes.UINT,
            wintypes.UINT,
            ctypes.c_void_p,
            wintypes.UINT,
        ]
        user32.SystemParametersInfoW.restype = wintypes.BOOL

        # Enable Per-Monitor DPI Awareness v2 so coordinates match physical pixels
        try:
            user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
            user32.SetProcessDpiAwarenessContext.restype = wintypes.BOOL
            if not user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
                user32.SetProcessDPIAware()
        except Exception:
            try:
                user32.SetProcessDPIAware()
            except Exception:
                pass
        return user32
    except Exception:
        return None


USER32 = _setup_user32()


def get_virtual_screen_layout() -> dict[str, Any]:
    """Return virtual screen bounds and per-monitor rects normalized relative to (vx, vy)."""
    if USER32 is None:
        return {
            "vx": 0,
            "vy": 0,
            "vw": 1920,
            "vh": 1080,
            "safeBottom": 64,
            "safeRight": 26,
            "primary": {"left": 0, "top": 0, "width": 1920, "height": 1080},
            "monitors": [
                {"left": 0, "top": 0, "right": 1920, "bottom": 1080, "width": 1920, "height": 1080, "primary": True}
            ],
        }

    try:
        pw = max(640, int(USER32.GetSystemMetrics(SM_CXSCREEN)))
        ph = max(480, int(USER32.GetSystemMetrics(SM_CYSCREEN)))
        vx = int(USER32.GetSystemMetrics(SM_XVIRTUALSCREEN))
        vy = int(USER32.GetSystemMetrics(SM_YVIRTUALSCREEN))
        vw = max(pw, int(USER32.GetSystemMetrics(SM_CXVIRTUALSCREEN)))
        vh = max(ph, int(USER32.GetSystemMetrics(SM_CYVIRTUALSCREEN)))

        rect = wintypes.RECT()
        ok = USER32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0)
        if ok and rect.bottom > 0:
            taskbar_h = max(0, ph - int(rect.bottom))
            safe_bottom = max(56, taskbar_h + 18)
            taskbar_right = max(0, pw - int(rect.right))
            safe_right = max(26, taskbar_right + 22)
        else:
            safe_bottom = 64
            safe_right = 26

        raw_monitors: list[tuple[int, int, int, int]] = []

        def _cb(_hmon: Any, _hdc: Any, lprc: Any, _lp: Any) -> bool:
            r = lprc.contents
            raw_monitors.append((int(r.left), int(r.top), int(r.right), int(r.bottom)))
            return True

        USER32.EnumDisplayMonitors(None, None, MONITORENUMPROC(_cb), 0)
        if not raw_monitors:
            raw_monitors = [(0, 0, pw, ph)]

        monitors: list[dict[str, Any]] = []
        primary_rect = {"left": -vx, "top": -vy, "width": pw, "height": ph}
        for left, top, right, bottom in sorted(raw_monitors, key=lambda m: (m[0], m[1])):
            is_primary = left == 0 and top == 0
            entry = {
                "left": left - vx,
                "top": top - vy,
                "right": right - vx,
                "bottom": bottom - vy,
                "width": right - left,
                "height": bottom - top,
                "primary": is_primary,
                "abs_left": left,
                "abs_top": top,
                "abs_right": right,
                "abs_bottom": bottom,
            }
            monitors.append(entry)
            if is_primary:
                primary_rect = {
                    "left": entry["left"],
                    "top": entry["top"],
                    "width": entry["width"],
                    "height": entry["height"],
                }

        return {
            "vx": vx,
            "vy": vy,
            "vw": vw,
            "vh": vh,
            "safeBottom": safe_bottom,
            "safeRight": safe_right,
            "primary": primary_rect,
            "monitors": monitors,
        }
    except Exception:
        return {
            "vx": 0,
            "vy": 0,
            "vw": 1920,
            "vh": 1080,
            "safeBottom": 64,
            "safeRight": 26,
            "primary": {"left": 0, "top": 0, "width": 1920, "height": 1080},
            "monitors": [
                {"left": 0, "top": 0, "right": 1920, "bottom": 1080, "width": 1920, "height": 1080, "primary": True}
            ],
        }


def get_screen_metrics() -> tuple[int, int, int]:
    """Compatibility helper returning (virtual_width, virtual_height, safe_bottom)."""
    layout = get_virtual_screen_layout()
    return int(layout["vw"]), int(layout["vh"]), int(layout["safeBottom"])


class WallpaperWindowController:
    """Spans a single extended window across all monitors behind desktop icons."""

    def __init__(
        self,
        width: int,
        height: int,
        vx: int = 0,
        vy: int = 0,
        title: str = WINDOW_TITLE,
    ) -> None:
        self._vx = int(vx)
        self._vy = int(vy)
        self._width = int(width)
        self._height = int(height)
        self._title = title
        self._hwnd: int | None = None
        self._interactive = False
        self._was_hidden = False
        self._host_kind = "none"
        self._host_hwnd: int | None = None
        self._defview_hwnd: int | None = None
        self._progman_hwnd: int | None = None
        self._render_hwnd: int | None = None
        self._lock = threading.Lock()

    def update_bounds(self, vx: int, vy: int, width: int, height: int) -> None:
        with self._lock:
            self._vx = int(vx)
            self._vy = int(vy)
            self._width = int(width)
            self._height = int(height)

    def get_hwnd(self) -> int | None:
        with self._lock:
            return self._hwnd

    def get_host_info(self) -> tuple[str, int | None, int | None]:
        with self._lock:
            return self._host_kind, self._host_hwnd, self._defview_hwnd

    def resolve_hwnd(self, window: Any) -> int | None:
        if USER32 is None:
            return None
        hwnd: int | None = None
        try:
            native = getattr(window, "native", None)
            handle = getattr(native, "Handle", None) if native is not None else None
            if handle is not None:
                val = int(handle.ToInt64()) if hasattr(handle, "ToInt64") else int(handle)
                if val:
                    hwnd = val
        except Exception:
            hwnd = None

        if not hwnd:
            try:
                found = USER32.FindWindowW(None, self._title)
                if found:
                    hwnd = int(found)
            except Exception:
                hwnd = None

        if hwnd:
            with self._lock:
                self._hwnd = hwnd
        return hwnd

    def _discover_wallpaper_host(self) -> tuple[str, int | None, int | None, int | None]:
        if USER32 is None:
            return "fallback", None, None, None

        progman = USER32.FindWindowW("Progman", None)
        if not progman:
            return "fallback", None, None, None
        progman_int = int(progman)

        result = ctypes.c_size_t(0)
        USER32.SendMessageTimeoutW(
            progman, MSG_SPAWN_WORKERW, 0x0D, 0x1, SMTO_NORMAL, 1000, ctypes.byref(result)
        )

        # Windows 11 24H2 Raised Desktop (SHELLDLL_DefView stays inside Progman)
        defview = USER32.FindWindowExW(progman, None, "SHELLDLL_DefView", None)
        if defview:
            child_worker = USER32.FindWindowExW(progman, None, "WorkerW", None)
            if not child_worker:
                USER32.SendMessageTimeoutW(
                    progman, MSG_SPAWN_WORKERW, 0, 0, SMTO_NORMAL, 1000, ctypes.byref(result)
                )
            return "progman_24h2", progman_int, int(defview), progman_int

        # Windows 10 / Windows 11 23H2 sibling WorkerW behind SHELLDLL_DefView
        w = USER32.FindWindowExW(None, None, "WorkerW", None)
        while w:
            sd = USER32.FindWindowExW(w, None, "SHELLDLL_DefView", None)
            if sd:
                bg_worker = USER32.FindWindowExW(None, w, "WorkerW", None)
                if bg_worker:
                    return "workerw_legacy", int(bg_worker), int(sd), progman_int
                break
            w = USER32.FindWindowExW(None, w, "WorkerW", None)

        return "fallback", None, None, progman_int

    def _host_relative_origin(self, host_hwnd: int) -> tuple[int, int]:
        """Compute virtual (vx, vy) relative to host_hwnd screen origin (supports negative X/Y)."""
        if USER32 is None:
            return 0, 0
        hr = wintypes.RECT()
        if USER32.GetWindowRect(wintypes.HWND(host_hwnd), ctypes.byref(hr)):
            return self._vx - int(hr.left), self._vy - int(hr.top)
        return 0, 0

    def apply_mode(self, interactive: bool, show: bool = True) -> bool:
        if USER32 is None:
            return False
        hwnd = self.get_hwnd()
        if not hwnd:
            return False

        hwnd_ptr = wintypes.HWND(hwnd)
        target_interactive = bool(interactive)
        vis_flag = SWP_SHOWWINDOW if show else SWP_HIDEWINDOW

        try:
            # Discover/cache wallpaper host once so WebView2 is NEVER torn down across Alt+H switches
            with self._lock:
                host_kind = self._host_kind
                host_hwnd = self._host_hwnd
                defview_hwnd = self._defview_hwnd
                progman_hwnd = self._progman_hwnd
                vx, vy, vw, vh = self._vx, self._vy, self._width, self._height

            if host_kind == "none" or (host_kind == "progman_24h2" and (not host_hwnd or not defview_hwnd)):
                host_kind, host_hwnd, defview_hwnd, progman_hwnd = self._discover_wallpaper_host()
                with self._lock:
                    self._host_kind = host_kind
                    self._host_hwnd = host_hwnd
                    self._defview_hwnd = defview_hwnd
                    self._progman_hwnd = progman_hwnd

            with self._lock:
                self._interactive = target_interactive
                was_hidden = self._was_hidden
                just_revealed = bool(show and was_hidden)
                self._was_hidden = not show

            ex_style = int(USER32.GetWindowLongW(hwnd_ptr, GWL_EXSTYLE))
            ex_style |= WS_EX_TOOLWINDOW
            ex_style &= ~(WS_EX_APPWINDOW | WS_EX_LAYERED)

            # Win11 24H2 Progman host: mount ONCE and toggle ONLY Z-order + WS_EX_TRANSPARENT.
            # Never call SetParent(hwnd, None) on Alt+H or Chromium/WebView2 DirectComposition turns black!
            if host_kind == "progman_24h2" and host_hwnd and defview_hwnd:
                rel_x, rel_y = self._host_relative_origin(host_hwnd)
                cur_parent = int(USER32.GetParent(hwnd_ptr) or 0)
                if cur_parent != host_hwnd:
                    USER32.SetParent(hwnd_ptr, wintypes.HWND(host_hwnd))

                if target_interactive:
                    ex_style &= ~WS_EX_TRANSPARENT
                    z_after = wintypes.HWND(HWND_TOP)
                else:
                    ex_style |= WS_EX_TRANSPARENT
                    z_after = wintypes.HWND(defview_hwnd)

                USER32.SetWindowLongW(hwnd_ptr, GWL_EXSTYLE, ex_style)
                if just_revealed:
                    # Sends WM_SHOWWINDOW(TRUE) so WinForms/WebView2 flips CoreWebView2Controller.IsVisible=true
                    USER32.ShowWindow(hwnd_ptr, SW_SHOWNOACTIVATE)
                USER32.SetWindowPos(
                    hwnd_ptr,
                    z_after,
                    rel_x,
                    rel_y,
                    vw,
                    vh,
                    SWP_NOACTIVATE | SWP_FRAMECHANGED | vis_flag,
                )
                if show:
                    USER32.RedrawWindow(
                        hwnd_ptr,
                        None,
                        None,
                        RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW,
                    )
                    USER32.InvalidateRect(wintypes.HWND(host_hwnd), None, False)
                    if just_revealed:
                        USER32.RedrawWindow(
                            wintypes.HWND(host_hwnd),
                            None,
                            None,
                            RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW,
                        )
                    if target_interactive or just_revealed:
                        self.focus_webview()
                return True

            if not target_interactive:
                if host_kind == "workerw_legacy" and host_hwnd:
                    rel_x, rel_y = self._host_relative_origin(host_hwnd)
                    ex_style |= WS_EX_TRANSPARENT
                    USER32.SetWindowLongW(hwnd_ptr, GWL_EXSTYLE, ex_style)
                    cur_parent = int(USER32.GetParent(hwnd_ptr) or 0)
                    if cur_parent != host_hwnd:
                        USER32.SetParent(hwnd_ptr, wintypes.HWND(host_hwnd))
                    if just_revealed:
                        USER32.ShowWindow(hwnd_ptr, SW_SHOWNOACTIVATE)
                    USER32.SetWindowPos(
                        hwnd_ptr,
                        None,
                        rel_x,
                        rel_y,
                        vw,
                        vh,
                        SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED | vis_flag,
                    )
                    if show:
                        USER32.RedrawWindow(
                            hwnd_ptr,
                            None,
                            None,
                            RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW,
                        )
                        if just_revealed:
                            self.focus_webview()
                    return True

                USER32.SetParent(hwnd_ptr, None)
                ex_style |= WS_EX_LAYERED | WS_EX_TRANSPARENT
                USER32.SetWindowLongW(hwnd_ptr, GWL_EXSTYLE, ex_style)
                USER32.SetLayeredWindowAttributes(hwnd_ptr, 0, 255, LWA_ALPHA)
                if just_revealed:
                    USER32.ShowWindow(hwnd_ptr, SW_SHOWNOACTIVATE)
                USER32.SetWindowPos(
                    hwnd_ptr,
                    wintypes.HWND(HWND_BOTTOM),
                    vx,
                    vy,
                    vw,
                    vh,
                    SWP_NOACTIVATE | SWP_FRAMECHANGED | vis_flag,
                )
                return True

            USER32.SetParent(hwnd_ptr, None)
            ex_style &= ~WS_EX_TRANSPARENT
            USER32.SetWindowLongW(hwnd_ptr, GWL_EXSTYLE, ex_style)
            USER32.SetWindowPos(
                hwnd_ptr,
                wintypes.HWND(HWND_BOTTOM),
                vx,
                vy,
                vw,
                vh,
                SWP_NOACTIVATE | SWP_FRAMECHANGED | vis_flag,
            )
            if progman_hwnd:
                USER32.InvalidateRect(wintypes.HWND(progman_hwnd), None, True)
            return True
        except Exception:
            return False

    def nudge_compositor(self) -> bool:
        """Wake Chromium/WebView2 DirectComposition swapchain after hidden->visible reveal."""
        if USER32 is None:
            return False
        with self._lock:
            hwnd = self._hwnd
            interactive = self._interactive
            host_kind = self._host_kind
            host_hwnd = self._host_hwnd
            defview_hwnd = self._defview_hwnd
        if not hwnd:
            return False
        try:
            hp = wintypes.HWND(hwnd)
            USER32.ShowWindow(hp, SW_SHOWNOACTIVATE)
            if host_kind == "progman_24h2" and defview_hwnd:
                z_after = wintypes.HWND(HWND_TOP if interactive else defview_hwnd)
                USER32.SetWindowPos(
                    hp,
                    z_after,
                    0,
                    0,
                    0,
                    0,
                    SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_SHOWWINDOW,
                )
            else:
                USER32.SetWindowPos(
                    hp,
                    None,
                    0,
                    0,
                    0,
                    0,
                    SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE | SWP_FRAMECHANGED | SWP_SHOWWINDOW,
                )
            USER32.RedrawWindow(hp, None, None, RDW_INVALIDATE | RDW_ALLCHILDREN | RDW_UPDATENOW)
            if host_hwnd:
                USER32.InvalidateRect(wintypes.HWND(host_hwnd), None, False)
            self.focus_webview()
            return True
        except Exception:
            return False

    def keep_at_bottom(self) -> None:
        if USER32 is None:
            return
        with self._lock:
            hwnd = self._hwnd
            interactive = self._interactive
            host_kind = self._host_kind
            defview_hwnd = self._defview_hwnd
        if not hwnd:
            return
        try:
            hwnd_ptr = wintypes.HWND(hwnd)
            if host_kind == "progman_24h2" and defview_hwnd:
                if not interactive:
                    prev_hwnd = USER32.GetWindow(hwnd_ptr, GW_HWNDPREV)
                    if prev_hwnd and int(prev_hwnd) == int(defview_hwnd):
                        return
                    USER32.SetWindowPos(
                        hwnd_ptr,
                        wintypes.HWND(defview_hwnd),
                        0,
                        0,
                        0,
                        0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                    )
                else:
                    if not USER32.GetWindow(hwnd_ptr, GW_HWNDPREV):
                        return
                    USER32.SetWindowPos(
                        hwnd_ptr,
                        wintypes.HWND(HWND_TOP),
                        0,
                        0,
                        0,
                        0,
                        SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                    )
                return

            if not interactive:
                if host_kind == "workerw_legacy":
                    return
                if not USER32.GetWindow(hwnd_ptr, GW_HWNDNEXT):
                    return
                USER32.SetWindowPos(
                    hwnd_ptr,
                    wintypes.HWND(HWND_BOTTOM),
                    0,
                    0,
                    0,
                    0,
                    SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                )
            else:
                if not USER32.GetWindow(hwnd_ptr, GW_HWNDNEXT):
                    return
                USER32.SetWindowPos(
                    hwnd_ptr,
                    wintypes.HWND(HWND_BOTTOM),
                    0,
                    0,
                    0,
                    0,
                    SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE,
                )
        except Exception:
            pass

    def _get_class_name(self, hwnd: int) -> str:
        if USER32 is None or not hwnd:
            return ""
        try:
            buf = ctypes.create_unicode_buffer(128)
            length = USER32.GetClassNameW(wintypes.HWND(hwnd), buf, 128)
            return buf.value if length > 0 else ""
        except Exception:
            return ""

    def find_webview_input_hwnd(self) -> int | None:
        if USER32 is None:
            return None
        with self._lock:
            root_hwnd = self._hwnd
            cached = self._render_hwnd
        if not root_hwnd:
            return None
        try:
            if cached and USER32.IsWindow(wintypes.HWND(cached)):
                return cached
        except Exception:
            pass

        found_chrome: list[int] = []
        found_d3d: list[int] = []

        def _cb(child_hwnd: Any, _lp: Any) -> bool:
            cid = int(child_hwnd or 0)
            cls = self._get_class_name(cid)
            if cls == "Chrome_RenderWidgetHostHWND":
                found_chrome.append(cid)
                return False
            if cls == "Intermediate D3D Window":
                found_d3d.append(cid)
            return True

        try:
            USER32.EnumChildWindows(wintypes.HWND(root_hwnd), ENUMCHILDPROC(_cb), 0)
        except Exception:
            pass
        chosen = found_chrome[0] if found_chrome else (found_d3d[0] if found_d3d else root_hwnd)
        with self._lock:
            self._render_hwnd = chosen
        return chosen

    def _is_own_window_or_child(self, target_hwnd: int) -> bool:
        if USER32 is None or not target_hwnd:
            return False
        with self._lock:
            root_hwnd = self._hwnd
        if not root_hwnd:
            return False
        cur = int(target_hwnd)
        for _ in range(12):
            if not cur:
                return False
            if cur == int(root_hwnd):
                return True
            try:
                cur = int(USER32.GetParent(wintypes.HWND(cur)) or 0)
            except Exception:
                return False
        return False

    def _is_desktop_shell_hwnd(self, target_hwnd: int) -> bool:
        if USER32 is None or not target_hwnd:
            return False
        candidates = [int(target_hwnd)]
        try:
            parent = int(USER32.GetParent(wintypes.HWND(target_hwnd)) or 0)
            if parent:
                candidates.append(parent)
        except Exception:
            pass
        try:
            root = int(USER32.GetAncestor(wintypes.HWND(target_hwnd), GA_ROOT) or 0)
            if root:
                candidates.append(root)
        except Exception:
            pass
        for cid in candidates:
            if self._get_class_name(cid) in DESKTOP_SHELL_CLASSES:
                return True
        return False

    def focus_webview(self) -> None:
        if USER32 is None:
            return
        target = self.find_webview_input_hwnd()
        if not target:
            return
        try:
            USER32.PostMessageW(wintypes.HWND(target), WM_SETFOCUS, 0, 0)
        except Exception:
            pass

    def map_interactive_point(self, screen_x: int, screen_y: int) -> tuple[bool, float, float]:
        """Validate cursor belongs to desktop/our window and normalize to [0, 1] viewport coords."""
        if USER32 is None:
            return False, 0.0, 0.0
        with self._lock:
            interactive = self._interactive
            root_hwnd = self._hwnd
        if not interactive or not root_hwnd:
            return False, 0.0, 0.0
        try:
            pt_hwnd = int(USER32.WindowFromPoint(wintypes.POINT(int(screen_x), int(screen_y))) or 0)
        except Exception:
            return False, 0.0, 0.0
        if not pt_hwnd:
            return False, 0.0, 0.0
        # Never hijack clicks/hovers over Chrome, VSCode, taskbar, or any other app
        if not (self._is_own_window_or_child(pt_hwnd) or self._is_desktop_shell_hwnd(pt_hwnd)):
            return False, 0.0, 0.0

        rect = wintypes.RECT()
        try:
            if not USER32.GetWindowRect(wintypes.HWND(root_hwnd), ctypes.byref(rect)):
                return False, 0.0, 0.0
        except Exception:
            return False, 0.0, 0.0
        w = max(1, int(rect.right) - int(rect.left))
        h = max(1, int(rect.bottom) - int(rect.top))
        rx = (float(screen_x) - float(rect.left)) / float(w)
        ry = (float(screen_y) - float(rect.top)) / float(h)
        if rx < 0.0 or rx > 1.0 or ry < 0.0 or ry > 1.0:
            return False, 0.0, 0.0
        return True, rx, ry

    def forward_mouse_event(
        self,
        kind: str,
        screen_x: int,
        screen_y: int,
        wheel_delta: int = 0,
    ) -> bool:
        """Forward mouse events intercepted by Win11 24H2 SHELLDLL_DefView into WebView2."""
        if USER32 is None:
            return False
        with self._lock:
            interactive = self._interactive
            root_hwnd = self._hwnd
        if not interactive or not root_hwnd:
            return False
        try:
            pt_hwnd = int(USER32.WindowFromPoint(wintypes.POINT(int(screen_x), int(screen_y))) or 0)
        except Exception:
            return False
        if not pt_hwnd:
            return False
        # Native Win32 already delivered input to WebView2 — never double-fire
        if self._is_own_window_or_child(pt_hwnd):
            return False
        # Cursor is over another user application — never hijack its clicks
        if not self._is_desktop_shell_hwnd(pt_hwnd):
            return False

        target = self.find_webview_input_hwnd()
        if not target:
            return False
        target_ptr = wintypes.HWND(target)
        pt = wintypes.POINT(int(screen_x), int(screen_y))
        try:
            USER32.ScreenToClient(target_ptr, ctypes.byref(pt))
            lparam_client = ((pt.y & 0xFFFF) << 16) | (pt.x & 0xFFFF)
            if kind == "move":
                USER32.PostMessageW(target_ptr, WM_MOUSEMOVE, 0, lparam_client)
                return True
            if kind == "down":
                USER32.PostMessageW(target_ptr, WM_SETFOCUS, 0, 0)
                USER32.PostMessageW(target_ptr, WM_MOUSEMOVE, 0, lparam_client)
                USER32.PostMessageW(target_ptr, WM_LBUTTONDOWN, MK_LBUTTON, lparam_client)
                return True
            if kind == "up":
                USER32.PostMessageW(target_ptr, WM_LBUTTONUP, 0, lparam_client)
                return True
            if kind == "wheel":
                wparam_wheel = ((int(wheel_delta) * 120) & 0xFFFF) << 16
                lparam_screen = ((int(screen_y) & 0xFFFF) << 16) | (int(screen_x) & 0xFFFF)
                USER32.PostMessageW(target_ptr, WM_MOUSEWHEEL, wparam_wheel, lparam_screen)
                return True
        except Exception:
            return False
        return False

    def refresh_desktop_wallpaper(self) -> None:
        """Force Explorer/DWM to immediately repaint the user's original desktop wallpaper."""
        if USER32 is None:
            return
        with self._lock:
            host_hwnd = self._host_hwnd
            defview_hwnd = self._defview_hwnd
            progman_hwnd = self._progman_hwnd
        if not (host_hwnd or defview_hwnd or progman_hwnd):
            return
        try:
            targets: list[int] = []
            for h in (host_hwnd, defview_hwnd, progman_hwnd):
                if h and h not in targets:
                    targets.append(h)
            if progman_hwnd:
                child_w = USER32.FindWindowExW(wintypes.HWND(progman_hwnd), None, "WorkerW", None)
                if child_w and int(child_w) not in targets:
                    targets.append(int(child_w))
            for h in targets:
                hp = wintypes.HWND(h)
                USER32.InvalidateRect(hp, None, True)
                USER32.RedrawWindow(
                    hp,
                    None,
                    None,
                    RDW_INVALIDATE | RDW_ERASE | RDW_ALLCHILDREN | RDW_UPDATENOW,
                )
            buf = ctypes.create_unicode_buffer(512)
            ok = USER32.SystemParametersInfoW(
                SPI_GETDESKWALLPAPER,
                len(buf),
                ctypes.cast(buf, ctypes.c_void_p),
                0,
            )
            wp_ptr = ctypes.cast(buf, ctypes.c_void_p) if (ok and buf.value) else None
            USER32.SystemParametersInfoW(
                SPI_SETDESKWALLPAPER,
                0,
                wp_ptr,
                SPIF_SENDCHANGE,
            )
        except Exception:
            pass

    def detach(self) -> None:
        if USER32 is None:
            return
        with self._lock:
            hwnd = self._hwnd
        try:
            if hwnd:
                hp = wintypes.HWND(hwnd)
                USER32.ShowWindow(hp, SW_HIDE)
                USER32.SetWindowPos(
                    hp,
                    None,
                    0,
                    0,
                    0,
                    0,
                    SWP_HIDEWINDOW | SWP_NOACTIVATE | SWP_NOMOVE | SWP_NOSIZE | SWP_NOZORDER,
                )
                USER32.SetParent(hp, None)
            self.refresh_desktop_wallpaper()
        except Exception:
            pass
