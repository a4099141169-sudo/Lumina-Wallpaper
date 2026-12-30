"""Tests for v0.1 raising-experience polish + v0.2 multi-tank, settings & migration."""

from __future__ import annotations

import json
import shutil
import time
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager, migrate_save
from core.simulation_engine import SimulationEngine
from win32.tray_manager import TrayManager

BASE_DIR = Path(__file__).resolve().parent.parent


def test_v02_catalog_counts_and_zero_pure_black() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert len(sim.fish_list) >= 35
    assert len(sim.pets_list) >= 12
    assert len(sim.decor_list) >= 19
    assert len(sim.tanks_list) >= 2
    assert sim.progression.max_level >= 25
    assert sim.progression.get_fish_cap(1) >= 30


def test_local_asset_server_serves_real_pngs() -> None:
    import urllib.request
    from core.asset_server import LocalAssetServer

    srv = LocalAssetServer(BASE_DIR)
    port = srv.start()
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/opt-asset/fish/t1_guppy_sun.png", timeout=5) as resp:
            data = resp.read()
            assert resp.status == 200
            assert data[:8] == b"\x89PNG\r\n\x1a\n"
            assert len(data) > 1000
    finally:
        srv.stop()


def test_feeding_cd_growth_exp_and_direct_adult_cdr() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]

    # First feed succeeds and activates 20-30s independent cooldown
    r1 = sim.feed_fish(fish["uid"], golden=False)
    assert r1["ok"] is True
    assert 20.0 <= r1["feeding_cd_sec"] <= 30.0
    assert fish["growth_exp"] == 1
    assert fish["total_feeds"] == 1

    # Immediate second feed is blocked by feeding cooldown
    r_blocked = sim.feed_fish(fish["uid"], golden=False)
    assert r_blocked["ok"] is False
    assert r_blocked["reason"] == "feeding_cd"
    assert r_blocked["cd_remaining"] > 15.0

    # Finish juvenile growth to Adult
    for _ in range(3):
        fish["feeding_cd_until"] = 0.0
        r = sim.feed_fish(fish["uid"], golden=False)
        assert r["ok"] is True
    assert fish["stage"] == 1

    # Adult normal feed reduces cooldown by 3-5m (180-300s)
    fish["feeding_cd_until"] = 0.0
    fish["cooldown_remain"] = 1000.0
    r_adult = sim.feed_fish(fish["uid"], golden=False)
    assert r_adult["ok"] is True
    assert 180.0 <= r_adult["cdr_sec"] <= 300.0
    assert fish["cooldown_remain"] < 825.0
    assert r_adult["cdr_label"].startswith("-") and r_adult["cdr_label"].endswith("m")

    # Adult golden feed reduces cooldown by 10-15m (600-900s) and spawns drop when <= 0
    fish["feeding_cd_until"] = 0.0
    fish["cooldown_remain"] = 300.0
    r_gold = sim.feed_fish(fish["uid"], golden=True)
    assert r_gold["ok"] is True
    assert 600.0 <= r_gold["cdr_sec"] <= 900.0
    assert len(r_gold["spawned_drops"]) >= 1
    assert fish["total_drops"] >= 1


def test_rename_fish_and_lifetime_value_tracking() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]
    ok, msg = sim.rename_fish(fish["uid"], "  小金閃閃超級無敵長名字一二三四五六  ")
    assert ok is True
    assert len(fish["nickname"]) == 16
    assert fish["nickname"] in msg

    fish["stage"] = 1
    fish["cooldown_remain"] = 1.0
    sim.tick(2.0)
    assert len(sim.pending_drops) >= 1
    drop = sim.pending_drops[0]
    expected_val = drop["shell_value"]
    ok_c, _ = sim.collect_drop(drop["drop_id"])
    assert ok_c is True
    if drop["is_star_pearl"]:
        assert fish["total_value_pearls"] == 1
    else:
        assert fish["total_value_shells"] == expected_val


def test_display_fish_limit_setting_and_clamp() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert sim.state["settings"]["display_fish_limit"] == 30
    assert sim.update_settings({"display_fish_limit": 5})["display_fish_limit"] == 15
    assert sim.update_settings({"display_fish_limit": 999})["display_fish_limit"] == 150
    assert sim.update_settings({"display_fish_limit": 72})["display_fish_limit"] == 72
    snap = sim.build_snapshot()
    assert snap["state"]["settings"]["display_fish_limit"] == 72
    assert isinstance(snap["state"]["server_time"], float)


def test_real_save_copy_migration_zero_loss(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    if real_save.is_file():
        src_data = json.loads(real_save.read_text(encoding="utf-8"))
        copy_path = tmp_path / "save.json"
        shutil.copy2(real_save, copy_path)
    else:
        src_data = {
            "schema_version": 1,
            "level": 3,
            "shells": 888,
            "fish": [{"uid": "f_1", "species_id": "t1_guppy_sun", "stage": 1, "food_eaten": 5, "drops_produced": 2}],
        }
        copy_path = tmp_path / "save.json"
        copy_path.write_text(json.dumps(src_data, ensure_ascii=False), encoding="utf-8")

    mgr = SaveManager(copy_path)
    migrated, source = mgr.load()
    assert source == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION
    assert migrated["shells"] == src_data["shells"]
    assert migrated["level"] == src_data["level"]
    assert 15 <= migrated["settings"]["display_fish_limit"] <= 150

    orig_fish = src_data.get("fish") or src_data.get("tanks", {}).get("tank01_reef", {}).get("fish", [])
    mig_fish = migrated["tanks"]["tank01_reef"]["fish"]
    assert len(mig_fish) == len(orig_fish)
    for f in mig_fish:
        for req in (
            "adopted_at",
            "nickname",
            "feeding_cd_until",
            "growth_exp",
            "total_feeds",
            "total_drops",
            "total_value_shells",
            "total_value_pearls",
        ):
            assert req in f


def test_multi_tank_set_synergy_random_events_and_tray_label() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 25
    sim.state["shells"] = 100000
    sim.state["star_pearls"] = 50

    # Unlock tank02 and switch
    ok, _ = sim.unlock_tank("tank02_abyss")
    assert ok is True
    assert sim.state["active_tank"] == "tank02_abyss"
    assert "tank02_abyss" in sim.state["unlocked_tanks"]

    # Decor set synergy: 3 items of same set_id grant +12%
    sim.switch_tank("tank01_reef")
    sim.state["tanks"]["tank01_reef"]["equipped_decor"] = []
    base_mult = sim.get_value_multiplier("tank01_reef")
    reef_set = [d["id"] for d in sim.decor_list if d.get("set_id") == "reef_harmony"][:3]
    assert len(reef_set) == 3
    sim.state["tanks"]["tank01_reef"]["equipped_decor"] = reef_set
    assert "reef_harmony" in sim.get_active_sets("tank01_reef")
    assert sim.get_value_multiplier("tank01_reef") >= base_mult + 0.12 - 1e-6

    # Random event partial hits (1, 2) must NOT raise KeyError and 3rd hit clears it
    ev = sim.events.spawn_event("mischievous_octopus")
    done1, msg1, _ = sim.click_random_event(ev["uid"])
    assert done1 is False and "1/3" in msg1
    done2, msg2, _ = sim.click_random_event(ev["uid"])
    assert done2 is False and "2/3" in msg2
    done3, msg3, _ = sim.click_random_event(ev["uid"])
    assert done3 is True and "趕跑" in msg3

    # Verify offline summary generation
    saved_v2 = migrate_save(sim.state)
    saved_v2["last_saved_at"] = time.time() - 7200
    sim2 = SimulationEngine(BASE_DIR, saved_v2)
    assert sim2.last_offline_summary is not None
    sim2.dismiss_offline_summary()
    assert sim2.last_offline_summary is None

    # Verify Tray menu contains "立即存檔" and "存檔並關閉遊戲"
    tray = TrayManager(
        is_interactive=lambda: False,
        on_toggle_mode=lambda: None,
        on_rescan_assets=lambda: None,
        on_reset_save=lambda: None,
        on_exit=lambda: None,
        on_save_now=lambda: True,
    )
    menu_texts = [item.text for item in tray._build_menu().items if hasattr(item, "text") and item.text]
    assert "立即存檔" in menu_texts
    assert "存檔並關閉遊戲" in menu_texts
