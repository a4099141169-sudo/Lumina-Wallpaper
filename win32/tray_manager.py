"""System tray menu powered by pystray with warm Disney-palette procedural icon."""

from __future__ import annotations

import threading
from typing import Any, Callable

import pystray
from PIL import Image, ImageDraw


def create_tray_image() -> Image.Image:
    """Generate a 64x64 RGBA aquarium orb icon with warm colored linework (no pure black)."""
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Turquoise-to-sapphire water orb with warm pearl rim
    draw.ellipse((2, 2, 61, 61), fill=(21, 96, 134, 240), outline=(146, 232, 238, 255), width=3)
    draw.ellipse((7, 7, 56, 56), fill=(28, 126, 158, 255))
    draw.pieslice((9, 9, 54, 42), start=180, end=360, fill=(96, 214, 208, 185))

    # Warm coral-orange guppy silhouette with soft brown line
    draw.polygon([(39, 32), (51, 22), (51, 42)], fill=(255, 206, 148, 255), outline=(110, 53, 36, 200))
    draw.ellipse((17, 22, 42, 42), fill=(255, 162, 92, 255), outline=(110, 53, 36, 220), width=2)
    draw.ellipse((28, 23, 33, 41), fill=(255, 244, 228, 215))

    # Expressive eye with warm dark-brown pupil
    draw.ellipse((21, 27, 27, 33), fill=(255, 252, 246, 255))
    draw.ellipse((22, 28, 25, 31), fill=(58, 42, 36, 255))

    # Sunlit orb highlight and bubble
    draw.ellipse((15, 13, 27, 20), fill=(238, 252, 250, 175))
    draw.ellipse((42, 14, 48, 20), fill=(216, 250, 248, 220))
    return img


class TrayManager:
    """Manages the Windows system tray icon, quick tank switcher, and actions."""

    def __init__(
        self,
        is_interactive: Callable[[], bool],
        on_toggle_mode: Callable[[], None],
        on_rescan_assets: Callable[[], None],
        on_reset_save: Callable[[], None],
        on_exit: Callable[[], None],
        get_tanks: Callable[[], list[dict[str, Any]]] | None = None,
        on_switch_tank: Callable[[str], Any] | None = None,
        on_save_now: Callable[[], Any] | None = None,
        on_collect_all: Callable[[], Any] | None = None,
        on_toggle_clock: Callable[[], Any] | None = None,
        is_clock_enabled: Callable[[], bool] | None = None,
    ) -> None:
        self._is_interactive = is_interactive
        self._on_toggle_mode = on_toggle_mode
        self._on_rescan_assets = on_rescan_assets
        self._on_reset_save = on_reset_save
        self._on_exit = on_exit
        self._get_tanks = get_tanks
        self._on_switch_tank = on_switch_tank
        self._on_save_now = on_save_now
        self._on_collect_all = on_collect_all
        self._on_toggle_clock = on_toggle_clock
        self._is_clock_enabled = is_clock_enabled
        self._icon: pystray.Icon | None = None

    def _build_tank_items(self) -> list[pystray.MenuItem]:
        if not self._get_tanks or not self._on_switch_tank:
            return []
        tanks = self._get_tanks() or []
        items: list[pystray.MenuItem] = []
        for t in tanks:
            tid = str(t.get("id", ""))
            name = str(t.get("name", tid))

            def _make_cb(target_id: str) -> Callable[[Any, Any], None]:
                return lambda _icon, _item: self._on_switch_tank(target_id) if self._on_switch_tank else None

            def _make_chk(target_id: str) -> Callable[[Any], bool]:
                return lambda _item: any(
                    x.get("id") == target_id and x.get("active")
                    for x in (self._get_tanks() if self._get_tanks else [])
                )

            items.append(pystray.MenuItem(name, _make_cb(tid), checked=_make_chk(tid), radio=True))
        return items

    def _build_menu(self) -> pystray.Menu:
        entries: list[Any] = [
            pystray.MenuItem(
                "切換互動/穿透模式 (Alt+H)",
                lambda _icon, _item: self._on_toggle_mode(),
                checked=lambda _item: self._is_interactive(),
                default=True,
            ),
        ]
        if self._get_tanks and self._on_switch_tank:
            entries.append(
                pystray.MenuItem(
                    "切換水箱",
                    pystray.Menu(lambda: self._build_tank_items()),
                )
            )
        if self._on_collect_all is not None:
            entries.append(
                pystray.MenuItem(
                    "一鍵收成全缸寶物",
                    lambda _icon, _item: self._on_collect_all(),
                )
            )
        if self._on_toggle_clock is not None:
            entries.append(
                pystray.MenuItem(
                    "顯示桌面微光時鐘",
                    lambda _icon, _item: self._on_toggle_clock(),
                    checked=(lambda _item: self._is_clock_enabled()) if self._is_clock_enabled else None,
                )
            )
        if self._on_save_now is not None:
            entries.append(
                pystray.MenuItem(
                    "立即存檔",
                    lambda _icon, _item: self._on_save_now(),
                )
            )
        entries.extend(
            [
                pystray.MenuItem(
                    "重新掃描 assets 素材",
                    lambda _icon, _item: self._on_rescan_assets(),
                ),
                pystray.MenuItem(
                    "重置存檔",
                    lambda _icon, _item: self._on_reset_save(),
                ),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem(
                    "存檔並關閉遊戲",
                    lambda _icon, _item: self._on_exit(),
                ),
            ]
        )
        return pystray.Menu(*entries)

    def start(self) -> None:
        if self._icon is not None:
            return
        try:
            self._icon = pystray.Icon(
                "LuminaWallpaperTank",
                create_tray_image(),
                "微光深海桌布 (Alt+H 切換模式)",
                menu=self._build_menu(),
            )
            if hasattr(self._icon, "run_detached"):
                self._icon.run_detached()
            else:
                thread = threading.Thread(
                    target=self._icon.run,
                    name="LuminaTrayThread",
                    daemon=True,
                )
                thread.start()
        except Exception:
            self._icon = None

    def update(self) -> None:
        if self._icon is None:
            return
        try:
            self._icon.update_menu()
        except Exception:
            pass

    def stop(self) -> None:
        icon = self._icon
        self._icon = None
        if icon is None:
            return
        try:
            icon.stop()
        except Exception:
            pass
