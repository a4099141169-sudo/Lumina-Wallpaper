"""Unit tests for Lumina Wallpaper Tank v0.1 core modules."""

from __future__ import annotations

import json
import math
import time
from pathlib import Path

from core.economy_manager import EconomyManager
from core.input_engine import InputProcessor
from core.progression_manager import ProgressionManager
from core.save_manager import SCHEMA_VERSION, SaveManager, migrate_save
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_data_catalogs_and_manifest_counts() -> None:
    fish_pack = json.loads((BASE_DIR / "data/fish_packs/v01_base_t1.json").read_text(encoding="utf-8"))
    pets = json.loads((BASE_DIR / "data/pets_catalog.json").read_text(encoding="utf-8"))
    decor = json.loads((BASE_DIR / "data/decor_catalog.json").read_text(encoding="utf-8"))
    tanks = json.loads((BASE_DIR / "data/tanks_catalog.json").read_text(encoding="utf-8"))
    manifest = json.loads((BASE_DIR / "assets/assets_manifest.json").read_text(encoding="utf-8"))

    assert len(fish_pack["fish"]) >= 15
    assert len(pets["pets"]) >= 4
    assert len(decor["decor"]) >= 10
    assert len(tanks["tanks"]) >= 1
    assert len(manifest["assets"]) >= 30

    # Ensure strictly NO pure black hard outlines (#000000) in any palette
    raw_all = (
        json.dumps(fish_pack) + json.dumps(pets) + json.dumps(decor) + json.dumps(tanks)
    ).lower()
    assert "#000000" not in raw_all


def test_input_processor_weights_caps_combo_and_fever() -> None:
    proc = InputProcessor()
    t = 10.0

    # Soft cap: max 12 keys per second
    accepted = 0
    for _ in range(20):
        res = proc.process_event("key", t)
        if res["accepted"]:
            accepted += 1
    assert accepted == 12
    assert proc.combo == 12

    # Advance to 30 combo -> auto-feed + 1.5x multiplier (respecting 12/s soft cap)
    saw_auto_feed = False
    t += 1.05
    for _ in range(18):
        t += 0.1
        res = proc.process_event("key", t)
        if res["auto_feed_count"] > 0:
            saw_auto_feed = True
    assert proc.combo == 30
    assert saw_auto_feed

    # Advance to 100 combo -> Fever triggers with Volt bonus (+3s)
    saw_fever = False
    saw_volt = False
    for _ in range(72):
        t += 0.12
        res = proc.process_event("key", t, volt_bonus_sec=3.0)
        if res["trigger_volt_lightning"]:
            saw_volt = True
        if res["trigger_fever"]:
            saw_fever = True
    assert saw_volt
    assert saw_fever
    assert math.isclose(proc.fever_remaining, 18.0, abs_tol=0.5)

    # Enter finisher resets combo >= 5
    res_enter = proc.process_event("enter", t + 0.1)
    assert res_enter["trigger_enter_finisher"]
    assert proc.combo == 0

    # Backspace purify soft cap 6/s
    bs_ok = sum(1 for _ in range(10) if proc.process_event("backspace", t + 2.0)["accepted"])
    assert bs_ok == 6

    # Scroll 5 ticks -> Deep Current
    cur_triggered = False
    for _ in range(5):
        if proc.process_event("scroll", t + 2.5, value=1.0)["trigger_deep_current"]:
            cur_triggered = True
    assert cur_triggered


def test_progression_curve_and_level_cap() -> None:
    pm = ProgressionManager(BASE_DIR / "data/levels_catalog.json")
    assert pm.max_level >= 10
    assert pm.exp_for_next_level(1) == math.floor(120 * (1 ** 2.15) + 300)
    assert pm.exp_for_next_level(5) == math.floor(120 * (5 ** 2.15) + 300 * 5)

    st = {"level": 1, "exp": 0, "shells": 0, "star_pearls": 0}
    ev = pm.add_exp(st, 10 ** 12)
    assert st["level"] == pm.max_level
    assert st["exp"] > 0  # Overflow EXP preserved for future versions
    assert len(ev) == pm.max_level - 1
    assert st["shells"] > 0
    assert not pm.is_unlocked(3, 5)
    assert pm.is_unlocked(5, 5)


def test_economy_daily_orders_and_claim() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    orders = sim.economy.ensure_daily_orders(sim.state, date_key=sim.economy.today_key())
    assert len(orders) == 3

    target = orders[0]
    sim.state["inventory"][target["item_id"]] = target["required_qty"]
    pre_shells = sim.state["shells"]
    ok, _msg, lv_ev = sim.claim_order(target["order_id"])
    assert ok
    assert sim.state["shells"] == pre_shells + target["reward_shells"]
    assert isinstance(lv_ev, list)

    ok_again, _msg2, _ = sim.claim_order(target["order_id"])
    assert not ok_again


def test_simulation_dual_track_pets_and_non_lethal_hunger() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]

    # Grow baby fish to adult by feeding (respecting 20-30s feeding cooldown)
    for _ in range(4):
        fish["feeding_cd_until"] = 0.0
        res = sim.feed_fish(fish["uid"])
        assert res["ok"]
    assert fish["stage"] == 1

    # Push cooldown to drop -> emits real-time drop_spawned event
    fish["cooldown_remain"] = 10.0
    ev1 = sim.tick(4.0)
    ev2 = sim.tick(4.0)
    ev3 = sim.tick(4.0)
    all_tick_ev = ev1 + ev2 + ev3
    assert len(sim.pending_drops) >= 1
    assert any(e["type"] == "drop_spawned" for e in all_tick_ev)

    # Equip snail -> auto-collects on next tick
    sim.state["shells"] = 2000
    sim.state["star_pearls"] = 5
    sim.state["level"] = 7
    ok_snail, _ = sim.buy_pet("pet_snail_stinky")
    assert ok_snail
    ev = sim.tick(0.2)
    assert any(e["type"] == "auto_collect" for e in ev)

    # Buy Clank, Volt, Bubbles & test skills
    assert sim.buy_pet("pet_crab_clank")[0]
    sim.state["equipped_pets"] = ["pet_crab_clank", "pet_jelly_volt", "pet_shrimp_bubbles"]
    sim.state["water_quality"] = 80.0
    sim.state["algae_level"] = 25.0
    res_bs = sim.apply_input_event("backspace", 100.0)
    assert res_bs["delta"]["accepted"]
    assert sim.state["water_quality"] > 80.0

    # Non-lethal hunger: fish never dies
    fish["idle_hunger_sec"] = 9999.0
    sim.tick(1.0)
    assert fish["hungry"] is True
    assert fish in sim.state["fish"]


def test_offline_settlement_and_save_recovery(tmp_path: Path) -> None:
    mgr = SaveManager(tmp_path / "save.json")
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["fish"][0]["stage"] = 1
    sim.state["fish"][0]["cooldown_remain"] = 500.0
    sim.state["shells"] = 777
    assert mgr.save(sim.state)

    # Update save so save.bak holds the previous valid copy
    sim.state["shells"] = 999
    assert mgr.save(sim.state)
    assert mgr.bak_path.is_file()

    # Corrupt live save.json -> must recover from save.bak seamlessly
    mgr.save_path.write_text("{corrupt json", encoding="utf-8")
    recovered, source = mgr.load()
    assert source == "save.bak"
    assert recovered is not None
    assert recovered["schema_version"] == SCHEMA_VERSION
    assert recovered["shells"] == 777

    # Offline settlement produces drops when time elapsed
    recovered["last_saved_at"] = time.time() - 7200
    recovered["fish"][0]["stage"] = 1
    recovered["fish"][0]["cooldown_remain"] = 100.0
    sim_off = SimulationEngine(BASE_DIR, recovered)
    assert len(sim_off.pending_drops) >= 1

    # Schema migration from legacy v0
    v0 = {"shells": 321}
    migrated = migrate_save(v0)
    assert migrated["schema_version"] == SCHEMA_VERSION
    assert migrated["shells"] == 321
    assert "daily_orders" in migrated
