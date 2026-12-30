"""Tests for Lumina Wallpaper Tank v3.3: 3,500 Species, Astral Stage 3, Transfer, Evolution & Pet Skills."""

from __future__ import annotations

import shutil
import time
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine
from tools.validate_catalog import validate_all

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v10_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 10
    assert "pet_skill_state" in migrated


def test_3500_species_17_pavilions_and_fast_load() -> None:
    ok, errors, stats = validate_all(BASE_DIR)
    assert ok is True, f"Catalog errors: {errors}"
    assert stats["fish"] >= 3500

    t0 = time.perf_counter()
    sim = SimulationEngine(BASE_DIR, None)
    load_sec = time.perf_counter() - t0
    assert load_sec < 0.5, f"Slow engine load: {load_sec:.3f}s"

    pavilions = {f.get("pavilion", "base") for f in sim.fish_list}
    for req in (
        "base", "zodiac", "shengxiao", "solar_terms", "tarot", "tropical_ext",
        "crystal_matrix", "botanical", "steampunk", "patisserie", "art_gallery",
        "mythology", "biolum", "seasonal", "evolution_branch", "ocean_kingdom", "celestial",
    ):
        assert req in pavilions, f"Missing pavilion {req}"


def test_seasonal_fish_value_bonus() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    spring_spec = next(f for f in sim.fish_list if f.get("season_tag") == "spring")
    fish = {"uid": "sp1", "species_id": spring_spec["id"], "stage": 1, "variant": "normal"}
    sim.update_settings({"season_mode": "winter"})
    v_winter = sim._get_fish_drop_value("tank01_reef", fish)
    sim.update_settings({"season_mode": "spring"})
    v_spring = sim._get_fish_drop_value("tank01_reef", fish)
    assert v_spring > v_winter


def test_astral_keep_in_tank_stage_3() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]
    fish["nickname"] = "星辰寶貝"
    fish["stage"] = 2
    crown_val = sim._get_fish_drop_value("tank01_reef", fish)

    sim.state["star_pearls"] = 20
    ok, msg = sim.ascend_fish_to_astral(fish["uid"])
    assert ok is True, msg
    assert fish["stage"] == 3
    assert fish["nickname"] == "星辰寶貝"
    assert fish in sim.state["fish"]
    assert sim._get_fish_drop_value("tank01_reef", fish) > crown_val
    assert sim.state["codex"][fish["species_id"]]["astral"] is True


def test_transfer_fish_between_tanks() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 25
    sim.state["shells"] = 100_000
    sim.state["star_pearls"] = 50
    assert sim.unlock_tank("tank02_abyss")[0] is True
    sim.switch_tank("tank01_reef")
    fish = sim.state["fish"][0]
    fish["nickname"] = "探險家"

    ok, msg = sim.transfer_fish(fish["uid"], "tank02_abyss")
    assert ok is True, msg
    assert not any(f["uid"] == fish["uid"] for f in sim.state["tanks"]["tank01_reef"]["fish"])
    moved = next(f for f in sim.state["tanks"]["tank02_abyss"]["fish"] if f["uid"] == fish["uid"])
    assert moved["nickname"] == "探險家"


def test_branch_evolution_preserves_history() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]
    fish["stage"] = 2
    fish["nickname"] = "小虹"
    fish["total_feeds"] = 42
    fish["total_drops"] = 18
    adopted = fish["adopted_at"]
    opts = sim.get_evolution_options(fish["uid"])
    assert len(opts) >= 1

    sim.state["shells"] = 10_000
    sim.state["star_pearls"] = 10
    ok, msg = sim.evolve_fish(fish["uid"], opts[0]["id"])
    assert ok is True, msg
    assert fish["species_id"] == opts[0]["id"]
    assert fish["nickname"] == "小虹"
    assert fish["total_feeds"] == 42
    assert fish["total_drops"] == 18
    assert fish["adopted_at"] == adopted


def test_collect_all_drops_and_pet_active_skills() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    for f in sim.state["fish"]:
        f["stage"] = 1
        f["cooldown_remain"] = 1.0
    sim.tick(2.0)
    assert len(sim.pending_drops) >= 2
    res_all = sim.collect_all_drops()
    assert res_all["ok"] is True
    assert res_all["count"] >= 2
    assert len(sim.pending_drops) == 0

    # Time Lobster daily 2-hour Time Tide
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_lobster_time", "pet_sneezy_prophet"]
    for f in sim.state["fish"]:
        f["cooldown_remain"] = 10000.0
    ok_l, _msg_l, ev_l = sim.trigger_pet_active_skill("pet_lobster_time")
    assert ok_l is True
    assert any(e["type"] == "lobster_time_tide" for e in ev_l)
    assert sim.state["fish"][0]["cooldown_remain"] < 3000.0
    ok_l2, _, _ = sim.trigger_pet_active_skill("pet_lobster_time")
    assert ok_l2 is False

    # Sneezy Prophet interactive burst + cooldown guard
    ok_s, _msg_s, ev_s = sim.trigger_pet_active_skill("pet_sneezy_prophet")
    assert ok_s is True
    assert any(e["type"] == "sneezy_burst" for e in ev_s)
    ok_s2, _, _ = sim.trigger_pet_active_skill("pet_sneezy_prophet")
    assert ok_s2 is False
