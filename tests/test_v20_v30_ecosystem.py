"""Tests for v2.0 (600+ themed species) & v3.0 (Crystal, Dynamic Fusion Matrix, 1,020+ species, MOD CLI)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine
from tools.create_mod_pack import create_mod_pack
from tools.validate_catalog import validate_all

BASE_DIR = Path(__file__).resolve().parent.parent


def test_v20_v30_scale_over_1000_species_and_valid() -> None:
    ok, errors, stats = validate_all(BASE_DIR)
    assert ok is True, f"Catalog errors: {errors}"
    assert stats["fish"] >= 1000
    assert stats["pets"] == 42
    assert stats["tanks"] == 5

    sim = SimulationEngine(BASE_DIR, None)
    assert len(sim.fish_list) >= 1000
    pavilions = {f.get("pavilion", "base") for f in sim.fish_list}
    for req in ("zodiac", "shengxiao", "solar_terms", "tarot", "tropical_ext", "crystal_matrix"):
        assert req in pavilions


def test_dynamic_fusion_matrix_and_season_setting() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["inventory"]["pearl_silver_mini"] = 3
    pool = [f for f in sim.fish_list if f.get("pavilion") == "crystal_matrix"][:20]
    ok, msg, pod = sim.fusion.start_dynamic_matrix(
        sim.state, ["pearl_silver_mini", "pearl_silver_mini", "pearl_silver_mini"], pool
    )
    assert ok is True, msg
    assert pod is not None
    assert pod["recipe_id"] == "dynamic_matrix"

    st = sim.update_settings({"season_mode": "spring"})
    assert st["season_mode"] == "spring"


def test_mod_pack_generator_in_tmp_path(tmp_path: Path) -> None:
    out_file = create_mod_pack("my_coral", "測試珊瑚MOD", count=12, tier=3, out_dir=tmp_path)
    assert out_file.is_file()
    doc = json.loads(out_file.read_text(encoding="utf-8"))
    assert len(doc["fish"]) == 12
    assert "#000000" not in json.dumps(doc).lower()


def test_clean_starter_save_copy_migrates_to_v7_zero_loss(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    raw_orig = json.loads(copy_path.read_text(encoding="utf-8"))
    orig_fish = raw_orig.get("tanks", {}).get("tank01_reef", {}).get("fish", raw_orig.get("fish", []))
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 7
    assert len(migrated["tanks"]["tank01_reef"]["fish"]) == len(orig_fish)
    assert 15 <= migrated["settings"]["display_fish_limit"] <= 150
    assert migrated["settings"]["season_mode"] == "auto"
    assert "talents" in migrated
    assert "codex" in migrated
    assert "fusion_pods" in migrated
