"""v4.5 tests: pet upgrade hover preview tooltip, real scaling for all 42 pets, and persistent bottom food."""

from __future__ import annotations

import json
from pathlib import Path

from core.simulation_engine import PET_MAX_LEVEL, SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_all_42_pets_have_upgrade_preview_and_lv1_parity() -> None:
    pets_catalog = json.loads((BASE_DIR / "data" / "pets_catalog.json").read_text(encoding="utf-8"))
    pets = pets_catalog["pets"]
    assert len(pets) == 42

    sim = SimulationEngine(BASE_DIR, None)
    for p in pets:
        pid = p["id"]
        prev_lv1 = sim.get_pet_upgrade_preview(pid, level=1)
        assert prev_lv1["id"] == pid
        assert prev_lv1["level"] == 1
        assert prev_lv1["next_level"] == 2
        assert prev_lv1["is_max"] is False
        assert prev_lv1["power_pct"] == 100
        assert prev_lv1["next_power_pct"] == 105
        assert prev_lv1["milestone"] == "Lv.5 星銀光環"
        assert prev_lv1["milestone_unlocks_now"] is False
        assert len(prev_lv1["stats"]) >= 1
        for row in prev_lv1["stats"]:
            assert row["label"] and row["current"] and row["next"]

        prev_lv4 = sim.get_pet_upgrade_preview(pid, level=4)
        assert prev_lv4["milestone"] == "Lv.5 星銀光環"
        assert prev_lv4["milestone_unlocks_now"] is True

        prev_max = sim.get_pet_upgrade_preview(pid, level=PET_MAX_LEVEL)
        assert prev_max["is_max"] is True
        assert prev_max["cost"] is None
        assert prev_max["milestone"] == "已解鎖全部神話光環"

    # Lv.1 power mult stays strictly 1.0
    assert sim.get_pet_level_mult(1) == 1.0
    assert abs(sim.get_pet_level_mult(20) - 1.95) < 1e-9


def test_snail_stinky_and_utility_pet_level_scaling_real_effect() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 50
    sim.state["shells"] = 1_000_000
    sim.state["owned_pets"] = ["pet_snail_stinky", "pet_shrimp_bubbles", "pet_otter_trader", "pet_crab_clank"]
    eq = sim.state["tanks"]["tank01_reef"]["equipped_pets"]
    eq.extend(["pet_snail_stinky", "pet_shrimp_bubbles", "pet_otter_trader", "pet_crab_clank"])

    # Baseline Lv.1 value breakdown
    bd1 = sim.get_value_breakdown("tank01_reef")
    assert abs(bd1["water"] - 0.15) < 1e-6

    # Upgrade shrimp bubbles & otter trader -> real value increase
    sim.state["pet_levels"]["pet_shrimp_bubbles"] = 10
    sim.state["pet_levels"]["pet_otter_trader"] = 6
    bd2 = sim.get_value_breakdown("tank01_reef")
    assert bd2["water"] > bd1["water"]
    assert bd2["pets"] >= bd1["pets"] + 0.05

    # Snail Stinky Lv.6 auto-collect yields real bonus shells
    sim.state["pet_levels"]["pet_snail_stinky"] = 6
    sim.state["tanks"]["tank01_reef"]["pending_drops"] = [
        {
            "drop_id": "d_test_snail",
            "fish_uid": "f_1",
            "item_id": "pearl_sun",
            "item_name": "晨光珠",
            "shell_value": 100,
            "is_star_pearl": False,
            "exp_reward": 5,
            "x_norm": 0.5,
            "y_norm": 0.5,
        }
    ]
    shells_before = sim.state["shells"]
    events = sim.tick(0.2)
    auto_evs = [e for e in events if e.get("type") == "auto_collect"]
    assert auto_evs
    assert auto_evs[0]["snail_bonus_shells"] == 10
    assert sim.state["shells"] == shells_before + 110

    # Snapshot exposes previews for every owned pet
    snap = sim.build_snapshot(include_catalogs=False)
    previews = snap["state"]["pet_upgrade_previews"]
    assert set(previews.keys()) == {"pet_snail_stinky", "pet_shrimp_bubbles", "pet_otter_trader", "pet_crab_clank"}


def test_pet_upgrade_tooltip_win11_native_move_contract() -> None:
    html = (BASE_DIR / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    assert 'id="pet-upgrade-tooltip"' in html
    assert "#pet-upgrade-tooltip" in css
    assert "body.mode-passthrough #pet-upgrade-tooltip" in css
    assert "data-pet-id=" in ui
    assert "updatePetUpgradeTooltipAt(ev.clientX, ev.clientY)" in ui
    assert "updatePetUpgradeTooltipAt(cx, cy)" in ui
    assert "pet_upgrade_previews" in ui


def test_food_pellets_persist_without_settle_fade_and_fish_reach_bottom() -> None:
    renderer = (BASE_DIR / "frontend" / "renderer.js").read_text(encoding="utf-8")
    assert "settleTimer" not in renderer
    assert "MAX_FOOD_PELLETS = 120" in renderer
    assert "this.foodPellets = [];" in renderer
    assert "const sandMargin = nearestIdx >= 0 ? 18 : 52;" in renderer


def test_tanks_tab_backgrounds_on_top_and_wrapped_visual_roster() -> None:
    css = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    assert ".tank-top-grid" in css
    assert ".roster-fish-card" in css
    assert "flex-wrap: wrap;" in css
    assert "overflow-x: auto;" not in css.split(".roster-list")[1].split("}")[0]

    assert "function renderTanks()" in ui
    tanks_body = ui.split("function renderTanks()")[1].split("function renderFusion()")[0]
    assert "tank-top-grid" in tanks_body
    assert "drawerCustom.appendChild(tankGrid);" in tanks_body
    assert "roster-fish-card" in tanks_body
    assert 'pixiApp.getPreviewUrl(sp.id || f.species_id, "fish", sp, variant)' in tanks_body
    assert 'card.setAttribute("data-roster-uid", f.uid);' in tanks_body
    assert tanks_body.index("tank-top-grid") < tanks_body.index("roster-fish-card")
