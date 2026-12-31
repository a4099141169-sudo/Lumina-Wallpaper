"""v3.8 Tests: Time springs, drifting lucky events, puffin scout acceleration & roster bridge."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v14_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    if real_save.is_file():
        src = json.loads(real_save.read_text(encoding="utf-8"))
        shutil.copy2(real_save, copy_path)
    else:
        src = {"schema_version": 13, "level": 1, "shells": 150, "tanks": {"tank01_reef": {"fish": []}}}
        copy_path.write_text(json.dumps(src, ensure_ascii=False), encoding="utf-8")

    mgr = SaveManager(copy_path)
    migrated, _ = mgr.load()
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 14
    assert migrated["time_springs"] == int(src.get("time_springs", 0) or 0)
    assert migrated["shells"] == src["shells"]


def test_drifting_chest_and_lucky_bottle_events() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["shells"] = 0
    sim.state["star_pearls"] = 0
    sim.state["time_springs"] = 0

    chest = sim.events.spawn_event("drifting_chest")
    done_c, msg_c, pay_c = sim.click_random_event(chest["uid"])
    assert done_c is True and "開啟" in msg_c and pay_c is not None
    assert pay_c["exp"] == 60
    assert sim.state["shells"] == 360
    assert sim.state["star_pearls"] == 2
    assert sim.state["time_springs"] == 0

    bottle = sim.events.spawn_event("lucky_merchant_bottle")
    done_b, msg_b, pay_b = sim.click_random_event(bottle["uid"])
    assert done_b is True and "開啟" in msg_b and "時光發條" in msg_b and pay_b is not None
    assert pay_b["exp"] == 50
    assert pay_b["time_springs"] == 1
    assert sim.state["time_springs"] == 1

    # Verify puffin scout accelerates random event spawn timer by 1.35x (use dt <= 5.0 per tick cap)
    sim_base = SimulationEngine(BASE_DIR, None)
    sim_base.events.spawn_timer = 100.0
    sim_base.tick(4.0)
    assert abs(sim_base.events.spawn_timer - 96.0) < 1e-6

    sim_scout = SimulationEngine(BASE_DIR, None)
    sim_scout.state["owned_pets"].append("pet_puffin_scout")
    sim_scout._active_bucket()["equipped_pets"].append("pet_puffin_scout")
    sim_scout.events.spawn_timer = 100.0
    sim_scout.tick(4.0)
    assert abs(sim_scout.events.spawn_timer - 94.6) < 1e-6


def test_time_spring_baby_growth_and_adult_cdr() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish_list = sim._active_bucket()["fish"]
    baby = fish_list[0]
    baby["stage"] = 0
    baby["growth_exp"] = 0

    # Empty springs -> rejected
    sim.state["time_springs"] = 0
    ok0, msg0, _ = sim.use_time_spring(baby["uid"])
    assert ok0 is False and "時光微縮發條" in msg0

    # Baby growth & promote
    sim.state["time_springs"] = 2
    ok1, _, ev1 = sim.use_time_spring(baby["uid"])
    assert ok1 is True and sim.state["time_springs"] == 1
    assert baby["growth_exp"] == 3
    assert any(e["type"] == "time_spring_used" for e in ev1)

    ok2, _, _ = sim.use_time_spring(baby["uid"])
    assert ok2 is True and sim.state["time_springs"] == 0
    assert baby["stage"] == 1

    # Adult 2h CDR & drop generation without advancing other fish
    other = fish_list[1]
    other["stage"] = 1
    other["cooldown_remain"] = 10_000.0
    baby["cooldown_remain"] = 1_000.0
    sim.state["time_springs"] = 1
    ok3, _, ev3 = sim.use_time_spring(baby["uid"])
    assert ok3 is True and sim.state["time_springs"] == 0
    assert any(e["type"] == "drop_spawned" for e in ev3)
    assert other["cooldown_remain"] == 10_000.0

    # Time lobster daily active skill awards +1 time spring
    sim.state["owned_pets"].append("pet_lobster_time")
    sim._active_bucket()["equipped_pets"].append("pet_lobster_time")
    ok_lob, msg_lob, ev_lob = sim.trigger_pet_active_skill("pet_lobster_time")
    assert ok_lob is True and "時光微縮發條" in msg_lob
    assert any(e.get("type") == "lobster_time_tide" and e.get("time_springs") == 1 for e in ev_lob)
    assert sim.state["time_springs"] == 1


def test_bridge_api_use_time_spring_isolated(tmp_path: Path) -> None:
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = SimulationEngine(BASE_DIR, None)
    coord.sim.state["time_springs"] = 2
    target_uid = coord.sim._active_bucket()["fish"][0]["uid"]
    api = BridgeApi(coord)

    res = api.use_time_spring(target_uid)
    assert res["ok"] is True
    assert res["snapshot"]["state"]["time_springs"] == 1
    assert isinstance(res["events"], list) and len(res["events"]) >= 1
    assert isolated_save.is_file()
    persisted = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert persisted["schema_version"] == SCHEMA_VERSION
    assert persisted["time_springs"] == 1


def test_event_png_assets_discovered_served_and_wired(tmp_path: Path) -> None:
    import io
    import urllib.request
    from PIL import Image
    from core.asset_server import ALLOWED_ASSET_CATS, LocalAssetServer

    event_ids = (
        "mischievous_octopus",
        "pirate_crab",
        "drifting_chest",
        "lucky_merchant_bottle",
    )
    assert "events" in ALLOWED_ASSET_CATS

    srv = LocalAssetServer(BASE_DIR, cache_dir=tmp_path / "asset_cache")
    srv.start()
    try:
        coord = AppCoordinator(
            BASE_DIR,
            {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
            asset_base_url=srv.base_url,
            asset_server=srv,
        )
        manifest = coord.scan_asset_manifest()
        for eid in event_ids:
            assert eid in manifest, f"Missing event PNG in scan_asset_manifest(): {eid}"
            assert f"/opt-asset/events/{eid}.png" in manifest[eid]
            with urllib.request.urlopen(manifest[eid], timeout=5.0) as resp:
                assert resp.status == 200
                data = resp.read()
            with Image.open(io.BytesIO(data)) as img:
                assert img.mode == "RGBA"
                assert max(img.size) <= 512
    finally:
        srv.stop()

    renderer = (BASE_DIR / "frontend" / "renderer.js").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    assert 'this.getTexture(ev.kind, "event")' in renderer
    assert 'if (kind === "event")' in renderer
    assert "_applyEventSpriteScale(" in renderer
    for eid in event_ids:
        assert f'"{eid}"' in ui
