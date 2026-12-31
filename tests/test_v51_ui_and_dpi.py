"""v5.1 UI, cross-DPI scaling, 28-node SVG Star Chart, 5-tier bubble badges & updater whitelist tests."""

from __future__ import annotations

import re
from pathlib import Path

from core.asset_server import ALLOWED_ASSET_CATS

BASE_DIR = Path(__file__).resolve().parent.parent


def _read(rel: str) -> str:
    return (BASE_DIR / rel).read_text(encoding="utf-8")


def test_cross_dpi_viewport_scaling_and_benthic_pet_lock() -> None:
    renderer = _read("frontend/renderer.js")
    mesh = _read("frontend/pixi_mesh_animator.js")
    aqua = _read("frontend/aquascape.js")

    assert "clamp(logicalH / 1080, 0.55, 1.8)" in renderer
    assert "clamp(refH / 1080, 0.55, 1.8)" in aqua
    assert "Math.max(0.55, Math.min(1.8, globalScale || 1.0))" in mesh
    assert "768p" in renderer and "2K" in renderer and "4K" in renderer
    assert "if (petId === \"pet_snail_stinky\") return 102;" in renderer
    assert "if (petId === \"pet_crab_clank\") return 108;" in renderer
    assert "clamp(1.0 + Math.max(0, petLv - 1) * (0.15 / 19), 1.0, 1.15)" in renderer
    assert "this._applyPetScale(pent, tex);" in renderer
    assert "const QUALITY_SIZE_SCALE =" in mesh
    for token in ("normal: 1.00", "jade:   1.16", "azure:  1.32", "astral: 1.48", "prism:  1.64"):
        assert token in mesh, f"Missing {token} in QUALITY_SIZE_SCALE"
    assert "74 * stageScale * specScale * qualityScale" in mesh


def test_ui_assets_hot_loading_and_coral_island_tokens() -> None:
    assert "ui" in ALLOWED_ASSET_CATS
    html = _read("frontend/index.html")
    ui = _read("frontend/ui_overlay.js")

    expected_assets = (
        "nav_shop", "nav_pets", "nav_orders", "nav_decor", "nav_tanks", "nav_reserve",
        "nav_fusion", "nav_upgrade", "nav_codex", "nav_talents", "nav_stats", "nav_settings",
        "nav_aquascape", "nav_harvest", "nav_photo", "nav_clean", "nav_passthrough",
        "currency_shell", "currency_pearl", "currency_crystal",
    )
    for stem in expected_assets:
        assert f'data-ui-asset="{stem}"' in html, f"Missing data-ui-asset={stem}"

    assert "function applyUiAssetOverrides(" in ui
    assert "talent_chart_bg" in ui
    assert "v51-welcome-modal" in html and "claim_v51_welcome_gift" in ui


def test_five_tier_badges_workshop_reserve_starchart_and_clean_rules() -> None:
    ui = _read("frontend/ui_overlay.js")
    css = _read("frontend/style.css")
    html = _read("frontend/index.html")

    # 5 double-char bubble badge names present
    for label in ("常鱗", "碧輝", "琉璃", "星輝", "虹霓"):
        assert label in ui

    # Removed old single-char codex chips, roster legacy variant tags, and shop auto-sell toggles
    assert 'codex-chip${rec.normal ? " got" : ""}">原' not in ui
    assert 'roster-variant-tag shiny">異色' not in ui
    assert 'roster-variant-tag">水晶' not in ui
    assert "btn-autosell-normal" not in ui
    assert "btn-autosell-shiny" not in ui

    # New v5.1 views wired
    assert "function renderReserve()" in ui
    assert "function renderUpgradeWorkshop()" in ui
    assert "starchart-viewport" in ui and "starchart-node" in ui
    assert "upgrade_fish_workshop" in ui
    assert "store_fish_in_reserve" in ui
    assert "respec_talents" in ui

    # Strict cleanliness: zero #000000, zero shadowBlur in modified files
    for content in (ui, css, html):
        assert "#000000" not in content.lower()
        assert "shadowBlur" not in content

    # Bare single-char currency check avoided in new v5.1 UI strings
    assert not re.search(r"\d+\s*[貝珠](?![幣])", _read("data/talents_catalog.json"))


def test_version_and_updater_trampoline_save_whitelist() -> None:
    assert _read("version.txt").strip() == "5.1.0"
    bat = _read("tools/updater_trampoline.bat")
    for guarded in ("save.json", "config.json", "*.bak", "*.tmp", ".env"):
        assert guarded in bat, f"Missing {guarded} exclusion in updater_trampoline.bat"


def test_all_30_v51_ui_pngs_present_and_wired() -> None:
    from core.bridge_api import AppCoordinator

    required_ui_stems = (
        "nav_shop", "nav_pets", "nav_orders", "nav_decor", "nav_tanks", "nav_reserve",
        "nav_fusion", "nav_upgrade", "nav_codex", "nav_talents", "nav_stats", "nav_settings",
        "nav_aquascape", "nav_harvest", "nav_photo", "nav_clean", "nav_passthrough",
        "currency_shell", "currency_pearl", "currency_crystal",
        "crown_normal", "crown_jade", "crown_azure", "crown_astral", "crown_prism",
        "talent_chart_bg", "talent_core_node",
        "talent_keystone_north", "talent_keystone_east", "talent_keystone_south", "talent_keystone_west",
    )
    assert len(required_ui_stems) == 31
    ui_dir = BASE_DIR / "assets" / "ui"
    for stem in required_ui_stems:
        assert (ui_dir / f"{stem}.png").is_file(), f"Missing assets/ui/{stem}.png"

    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    manifest = coord.scan_asset_manifest()
    for stem in required_ui_stems:
        assert stem in manifest, f"Asset {stem} missing from scan_asset_manifest()"

    ui_js = _read("frontend/ui_overlay.js")
    for crown_stem in ("crown_normal", "crown_jade", "crown_azure", "crown_astral", "crown_prism"):
        assert f'"{crown_stem}"' in ui_js
    assert 'uiAssetsMap[`crown_${quality}`]' in ui_js


def test_v511_starchart_fullscreen_28_icons_and_slicer() -> None:
    import json
    from tools.slice_ui_grid import all_mapped_icon_names

    tal_doc = json.loads(_read("data/talents_catalog.json"))
    talents = tal_doc["talents"]
    assert len(talents) == 28
    assert all(bool(t.get("icon")) for t in talents)

    # All 53 UI & Star Chart icon filenames mapped uniquely in slice_ui_grid.py
    mapped = all_mapped_icon_names()
    assert len(mapped) == 53
    assert len(set(mapped)) == 53
    for t in talents:
        assert t["icon"] in mapped, f"Talent icon {t['icon']} missing from slice_ui_grid.py"

    # Temporary Star Chart fullscreen mode + Esc shrink-first
    css = _read("frontend/style.css")
    ui = _read("frontend/ui_overlay.js")
    assert ".starchart-fullscreen" in css
    assert "function setStarChartFullscreen(" in ui
    assert "sc-fullscreen-btn" in ui
    assert "if (starChartFullscreen)" in ui
    assert "sc-clip-" in ui
    assert (BASE_DIR / "prompts" / "GPT_UI_ICON_3x3_PROMPTS.md").is_file()


def test_v512_all_53_sliced_icons_and_reserve_transition_guards() -> None:
    from PIL import Image
    from core.bridge_api import AppCoordinator
    from tools.slice_ui_grid import all_mapped_icon_names

    ui_dir = BASE_DIR / "assets" / "ui"
    mapped = all_mapped_icon_names()
    assert len(mapped) == 53
    for stem in mapped:
        p = ui_dir / f"{stem}.png"
        assert p.is_file() and p.stat().st_size > 1024, f"Missing or tiny icon: {p}"
        with Image.open(p) as im:
            assert im.mode == "RGBA"
            assert im.size == (512, 512)

    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    manifest = coord.scan_asset_manifest()
    for stem in mapped:
        assert stem in manifest, f"Sliced icon {stem} missing from scan_asset_manifest()"

    ui = _read("frontend/ui_overlay.js")
    renderer = _read("frontend/renderer.js")
    css = _read("frontend/style.css")

    # Prevent duplicate click listener regression ("找不到該條魚")
    assert ui.count('inspReserveBtn.addEventListener("click"') == 1
    assert ui.count('v51WelcomeClaim.addEventListener("click"') == 1

    # Reserve transition UX & batch button wired
    assert "reserveTransferBusy" in ui
    assert "function playFishArcToNav(" in ui
    assert "btn-roster-batch-reserve" in ui
    assert "store_fish_batch_in_reserve" in ui
    assert "playReserveStoreFx(" in renderer
    assert "playReserveRetrieveFx(" in renderer
    assert ".reserve-card-new" in css
    assert ".nav-pool-pulse" in css
    assert ".fish-transfer-orb" in css
    assert ".reserve-card-leaving" in css


