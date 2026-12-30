"""v5.4 tests: Unified sunny Coral Island × Disney bubble-storybook UI theme."""

from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_unified_storybook_theme_tokens_and_surfaces() -> None:
    css = (ROOT / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (ROOT / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    # Root tokens & bright storybook surfaces
    assert "--panel-bg:" in css
    assert "--ink-deep: #1B4B66;" in css
    assert "linear-gradient(180deg, #52E6F2 0%, #1CB2DC 100%)" in css  # drawer header ribbon
    assert "linear-gradient(180deg, #FFE678 0%, #FFB028 100%)" in css  # primary jelly button
    assert "linear-gradient(180deg, #7EF4F0 0%, #24C8D0 100%)" in css  # secondary jelly button
    assert "linear-gradient(180deg, #92F48A 0%, #34C858 100%)" in css  # equipped mint jelly button
    assert "linear-gradient(180deg, #FF94A8 0%, #F04A6A 100%)" in css  # danger coral jelly button
    assert "linear-gradient(180deg, #FF849B 0%, #EE4668 100%)" in css  # bubble close button

    # All major overlays consume unified light panel surface
    for sel in (
        "#status-hud",
        "#drawer-panel",
        "#fish-inspector",
        "#decor-mode-banner",
        "#decor-action-bar",
        "#pet-upgrade-tooltip",
        "#item-source-tooltip",
        "#toast-msg",
        "#mode-toast",
        ".offline-card",
    ):
        assert sel in css, f"Missing selector {sel}"

    # Passthrough hide safety preserved
    assert "body.mode-passthrough #decor-mode-banner" in css
    assert "body.mode-passthrough #pet-upgrade-tooltip" in css
    assert "body.mode-passthrough #item-source-tooltip" in css

    # Top toolbar intact
    assert "#top-nav" in css
    for cls in (
        "nav-shop",
        "nav-pets",
        "nav-orders",
        "nav-decor",
        "nav-tanks",
        "nav-fusion",
        "nav-codex",
        "nav-talents",
        "nav-stats",
        "nav-settings",
        "nav-decor-mode",
        "nav-collect",
        "nav-snapshot",
        "nav-clean",
        "nav-lock",
    ):
        assert f".{cls}" in css

    # Compact cycle label & readable chart text on light cream card
    assert "function formatCycleShort(" in ui
    assert "formatCycleShort(f.drop && f.drop.base_cooldown_sec)" in ui
    assert 'fill="#A4540A"' in ui
    assert 'fill="#346B86"' in ui

    # Quality guardrails
    assert "#000000" not in css.lower()
    assert "#000000" not in ui.lower()
    assert "shadowBlur" not in css
    assert re.search(r"[\d\}\)](?:貝|珠)", ui) is None
