"""Tests for Lumina Wallpaper Tank v3.5: Daily History Chart & Decor Presets."""

from __future__ import annotations

import shutil
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v12_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 12
    assert "daily_history" in migrated["stats"]
    assert "decor_presets" in migrated


def test_daily_history_tracking_and_14_day_cap() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    # Seed 14 prior days
    sim.state["stats"]["daily_history"] = [
        {"date": f"2026-11-{d:02d}", "keys": d * 10, "clicks": 1, "pomodoros": 0}
        for d in range(1, 15)
    ]
    sim.apply_input_event("key", 10.0)
    sim.apply_input_event("click", 10.1)
    hist = sim.state["stats"]["daily_history"]
    assert len(hist) == 14
    assert hist[-1]["keys"] >= 1
    assert hist[-1]["clicks"] >= 1


def test_aquascape_decor_presets_save_and_apply() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    orig = list(sim.state["tanks"]["tank01_reef"]["equipped_decor"])
    ok_s, _ = sim.save_decor_preset(1)
    assert ok_s is True

    # Change active layout
    sim.state["tanks"]["tank01_reef"]["equipped_decor"] = ["dec_sand_dune"]
    # Inject a fake unowned id into preset to verify safe filtering
    slot_data = sim.state["decor_presets"]["tank01_reef"]["1"]
    if isinstance(slot_data, dict):
        slot_data.setdefault("equipped_decor", []).append("dec_nonexistent")
    else:
        slot_data.append("dec_nonexistent")
    ok_a, _ = sim.apply_decor_preset(1)
    assert ok_a is True
    restored = sim.state["tanks"]["tank01_reef"]["equipped_decor"]
    assert "dec_nonexistent" not in restored
    for did in orig:
        assert did in restored
