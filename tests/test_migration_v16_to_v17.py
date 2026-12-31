"""Comprehensive v5.1 tests: v16->v17 zero-loss migration, 5-tier blind-raise, 28-node Star Chart,
Mstar Upgrade Workshop, Reserve Pool, Shop streamlining, and Fusion Lab pavilion recipes.
"""

from __future__ import annotations

import json
import time
from pathlib import Path

from core.save_manager import (
    SCHEMA_VERSION,
    SaveManager,
    calc_talent_points_for_level,
    migrate_v16_to_v17,
)
from core.simulation_engine import (
    FUSION_ONLY_PAVILIONS,
    QUALITY_TIERS,
    SimulationEngine,
)

BASE_DIR = Path(__file__).resolve().parent.parent


def test_v16_to_v17_empty_and_missing_fields_tolerance() -> None:
    empty = {"schema_version": 16}
    out = migrate_v16_to_v17(empty)
    assert out["schema_version"] == 17
    assert out["talents"]["core_lumina"] == 1
    assert out["talent_points"] == calc_talent_points_for_level(1)
    assert out["reserve_pool"] == []
    assert out["reserve_pool_cap"] == 30
    assert out["codex_v2"] == {}
    assert out["v51_migration_notice_seen"] is False
    assert out["v51_welcome_gift_claimed"] is False

    # Missing fields on fish entries
    sparse = {
        "schema_version": 16,
        "level": 5,
        "tanks": {"tank01_reef": {"fish": [{"uid": "f_1", "species_id": "t1_guppy_sun"}]}},
        "settings": {"auto_sell_non_shiny": True, "auto_sell_normal_on_buy": True},
    }
    out2 = migrate_v16_to_v17(sparse)
    f = out2["tanks"]["tank01_reef"]["fish"][0]
    assert f["quality"] is None
    assert f["quality_revealed"] is False
    assert f["hidden_quality"] is None
    assert f["star_level"] == 0
    assert f["upgrade_pity"] == 0
    assert "auto_sell_non_shiny" not in out2["settings"]
    assert "auto_sell_normal_on_buy" not in out2["settings"]


def test_v16_to_v17_lv10_and_lv100_full_migration_and_refund() -> None:
    now = time.time()
    # Lv.100 maxed legacy save
    legacy = {
        "schema_version": 16,
        "level": 100,
        "shells": 500_000,
        "star_pearls": 50,
        "abyssal_essence": 200,
        "active_tank": "tank01_reef",
        "unlocked_tanks": ["tank01_reef"],
        "tanks": {
            "tank01_reef": {
                "fish": [
                    {"uid": "f_1", "species_id": "t1_guppy_sun", "stage": 1, "variant": "normal", "adopted_at": now - 86400},
                    {"uid": "f_2", "species_id": "t1_guppy_sakura", "stage": 3, "variant": "normal"},
                    {"uid": "f_3", "species_id": "zodiac_01", "stage": 2, "variant": "shiny"},
                    {"uid": "f_4", "species_id": "t2_clownfish_apricot", "stage": 2, "variant": "crystal"},
                    {"uid": "f_5", "species_id": "t3_abyss_lantern", "stage": 2, "is_shiny": True, "is_crystal": True},
                    {"uid": "f_6", "species_id": "t1_neon_tetra", "stage": 0, "variant": "shiny"},
                    {"uid": "f_7", "species_id": "t1_cardinal_tetra", "stage": 0, "variant": "crystal"},
                    {"uid": "f_8", "species_id": "t1_guppy_azure", "stage": 0, "variant": "normal"},
                ]
            }
        },
        "codex": {
            "t1_guppy_sun": {"normal": True, "shiny": True, "crystal": True, "crown": True, "astral": True},
            "t1_neon_tetra": {"normal": True, "shiny": True, "crystal": False, "crown": False, "astral": False},
        },
        "talents": {
            "tal_offline_eff": 2,     # 10 + 20 = 30
            "tal_global_speed": 2,    # 12 + 24 = 36
            "tal_shiny_luck": 1,      # 15
            "tal_fusion_speed": 1,    # 12
            "tal_enter_crit": 1,      # 18
            "tal_pearl_yield": 2,     # 14 + 28 = 42
        },
        "legacy_talent_spent": {"shells": 1000, "star_pearls": 3},
        "settings": {"auto_sell_non_shiny": True, "auto_sell_shiny_on_buy": True},
    }
    expected_essence_refund = 30 + 36 + 15 + 12 + 18 + 42

    migrated = migrate_v16_to_v17(legacy)
    assert migrated["schema_version"] == 17
    fish_map = {f["uid"]: f for f in migrated["tanks"]["tank01_reef"]["fish"]}
    assert fish_map["f_1"]["quality"] == "normal" and fish_map["f_1"]["quality_revealed"] is True
    assert fish_map["f_2"]["quality"] == "jade" and fish_map["f_2"]["quality_revealed"] is True
    assert fish_map["f_3"]["quality"] == "azure" and fish_map["f_3"]["species_id"] == "zodiac_01"
    assert fish_map["f_4"]["quality"] == "astral"
    assert fish_map["f_5"]["quality"] == "prism"
    assert fish_map["f_6"]["quality"] is None and fish_map["f_6"]["hidden_quality"] == "azure"
    assert fish_map["f_7"]["quality"] is None and fish_map["f_7"]["hidden_quality"] == "astral"
    assert fish_map["f_8"]["quality"] is None and fish_map["f_8"]["hidden_quality"] is None

    # Codex archive & generous badge alignment
    assert migrated["_legacy_codex_v16"] == legacy["codex"]
    assert set(migrated["codex_v2"]["t1_guppy_sun"]["crowned_qualities"]) == {"normal", "jade", "azure", "astral"}
    assert migrated["codex_v2"]["t1_neon_tetra"]["crowned_qualities"] == []
    assert set(migrated["codex_v2"]["t1_neon_tetra"]["seen_qualities"]) == {"normal", "azure"}

    # Full talent refund + free core + level points
    assert migrated["abyssal_essence"] == 200 + expected_essence_refund
    assert migrated["shells"] == 501_000
    assert migrated["star_pearls"] == 53
    assert migrated["talents"] == {"core_lumina": 1}
    assert migrated["talent_points"] == calc_talent_points_for_level(100)
    assert "auto_sell_non_shiny" not in migrated["settings"]
    assert "auto_sell_shiny_on_buy" not in migrated["settings"]


def test_permanent_pre_v17_snapshot_survives_rolling_backups(tmp_path: Path) -> None:
    save_path = tmp_path / "save.json"
    bak_dir = tmp_path / "backups"
    raw_v16 = {"schema_version": 16, "level": 10, "shells": 12345, "tanks": {"tank01_reef": {"fish": []}}}
    save_path.write_text(json.dumps(raw_v16, ensure_ascii=False), encoding="utf-8")

    mgr = SaveManager(save_path, backup_dir=bak_dir)
    loaded, src = mgr.load()
    assert src == "save.json"
    assert loaded is not None and loaded["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 17

    snaps = list(bak_dir.glob("save_pre_v17_snapshot_*.json"))
    assert len(snaps) == 1
    assert json.loads(snaps[0].read_text(encoding="utf-8"))["shells"] == 12345

    # Original file untouched until explicit save()
    assert json.loads(save_path.read_text(encoding="utf-8"))["schema_version"] == 16

    # Perform 8 rolling backups and verify permanent snapshot still exists
    for i in range(8):
        loaded["shells"] = 1000 + i
        ok, _ = mgr.backup_to_appdata(loaded, backup_dir=bak_dir, max_keep=5)
        assert ok is True
    assert snaps[0].is_file()
    assert len(list(bak_dir.glob("save_backup_*.json"))) <= 5


def test_blind_raise_reveal_pity_and_crown_gated_codex() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 20
    sim.state["shells"] = 500_000
    ok, _msg, baby = sim.buy_fish("t1_guppy_sun")
    assert ok is True and baby is not None
    assert baby["quality"] is None
    assert baby["quality_revealed"] is False

    # Force normal reveal -> pity increases +0.003
    sim.rng.random = lambda: 0.01  # type: ignore[method-assign]
    baby["growth_exp"] = 99
    baby["feeding_cd_until"] = 0.0
    res = sim.feed_fish(baby["uid"])
    assert res["ok"] is True and res["stage"] == 1
    assert res["quality_revealed"]["quality"] == "normal"
    rec = sim.state["codex_v2"]["t1_guppy_sun"]
    assert "normal" in rec["seen_qualities"]
    assert "normal" not in rec["crowned_qualities"]
    assert abs(rec["pity_prism_bonus"] - 0.003) < 1e-6

    # Reaching Crown lights the colored codex badge
    baby["drops_produced"] = 99
    baby["feeding_cd_until"] = 0.0
    sim.feed_fish(baby["uid"])
    assert baby["stage"] == 2
    assert "normal" in sim.state["codex_v2"]["t1_guppy_sun"]["crowned_qualities"]

    # Prism reveal resets pity to 0
    sim.rng.random = lambda: 0.9999  # type: ignore[method-assign]
    _, _, baby2 = sim.buy_fish("t1_guppy_sun")
    assert baby2 is not None
    baby2["growth_exp"] = 99
    baby2["feeding_cd_until"] = 0.0
    res2 = sim.feed_fish(baby2["uid"])
    assert res2["quality_revealed"]["quality"] == "prism"
    assert sim.state["codex_v2"]["t1_guppy_sun"]["pity_prism_bonus"] == 0.0


def test_28_node_star_chart_prerequisites_keystones_and_respec() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert len(sim.talents.talents) == 28
    assert sim.talents.get_rank(sim.state, "core_lumina") == 1

    # Cannot jump directly to keystone without prerequisites
    sim.state["talent_points"] = 20
    ok_fail, _ = sim.upgrade_talent("w6_keystone_fleet")
    assert ok_fail is False

    # Walk West branch to Keystone (+1 pet cap)
    base_pet_cap = sim.get_effective_pet_cap()
    for tid in ("w1_pet_haste", "w2_pet_bond", "w4_auto_scout", "w6_keystone_fleet"):
        ok, msg = sim.upgrade_talent(tid)
        assert ok is True, msg
    assert sim.get_effective_pet_cap() == base_pet_cap + 1
    assert sim.talents.get_spent_points(sim.state) == 4

    # Respec refunds all 4 points for shells
    sim.state["shells"] = 100_000
    ok_r, _ = sim.respec_talents()
    assert ok_r is True
    assert sim.talents.get_spent_points(sim.state) == 0
    assert sim.state["talent_points"] == 20
    assert sim.get_effective_pet_cap() == base_pet_cap


def test_mstar_upgrade_workshop_pity_and_no_break() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["shells"] = 500_000
    sim.state["star_pearls"] = 50
    fish = sim.state["fish"][0]
    fish["stage"] = 1
    fish["quality"] = "normal"
    fish["quality_revealed"] = True
    drop_id = sim.fish_by_id[fish["species_id"]]["drop"]["item_id"]
    sim.state["inventory"][drop_id] = 20

    # Force failure -> fish never destroyed, pity rises +20
    sim.rng.random = lambda: 0.9999  # type: ignore[method-assign]
    ok, _msg, detail = sim.upgrade_fish_workshop(fish["uid"], mode="star")
    assert ok is True and detail["success"] is False
    assert fish in sim._active_bucket()["fish"]
    assert fish["upgrade_pity"] == 20

    # Pity at 100 guarantees success even with bad RNG
    fish["upgrade_pity"] = 100
    ok2, _msg2, detail2 = sim.upgrade_fish_workshop(fish["uid"], mode="quality")
    assert ok2 is True and detail2["success"] is True
    assert fish["quality"] == "jade"
    assert fish["upgrade_pity"] == 0


def test_reserve_pool_store_retrieve_expand_and_welcome_gift() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["shells"] = 200_000
    sim.state["level"] = 20
    assert sim.state["reserve_pool_cap"] == 30

    fish = sim.state["fish"][0]
    fish["nickname"] = "阿光"
    fish["total_feeds"] = 77
    ok_st, _ = sim.store_fish_in_reserve(fish["uid"])
    assert ok_st is True
    assert len(sim.state["reserve_pool"]) == 1
    assert sim.state["reserve_pool"][0]["nickname"] == "阿光"

    # Last fish guard
    last_fish = sim.state["fish"][0]
    ok_last, _ = sim.store_fish_in_reserve(last_fish["uid"])
    assert ok_last is False

    # Expand 30 -> 50
    ok_ex, _ = sim.expand_reserve_pool()
    assert ok_ex is True and sim.state["reserve_pool_cap"] == 50

    # Retrieve preserving companion history
    ok_ret, _ = sim.retrieve_fish_from_reserve(fish["uid"])
    assert ok_ret is True
    found = next(f for f in sim.state["fish"] if f["uid"] == fish["uid"])
    assert found["nickname"] == "阿光" and found["total_feeds"] == 77

    # Welcome gift is idempotent (+5,000 shells + +5 pearls)
    sim.state["v51_welcome_gift_claimed"] = False
    sim.state["v51_migration_notice_seen"] = False
    sh0, pr0 = sim.state["shells"], sim.state["star_pearls"]
    sim.claim_v51_welcome_gift()
    assert sim.state["shells"] == sh0 + 5000
    assert sim.state["star_pearls"] == pr0 + 5
    sim.claim_v51_welcome_gift()
    assert sim.state["shells"] == sh0 + 5000


def test_shop_streamlined_and_15_pavilions_in_fusion_lab() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 100
    sim.state["shells"] = 10_000_000
    sim.state["star_pearls"] = 100
    assert len(FUSION_ONLY_PAVILIONS) == 15

    # Pavilion fish blocked in shop
    pav_fish = next(f for f in sim.fish_list if f.get("pavilion") == "zodiac")
    ok_buy, msg_buy, _ = sim.buy_fish(pav_fish["id"])
    assert ok_buy is False and "融合" in msg_buy

    # Available in Fusion Lab with ingredients
    recs = sim.get_pavilion_fusion_recipes("zodiac")
    assert len(recs) > 0
    rec = recs[0]
    for iid in rec["ingredients"]:
        sim.state["inventory"][iid] = sim.state["inventory"].get(iid, 0) + 2
    ok_fus, _ = sim.start_pavilion_fusion(rec["result_species_id"])
    assert ok_fus is True
    assert any(p["result_species_id"] == rec["result_species_id"] for p in sim.state["fusion_pods"])

    # Decor repriced x10
    paid_decor = [d for d in sim.decor_list if int((d.get("cost") or {}).get("shells", 0)) > 0]
    assert min(int(d["cost"]["shells"]) for d in paid_decor) >= 900
    assert max(int(d["cost"]["shells"]) for d in paid_decor) >= 1_000_000
    assert len(QUALITY_TIERS) == 5


def test_store_fish_batch_in_reserve_guards_and_history_preservation() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["shells"] = 100_000
    sim.state["level"] = 30
    tid = sim.state["active_tank"]
    bucket = sim.state["tanks"][tid]
    base_species = sim.fish_list[0]["id"]
    bucket["fish"] = [
        {
            "uid": f"batch_f_{i}",
            "species_id": base_species,
            "nickname": f"小魚{i}",
            "stage": 1,
            "quality": "azure",
            "quality_revealed": True,
            "star_level": i % 4,
            "upgrade_pity": 20,
            "adopted_at": 1700000000 + i * 100,
            "total_value_shells": 1000 + i * 250,
            "total_value_pearls": i,
            "cooldown_remain": 120.0,
            "hungry": False,
        }
        for i in range(4)
    ]
    sim._sync_active_mirrors()

    # Guard: cannot leave zero fish across unlocked tanks
    ok_all, msg_all, moved_all = sim.store_fish_batch_in_reserve([f"batch_f_{i}" for i in range(4)])
    assert ok_all is False and moved_all == [] and "1 條魚" in msg_all

    # Guard: reserve capacity check
    sim.state["reserve_pool_cap"] = 30
    sim.state["reserve_pool"] = [{"uid": f"occ_{j}", "species_id": base_species} for j in range(29)]
    ok_cap, msg_cap, moved_cap = sim.store_fish_batch_in_reserve(["batch_f_0", "batch_f_1"])
    assert ok_cap is False and moved_cap == [] and "空間不足" in msg_cap

    # Valid batch move preserves all companion fields
    sim.state["reserve_pool"] = []
    ok_mv, _msg_mv, moved_uids = sim.store_fish_batch_in_reserve(["batch_f_1", "batch_f_2", "batch_f_1"])
    assert ok_mv is True
    assert moved_uids == ["batch_f_1", "batch_f_2"]
    assert [f["uid"] for f in bucket["fish"]] == ["batch_f_0", "batch_f_3"]
    assert [f["uid"] for f in sim.state["reserve_pool"]] == ["batch_f_1", "batch_f_2"]
    stored = sim.state["reserve_pool"][1]
    assert stored["nickname"] == "小魚2"
    assert stored["total_value_shells"] == 1500
    assert stored["total_value_pearls"] == 2
    assert stored["star_level"] == 2
    assert stored["upgrade_pity"] == 20


def test_save_manager_downgrade_shield_codex_union_and_reserve_guard(tmp_path: Path) -> None:
    save_path = tmp_path / "save.json"
    bdir = tmp_path / "backups"
    mgr = SaveManager(save_path, backup_dir=bdir)

    # 1) Newer-schema downgrade shield (v(N+1) save MUST never be overwritten by vN build)
    future_ver = SCHEMA_VERSION + 1
    v_future = {
        "schema_version": future_ver,
        "level": 50,
        "future_field": {"keep": True},
        "codex_v2": {"t1_guppy_sun": {"seen_qualities": ["prism"], "crowned_qualities": ["prism"], "pity_prism_bonus": 0.9}},
    }
    save_path.write_text(json.dumps(v_future), encoding="utf-8")
    loaded, src = mgr.load()
    assert src == "save.json" and loaded is not None and loaded["future_field"] == {"keep": True}
    assert mgr.save({"schema_version": SCHEMA_VERSION, "level": 1}) is False
    on_disk = json.loads(save_path.read_text(encoding="utf-8"))
    assert on_disk["schema_version"] == future_ver and on_disk["future_field"] == {"keep": True}
    assert len(list(bdir.glob("save_newer_schema_snapshot_*.json"))) == 1

    # 2) Monotonic codex_v2 union + max(reserve_pool_cap) + unexpected reserve drop snapshot
    save2 = tmp_path / "save2.json"
    bdir2 = tmp_path / "backups2"
    mgr2 = SaveManager(save2, backup_dir=bdir2)
    initial = {
        "schema_version": SCHEMA_VERSION,
        "level": 12,
        "reserve_pool_cap": 200,
        "reserve_pool": [{"uid": "r1", "species_id": "t1_guppy_sun"}, {"uid": "r2", "species_id": "t1_neon_tetra"}],
        "codex_v2": {
            "t1_guppy_sun": {
                "seen_qualities": ["normal", "jade", "azure", "astral", "prism"],
                "crowned_qualities": ["normal", "jade", "azure", "astral", "prism"],
                "pity_prism_bonus": 1.2,
            }
        },
    }
    save2.write_text(json.dumps(initial), encoding="utf-8")
    stale_write = {
        "schema_version": SCHEMA_VERSION,
        "level": 12,
        "reserve_pool_cap": 30,
        "reserve_pool": [],
        "codex_v2": {
            "t1_guppy_sun": {
                "seen_qualities": ["normal"],
                "crowned_qualities": ["normal"],
                "pity_prism_bonus": 0.0,
            }
        },
    }
    assert mgr2.save(stale_write) is True
    after = json.loads(save2.read_text(encoding="utf-8"))
    assert after["reserve_pool_cap"] == 200
    assert stale_write["reserve_pool_cap"] == 200
    assert set(after["codex_v2"]["t1_guppy_sun"]["crowned_qualities"]) == {"normal", "jade", "azure", "astral", "prism"}
    assert after["codex_v2"]["t1_guppy_sun"]["pity_prism_bonus"] == 1.2
    assert len(list(bdir2.glob("save_reserve_guard_*.json"))) == 1
