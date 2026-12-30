"""Tests for Lumina Wallpaper Tank v3.6: Feed Quality Workshop & README."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v13_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    raw_src = json.loads(copy_path.read_text(encoding="utf-8"))
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 13
    assert migrated["food_level"] == raw_src.get("food_level", 1)
    assert 1 <= int(migrated["food_level"]) <= 10


def test_feed_workshop_upgrade_curve_and_effects() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]
    fish["stage"] = 1
    fish["cooldown_remain"] = 2000.0
    r1 = sim.feed_fish(fish["uid"], golden=False)
    assert r1["ok"] is True
    assert 20.0 <= r1["feeding_cd_sec"] <= 30.0
    assert 180.0 <= r1["cdr_sec"] <= 300.0

    # Upgrade to Lv.6 verifying cost scaling & pearl gate
    c1 = sim.get_food_upgrade_cost()["shells"]
    sim.state["shells"] = 1_000_000
    sim.state["star_pearls"] = 200
    for _ in range(5):
        ok, msg = sim.upgrade_food_quality()
        assert ok is True, msg
    assert sim.get_food_level() == 6
    c6 = sim.get_food_upgrade_cost()
    assert c6["shells"] > c1
    assert c6["star_pearls"] >= 1

    # Feed at Lv.6: tighter CD & boosted CDR
    fish["feeding_cd_until"] = 0.0
    fish["cooldown_remain"] = 2000.0
    r6 = sim.feed_fish(fish["uid"], golden=False)
    assert r6["ok"] is True
    assert r6["feeding_cd_sec"] <= 27.6
    assert r6["cdr_sec"] >= 180.0 * 1.40 - 0.1

    # Cap at Lv.10
    for _ in range(4):
        assert sim.upgrade_food_quality()[0] is True
    assert sim.get_food_level() == 10
    assert sim.upgrade_food_quality()[0] is False


def test_readme_exists_and_clean() -> None:
    readme = BASE_DIR / "README.md"
    assert readme.is_file()
    raw = readme.read_text(encoding="utf-8")
    assert len(raw) > 500
    assert "#000000" not in raw.lower()
