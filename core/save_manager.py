"""Atomic dual-backup save manager with forward-compatible schema migrations (v1 -> v18)."""

from __future__ import annotations

import copy
import json
import os
import re
import shutil
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable

SCHEMA_VERSION = 18
BACKUP_INTERVAL_SEC = 300.0
BACKUP_RETENTION_DAYS = 30
BACKUP_PAST_SLOT_HOURS = 4
BACKUP_TODAY_SLOT_MINUTES = 5
_BACKUP_STAMP_RE = re.compile(r"^save_backup_(\d{8})_(\d{6})\.json$")
BENTHIC_SLOTS_DEFAULT = 3
BENTHIC_SLOTS_MAX = 6
PELAGIC_SHOW_SLOTS_DEFAULT = 1
PELAGIC_SHOW_SLOTS_MAX = 2
ALLOWED_TARGET_FPS = (60, 30, 24)
QUALITY_TIERS: tuple[str, ...] = ("normal", "jade", "azure", "astral", "prism")
DEPRECATED_SETTING_KEYS: tuple[str, ...] = (
    "auto_sell_non_shiny",
    "auto_sell_normal_on_buy",
    "auto_sell_shiny_on_buy",
)
LEGACY_TALENT_SPECS: dict[str, tuple[int, int]] = {
    "tal_offline_eff": (10, 10),
    "tal_global_speed": (12, 12),
    "tal_shiny_luck": (15, 15),
    "tal_fusion_speed": (12, 12),
    "tal_enter_crit": (18, 18),
    "tal_pearl_yield": (14, 14),
}
_VALID_V17_TALENT_IDS = frozenset({
    "core_lumina",
    "n1_breeze_key", "n2_combo_flow", "n3_scroll_wave", "n4_enter_bloom",
    "n5_fever_extend", "n6_starlight_trail", "n7_keystone_duet",
    "e1_shell_tide", "e2_pearl_luster", "e3_merchant_favor", "e4_offline_harbor",
    "e5_feed_digest", "e6_crown_glory", "e7_keystone_harvest",
    "s1_prism_sense", "s2_star_blessing", "s3_pity_warmth", "s4_fusion_swift",
    "s5_upgrade_grace", "s6_pity_surge", "s7_keystone_creator",
    "w1_pet_haste", "w2_pet_bond", "w3_decor_aura", "w4_auto_scout",
    "w5_reserve_harmony", "w6_keystone_fleet",
})


def calc_talent_points_for_level(level: int) -> int:
    """Compute cumulative Star Chart points granted for an aquarist level."""
    lv = max(1, int(level or 1))
    return lv + (lv // 10) * 2


def normalize_target_fps(raw: Any) -> int:
    """Normalize target FPS setting strictly to one of 60 / 30 / 24."""
    try:
        val = int(round(float(raw)))
    except (TypeError, ValueError):
        return 60
    if val in ALLOWED_TARGET_FPS:
        return val
    if val <= 27:
        return 24
    if val <= 45:
        return 30
    return 60


def _ordered_qualities(items: set[str]) -> list[str]:
    return [q for q in QUALITY_TIERS if q in items]


def _ensure_fish_profile(fish: dict[str, Any], default_ts: float) -> dict[str, Any]:
    """Backfill raising-profile & v5.1 quality fields on any fish record with zero data loss."""
    f = dict(fish)
    raw_adopted = f.get("adopted_at")
    if not isinstance(raw_adopted, (int, float)) or float(raw_adopted) <= 0:
        f["adopted_at"] = float(default_ts)
    else:
        f["adopted_at"] = float(raw_adopted)

    raw_nick = f.get("nickname")
    f["nickname"] = str(raw_nick).strip()[:16] if isinstance(raw_nick, str) else ""

    raw_cd = f.get("feeding_cd_until")
    f["feeding_cd_until"] = float(raw_cd) if isinstance(raw_cd, (int, float)) else 0.0

    food_eaten = int(f.get("food_eaten", 0) or 0)
    drops_prod = int(f.get("drops_produced", 0) or 0)

    f["growth_exp"] = int(f["growth_exp"]) if isinstance(f.get("growth_exp"), (int, float)) else food_eaten
    f["total_feeds"] = int(f["total_feeds"]) if isinstance(f.get("total_feeds"), (int, float)) else food_eaten
    f["total_drops"] = int(f["total_drops"]) if isinstance(f.get("total_drops"), (int, float)) else drops_prod
    f["total_value_shells"] = int(f.get("total_value_shells", 0) or 0)
    f["total_value_pearls"] = int(f.get("total_value_pearls", 0) or 0)
    raw_var = str(f.get("variant") or "normal")
    f["variant"] = raw_var if raw_var in ("normal", "shiny", "crystal") else "normal"

    stage = int(f.get("stage", 0) or 0)
    raw_q = f.get("quality")
    raw_hq = f.get("hidden_quality")
    if "quality_revealed" in f:
        revealed = bool(f.get("quality_revealed"))
    else:
        revealed = stage >= 1

    if revealed:
        f["quality_revealed"] = True
        f["quality"] = raw_q if raw_q in QUALITY_TIERS else "normal"
        f["hidden_quality"] = None
    else:
        f["quality_revealed"] = False
        f["quality"] = raw_q if raw_q in QUALITY_TIERS else None
        f["hidden_quality"] = raw_hq if raw_hq in QUALITY_TIERS else None

    f["star_level"] = max(0, min(5, int(f.get("star_level", 0) or 0)))
    f["upgrade_pity"] = max(0, min(100, int(f.get("upgrade_pity", 0) or 0)))
    return f


def _migrate_single_fish_v16_to_v17(fish: dict[str, Any], default_ts: float) -> dict[str, Any]:
    """Generously uplift a single v16 fish record into v17 5-tier blind-raise quality."""
    f = dict(fish)
    stage = int(f.get("stage", 0) or 0)
    raw_var = str(f.get("variant") or "normal")
    was_shiny = bool(f.get("is_shiny")) or raw_var == "shiny"
    was_crystal = bool(f.get("is_crystal")) or raw_var == "crystal"

    if was_shiny and was_crystal:
        mapped_q = "prism"
    elif was_crystal:
        mapped_q = "astral"
    elif was_shiny:
        mapped_q = "azure"
    elif stage >= 3:
        mapped_q = "jade"
    else:
        mapped_q = "normal"

    if stage >= 1:
        f["quality_revealed"] = True
        f["quality"] = mapped_q
        f["hidden_quality"] = None
    else:
        f["quality_revealed"] = False
        f["quality"] = None
        f["hidden_quality"] = mapped_q if (was_shiny or was_crystal) else None

    f["star_level"] = max(0, min(5, int(f.get("star_level", 0) or 0)))
    f["upgrade_pity"] = max(0, min(100, int(f.get("upgrade_pity", 0) or 0)))
    return _ensure_fish_profile(f, default_ts)


def _migrate_v0_to_v1(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 1
    migrated.setdefault("level", 1)
    migrated.setdefault("exp", 0)
    migrated.setdefault("shells", 150)
    migrated.setdefault("star_pearls", 0)
    migrated.setdefault("abyssal_essence", 0)
    migrated.setdefault("water_quality", 100.0)
    migrated.setdefault("algae_level", 0.0)
    migrated.setdefault("active_tank", "tank01_reef")
    migrated.setdefault("inventory", {})
    migrated.setdefault("owned_pets", [])
    migrated.setdefault("equipped_pets", [])
    migrated.setdefault("owned_decor", ["dec_sand_dune", "dec_coral_staghorn", "dec_kelp_cluster"])
    migrated.setdefault("equipped_decor", ["dec_sand_dune", "dec_coral_staghorn", "dec_kelp_cluster"])
    migrated.setdefault("daily_orders", {"date": "", "orders": []})
    migrated.setdefault("stats", {"total_keys": 0, "total_clicks": 0, "best_combo": 0, "fever_count": 0})
    migrated.setdefault("last_saved_at", time.time())
    return migrated


def _migrate_v1_to_v2(data: dict[str, Any]) -> dict[str, Any]:
    """Wrap v0.1 single-tank fields into multi-tank tanks['tank01_reef'] with zero data loss."""
    migrated = dict(data)
    migrated["schema_version"] = 2
    active = str(migrated.get("active_tank", "tank01_reef") or "tank01_reef")
    migrated["active_tank"] = active
    unlocked = list(migrated.get("unlocked_tanks") or ["tank01_reef"])
    if active not in unlocked:
        unlocked.append(active)
    migrated["unlocked_tanks"] = unlocked

    tanks = dict(migrated.get("tanks") or {})
    if "tank01_reef" not in tanks:
        tanks["tank01_reef"] = {
            "fish": list(migrated.get("fish") or []),
            "equipped_pets": list(migrated.get("equipped_pets") or []),
            "equipped_decor": list(
                migrated.get("equipped_decor") or ["dec_sand_dune", "dec_coral_staghorn", "dec_kelp_cluster"]
            ),
            "water_quality": float(migrated.get("water_quality", 100.0)),
            "algae_level": float(migrated.get("algae_level", 0.0)),
            "pending_drops": list(migrated.get("pending_drops") or []),
        }
    migrated["tanks"] = tanks
    settings = dict(migrated.get("settings") or {})
    settings["display_fish_limit"] = max(15, min(150, int(settings.get("display_fish_limit", 30))))
    migrated["settings"] = settings
    return migrated


def _migrate_v2_to_v3(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 3
    migrated.setdefault("fusion_pods", [])
    settings = dict(migrated.get("settings") or {})
    settings.setdefault("auto_rotate_min", 0)
    migrated["settings"] = settings
    return migrated


def _migrate_v3_to_v4(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 4
    migrated.setdefault("codex", {})
    migrated.setdefault("species_stars", {})
    settings = dict(migrated.get("settings") or {})
    settings.setdefault("daylight_mode", "auto")
    migrated["settings"] = settings
    return migrated


def _migrate_v4_to_v5(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 5
    migrated.setdefault("talents", {})
    migrated.setdefault("transcendence_level", 0)
    return migrated


def _migrate_v5_to_v6(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 6
    stats = dict(migrated.get("stats") or {})
    stats.setdefault("daily_date", "")
    stats.setdefault("daily_keys", 0)
    stats.setdefault("daily_clicks", 0)
    stats.setdefault("pomodoro_count", 0)
    migrated["stats"] = stats
    return migrated


def _migrate_v6_to_v7(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 7
    settings = dict(migrated.get("settings") or {})
    settings.setdefault("season_mode", "auto")
    migrated["settings"] = settings
    return migrated


def _migrate_v7_to_v8(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 8
    migrated.setdefault("pet_levels", {})
    migrated.setdefault("weekly_orders", {"week": "", "orders": []})
    migrated.setdefault(
        "daily_milestones",
        {"date": "", "combo30": False, "fever": False, "pomodoro": False},
    )
    settings = dict(migrated.get("settings") or {})
    settings.setdefault("startup_enabled", False)
    migrated["settings"] = settings
    return migrated


def _migrate_v8_to_v9(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 9
    migrated.setdefault("codex_milestones_claimed", [])
    settings = dict(migrated.get("settings") or {})
    settings.setdefault("open_ocean_roaming", True)
    settings.setdefault("sound_enabled", False)
    migrated["settings"] = settings
    return migrated


def _migrate_v9_to_v10(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 10
    migrated.setdefault("pet_skill_state", {"lobster_tide_date": "", "sneezy_last_ts": 0.0})
    return migrated


def _migrate_v10_to_v11(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 11
    migrated.setdefault("achievements_claimed", [])
    settings = dict(migrated.get("settings") or {})
    settings.setdefault("desktop_clock", False)
    settings.setdefault("parallax_enabled", True)
    migrated["settings"] = settings
    return migrated


def _migrate_v11_to_v12(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 12
    stats = dict(migrated.get("stats") or {})
    stats.setdefault("daily_history", [])
    migrated["stats"] = stats
    migrated.setdefault("decor_presets", {})
    return migrated


def _migrate_v12_to_v13(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 13
    migrated.setdefault("food_level", 1)
    return migrated


def _migrate_v13_to_v14(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 14
    migrated.setdefault("time_springs", 0)
    return migrated


def _migrate_v14_to_v15(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 15
    migrated.setdefault("tank_expansions", {})
    return migrated


def _migrate_v15_to_v16(data: dict[str, Any]) -> dict[str, Any]:
    migrated = dict(data)
    migrated["schema_version"] = 16
    inv = dict(migrated.get("decor_inventory") or {})
    for did in migrated.get("owned_decor") or []:
        if did and int(inv.get(did, 0) or 0) < 1:
            inv[did] = 1
    migrated["decor_inventory"] = inv
    migrated.setdefault("next_decor_uid", 1)
    tanks = migrated.get("tanks")
    if isinstance(tanks, dict):
        new_tanks: dict[str, Any] = {}
        for tid, bucket in tanks.items():
            if isinstance(bucket, dict):
                b = dict(bucket)
                b.setdefault("placed_decor", [])
                new_tanks[tid] = b
            else:
                new_tanks[tid] = bucket
        migrated["tanks"] = new_tanks
    return migrated


def migrate_v16_to_v17(data: dict[str, Any]) -> dict[str, Any]:
    """Zero-loss deep-copy migration from schema v16 to v17 (v5.1 Lumina Tide Star Chart)."""
    migrated = copy.deepcopy(data)
    now_ts = time.time()
    migrated["schema_version"] = 17

    # 1) Migrate all fish entities across tanks, mirror, and reserve_pool
    migrated_fish_count = 0
    tanks = migrated.get("tanks")
    if isinstance(tanks, dict):
        for tid, bucket in list(tanks.items()):
            if not isinstance(bucket, dict):
                continue
            raw_fish = bucket.get("fish")
            if isinstance(raw_fish, list):
                new_fish = [
                    _migrate_single_fish_v16_to_v17(f, now_ts)
                    for f in raw_fish
                    if isinstance(f, dict)
                ]
                bucket["fish"] = new_fish
                migrated_fish_count += len(new_fish)

    active_tid = str(migrated.get("active_tank") or "tank01_reef")
    if isinstance(tanks, dict) and isinstance(tanks.get(active_tid), dict):
        active_bucket_fish = tanks[active_tid].get("fish")
        if isinstance(active_bucket_fish, list):
            migrated["fish"] = copy.deepcopy(active_bucket_fish)
    elif isinstance(migrated.get("fish"), list):
        migrated["fish"] = [
            _migrate_single_fish_v16_to_v17(f, now_ts)
            for f in migrated["fish"]
            if isinstance(f, dict)
        ]
        migrated_fish_count += len(migrated["fish"])

    raw_reserve = migrated.get("reserve_pool")
    if isinstance(raw_reserve, list):
        migrated["reserve_pool"] = [
            _migrate_single_fish_v16_to_v17(f, now_ts)
            for f in raw_reserve
            if isinstance(f, dict)
        ]
    else:
        migrated["reserve_pool"] = []
    migrated["reserve_pool_cap"] = max(30, int(migrated.get("reserve_pool_cap", 30) or 30))

    # 2) Archive legacy codex & map to codex_v2
    raw_codex = migrated.get("codex") if isinstance(migrated.get("codex"), dict) else {}
    if "_legacy_codex_v16" not in migrated:
        migrated["_legacy_codex_v16"] = copy.deepcopy(raw_codex)
    codex_v2 = migrated.get("codex_v2") if isinstance(migrated.get("codex_v2"), dict) else {}
    for sid, rec in raw_codex.items():
        if not isinstance(rec, dict):
            continue
        existing = codex_v2.get(sid) if isinstance(codex_v2.get(sid), dict) else {}
        seen: set[str] = set(existing.get("seen_qualities") or [])
        crowned: set[str] = set(existing.get("crowned_qualities") or [])
        if rec.get("crown"):
            seen.add("normal")
            crowned.add("normal")
            if rec.get("shiny"):
                seen.add("azure")
                crowned.add("azure")
            if rec.get("crystal"):
                seen.add("astral")
                crowned.add("astral")
            if rec.get("astral"):
                seen.add("jade")
                crowned.add("jade")
        else:
            if rec.get("normal"):
                seen.add("normal")
            if rec.get("shiny"):
                seen.add("azure")
            if rec.get("crystal"):
                seen.add("astral")
            if rec.get("astral"):
                seen.add("jade")
        codex_v2[sid] = {
            "seen_qualities": _ordered_qualities(seen),
            "crowned_qualities": _ordered_qualities(crowned),
            "pity_prism_bonus": max(0.0, float(existing.get("pity_prism_bonus", 0.0) or 0.0)),
        }
    migrated["codex_v2"] = codex_v2

    # 3) Refund 100% of legacy 6 talents & initialize 28-node Star Chart
    old_talents = migrated.get("talents") if isinstance(migrated.get("talents"), dict) else {}
    refunded_essence = 0
    refunded_shells = 0
    refunded_pearls = 0
    legacy_found: dict[str, int] = {}
    new_talents: dict[str, int] = {"core_lumina": 1}

    for tid, raw_rank in old_talents.items():
        try:
            rank = max(0, int(raw_rank or 0))
        except (TypeError, ValueError):
            rank = 0
        if tid in LEGACY_TALENT_SPECS:
            legacy_found[tid] = rank
            base, step = LEGACY_TALENT_SPECS[tid]
            refunded_essence += sum(base + k * step for k in range(rank))
        elif tid in _VALID_V17_TALENT_IDS and tid != "core_lumina":
            new_talents[tid] = rank

    legacy_spent_extra = migrated.get("legacy_talent_spent")
    if isinstance(legacy_spent_extra, dict):
        refunded_shells += max(0, int(legacy_spent_extra.get("shells", 0) or 0))
        refunded_pearls += max(0, int(legacy_spent_extra.get("star_pearls", 0) or 0))
        refunded_essence += max(0, int(legacy_spent_extra.get("abyssal_essence", 0) or 0))

    if legacy_found and "_legacy_talents_v16" not in migrated:
        migrated["_legacy_talents_v16"] = copy.deepcopy(legacy_found)

    migrated["abyssal_essence"] = max(0, int(migrated.get("abyssal_essence", 0) or 0)) + refunded_essence
    migrated["shells"] = max(0, int(migrated.get("shells", 0) or 0)) + refunded_shells
    migrated["star_pearls"] = max(0, int(migrated.get("star_pearls", 0) or 0)) + refunded_pearls
    migrated["talents"] = new_talents

    level = max(1, int(migrated.get("level", 1) or 1))
    spent_v17 = sum(v for k, v in new_talents.items() if k != "core_lumina")
    granted_pts = calc_talent_points_for_level(level)
    migrated["talent_points"] = max(0, granted_pts - spent_v17)

    migrated.setdefault("v51_migration_notice_seen", False)
    migrated.setdefault("v51_welcome_gift_claimed", False)
    migrated["v51_migration_summary"] = {
        "refunded_essence": refunded_essence,
        "refunded_shells": refunded_shells,
        "refunded_pearls": refunded_pearls,
        "granted_talent_points": granted_pts,
        "migrated_fish_count": migrated_fish_count,
        "migrated_codex_count": len(codex_v2),
    }

    # 4) Silently strip deprecated auto-sell setting keys
    settings = dict(migrated.get("settings") or {})
    for dep_key in DEPRECATED_SETTING_KEYS:
        settings.pop(dep_key, None)
    migrated["settings"] = settings
    return migrated


def _normalize_tank_ecology_slots(bucket: dict[str, Any]) -> dict[str, Any]:
    """Ensure a tank bucket carries valid benthic_slots (3..6) and pelagic_show_slots (1..2)."""
    b = dict(bucket)
    try:
        raw_benthic = int(b.get("benthic_slots", BENTHIC_SLOTS_DEFAULT))
    except (TypeError, ValueError):
        raw_benthic = BENTHIC_SLOTS_DEFAULT
    try:
        raw_pelagic = int(b.get("pelagic_show_slots", PELAGIC_SHOW_SLOTS_DEFAULT))
    except (TypeError, ValueError):
        raw_pelagic = PELAGIC_SHOW_SLOTS_DEFAULT
    b["benthic_slots"] = max(BENTHIC_SLOTS_DEFAULT, min(BENTHIC_SLOTS_MAX, raw_benthic))
    b["pelagic_show_slots"] = max(PELAGIC_SHOW_SLOTS_DEFAULT, min(PELAGIC_SHOW_SLOTS_MAX, raw_pelagic))
    return b


def migrate_v17_to_v18(data: dict[str, Any]) -> dict[str, Any]:
    """Zero-loss deep-copy migration from schema v17 to v18 (v5.2 Marine Fauna Ecology Slots)."""
    migrated = copy.deepcopy(data)
    migrated["schema_version"] = 18

    tanks = migrated.get("tanks")
    if isinstance(tanks, dict):
        new_tanks: dict[str, Any] = {}
        for tid, bucket in tanks.items():
            if isinstance(bucket, dict):
                new_tanks[tid] = _normalize_tank_ecology_slots(bucket)
            else:
                new_tanks[tid] = bucket
        migrated["tanks"] = new_tanks
    return migrated


MIGRATIONS: dict[int, Callable[[dict[str, Any]], dict[str, Any]]] = {
    0: _migrate_v0_to_v1,
    1: _migrate_v1_to_v2,
    2: _migrate_v2_to_v3,
    3: _migrate_v3_to_v4,
    4: _migrate_v4_to_v5,
    5: _migrate_v5_to_v6,
    6: _migrate_v6_to_v7,
    7: _migrate_v7_to_v8,
    8: _migrate_v8_to_v9,
    9: _migrate_v9_to_v10,
    10: _migrate_v10_to_v11,
    11: _migrate_v11_to_v12,
    12: _migrate_v12_to_v13,
    13: _migrate_v13_to_v14,
    14: _migrate_v14_to_v15,
    15: _migrate_v15_to_v16,
    16: migrate_v16_to_v17,
    17: migrate_v17_to_v18,
}


def migrate_save(data: dict[str, Any]) -> dict[str, Any]:
    payload = copy.deepcopy(data)
    version = int(payload.get("schema_version", 0) or 0)
    while version < SCHEMA_VERSION:
        fn = MIGRATIONS.get(version)
        if fn is None:
            payload["schema_version"] = SCHEMA_VERSION
            break
        payload = fn(payload)
        version = int(payload.get("schema_version", version + 1))

    # Backfill raising-profile & quality fields across mirror, tanks, and reserve_pool
    now_ts = time.time()
    if isinstance(payload.get("fish"), list):
        payload["fish"] = [
            _ensure_fish_profile(f, now_ts) for f in payload["fish"] if isinstance(f, dict)
        ]
    tanks = payload.get("tanks")
    if isinstance(tanks, dict):
        new_tanks: dict[str, Any] = {}
        for tid, bucket in tanks.items():
            if not isinstance(bucket, dict):
                new_tanks[tid] = bucket
                continue
            b = _normalize_tank_ecology_slots(bucket)
            if isinstance(b.get("fish"), list):
                b["fish"] = [
                    _ensure_fish_profile(f, now_ts) for f in b["fish"] if isinstance(f, dict)
                ]
            new_tanks[tid] = b
        payload["tanks"] = new_tanks
    if isinstance(payload.get("reserve_pool"), list):
        payload["reserve_pool"] = [
            _ensure_fish_profile(f, now_ts) for f in payload["reserve_pool"] if isinstance(f, dict)
        ]
    else:
        payload["reserve_pool"] = []
    payload["reserve_pool_cap"] = max(30, int(payload.get("reserve_pool_cap", 30) or 30))
    payload.setdefault("codex_v2", {})
    payload.setdefault("talent_points", calc_talent_points_for_level(int(payload.get("level", 1) or 1)))
    talents = dict(payload.get("talents") or {})
    talents["core_lumina"] = max(1, int(talents.get("core_lumina", 1) or 1))
    payload["talents"] = talents
    payload.setdefault("v51_migration_notice_seen", True)
    payload.setdefault("v51_welcome_gift_claimed", True)

    settings = dict(payload.get("settings") or {})
    for dep_key in DEPRECATED_SETTING_KEYS:
        settings.pop(dep_key, None)
    try:
        limit_val = int(round(float(settings.get("display_fish_limit", 30))))
    except (TypeError, ValueError):
        limit_val = 30
    settings["display_fish_limit"] = max(15, min(150, limit_val))
    settings["target_fps"] = normalize_target_fps(settings.get("target_fps", 60))
    settings["low_power_mode"] = bool(settings.get("low_power_mode", False))
    settings["typing_fx_enabled"] = bool(settings.get("typing_fx_enabled", True))
    settings["combo_hud_enabled"] = bool(settings.get("combo_hud_enabled", True))
    payload["settings"] = settings
    return payload


class SaveManager:
    """Thread-safe atomic writer with downgrade shield, monotonic codex & rolling backups."""

    def __init__(self, save_path: Path, backup_dir: Path | None = None) -> None:
        self.save_path = Path(save_path)
        self.tmp_path = self.save_path.with_suffix(".tmp")
        self.bak_path = self.save_path.with_suffix(".bak")
        self.backup_dir = Path(backup_dir) if backup_dir is not None else None
        self._lock = threading.Lock()
        self._newer_schema_detected: int = 0

    def _resolve_backup_dir(self, override: Path | None = None) -> Path:
        if override is not None:
            return Path(override)
        if self.backup_dir is not None:
            return self.backup_dir
        env_dir = os.environ.get("LUMINA_BACKUP_DIR")
        if env_dir:
            return Path(env_dir)
        return Path(os.environ.get("APPDATA") or Path.home()) / "LuminaWallpaperTank" / "backups"

    def _read_and_validate(self, path: Path) -> dict[str, Any] | None:
        if not path.is_file():
            return None
        try:
            with path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def _write_permanent_snapshot(self, source_path: Path, prefix: str) -> Path | None:
        """Copy save to a permanent snapshot outside the 5-file rolling rotation."""
        try:
            target_dir = self._resolve_backup_dir()
            target_dir.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y%m%d_%H%M%S")
            dest = target_dir / f"{prefix}_{stamp}.json"
            seq = 1
            while dest.exists():
                dest = target_dir / f"{prefix}_{stamp}_{seq}.json"
                seq += 1
            shutil.copy2(source_path, dest)
            return dest
        except Exception:
            return None

    def _snapshot_pre_v17(self, source_path: Path) -> Path | None:
        """Copy raw pre-v17 save to a permanent snapshot outside the 5-file rolling rotation."""
        return self._write_permanent_snapshot(source_path, "save_pre_v17_snapshot")

    def _snapshot_pre_v18(self, source_path: Path) -> Path | None:
        """Copy raw pre-v18 save to a permanent snapshot outside the 5-file rolling rotation."""
        return self._write_permanent_snapshot(source_path, "save_pre_v18_snapshot")

    @staticmethod
    def _union_codex_v2(base_codex: dict[str, Any], incoming_codex: dict[str, Any]) -> dict[str, Any]:
        """Monotonically union codex_v2 entries so discoveries/crowns never regress."""
        merged: dict[str, Any] = {}
        keys = set(base_codex.keys()) | set(incoming_codex.keys())
        for sid in keys:
            a = base_codex.get(sid) if isinstance(base_codex.get(sid), dict) else {}
            b = incoming_codex.get(sid) if isinstance(incoming_codex.get(sid), dict) else {}
            seen = set(a.get("seen_qualities") or []) | set(b.get("seen_qualities") or [])
            crowned = set(a.get("crowned_qualities") or []) | set(b.get("crowned_qualities") or [])
            pity = max(
                float(a.get("pity_prism_bonus", 0.0) or 0.0),
                float(b.get("pity_prism_bonus", 0.0) or 0.0),
            )
            merged[sid] = {
                "seen_qualities": _ordered_qualities(seen),
                "crowned_qualities": _ordered_qualities(crowned),
                "pity_prism_bonus": max(0.0, pity),
            }
        return merged

    def _safe_load_migrate(self, raw: dict[str, Any], source_path: Path) -> dict[str, Any] | None:
        raw_ver = int(raw.get("schema_version", 0) or 0)
        if raw_ver > SCHEMA_VERSION:
            self._newer_schema_detected = max(self._newer_schema_detected, raw_ver)
            self._write_permanent_snapshot(source_path, "save_newer_schema_snapshot")
            return copy.deepcopy(raw)
        if raw_ver < 17:
            self._snapshot_pre_v17(source_path)
        if raw_ver < 18:
            self._snapshot_pre_v18(source_path)
        try:
            migrated = migrate_save(copy.deepcopy(raw))
            if not isinstance(migrated, dict) or int(migrated.get("schema_version", 0) or 0) != SCHEMA_VERSION:
                return None
            # Verify round-trip JSON serializability before returning
            json.dumps(migrated, ensure_ascii=False)
            return migrated
        except Exception:
            return None

    def load(self) -> tuple[dict[str, Any] | None, str]:
        with self._lock:
            primary = self._read_and_validate(self.save_path)
            if primary is not None:
                migrated = self._safe_load_migrate(primary, self.save_path)
                if migrated is not None:
                    return migrated, "save.json"
                return None, "migration_failed"
            backup = self._read_and_validate(self.bak_path)
            if backup is not None:
                migrated = self._safe_load_migrate(backup, self.bak_path)
                if migrated is not None:
                    return migrated, "save.bak"
                return None, "migration_failed"
            return None, "new"

    def save(self, state: dict[str, Any]) -> bool:
        if not isinstance(state, dict):
            return False
        payload = dict(state)
        payload["schema_version"] = SCHEMA_VERSION
        payload["last_saved_at"] = time.time()

        with self._lock:
            try:
                if self._newer_schema_detected > SCHEMA_VERSION:
                    return False
                existing = self._read_and_validate(self.save_path)
                if existing is not None:
                    existing_ver = int(existing.get("schema_version", 0) or 0)
                    if existing_ver > SCHEMA_VERSION:
                        self._newer_schema_detected = max(self._newer_schema_detected, existing_ver)
                        self._write_permanent_snapshot(self.save_path, "save_newer_schema_snapshot")
                        return False
                    if existing_ver == SCHEMA_VERSION:
                        # Monotonic codex_v2 union & reserve_pool_cap preservation
                        ex_cx = existing.get("codex_v2")
                        in_cx = payload.get("codex_v2")
                        if isinstance(ex_cx, dict) and ex_cx:
                            merged_cx = self._union_codex_v2(
                                ex_cx,
                                in_cx if isinstance(in_cx, dict) else {},
                            )
                            payload["codex_v2"] = merged_cx
                            state["codex_v2"] = copy.deepcopy(merged_cx)
                        ex_cap = max(30, int(existing.get("reserve_pool_cap", 30) or 30))
                        in_cap = max(30, int(payload.get("reserve_pool_cap", 30) or 30))
                        if ex_cap > in_cap:
                            payload["reserve_pool_cap"] = ex_cap
                            state["reserve_pool_cap"] = ex_cap
                        # Safety snapshot if reserve_pool unexpectedly empties from >= 2 fish to 0
                        ex_pool = existing.get("reserve_pool") or []
                        in_pool = payload.get("reserve_pool") or []
                        if isinstance(ex_pool, list) and isinstance(in_pool, list) and len(ex_pool) >= 2 and len(in_pool) == 0:
                            self._write_permanent_snapshot(self.save_path, "save_reserve_guard")

                self.save_path.parent.mkdir(parents=True, exist_ok=True)
                with self.tmp_path.open("w", encoding="utf-8") as fh:
                    json.dump(payload, fh, ensure_ascii=False, indent=2)
                    fh.flush()
                    os.fsync(fh.fileno())
                if self._read_and_validate(self.tmp_path) is None:
                    if self.tmp_path.exists():
                        self.tmp_path.unlink()
                    return False
                if existing is not None:
                    shutil.copy2(self.save_path, self.bak_path)
                os.replace(self.tmp_path, self.save_path)
                return True
            except Exception:
                try:
                    if self.tmp_path.exists():
                        self.tmp_path.unlink()
                except Exception:
                    pass
                return False

    def prune_tiered_backups(
        self,
        backup_dir: Path | None = None,
        now_dt: datetime | None = None,
        retention_days: int = BACKUP_RETENTION_DAYS,
        past_slot_hours: int = BACKUP_PAST_SLOT_HOURS,
        today_slot_minutes: int = BACKUP_TODAY_SLOT_MINUTES,
    ) -> dict[str, int]:
        """Apply tiered GFS backup retention to save_backup_YYYYMMDD_HHMMSS.json ONLY.

        - Today (age_days <= 0): keep latest 1 file per 5-minute slot.
        - Past 1..30 days: keep latest 1 file per 4-hour slot (6 snapshots/day max).
        - Older than 30 days: delete.
        - Never touches save_backup.json or permanent migration/guard snapshots.
        """
        target_dir = self._resolve_backup_dir(backup_dir)
        if not target_dir.is_dir():
            return {"kept": 0, "deleted": 0}
        ref_dt = now_dt if now_dt is not None else datetime.now()
        today = ref_dt.date()
        keep_days = max(1, int(retention_days))
        slot_hours = max(1, int(past_slot_hours))
        slot_mins = max(1, int(today_slot_minutes))

        today_buckets: dict[tuple[Any, int], tuple[datetime, Path]] = {}
        past_buckets: dict[tuple[Any, int], tuple[datetime, Path]] = {}
        to_delete: list[Path] = []
        kept = 0

        for path in target_dir.glob("save_backup_*.json"):
            m = _BACKUP_STAMP_RE.match(path.name)
            if m:
                try:
                    fdt = datetime.strptime(m.group(1) + m.group(2), "%Y%m%d%H%M%S")
                except ValueError:
                    continue
            else:
                continue
            age_days = (today - fdt.date()).days
            if age_days > keep_days:
                to_delete.append(path)
                continue
            if age_days <= 0:
                bucket_key = (fdt.date(), (fdt.hour * 60 + fdt.minute) // slot_mins)
                prev = today_buckets.get(bucket_key)
                if prev is None or (fdt, path.name) >= (prev[0], prev[1].name):
                    if prev is not None:
                        to_delete.append(prev[1])
                    today_buckets[bucket_key] = (fdt, path)
                else:
                    to_delete.append(path)
            else:
                bucket_key = (fdt.date(), fdt.hour // slot_hours)
                prev = past_buckets.get(bucket_key)
                if prev is None or (fdt, path.name) >= (prev[0], prev[1].name):
                    if prev is not None:
                        to_delete.append(prev[1])
                    past_buckets[bucket_key] = (fdt, path)
                else:
                    to_delete.append(path)

        deleted = 0
        for stale in to_delete:
            try:
                stale.unlink()
                deleted += 1
            except OSError:
                pass
        kept = len(today_buckets) + len(past_buckets)
        return {"kept": kept, "deleted": deleted}

    def backup_to_appdata(
        self,
        state: dict[str, Any],
        backup_dir: Path | None = None,
        max_keep: int | None = None,
        now_dt: datetime | None = None,
    ) -> tuple[bool, Path | None]:
        """Write a compact backup snapshot to %APPDATA% with tiered retention.

        Never touches permanent migration/guard snapshots. When max_keep is explicitly
        passed (legacy callers/tests), rolls strictly by max_keep count; otherwise uses
        tiered GFS retention (5-min today, 6x4h/day for past 30 days, delete >30 days).
        """
        if not isinstance(state, dict):
            return False, None
        target_dir = self._resolve_backup_dir(backup_dir)
        dt = now_dt if now_dt is not None else datetime.now()
        payload = dict(state)
        payload["schema_version"] = SCHEMA_VERSION
        payload["last_saved_at"] = time.time()
        stamp = dt.strftime("%Y%m%d_%H%M%S")
        dest = target_dir / f"save_backup_{stamp}.json"
        latest = target_dir / "save_backup.json"
        with self._lock:
            try:
                target_dir.mkdir(parents=True, exist_ok=True)
                raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
                tmp = target_dir / f".backup_{os.getpid()}_{threading.get_ident()}.tmp"
                tmp.write_text(raw, encoding="utf-8")
                if self._read_and_validate(tmp) is None:
                    tmp.unlink(missing_ok=True)
                    return False, None
                os.replace(tmp, latest)
                shutil.copy2(latest, dest)
                if max_keep is not None:
                    # Rotate strictly save_backup_*.json; never delete permanent snapshots
                    rolling = sorted(
                        target_dir.glob("save_backup_*.json"),
                        key=lambda p: p.stat().st_mtime,
                        reverse=True,
                    )
                    for stale in rolling[max(1, int(max_keep)):]:
                        try:
                            stale.unlink()
                        except OSError:
                            pass
                else:
                    self.prune_tiered_backups(target_dir, now_dt=dt)
                return True, dest
            except Exception:
                return False, None

    def reset(self) -> None:
        with self._lock:
            for p in (self.save_path, self.bak_path, self.tmp_path):
                try:
                    if p.exists():
                        p.unlink()
                except Exception:
                    pass
