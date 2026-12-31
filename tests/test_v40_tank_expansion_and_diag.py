"""v4.0 Tests: Per-tank capacity expansion, diagnostics export & schema v15 migration."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi, export_diagnostics_to_dir
from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import (
    TANK_MAX_FISH_BONUS,
    TANK_MAX_PET_BONUS,
    SimulationEngine,
)

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v15_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    if real_save.is_file():
        src = json.loads(real_save.read_text(encoding="utf-8"))
        shutil.copy2(real_save, copy_path)
    else:
        src = {"schema_version": 14, "level": 1, "shells": 150, "tanks": {"tank01_reef": {"fish": []}}}
        copy_path.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")

    mgr = SaveManager(copy_path)
    migrated, _ = mgr.load()
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 15
    assert migrated["tank_expansions"] == src.get("tank_expansions", {})
    assert migrated["shells"] == src["shells"]


def test_per_tank_capacity_expansion_curve_and_limits() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 20
    sim.state["shells"] = 1_000_000
    sim.state["star_pearls"] = 200
    ok_u, _ = sim.unlock_tank("tank02_abyss")
    assert ok_u is True
    sim.switch_tank("tank01_reef")

    base_fish_cap = sim.progression.get_fish_cap(20)
    base_pet_cap = sim.progression.get_pet_cap(20)
    assert sim.get_effective_fish_cap("tank01_reef") == base_fish_cap
    assert sim.get_effective_pet_cap("tank01_reef") == base_pet_cap

    # First fish slot costs 1200 shells, 0 pearls
    c0 = sim.get_tank_expansion_cost("tank01_reef", "fish")
    assert c0 == {"shells": 1200, "star_pearls": 0}

    for i in range(TANK_MAX_FISH_BONUS):
        ok, msg = sim.expand_tank_capacity("tank01_reef", "fish")
        assert ok is True and f"+{i + 1}/{TANK_MAX_FISH_BONUS}" in msg
    assert sim.get_effective_fish_cap("tank01_reef") == base_fish_cap + TANK_MAX_FISH_BONUS
    assert sim.get_effective_fish_cap("tank02_abyss") == base_fish_cap
    ok_over, _ = sim.expand_tank_capacity("tank01_reef", "fish")
    assert ok_over is False

    for i in range(TANK_MAX_PET_BONUS):
        ok, msg = sim.expand_tank_capacity("tank01_reef", "pet")
        assert ok is True and f"+{i + 1}/{TANK_MAX_PET_BONUS}" in msg
    assert sim.get_effective_pet_cap("tank01_reef") == base_pet_cap + TANK_MAX_PET_BONUS
    assert sim.get_effective_pet_cap("tank02_abyss") == base_pet_cap
    assert sim.expand_tank_capacity("tank01_reef", "pet")[0] is False

    # transfer_fish must respect expanded target tank capacity
    sim.state["tanks"]["tank01_reef"]["fish"] = [
        dict(sim.state["tanks"]["tank01_reef"]["fish"][0], uid=f"tx_{k}")
        for k in range(base_fish_cap)
    ]
    sim.switch_tank("tank02_abyss")
    sim.state["tanks"]["tank02_abyss"]["fish"] = [
        dict(sim.state["tanks"]["tank01_reef"]["fish"][0], uid="tx_mover")
    ]
    ok_tx, _ = sim.transfer_fish("tx_mover", "tank01_reef")
    assert ok_tx is True


def test_bridge_api_expand_tank_isolated(tmp_path: Path) -> None:
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = SimulationEngine(BASE_DIR, None)
    coord.sim.state["shells"] = 10_000
    coord.sim.state["star_pearls"] = 20
    api = BridgeApi(coord)

    res = api.expand_tank("tank01_reef", "fish")
    assert res["ok"] is True
    info = res["snapshot"]["state"]["tank_expansion_info"]["tank01_reef"]
    assert info["fish_bonus"] == 1
    assert isolated_save.is_file()
    persisted = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert persisted["schema_version"] == SCHEMA_VERSION
    assert persisted["tank_expansions"]["tank01_reef"]["fish_bonus"] == 1


def test_export_diagnostics_to_dir_isolated(tmp_path: Path) -> None:
    ok, overall_pass, dest, msg = export_diagnostics_to_dir(BASE_DIR, tmp_path)
    assert ok is True
    assert overall_pass is True
    assert dest is not None and dest.is_file()
    assert "PASS" in msg
    content = dest.read_text(encoding="utf-8")
    assert "OVERALL: PASS" in content
    import re
    m = re.search(r"fish=(\d+)", content)
    assert m is not None and int(m.group(1)) >= 3534
