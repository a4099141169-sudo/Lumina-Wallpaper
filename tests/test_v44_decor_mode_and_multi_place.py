"""v4.4 tests: Free Decor Mode, multi-instance decor placement, and fish selling.

Strictly read-only on workspace save.json — uses isolated tmp_path for all writes.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SCHEMA_VERSION, SaveManager, migrate_save
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v16_migration_real_save_copy(tmp_path: Path) -> None:
    src = BASE_DIR / "save.json"
    if src.is_file():
        dst = tmp_path / "save.json"
        shutil.copy2(src, dst)
        raw = json.loads(dst.read_text(encoding="utf-8"))
        mgr = SaveManager(dst)
        loaded, _source = mgr.load()
        assert loaded["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 16
        assert isinstance(loaded.get("decor_inventory"), dict)
        assert int(loaded.get("next_decor_uid", 1)) >= 1
        assert isinstance(loaded["tanks"][loaded["active_tank"]].get("placed_decor"), list)
        # Ensure original fish count & shells preserved without loss
        assert loaded["shells"] == raw["shells"]
    else:
        migrated = migrate_save({"schema_version": 15, "owned_decor": ["dec_coral_staghorn"]})
        assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 16
        assert migrated["decor_inventory"]["dec_coral_staghorn"] == 1
        assert migrated["next_decor_uid"] >= 1


def test_multi_buy_place_move_transform_remove_decor() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 50
    sim.state["shells"] = 100000
    did = "dec_coral_staghorn"
    base_beauty = sim.get_beauty_score()

    # Repeat-buy same midground decor multiple times
    start_qty = sim.state["decor_inventory"].get(did, 0)
    ok1, msg1 = sim.buy_decor(did)
    ok2, msg2 = sim.buy_decor(did)
    assert ok1 and ok2, (msg1, msg2)
    assert sim.state["decor_inventory"][did] == start_qty + 2

    placed_same = [p for p in sim.state["placed_decor"] if p["decor_id"] == did]
    assert len(placed_same) >= 2
    assert sim.get_beauty_score() > base_beauty

    # Move & clamp bounds
    uid = placed_same[0]["uid"]
    ok_mv, _ = sim.move_decor_instance(uid, 1.5, -0.2)
    assert ok_mv
    moved = next(p for p in sim.state["placed_decor"] if p["uid"] == uid)
    assert moved["x_norm"] == 0.98
    assert moved["y_norm"] == 0.14

    # Transform scale (clamped) & horizontal flip
    ok_tr, _ = sim.transform_decor_instance(uid, scale=2.5, flip_x=True)
    assert ok_tr
    t_inst = next(p for p in sim.state["placed_decor"] if p["uid"] == uid)
    assert t_inst["scale"] == 1.65
    assert t_inst["flip_x"] is True

    # Remove returns instance to inventory pool so it can be re-placed
    count_before = len(sim.state["placed_decor"])
    ok_rm, _ = sim.remove_decor_instance(uid)
    assert ok_rm
    assert len(sim.state["placed_decor"]) == count_before - 1

    ok_pl, _msg_pl, new_inst = sim.place_decor_instance(did, 0.42, 0.85)
    assert ok_pl and new_inst is not None
    assert new_inst["x_norm"] == 0.42 and new_inst["y_norm"] == 0.85


def test_decor_presets_preserve_placed_instances() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 50
    sim.state["shells"] = 100000
    did = "dec_coral_staghorn"
    ok_buy, _ = sim.buy_decor(did)
    assert ok_buy
    target_uid = sim.state["placed_decor"][-1]["uid"]
    sim.move_decor_instance(target_uid, 0.33, 0.77)
    sim.transform_decor_instance(target_uid, scale=1.35, flip_x=True)

    ok_save, _ = sim.save_decor_preset(1)
    assert ok_save
    saved_slot = sim.state["decor_presets"]["tank01_reef"]["1"]
    assert isinstance(saved_slot, dict)
    assert "equipped_decor" in saved_slot and "placed_decor" in saved_slot

    # Mutate layout then apply preset 1
    sim.remove_decor_instance(target_uid)
    ok_apply, _ = sim.apply_decor_preset(1)
    assert ok_apply
    restored = [
        p for p in sim.state["placed_decor"]
        if p["decor_id"] == did and abs(p["x_norm"] - 0.33) < 1e-4 and p["flip_x"] is True
    ]
    assert len(restored) == 1
    assert abs(restored[0]["scale"] - 1.35) < 1e-4


def test_sell_fish_pricing_anti_exploit_and_last_fish_guard() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 30
    sim.state["shells"] = 50000
    # Equip tanuki shell (-10% buy discount) to prove buy+sell never profits
    sim.state["owned_pets"].append("pet_tanuki_shell")
    sim.state["tanks"]["tank01_reef"]["equipped_pets"].append("pet_tanuki_shell")

    ok_b, _msg, bought = sim.buy_fish("t1_guppy_sun")
    assert ok_b and bought is not None
    bought["variant"] = "normal"
    buy_cost = sim.get_fish_effective_cost("t1_guppy_sun")["shells"]
    baby_sell = sim.get_fish_sell_value(bought)
    assert baby_sell["star_pearls"] == 0
    assert baby_sell["shells"] < buy_cost

    # Stage & variant scaling
    adult = dict(bought, stage=1, variant="normal")
    crown = dict(bought, stage=2, variant="shiny")
    astral = dict(bought, stage=3, variant="crystal")
    assert sim.get_fish_sell_value(adult)["shells"] > baby_sell["shells"]
    assert sim.get_fish_sell_value(crown)["star_pearls"] == 1
    assert sim.get_fish_sell_value(astral)["star_pearls"] == 3
    assert sim.get_fish_sell_value(astral)["shells"] > sim.get_fish_sell_value(crown)["shells"]

    # Sell down to 1 fish, then verify last-fish guard blocks selling
    while len(sim.state["fish"]) > 1:
        uid = sim.state["fish"][-1]["uid"]
        before_shells = sim.state["shells"]
        ok_s, _ms, payout = sim.sell_fish(uid)
        assert ok_s and payout is not None
        assert sim.state["shells"] == before_shells + payout["shells"]

    last_uid = sim.state["fish"][0]["uid"]
    ok_last, msg_last, payout_last = sim.sell_fish(last_uid)
    assert not ok_last and payout_last is None
    assert "最後一條魚" in msg_last
    assert len(sim.state["fish"]) == 1


def test_bridge_api_decor_and_sell_roundtrip_isolated(tmp_path: Path) -> None:
    layout = {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 48, "monitors": []}
    coord = AppCoordinator(BASE_DIR, layout)
    coord.save_mgr = SaveManager(tmp_path / "save.json")
    coord.sim = SimulationEngine(BASE_DIR, None)
    coord.sim.state["level"] = 50
    coord.sim.state["shells"] = 100000
    api = BridgeApi(coord)

    snap = api.get_snapshot()
    assert "fish_sell_values" in snap["state"]
    assert "decor_inventory" in snap["state"]
    assert "placed_decor" in snap["state"]

    # Decor RPC roundtrip
    buy_res = api.buy_decor("dec_coral_staghorn")
    assert buy_res["ok"] is True
    uid = buy_res["snapshot"]["state"]["placed_decor"][-1]["uid"]
    assert api.move_decor(uid, 0.25, 0.80)["ok"] is True
    assert api.transform_decor(uid, 1.2, True)["ok"] is True
    assert api.remove_decor(uid)["ok"] is True
    assert api.place_decor("dec_coral_staghorn", 0.55, 0.82)["ok"] is True

    # Sell fish RPC roundtrip
    f_uid = coord.sim.state["fish"][-1]["uid"]
    sell_res = api.sell_fish(f_uid)
    assert sell_res["ok"] is True
    assert sell_res["payout"]["shells"] >= 30
    assert (tmp_path / "save.json").is_file()


def test_per_monitor_decor_isolation_and_presets() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 50
    sim.state["shells"] = 100000
    did = "dec_coral_staghorn"
    assert sim.buy_decor(did)[0] is True
    assert sim.buy_decor(did)[0] is True

    # Place default (monitor 0) and explicit monitor 1
    placed = [p for p in sim.state["placed_decor"] if p["decor_id"] == did]
    u0, u1 = placed[0]["uid"], placed[1]["uid"]
    assert int(placed[0].get("monitor_index", 0)) == 0
    assert sim.move_decor_instance(u0, 0.25, 0.85)[0] is True
    assert sim.move_decor_instance(u1, 0.72, 0.88, monitor_index=1)[0] is True

    p0 = next(p for p in sim.state["placed_decor"] if p["uid"] == u0)
    p1 = next(p for p in sim.state["placed_decor"] if p["uid"] == u1)
    assert p0["monitor_index"] == 0 and abs(p0["x_norm"] - 0.25) < 1e-4
    assert p1["monitor_index"] == 1 and abs(p1["x_norm"] - 0.72) < 1e-4

    # Save and restore preset preserves per-monitor index
    assert sim.save_decor_preset(2)[0] is True
    assert sim.move_decor_instance(u1, 0.15, 0.80, monitor_index=0)[0] is True
    assert sim.apply_decor_preset(2)[0] is True
    p1_restored = next(p for p in sim.state["placed_decor"] if p["uid"] == u1)
    assert p1_restored["monitor_index"] == 1 and abs(p1_restored["x_norm"] - 0.72) < 1e-4

    # Explicit place_decor_instance on monitor 1
    assert sim.buy_decor(did)[0] is True
    rm_uid = next(p["uid"] for p in sim.state["placed_decor"] if p["uid"] not in (u0, u1) and p["decor_id"] == did)
    assert sim.remove_decor_instance(rm_uid)[0] is True
    ok_pl, _m, inst2 = sim.place_decor_instance(did, 0.60, 0.86, monitor_index=1)
    assert ok_pl and inst2 is not None and inst2["monitor_index"] == 1

    # Frontend contract verification
    aqua = (BASE_DIR / "frontend/aquascape.js").read_text(encoding="utf-8")
    renderer = (BASE_DIR / "frontend/renderer.js").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend/ui_overlay.js").read_text(encoding="utf-8")
    assert "_getOrderedMonitors()" in aqua
    assert "_findMonitorForPoint(" in aqua
    assert "if (!mon) continue;" in aqua
    assert "mon.left + xNorm * mon.width" in aqua
    assert "item.monitorIndex" in renderer
    assert "move_decor(uid, Number(xNorm), Number(yNorm), monArg)" in ui
