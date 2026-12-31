"""v5.1 tests: Deprecated shop auto-sell flags are silently ignored & blind-raise applies."""

from __future__ import annotations

import json
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine

ROOT = Path(__file__).resolve().parent.parent


def _make_sim() -> SimulationEngine:
    sim = SimulationEngine(ROOT, None)
    sim.state["level"] = 50
    sim.state["shells"] = 100_000
    return sim


def test_deprecated_autosell_flags_silently_ignored() -> None:
    sim = _make_sim()
    out = sim.update_settings({
        "auto_sell_non_shiny": True,
        "auto_sell_normal_on_buy": True,
        "auto_sell_shiny_on_buy": True,
    })
    assert "auto_sell_non_shiny" not in out
    assert "auto_sell_normal_on_buy" not in out
    assert "auto_sell_shiny_on_buy" not in out


def test_buy_fish_always_spawns_unrevealed_baby() -> None:
    sim = _make_sim()
    species_id = "t1_guppy_sun"
    before_count = len(sim._active_bucket()["fish"])
    ok, msg, fish = sim.buy_fish(species_id)
    assert ok is True and fish is not None
    assert "未鑑定幼魚" in msg
    assert fish["quality"] is None
    assert fish["quality_revealed"] is False
    assert len(sim._active_bucket()["fish"]) == before_count + 1


def test_bridge_api_buy_fish_saves_unrevealed_baby(tmp_path: Path) -> None:
    coord = AppCoordinator(
        ROOT,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = _make_sim()
    api = BridgeApi(coord)

    res = api.buy_fish("t1_guppy_sun")
    assert res["ok"] is True
    assert res["fish"] is not None
    assert res["fish"]["quality_revealed"] is False
    persisted = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert persisted["schema_version"] == SCHEMA_VERSION
    assert any(f["uid"] == res["fish"]["uid"] for f in persisted["tanks"]["tank01_reef"]["fish"])
