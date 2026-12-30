"""Tests for v0.3 Treasure Fusion Lab & v0.4 Codex / Shiny / Astral Release."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_v03_v04_catalog_counts_and_zero_black() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert len(sim.fish_list) >= 80
    assert len(sim.pets_list) >= 30
    assert len(sim.decor_list) >= 49
    assert len(sim.tanks_list) >= 4
    assert len(sim.fusion.recipes) >= 15
    assert sim.progression.max_level >= 75

    raw = json.dumps(sim.fish_list) + json.dumps(sim.pets_list) + json.dumps(sim.decor_list)
    assert "#000000" not in raw.lower()


def test_fusion_lab_craft_accelerate_and_claim() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 30
    recipe = sim.fusion.recipes[0]
    for iid in recipe["ingredients"]:
        sim.state["inventory"][iid] = sim.state["inventory"].get(iid, 0) + 1

    ok, msg = sim.start_fusion(recipe["id"])
    assert ok is True, msg
    assert len(sim.state["fusion_pods"]) == 1
    pod = sim.state["fusion_pods"][0]

    # Advance remaining time to completion
    ev = sim.fusion.advance(sim.state, pod["remain_sec"] + 5.0)
    assert any(e["type"] == "fusion_ready" for e in ev)

    ok_c, _msg_c, hatched = sim.claim_fusion(pod["pod_id"])
    assert ok_c is True
    assert hatched is not None
    assert hatched["species_id"] == recipe["result_species_id"]
    assert hatched["species_id"] in sim.state["codex"]


def test_astral_release_codex_and_pet_synergies() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]
    fish["stage"] = 1
    ok_fail, _ = sim.release_fish_for_astral(fish["uid"])
    assert ok_fail is False

    fish["stage"] = 2
    ok_rel, _msg = sim.release_fish_for_astral(fish["uid"])
    assert ok_rel is True
    assert sim.state["abyssal_essence"] >= 10
    assert sim.state["species_stars"].get(fish["species_id"], 0) == 1
    assert sim.state["codex"][fish["species_id"]]["astral"] is True

    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_jelly_volt", "pet_jelly_prism"]
    assert "超導電網" in sim.get_active_synergies("tank01_reef")


def test_starter_save_copy_migrates_to_v4(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    raw_orig = json.loads(copy_path.read_text(encoding="utf-8"))
    orig_fish = raw_orig.get("tanks", {}).get("tank01_reef", {}).get("fish", raw_orig.get("fish", []))
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION
    assert len(migrated["tanks"]["tank01_reef"]["fish"]) == len(orig_fish)
    assert "fusion_pods" in migrated
    assert "codex" in migrated
    assert "species_stars" in migrated
    assert migrated["settings"]["daylight_mode"] in ("auto", "day", "night")
