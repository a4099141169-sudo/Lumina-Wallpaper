"""Tests for v5.1 Coral Island Storybook 17-button top toolbar & hover-only animated icons."""

from __future__ import annotations

import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _read(rel_path: str) -> str:
    return (BASE_DIR / rel_path).read_text(encoding="utf-8")


NAV_THEME_CLASSES = (
    "nav-shop",
    "nav-pets",
    "nav-orders",
    "nav-decor",
    "nav-tanks",
    "nav-reserve",
    "nav-fusion",
    "nav-upgrade",
    "nav-codex",
    "nav-talents",
    "nav-stats",
    "nav-settings",
    "nav-decor-mode",
    "nav-collect",
    "nav-snapshot",
    "nav-clean",
    "nav-lock",
)


def test_carnival_toolbar_has_15_full_color_bubble_icons_and_palettes() -> None:
    html = _read("frontend/index.html")
    css = _read("frontend/style.css")

    nav_block = html[html.index('id="top-nav"') : html.index("</nav>")]
    icons = re.findall(r'<svg class="nav-ic"[^>]*>(.*?)</svg>', nav_block, re.DOTALL)
    assert len(icons) == 17, f"Expected 17 .nav-ic SVGs, found {len(icons)}"
    assert "currentColor" not in nav_block, "Monochrome currentColor icon should be replaced"

    # Distinct theme classes & assets/ui hot-load tags in both HTML and CSS
    for cls in NAV_THEME_CLASSES:
        assert cls in nav_block, f"Missing {cls} in index.html"
        assert f".{cls}" in css, f"Missing .{cls} palette rule in style.css"

    # Coral Island storybook palette (#FDF7EC + #8C6239)
    assert "#fdf7ec" in css.lower()
    assert "#8c6239" in css.lower()

    # Every icon SVG should be uniquely crafted (no copy-paste duplicates)
    normalized = {re.sub(r"\s+", " ", ic).strip() for ic in icons}
    assert len(normalized) == 17, "Each nav icon SVG must be individually designed"

    # Ensure no pure black or shadowBlur in toolbar assets
    assert "#000000" not in html.lower()
    assert "#000000" not in css.lower()
    assert "shadowBlur" not in css


def test_toolbar_icon_animations_are_hover_only_and_bridged_for_win11() -> None:
    css = _read("frontend/style.css")
    ui = _read("frontend/ui_overlay.js")

    for cls in NAV_THEME_CLASSES:
        assert f".{cls}:hover" in css, f"Missing hover animation rule for .{cls}"
        assert f".{cls}.is-hovered" in css, f"Missing bridged .is-hovered animation rule for .{cls}"

    # Verify animations are only attached on :hover / .is-hovered rules (static at rest)
    for m in re.finditer(r"([^{}]+)\{([^}]*animation\s*:[^}]*)\}", css):
        sel = m.group(1).strip()
        if any(f".{cls}" in sel for cls in NAV_THEME_CLASSES):
            assert ":hover" in sel or ".is-hovered" in sel, f"Icon animation active at rest on: {sel}"

    assert "function updateNavHoverAt(" in ui
    assert "clearNavHover();" in ui
    assert "updateNavHoverAt(cx, cy);" in ui
    assert "updateNavHoverAt(ev.clientX, ev.clientY);" in ui
