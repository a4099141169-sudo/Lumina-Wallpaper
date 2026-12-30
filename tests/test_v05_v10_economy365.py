"""Tests for v0.5 Legends/Tech Tree & v1.0 365-day economy stability + validator."""

from __future__ import annotations

import math
from pathlib import Path

from core.simulation_engine import SimulationEngine
from tools.validate_catalog import validate_all

BASE_DIR = Path(__file__).resolve().parent.parent


def test_v05_v10_catalog_validator_and_counts() -> None:
    ok, errors, stats = validate_all(BASE_DIR)
    assert ok is True, f"Validator failed: {errors}"
    assert stats["fish"] >= 100
    assert stats["pets"] == 42
    assert stats["tanks"] >= 5
    assert stats["talents"] >= 6


def test_talent_tree_upgrade_boosts_value_mult() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    base = sim.get_value_multiplier()
    sim.state["abyssal_essence"] = 500
    ok, _msg = sim.upgrade_talent("tal_pearl_yield")
    assert ok is True
    assert sim.talents.get_rank(sim.state, "tal_pearl_yield") == 1
    assert sim.get_value_multiplier() > base


def test_365_day_economy_simulation_no_nan_or_overflow() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["fish"][0]["stage"] = 1
    sim.state["fish"][1]["stage"] = 1
    sim.state["equipped_pets"] = ["pet_snail_stinky"]
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_snail_stinky"]

    for day in range(365):
        # Simulate 8 hours of passive + light typing per day in clean steps
        sim._advance_fish_cooldowns(8 * 3600 * 0.70, tank_id="tank01_reef")
        drops = list(sim.pending_drops)
        for d in drops:
            sim.collect_drop(d["drop_id"])
        assert math.isfinite(sim.state["shells"])
        assert sim.state["shells"] >= 0
        assert sim.state["level"] >= 1
        assert sim.state["level"] <= sim.progression.max_level
        if day == 10:
            assert sim.state["shells"] > 150

    assert sim.state["shells"] > 10000
