"""Tests for Lumina Wallpaper Tank v3.2: Open-Ocean, 5-Layer Decor, 1,800 Species, Shortcuts, Codex Milestones & Stress."""

from __future__ import annotations

import shutil
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine
from tools.stress_test_72h import run_stress_test
from tools.validate_catalog import validate_all

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v9_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 9
    assert "codex_milestones_claimed" in migrated
    assert "open_ocean_roaming" in migrated["settings"]
    assert "sound_enabled" in migrated["settings"]


def test_1800_species_and_13_pavilions_valid() -> None:
    ok, errors, stats = validate_all(BASE_DIR)
    assert ok is True, f"Catalog errors: {errors}"
    assert stats["fish"] >= 1800
    assert stats["decor"] >= 72

    sim = SimulationEngine(BASE_DIR, None)
    pavilions = {f.get("pavilion", "base") for f in sim.fish_list}
    for req in (
        "base",
        "zodiac",
        "shengxiao",
        "solar_terms",
        "tarot",
        "tropical_ext",
        "crystal_matrix",
        "botanical",
        "steampunk",
        "patisserie",
        "art_gallery",
        "mythology",
        "biolum",
    ):
        assert req in pavilions, f"Missing pavilion {req}"


def test_five_layer_decor_equip_rules() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 100
    sim.state["shells"] = 1_000_000
    for did in (
        "dec_backdrop_wreck",
        "dec_backdrop_canyon",
        "dec_filter_amber",
        "dec_filter_aurora",
    ):
        ok, msg = sim.buy_decor(did)
        assert ok is True, msg

    eq = sim.state["tanks"]["tank01_reef"]["equipped_decor"]
    assert "dec_backdrop_canyon" in eq
    assert "dec_backdrop_wreck" not in eq
    assert "dec_filter_aurora" in eq
    assert "dec_filter_amber" not in eq


def test_shortcut_and_mouse_travel_pet_triggers() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 50
    sim.state["shells"] = 1_000_000
    sim.state["star_pearls"] = 100
    assert sim.unlock_tank("tank02_abyss")[0] is True
    # Put an adult fish in background tank02_abyss
    sim.state["tanks"]["tank02_abyss"]["fish"].append(
        {
            "uid": "bg_1",
            "species_id": "t1_guppy_sun",
            "stage": 1,
            "cooldown_remain": 1000.0,
            "idle_hunger_sec": 0.0,
            "hungry": False,
        }
    )
    sim.switch_tank("tank01_reef")
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = [
        "pet_turtle_chrono",
        "pet_seahorse_alche",
        "pet_octo_post",
        "pet_starfish_magnet",
    ]
    sim.state["fusion_pods"] = [
        {
            "pod_id": "pod_test",
            "recipe_id": "rec_t5_fuse_strawberry",
            "result_species_id": "t5_fuse_strawberry",
            "result_name": "草莓鮮奶油魚",
            "duration_sec": 1800.0,
            "remain_sec": 1000.0,
            "ready": False,
        }
    ]
    res_s = sim.apply_input_event("shortcut", 10.0, shortcut_id="ctrl_s")
    assert any(e["type"] == "shortcut_pulse" for e in res_s["events"])
    assert sim.state["tanks"]["tank02_abyss"]["fish"][0]["cooldown_remain"] < 750.0

    sim.apply_input_event("shortcut", 11.0, shortcut_id="ctrl_c")
    assert sim.state["fusion_pods"][0]["remain_sec"] < 915.0

    pre_mag = sim._magnet_cd
    res_m = sim.apply_input_event("mouse_move", 12.0, value=3200.0)
    assert any(e["type"] == "mouse_mote" for e in res_m["events"])
    assert sim._magnet_cd < pre_mag

    sim.state["tanks"]["tank02_abyss"]["pending_drops"].append(
        {
            "drop_id": "bg_d1",
            "tank_id": "tank02_abyss",
            "fish_uid": "bg_1",
            "item_id": "pearl_silver_mini",
            "item_name": "銀白小珍珠",
            "is_star_pearl": False,
            "is_crown": False,
            "shell_value": 50,
            "exp_reward": 5,
        }
    )
    sim.apply_input_event("shortcut", 13.0, shortcut_id="alt_tab")
    assert len(sim.state["tanks"]["tank02_abyss"]["pending_drops"]) == 0


def test_decor_set_synergy_fever_bonus() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    atl_set = [d["id"] for d in sim.decor_list if d.get("set_id") == "atlantis_ruins"][:3]
    assert len(atl_set) == 3
    sim.state["tanks"]["tank01_reef"]["equipped_decor"] = atl_set
    pre_shells = sim.state["shells"]

    sim.input_proc.combo = 99
    sim.input_proc.last_key_time = 20.0
    res = sim.apply_input_event("key", 20.1)
    assert any(e["type"] == "set_synergy_fx" and e["bonus_shells"] == 120 for e in res["events"])
    ms_shells = sum(int(e.get("shells", 0)) for e in res["events"] if e.get("type") == "daily_milestone")
    assert sim.state["shells"] == pre_shells + 120 + ms_shells


def test_codex_milestone_claim_and_idempotency() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    for i in range(10):
        sim._record_codex(sim.fish_list[i]["id"], variant="normal", stage=0)
    pre_p = sim.state["star_pearls"]
    pre_e = sim.state["abyssal_essence"]
    ok, msg, _ = sim.claim_codex_milestone(10)
    assert ok is True, msg
    assert sim.state["star_pearls"] > pre_p
    assert sim.state["abyssal_essence"] > pre_e

    ok2, _, _ = sim.claim_codex_milestone(10)
    assert ok2 is False


def test_24h_headless_stress_memory_bounded() -> None:
    res = run_stress_test(hours=24)
    assert res["pass"] is True
    assert float(res["delta_mb"]) < 15.0
