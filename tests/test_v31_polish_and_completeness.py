"""Comprehensive automated tests for Lumina Wallpaper Tank v3.1 full integration & polish."""

from __future__ import annotations

import hashlib
import json
import math
import shutil
import time
from pathlib import Path

from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine
from core.updater import (
    compare_semver,
    diff_content_manifest,
    read_local_version,
    verify_sha256,
)

BASE_DIR = Path(__file__).resolve().parent.parent


def test_schema_v8_migration_and_zero_loss_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    orig_data = json.loads(real_save.read_text(encoding="utf-8"))
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)

    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 8
    assert migrated["shells"] == orig_data["shells"]
    assert migrated["level"] == orig_data["level"]
    assert "pet_levels" in migrated
    assert "weekly_orders" in migrated
    assert "daily_milestones" in migrated
    assert "startup_enabled" in migrated["settings"]

    # Rolling AppData backup tested strictly inside tmp_path
    bdir = tmp_path / "backups"
    ok, dest = mgr.backup_to_appdata(migrated, backup_dir=bdir, max_keep=3)
    assert ok is True and dest is not None and dest.is_file()
    assert (bdir / "save_backup.json").is_file()


def test_all_six_talents_wired() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    base_val = sim.get_value_multiplier()
    base_spd = sim._get_global_speed_mult("tank01_reef")
    base_fus = sim._get_fusion_speed_mult()
    _, base_off_eff = sim._get_offline_params()

    sim.state["abyssal_essence"] = 5000
    for tid in (
        "tal_offline_eff",
        "tal_global_speed",
        "tal_shiny_luck",
        "tal_fusion_speed",
        "tal_enter_crit",
        "tal_pearl_yield",
    ):
        ok, msg = sim.upgrade_talent(tid)
        assert ok is True, msg

    assert sim.get_value_multiplier() > base_val
    assert sim._get_global_speed_mult("tank01_reef") > base_spd
    assert sim._get_fusion_speed_mult() > base_fus
    _, new_off_eff = sim._get_offline_params()
    assert new_off_eff > base_off_eff
    assert sim.talents.get_bonus(sim.state, "tal_shiny_luck") > 0
    assert sim.talents.get_bonus(sim.state, "tal_enter_crit") > 0


def test_species_stars_variant_multipliers_and_tank_synergy() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    fish = sim.state["fish"][0]
    fish["stage"] = 1
    fish["variant"] = "normal"

    base_drop = sim._get_fish_drop_value("tank01_reef", fish)
    fish["variant"] = "shiny"
    shiny_drop = sim._get_fish_drop_value("tank01_reef", fish)
    fish["variant"] = "crystal"
    crystal_drop = sim._get_fish_drop_value("tank01_reef", fish)
    assert shiny_drop > base_drop
    assert crystal_drop > shiny_drop

    # Species stars + pet_phoenix_koi + pet_elephant_astral
    fish["variant"] = "normal"
    sim.state["species_stars"][fish["species_id"]] = 4
    star_drop = sim._get_fish_drop_value("tank01_reef", fish)
    assert star_drop > base_drop
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_phoenix_koi", "pet_elephant_astral"]
    boosted_star_drop = sim._get_fish_drop_value("tank01_reef", fish)
    assert boosted_star_drop > star_drop

    # Sakura Garden koi bonus (+30%)
    sim.state["unlocked_tanks"].append("tank04_sakura")
    sim.state["tanks"]["tank04_sakura"] = sim._new_tank_bucket("tank04_sakura")
    koi_spec = next(f for f in sim.fish_list if "koi" in f["id"] or "錦鯉" in f["name"])
    koi_fish = {"uid": "k1", "species_id": koi_spec["id"], "stage": 1, "variant": "normal"}
    val_reef = sim._get_fish_drop_value("tank01_reef", koi_fish)
    val_sakura = sim._get_fish_drop_value("tank04_sakura", koi_fish)
    assert val_sakura > val_reef


def test_pet_leveling_and_all_42_pets_hooks() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert len(sim.pets_list) == 42

    sim.state["level"] = 150
    sim.state["shells"] = 10_000_000
    sim.state["star_pearls"] = 500
    ok_buy, _ = sim.buy_pet("pet_snail_stinky")
    assert ok_buy is True

    # Upgrade Lv.1 -> Lv.5 with 1.35^(Lv-1) scaling
    c1 = sim.get_pet_upgrade_cost("pet_snail_stinky")["shells"]
    c2 = 0
    for _ in range(4):
        ok_u, msg_u = sim.upgrade_pet("pet_snail_stinky")
        assert ok_u is True, msg_u
        if c2 == 0:
            c2 = sim.get_pet_upgrade_cost("pet_snail_stinky")["shells"]
    assert sim.get_pet_level("pet_snail_stinky") == 5
    assert c2 > c1
    assert math.isclose(sim.get_pet_power_mult("pet_snail_stinky"), 1.20, rel_tol=1e-4)

    # Economy & order pets
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = [
        "pet_otter_trader",
        "pet_tanuki_shell",
        "pet_coral_scribe",
        "pet_puffin_scout",
        "pet_crab_porter",
    ]
    orders = sim.economy.ensure_daily_orders(sim.state, extra_slots=sim._daily_order_extra_slots())
    assert len(orders) == 4
    base_cost = int(sim.fish_by_id["t1_guppy_sun"]["cost"]["shells"])
    assert sim.get_fish_effective_cost("t1_guppy_sun")["shells"] < base_cost

    # Octo post auto-claims ready orders
    target = orders[0]
    sim.state["inventory"][target["item_id"]] = target["required_qty"]
    sim.state["tanks"]["tank01_reef"]["equipped_pets"].append("pet_octo_post")
    ev_octo = sim.tick(0.2)
    assert any(e["type"] == "order_auto_claimed" for e in ev_octo)

    # Frog lotus & Orb spirit water locks
    sim.state["tanks"]["tank01_reef"]["water_quality"] = 50.0
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_frog_lotus"]
    sim.tick(0.2)
    assert sim.state["tanks"]["tank01_reef"]["water_quality"] >= 92.0

    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_orb_spirit"]
    sim.tick(0.2)
    assert sim.state["tanks"]["tank01_reef"]["water_quality"] == 100.0

    # Time Lobster extends offline cap to 48h
    cap_base, _ = sim._get_offline_params()
    assert cap_base == 86400.0
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_lobster_time"]
    cap_ext, _ = sim._get_offline_params()
    assert cap_ext == 172800.0

    # Sneezy prophet bursts every 50 keys
    sim.state["tanks"]["tank01_reef"]["equipped_pets"] = ["pet_sneezy_prophet"]
    saw_sneezy = False
    t = 50.0
    for _ in range(55):
        t += 0.12
        res = sim.apply_input_event("key", t)
        if any(e["type"] == "sneezy_burst" for e in res["events"]):
            saw_sneezy = True
    assert saw_sneezy is True


def test_weekly_orders_daily_milestones_and_transcendence() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    w_orders = sim.economy.ensure_weekly_orders(sim.state)
    assert len(w_orders) == 2
    wo = w_orders[0]
    for req in wo["required_items"]:
        sim.state["inventory"][req["item_id"]] = req["qty"]
    pre_ess = sim.state["abyssal_essence"]
    ok, msg, _ = sim.claim_weekly_order(wo["order_id"])
    assert ok is True, msg
    assert sim.state["abyssal_essence"] == pre_ess + wo["reward_essence"]

    # Daily milestone combo30 fires once
    sim.input_proc.combo = 29
    sim.input_proc.last_key_time = 20.0
    r1 = sim.apply_input_event("key", 20.1)
    assert any(e["type"] == "daily_milestone" and e["key"] == "combo30" for e in r1["events"])
    assert sim.state["daily_milestones"]["combo30"] is True

    # Infinite Transcendence past Lv.150
    sim.state["level"] = sim.progression.max_level
    sim.state["exp"] = 0
    sim.state["transcendence_level"] = 0
    needed = sim.progression.exp_for_next_level(sim.progression.max_level)
    ev = sim.progression.add_exp(sim.state, needed + 10)
    assert sim.state["transcendence_level"] == 1
    assert any(e["type"] == "transcendence_up" for e in ev)


def test_unique_fusion_recipes_and_dynamic_matrix() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    valid_items = {f["drop"]["item_id"] for f in sim.fish_list if f.get("drop", {}).get("item_id")}
    sigs: set[tuple[str, ...]] = set()
    for r in sim.fusion.recipes:
        ings = r.get("ingredients", [])
        assert len(ings) == 3, f"Recipe {r['id']} does not have 3 ingredients"
        for iid in ings:
            assert iid in valid_items, f"Unknown ingredient {iid} in recipe {r['id']}"
        sig = tuple(sorted(ings))
        assert sig not in sigs, f"Duplicate recipe signature {sig} in {r['id']}"
        sigs.add(sig)

    # Dynamic matrix via SimulationEngine
    sim.state["inventory"]["pearl_silver_mini"] = 3
    ok, msg = sim.start_dynamic_fusion(["pearl_silver_mini", "pearl_silver_mini", "pearl_silver_mini"])
    assert ok is True, msg
    assert len(sim.state["fusion_pods"]) == 1


def test_auto_rotate_tanks() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 25
    sim.state["shells"] = 100000
    sim.state["star_pearls"] = 50
    assert sim.unlock_tank("tank02_abyss")[0] is True
    assert sim.state["active_tank"] == "tank02_abyss"
    sim.update_settings({"auto_rotate_min": 1})

    rotated = False
    for _ in range(13):
        ev = sim.tick(5.0)
        if any(e["type"] == "tank_auto_rotated" for e in ev):
            rotated = True
            break
    assert rotated is True
    assert sim.state["active_tank"] == "tank01_reef"


def test_updater_semver_sha256_manifest_diff_and_offline_safe(tmp_path: Path) -> None:
    assert compare_semver(read_local_version(BASE_DIR), "3.1.0") >= 0
    assert compare_semver("0.1.0", "0.2.0") == -1
    assert compare_semver("3.1.0", "3.1.0") == 0
    assert compare_semver("4.0.0", "3.9.9") == 1

    f = tmp_path / "sample.bin"
    f.write_bytes(b"lumina-test-payload")
    digest = hashlib.sha256(b"lumina-test-payload").hexdigest()
    assert verify_sha256(f, digest) is True
    assert verify_sha256(f, "0" * 64) is False

    local_m = tmp_path / "manifest.json"
    local_m.write_text(
        json.dumps({"assets": [{"id": "a1", "sha256": "aaa"}, {"id": "a2", "sha256": "bbb"}]}),
        encoding="utf-8",
    )
    remote_m = {
        "assets": [
            {"id": "a1", "sha256": "aaa"},
            {"id": "a2", "sha256": "ccc"},
            {"id": "a3", "sha256": "ddd"},
        ]
    }
    diff = diff_content_manifest(local_m, remote_m)
    assert [d["id"] for d in diff] == ["a2", "a3"]


def test_zero_pure_black_across_entire_project() -> None:
    targets: list[Path] = []
    targets.extend((BASE_DIR / "data").rglob("*.json"))
    targets.extend((BASE_DIR / "frontend").glob("*.css"))
    targets.extend((BASE_DIR / "frontend").glob("*.js"))
    targets.extend((BASE_DIR / "frontend").glob("*.html"))

    offenders: list[str] = []
    for p in targets:
        if "#000000" in p.read_text(encoding="utf-8").lower():
            offenders.append(str(p.relative_to(BASE_DIR)))
    assert offenders == [], f"Found pure black #000000 in: {offenders}"
