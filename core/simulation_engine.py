"""Data-driven multi-tank aquarium simulation engine (v3.1 full integration).

Supports:
- Dual-track passive + active cooldowns across ALL unlocked tanks (headless background sim)
- All 42 special pets across 6 archetypes with Lv.1-20 upgrades & pet synergies
- All 6 Abyssal Essence global talents & Lv.150+ infinite transcendence
- Shiny & Crystal variants, species star bonuses, tank synergy bonuses, decor set synergies
- Curated 15-recipe + Dynamic 3-item Treasure Fusion Lab
- Daily orders (+ bonus slot), Weekly Epic Orders, and Daily Companion Milestones
- Auto-rotate unlocked tanks & offline settlement summary (up to 48h w/ Time Lobster)
- Low-pressure random events (mischievous_octopus & pirate_crab)
"""

from __future__ import annotations

import json
import random
import time
from pathlib import Path
from typing import Any

from core.achievement_manager import AchievementManager
from core.economy_manager import EconomyManager
from core.event_engine import EventEngine
from core.fusion_engine import FusionEngine
from core.input_engine import InputProcessor
from core.progression_manager import ProgressionManager
from core.save_manager import (
    BENTHIC_SLOTS_DEFAULT,
    BENTHIC_SLOTS_MAX,
    DEPRECATED_SETTING_KEYS,
    PELAGIC_SHOW_SLOTS_DEFAULT,
    PELAGIC_SHOW_SLOTS_MAX,
    QUALITY_TIERS,
    SCHEMA_VERSION,
    _ensure_fish_profile,
    calc_talent_points_for_level,
    normalize_target_fps,
)
from core.talent_manager import TalentManager
from core.updater import read_local_version

OFFLINE_MAX_SEC = 24 * 3600
OFFLINE_MAX_SEC_EXT = 48 * 3600
OFFLINE_EFFICIENCY = 0.70
HUNGER_IDLE_SEC = 1800.0
PET_MAX_LEVEL = 20
FOOD_MAX_LEVEL = 10
TANK_MAX_FISH_BONUS = 5
TANK_MAX_PET_BONUS = 2

QUALITY_NAMES: dict[str, str] = {
    "normal": "常鱗",
    "jade": "碧輝",
    "azure": "琉璃",
    "astral": "星輝",
    "prism": "虹霓",
}
QUALITY_BASE_WEIGHTS: dict[str, float] = {
    "normal": 55.0,
    "jade": 26.0,
    "azure": 12.0,
    "astral": 5.5,
    "prism": 1.5,
}
QUALITY_VALUE_MULT: dict[str, float] = {
    "normal": 1.0,
    "jade": 1.25,
    "azure": 1.60,
    "astral": 2.20,
    "prism": 3.20,
}
QUALITY_CROWN_MULT: dict[str, float] = {
    "normal": 2.0,
    "jade": 2.5,
    "azure": 3.2,
    "astral": 4.0,
    "prism": 5.0,
}
FUSION_ONLY_PAVILIONS = frozenset({
    "zodiac",
    "shengxiao",
    "solar_terms",
    "tarot",
    "crystal_matrix",
    "botanical",
    "steampunk",
    "patisserie",
    "art_gallery",
    "mythology",
    "biolum",
    "seasonal",
    "evolution_branch",
    "ocean_kingdom",
    "celestial",
})
UPGRADE_STAR_RATES: tuple[float, ...] = (0.80, 0.60, 0.40, 0.25, 0.25)
UPGRADE_QUALITY_RATES: tuple[float, ...] = (0.80, 0.60, 0.40, 0.25)
RESERVE_POOL_TIERS: tuple[tuple[int, int], ...] = (
    (30, 0),
    (50, 15000),
    (100, 60000),
    (200, 250000),
    (500, 1200000),
)
_FIXED_RULE_PETS = frozenset({
    "pet_otter_trader",
    "pet_octo_post",
    "pet_tanuki_shell",
    "pet_frog_lotus",
    "pet_narwhal_lance",
    "pet_puffin_scout",
    "pet_penguin_punch",
    "pet_elephant_astral",
    "pet_lobster_time",
})
PLACEABLE_DECOR_LAYERS = frozenset({"midground", "foreground"})
MAX_PLACED_DECOR_PER_TANK = 40
_MID_DECOR_X_NORMS = (0.16, 0.50, 0.84)
_FG_DECOR_X_NORMS = (0.09, 0.31, 0.69, 0.91, 0.23)

# (species_count, star_pearls, abyssal_essence, exp_reward)
CODEX_MILESTONES: tuple[tuple[int, int, int, int], ...] = (
    (10, 2, 10, 150),
    (25, 4, 20, 320),
    (50, 8, 35, 650),
    (100, 15, 60, 1400),
    (250, 25, 100, 3000),
    (500, 40, 160, 6000),
    (1000, 70, 260, 12000),
    (1500, 120, 400, 25000),
    (2500, 180, 600, 45000),
    (3500, 300, 1000, 80000),
)


def _load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


class SimulationEngine:
    """Authoritative simulation engine backed strictly by data/*.json registries."""

    def __init__(self, base_dir: Path, saved_state: dict[str, Any] | None = None) -> None:
        self.base_dir = Path(base_dir)
        self.data_dir = self.base_dir / "data"
        self.app_version = read_local_version(self.base_dir)

        self.fish_by_id: dict[str, dict[str, Any]] = {}
        self.fish_list: list[dict[str, Any]] = []
        loaded_pack_paths: set[Path] = set()
        catalog = _load_json(self.data_dir / "fish_catalog.json")
        for pack_rel in catalog.get("packs", []):
            pack_path = (self.base_dir / pack_rel).resolve()
            if pack_path.is_file():
                loaded_pack_paths.add(pack_path)
                pack = _load_json(pack_path)
                for item in pack.get("fish", []):
                    if item["id"] not in self.fish_by_id:
                        self.fish_by_id[item["id"]] = item
                        self.fish_list.append(item)
        # v1.0+ auto-discover any additional DLC/MOD fish packs in data/fish_packs/*.json
        packs_dir = self.data_dir / "fish_packs"
        if packs_dir.is_dir():
            for extra in sorted(packs_dir.glob("*.json")):
                res = extra.resolve()
                if res in loaded_pack_paths:
                    continue
                pack = _load_json(res)
                for item in pack.get("fish", []):
                    if item.get("id") and item["id"] not in self.fish_by_id:
                        self.fish_by_id[item["id"]] = item
                        self.fish_list.append(item)

        self.pets_list: list[dict[str, Any]] = _load_json(self.data_dir / "pets_catalog.json").get("pets", [])
        self.pets_by_id: dict[str, dict[str, Any]] = {p["id"]: p for p in self.pets_list}

        self.decor_list: list[dict[str, Any]] = _load_json(self.data_dir / "decor_catalog.json").get("decor", [])
        self.decor_by_id: dict[str, dict[str, Any]] = {d["id"]: d for d in self.decor_list}

        self.tanks_list: list[dict[str, Any]] = _load_json(self.data_dir / "tanks_catalog.json").get("tanks", [])
        self.tanks_by_id: dict[str, dict[str, Any]] = {t["id"]: t for t in self.tanks_list}

        self.progression = ProgressionManager(self.data_dir / "levels_catalog.json")
        self.economy = EconomyManager(self.fish_by_id)
        self.input_proc = InputProcessor()
        self.rng = random.Random()
        self.events = EventEngine(self.rng)
        self.fusion = FusionEngine(self.data_dir / "fusion_recipes.json", self.rng)
        self.talents = TalentManager(self.data_dir / "talents_catalog.json")
        self.achievements = AchievementManager(self.data_dir / "achievements_catalog.json")

        self.next_drop_id = 1
        self.last_offline_summary: dict[str, Any] | None = None
        self._oyster_cd = 14400.0
        self._magnet_cd = 35.0
        self._feeder_cd = 45.0
        self._sakura_petal_cd = 20.0
        self._focus_sec = 0.0
        self._sneezy_keys = 0
        self._auto_rotate_elapsed = 0.0

        self.state: dict[str, Any] = self._hydrate(saved_state)
        max_drop_num = 0
        for bucket in (self.state.get("tanks") or {}).values():
            for d in (bucket.get("pending_drops") or []):
                did = str(d.get("drop_id") or "")
                if did.startswith("d_"):
                    try:
                        max_drop_num = max(max_drop_num, int(did[2:]))
                    except ValueError:
                        pass
        self.next_drop_id = max_drop_num + 1
        self._drop_items_by_tier: dict[int, list[str]] = {}
        for _f in self.fish_list:
            _d = _f.get("drop") or {}
            _iid = str(_d.get("item_id") or "")
            if _iid and _f.get("pavilion") not in FUSION_ONLY_PAVILIONS:
                _t = max(1, min(6, int(_f.get("tier", 1) or 1)))
                bucket_ids = self._drop_items_by_tier.setdefault(_t, [])
                if _iid not in bucket_ids:
                    bucket_ids.append(_iid)
        self._sync_active_mirrors()
        self._ensure_daily_rollover()
        self.economy.ensure_daily_orders(self.state, extra_slots=self._daily_order_extra_slots())
        self.economy.ensure_weekly_orders(self.state)

        if saved_state is not None:
            self._apply_offline_settlement(saved_state.get("last_saved_at"))

    def _new_tank_bucket(self, tank_id: str, include_starters: bool = False) -> dict[str, Any]:
        default_eq_decor = (
            [d["id"] for d in self.decor_list if d.get("default_equipped")]
            if tank_id == "tank01_reef"
            else ["dec_abyss_sand"]
        )
        fish_entities: list[dict[str, Any]] = []
        if include_starters:
            now_ts = time.time()
            for idx, sid in enumerate(["t1_guppy_sun", "t1_guppy_sakura"], start=1):
                spec = self.fish_by_id.get(sid) or self.fish_list[0]
                fish_entities.append(
                    _ensure_fish_profile(
                        {
                            "uid": f"f_{idx}",
                            "species_id": spec["id"],
                            "stage": 0,
                            "food_eaten": 0,
                            "drops_produced": 0,
                            "cooldown_remain": float(spec["drop"]["base_cooldown_sec"]),
                            "idle_hunger_sec": 0.0,
                            "hungry": False,
                            "x_norm": 0.34 if idx == 1 else 0.66,
                            "y_norm": 0.42 if idx == 1 else 0.52,
                        },
                        now_ts,
                    )
                )
        return {
            "fish": fish_entities,
            "equipped_pets": [],
            "equipped_decor": default_eq_decor,
            "placed_decor": [],
            "benthic_slots": BENTHIC_SLOTS_DEFAULT,
            "pelagic_show_slots": PELAGIC_SHOW_SLOTS_DEFAULT,
            "water_quality": 100.0,
            "algae_level": 0.0,
            "pending_drops": [],
        }

    def _default_state(self) -> dict[str, Any]:
        default_owned_decor = [d["id"] for d in self.decor_list if d.get("default_owned")]
        bucket = self._new_tank_bucket("tank01_reef", include_starters=True)
        return {
            "schema_version": SCHEMA_VERSION,
            "level": 1,
            "exp": 0,
            "shells": 150,
            "star_pearls": 0,
            "abyssal_essence": 0,
            "food_level": 1,
            "time_springs": 0,
            "tank_expansions": {},
            "active_tank": "tank01_reef",
            "unlocked_tanks": ["tank01_reef"],
            "tanks": {"tank01_reef": bucket},
            "next_fish_uid": 3,
            "next_decor_uid": 1,
            "inventory": {},
            "owned_pets": [],
            "pet_levels": {},
            "owned_decor": default_owned_decor,
            "decor_inventory": {did: 1 for did in default_owned_decor},
            "decor_presets": {},
            "daily_orders": {"date": "", "orders": []},
            "weekly_orders": {"week": "", "orders": []},
            "daily_milestones": {"date": "", "combo30": False, "fever": False, "pomodoro": False},
            "fusion_pods": [],
            "codex": {},
            "codex_v2": {},
            "_legacy_codex_v16": {},
            "codex_milestones_claimed": [],
            "achievements_claimed": [],
            "pet_skill_state": {"lobster_tide_date": "", "sneezy_last_ts": 0.0},
            "species_stars": {},
            "talents": {"core_lumina": 1},
            "talent_points": calc_talent_points_for_level(1),
            "reserve_pool": [],
            "reserve_pool_cap": 30,
            "v51_migration_notice_seen": True,
            "v51_welcome_gift_claimed": True,
            "v51_migration_summary": {},
            "transcendence_level": 0,
            "stats": {
                "total_keys": 0,
                "total_clicks": 0,
                "best_combo": 0,
                "fever_count": 0,
                "fusion_count": 0,
                "evolve_count": 0,
                "daily_date": "",
                "daily_keys": 0,
                "daily_clicks": 0,
                "pomodoro_count": 0,
                "daily_history": [],
            },
            "settings": {
                "display_fish_limit": 30,
                "auto_rotate_min": 0,
                "daylight_mode": "auto",
                "season_mode": "auto",
                "startup_enabled": False,
                "open_ocean_roaming": True,
                "sound_enabled": False,
                "desktop_clock": False,
                "parallax_enabled": True,
                "target_fps": 60,
                "low_power_mode": False,
                "typing_fx_enabled": True,
                "combo_hud_enabled": True,
            },
            "last_saved_at": time.time(),
            # Mirror fields kept synchronized for active tank compatibility
            "fish": bucket["fish"],
            "equipped_pets": bucket["equipped_pets"],
            "equipped_decor": bucket["equipped_decor"],
            "placed_decor": bucket["placed_decor"],
            "water_quality": bucket["water_quality"],
            "algae_level": bucket["algae_level"],
        }

    def _hydrate(self, saved: dict[str, Any] | None) -> dict[str, Any]:
        st = self._default_state()
        if not saved or not isinstance(saved, dict):
            return st

        for key in (
            "level", "exp", "shells", "star_pearls", "abyssal_essence", "food_level", "time_springs",
            "tank_expansions", "active_tank", "unlocked_tanks", "next_fish_uid", "next_decor_uid", "inventory",
            "owned_pets", "pet_levels", "owned_decor", "decor_inventory", "decor_presets", "daily_orders",
            "weekly_orders", "daily_milestones", "fusion_pods",
            "codex", "codex_v2", "_legacy_codex_v16", "codex_milestones_claimed", "achievements_claimed",
            "pet_skill_state", "species_stars", "talents", "_legacy_talents_v16", "talent_points",
            "reserve_pool", "reserve_pool_cap",
            "v51_migration_notice_seen", "v51_welcome_gift_claimed", "v51_migration_summary",
            "transcendence_level", "stats", "settings",
        ):
            if key in saved:
                st[key] = saved[key]

        raw_settings = dict(st.get("settings") or {})
        for dep_key in DEPRECATED_SETTING_KEYS:
            raw_settings.pop(dep_key, None)
        raw_settings["display_fish_limit"] = max(15, min(150, int(raw_settings.get("display_fish_limit", 30))))
        raw_settings.setdefault("auto_rotate_min", 0)
        raw_settings.setdefault("daylight_mode", "auto")
        raw_settings.setdefault("season_mode", "auto")
        raw_settings.setdefault("startup_enabled", False)
        raw_settings.setdefault("open_ocean_roaming", True)
        raw_settings.setdefault("sound_enabled", False)
        raw_settings.setdefault("desktop_clock", False)
        raw_settings.setdefault("parallax_enabled", True)
        raw_settings["target_fps"] = normalize_target_fps(raw_settings.get("target_fps", 60))
        raw_settings["low_power_mode"] = bool(raw_settings.get("low_power_mode", False))
        raw_settings["typing_fx_enabled"] = bool(raw_settings.get("typing_fx_enabled", True))
        raw_settings["combo_hud_enabled"] = bool(raw_settings.get("combo_hud_enabled", True))
        st["settings"] = raw_settings
        st["achievements_claimed"] = list(st.get("achievements_claimed") or [])
        st["codex_milestones_claimed"] = [int(x) for x in (st.get("codex_milestones_claimed") or [])]
        pss = dict(st.get("pet_skill_state") or {})
        pss.setdefault("lobster_tide_date", "")
        pss.setdefault("sneezy_last_ts", 0.0)
        st["pet_skill_state"] = pss

        st["pet_levels"] = dict(st.get("pet_levels") or {})
        st["weekly_orders"] = dict(st.get("weekly_orders") or {"week": "", "orders": []})
        st["daily_milestones"] = dict(
            st.get("daily_milestones") or {"date": "", "combo30": False, "fever": False, "pomodoro": False}
        )
        st["stats"] = dict(st.get("stats") or {})
        st["stats"].setdefault("daily_date", "")
        st["stats"].setdefault("daily_keys", 0)
        st["stats"].setdefault("daily_clicks", 0)
        st["stats"].setdefault("pomodoro_count", 0)
        st["stats"].setdefault("daily_history", [])
        st["decor_presets"] = dict(st.get("decor_presets") or {})

        st["level"] = max(1, min(self.progression.max_level, int(st["level"])))
        st["food_level"] = max(1, min(FOOD_MAX_LEVEL, int(st.get("food_level", 1) or 1)))
        st["time_springs"] = max(0, int(st.get("time_springs", 0) or 0))
        raw_exp = st.get("tank_expansions")
        norm_exp: dict[str, dict[str, int]] = {}
        if isinstance(raw_exp, dict):
            for tid, entry in raw_exp.items():
                if isinstance(entry, dict) and tid in self.tanks_by_id:
                    norm_exp[tid] = {
                        "fish_bonus": max(0, min(TANK_MAX_FISH_BONUS, int(entry.get("fish_bonus", 0) or 0))),
                        "pet_bonus": max(0, min(TANK_MAX_PET_BONUS, int(entry.get("pet_bonus", 0) or 0))),
                    }
        st["tank_expansions"] = norm_exp
        unlocked = [tid for tid in (st.get("unlocked_tanks") or ["tank01_reef"]) if tid in self.tanks_by_id]
        if not unlocked:
            unlocked = ["tank01_reef"]
        st["unlocked_tanks"] = unlocked
        if st.get("active_tank") not in unlocked:
            st["active_tank"] = unlocked[0]

        tanks_in = saved.get("tanks")
        tanks_out: dict[str, dict[str, Any]] = {}
        now_ts = time.time()
        if isinstance(tanks_in, dict) and tanks_in:
            for tid in unlocked:
                src = tanks_in.get(tid) or self._new_tank_bucket(tid, include_starters=(tid == "tank01_reef"))
                clean_fish = [
                    _ensure_fish_profile(f, now_ts)
                    for f in (src.get("fish") or [])
                    if isinstance(f, dict) and f.get("species_id") in self.fish_by_id
                ]
                try:
                    raw_b_slots = int(src.get("benthic_slots", BENTHIC_SLOTS_DEFAULT))
                except (TypeError, ValueError):
                    raw_b_slots = BENTHIC_SLOTS_DEFAULT
                try:
                    raw_p_slots = int(src.get("pelagic_show_slots", PELAGIC_SHOW_SLOTS_DEFAULT))
                except (TypeError, ValueError):
                    raw_p_slots = PELAGIC_SHOW_SLOTS_DEFAULT
                tanks_out[tid] = {
                    "fish": clean_fish,
                    "equipped_pets": list(src.get("equipped_pets") or []),
                    "equipped_decor": list(src.get("equipped_decor") or []),
                    "placed_decor": [
                        {**dict(p), "monitor_index": max(0, int(p.get("monitor_index", 0) or 0))}
                        for p in (src.get("placed_decor") or [])
                        if isinstance(p, dict) and p.get("decor_id") in self.decor_by_id
                    ],
                    "benthic_slots": max(BENTHIC_SLOTS_DEFAULT, min(BENTHIC_SLOTS_MAX, raw_b_slots)),
                    "pelagic_show_slots": max(PELAGIC_SHOW_SLOTS_DEFAULT, min(PELAGIC_SHOW_SLOTS_MAX, raw_p_slots)),
                    "water_quality": max(30.0, min(100.0, float(src.get("water_quality", 100.0)))),
                    "algae_level": max(0.0, min(100.0, float(src.get("algae_level", 0.0)))),
                    "pending_drops": list(src.get("pending_drops") or []),
                }
        else:
            # Legacy v0.1 payload fallback
            clean_fish = [
                _ensure_fish_profile(f, now_ts)
                for f in (saved.get("fish") or st["fish"])
                if isinstance(f, dict) and f.get("species_id") in self.fish_by_id
            ]
            tanks_out["tank01_reef"] = {
                "fish": clean_fish,
                "equipped_pets": list(saved.get("equipped_pets") or []),
                "equipped_decor": list(saved.get("equipped_decor") or st["equipped_decor"]),
                "placed_decor": [],
                "benthic_slots": BENTHIC_SLOTS_DEFAULT,
                "pelagic_show_slots": PELAGIC_SHOW_SLOTS_DEFAULT,
                "water_quality": max(30.0, min(100.0, float(saved.get("water_quality", 100.0)))),
                "algae_level": max(0.0, min(100.0, float(saved.get("algae_level", 0.0)))),
                "pending_drops": list(saved.get("pending_drops") or []),
            }
        # Normalize decor_inventory & migrate legacy equipped midground/foreground into placed_decor
        inv: dict[str, int] = {}
        raw_inv = st.get("decor_inventory") or {}
        if isinstance(raw_inv, dict):
            for did, cnt in raw_inv.items():
                if did in self.decor_by_id:
                    inv[did] = max(0, int(cnt or 0))
        for did in st.get("owned_decor") or []:
            if did in self.decor_by_id and inv.get(did, 0) < 1:
                inv[did] = 1
        st["decor_inventory"] = inv

        max_dec_num = max(0, int(st.get("next_decor_uid", 1) or 1) - 1)
        for bucket in tanks_out.values():
            for inst in bucket["placed_decor"]:
                uid_str = str(inst.get("uid") or "")
                if uid_str.startswith("dec_"):
                    try:
                        max_dec_num = max(max_dec_num, int(uid_str[4:]))
                    except ValueError:
                        pass
        next_uid = max_dec_num + 1
        for bucket in tanks_out.values():
            if not bucket["placed_decor"]:
                for did in bucket["equipped_decor"]:
                    spec = self.decor_by_id.get(did)
                    if not spec or spec.get("slot_layer") not in PLACEABLE_DECOR_LAYERS:
                        continue
                    is_mid = spec.get("slot_layer") == "midground"
                    norms = _MID_DECOR_X_NORMS if is_mid else _FG_DECOR_X_NORMS
                    idx = max(0, min(len(norms) - 1, int(spec.get("slot_index", 0) or 0)))
                    bucket["placed_decor"].append({
                        "uid": f"dec_{next_uid}",
                        "decor_id": did,
                        "monitor_index": 0,
                        "x_norm": float(norms[idx]),
                        "y_norm": 0.87 if is_mid else 0.90,
                        "scale": 1.0,
                        "flip_x": False,
                    })
                    next_uid += 1
        st["next_decor_uid"] = next_uid
        st["tanks"] = tanks_out
        st["codex_v2"] = dict(st.get("codex_v2") or {})
        st["reserve_pool"] = [
            _ensure_fish_profile(f, now_ts)
            for f in (st.get("reserve_pool") or [])
            if isinstance(f, dict) and f.get("species_id") in self.fish_by_id
        ]
        st["reserve_pool_cap"] = max(30, int(st.get("reserve_pool_cap", 30) or 30))
        st["talents"] = dict(st.get("talents") or {})
        self.talents.ensure_core_unlocked(st)
        if "talent_points" not in saved or saved.get("talent_points") is None:
            spent = self.talents.get_spent_points(st)
            st["talent_points"] = max(0, calc_talent_points_for_level(int(st["level"])) - spent)
        else:
            st["talent_points"] = max(0, int(st.get("talent_points", 0) or 0))
        return st

    def _active_bucket(self) -> dict[str, Any]:
        return self.state["tanks"][self.state["active_tank"]]

    def _sync_active_mirrors(self) -> None:
        b = self._active_bucket()
        self.state["fish"] = b["fish"]
        self.state["equipped_pets"] = b["equipped_pets"]
        self.state["equipped_decor"] = b["equipped_decor"]
        self.state["placed_decor"] = b.setdefault("placed_decor", [])
        self.state["water_quality"] = b["water_quality"]
        self.state["algae_level"] = b["algae_level"]

    @property
    def pending_drops(self) -> list[dict[str, Any]]:
        return self._active_bucket()["pending_drops"]

    def _ensure_daily_rollover(self) -> None:
        today = EconomyManager.today_key()
        stats = self.state.setdefault("stats", {})
        if stats.get("daily_date") != today:
            stats["daily_date"] = today
            stats["daily_keys"] = 0
            stats["daily_clicks"] = 0
        ms = self.state.setdefault("daily_milestones", {})
        if ms.get("date") != today:
            self.state["daily_milestones"] = {
                "date": today,
                "combo30": False,
                "fever": False,
                "pomodoro": False,
            }

    def _award_daily_milestone(self, key: str, shell_reward: int) -> dict[str, Any] | None:
        self._ensure_daily_rollover()
        ms = self.state["daily_milestones"]
        if ms.get(key):
            return None
        ms[key] = True
        gain = max(0, int(shell_reward))
        if gain > 0:
            self.economy.add_currency(self.state, shells=gain)
        return {"type": "daily_milestone", "key": key, "exp": 0, "shells": gain}

    def _is_night_time(self) -> bool:
        mode = (self.state.get("settings") or {}).get("daylight_mode", "auto")
        if mode == "night":
            return True
        if mode == "day":
            return False
        hour = time.localtime().tm_hour
        return hour >= 20 or hour < 6

    def has_equipped_pet(self, pet_id: str, tank_id: str | None = None) -> bool:
        tid = tank_id or self.state["active_tank"]
        return pet_id in self.state["tanks"].get(tid, {}).get("equipped_pets", [])

    def has_pet_anywhere(self, pet_id: str) -> bool:
        for tid in self.state.get("unlocked_tanks", []):
            if pet_id in self.state["tanks"].get(tid, {}).get("equipped_pets", []):
                return True
        return False

    def get_pet_level(self, pet_id: str) -> int:
        raw = (self.state.get("pet_levels") or {}).get(pet_id, 1)
        return max(1, min(PET_MAX_LEVEL, int(raw or 1)))

    def get_pet_level_mult(self, level: int) -> float:
        clamped = max(1, min(PET_MAX_LEVEL, int(level or 1)))
        return 1.0 + 0.05 * (clamped - 1)

    def get_pet_power_mult(self, pet_id: str) -> float:
        return self.get_pet_level_mult(self.get_pet_level(pet_id))

    def _pet_stats_at_level(self, pet_id: str, lv: int) -> list[tuple[str, str]]:
        spec = self.pets_by_id.get(pet_id) or {}
        params = spec.get("params") or {}
        mult = self.get_pet_level_mult(lv)
        extra_lv = max(0, lv - 1)
        aura_row = ("羈絆產值光環", f"+{extra_lv}%")

        if pet_id == "pet_snail_stinky":
            crawl_spd = int(round(float(params.get("base_speed", 46)) * mult))
            collect_bonus = extra_lv * 2
            return [
                ("缸底爬行速度", f"{crawl_spd}"),
                ("代收貝幣紅利", f"+{collect_bonus}%"),
            ]
        if pet_id == "pet_crab_clank":
            cdr_pct = float(params.get("cdr_percent", 0.01)) * mult * 100.0
            dbl_pct = min(0.35, float(params.get("double_drop_chance", 0.10)) * mult) * 100.0
            return [
                ("Enter 聲納縮時", f"-{cdr_pct:.1f}%"),
                ("雙倍產出機率", f"{dbl_pct:.1f}%"),
            ]
        if pet_id == "pet_jelly_volt":
            fever_sec = float(params.get("fever_bonus_sec", 3.0)) * mult
            lt_min = float(params.get("lightning_cdr_sec", 600)) * mult / 60.0
            return [
                ("Fever 延長", f"+{fever_sec:.1f}s"),
                ("連鎖閃電縮時", f"-{lt_min:.1f}m"),
            ]
        if pet_id == "pet_shrimp_bubbles":
            water_val = (0.10 + 0.05 * mult) * 100.0
            clean_mult = 2.0 * mult
            return [
                ("高水質產值加成", f"+{water_val:.1f}%"),
                ("淨化氣泡倍率", f"×{clean_mult:.2f}"),
            ]
        if pet_id == "pet_starfish_magnet":
            pull_sec = max(15.0, float(params.get("pull_interval_sec", 35)) / mult)
            return [("磁力吸附週期", f"每 {pull_sec:.1f}s")]
        if pet_id == "pet_seahorse_feeder":
            intv = float(params.get("auto_feed_interval_sec", 45)) / mult
            dbl = min(0.65, 0.28 * mult) * 100.0
            return [
                ("自動灑料週期", f"每 {intv:.1f}s"),
                ("雙倍成長機率", f"{dbl:.1f}%"),
            ]
        if pet_id == "pet_crab_porter":
            order_pct = 0.08 * mult * 100.0
            spd = int(round(float(params.get("base_speed", 52)) * mult))
            return [
                ("訂單獎勵加成", f"+{order_pct:.1f}%"),
                ("搬運移動速度", f"{spd}"),
            ]
        if pet_id == "pet_turtle_chrono":
            spd_pct = 0.10 * mult * 100.0
            return [("全缸冷卻速度", f"+{spd_pct:.1f}%")]
        if pet_id == "pet_dolphin_echo":
            shells = int(round(int(params.get("chest_shells", 2200)) * mult))
            return [("專注寶箱獎勵", f"{shells:,} 海貝")]
        if pet_id == "pet_anglerfish_lumen":
            night_pct = 0.30 * mult * 100.0
            return [("夜間輸入能量", f"+{night_pct:.1f}%")]
        if pet_id == "pet_clam_niko":
            cd_hr = float(params.get("giant_pearl_cd_sec", 14400)) / mult / 3600.0
            val = int(round(int(params.get("giant_pearl_value", 2400)) * mult))
            return [
                ("巨珠孕育週期", f"{cd_hr:.2f}h"),
                ("母貝巨珠價值", f"{val:,} 海貝"),
            ]
        if pet_id == "pet_swordfish_blade":
            return [("事件奪寶獎勵", f"×{mult:.2f}")]
        if pet_id == "pet_seahorse_alche":
            f_mult = 1.0 + 0.50 * mult
            return [("打字融合加速", f"×{f_mult:.2f}")]
        if pet_id == "pet_anemone_catalyst":
            return [("融合基礎速度", f"+{0.25 * mult * 100.0:.1f}%")]
        if pet_id == "pet_turtle_master":
            twin = min(0.40, 0.15 * mult) * 100.0
            return [("融合雙生機率", f"{twin:.1f}%")]
        if pet_id == "pet_jelly_prism":
            return [("全缸產值加成", f"+{0.05 * mult * 100.0:.1f}%")]
        if pet_id == "pet_coral_scribe":
            return [("訂單經驗加成", f"+{0.25 * mult * 100.0:.1f}%")]
        if pet_id == "pet_nautilus_sage":
            return [("全缸產值加成", f"+{0.10 * mult * 100.0:.1f}%")]
        if pet_id == "pet_koi_spirit":
            chance = min(0.50, 0.20 * mult) * 100.0
            return [("櫻庭額外成長率", f"{chance:.1f}%")]
        if pet_id == "pet_crane_shrine":
            return [("流光異色倍率", f"×{2.0 * mult:.2f}")]
        if pet_id == "pet_fox_lantern":
            return [("夜間專注倍率", f"×{2.0 * mult:.2f}")]
        if pet_id == "pet_butterfly_sakura":
            gain = int(round(15 * mult))
            return [("花瓣轉化收益", f"+{gain} 海貝 / 20s")]
        if pet_id == "pet_dragonfly_dew":
            return [("深海洋流延長", f"+{5.0 * mult:.1f}s")]
        if pet_id == "pet_shrimp_artisan":
            return [("放歸精華加成", f"+{0.20 * mult * 100.0:.1f}%")]
        if pet_id == "pet_whale_mini":
            return [("離線結算效率", f"+{0.10 * mult * 100.0:.1f}%")]
        if pet_id == "pet_phoenix_koi":
            return [("圖鑑星等額外加成", f"+{0.02 * mult * 100.0:.2f}%/星")]
        if pet_id == "pet_ray_glide":
            return [("全缸產出加速", f"+{0.06 * mult * 100.0:.1f}%")]
        if pet_id == "pet_seal_clapper":
            return [("Fever 產值加成", f"+{0.18 * mult * 100.0:.1f}%")]
        if pet_id == "pet_sneezy_prophet":
            return [("50鍵全缸縮時", f"-{0.01 * mult * 100.0:.2f}%")]
        if pet_id == "pet_orb_spirit":
            return [("全缸產值加成", f"+{0.12 * mult * 100.0:.1f}%")]
        if pet_id == "pet_wyrm_aurora":
            return [("跨缸產值光環", f"+{0.20 * mult * 100.0:.1f}%")]
        if pet_id == "pet_mecha_octo":
            return [("融合基礎速度", f"+{0.40 * mult * 100.0:.1f}%")]
        if pet_id == "pet_phoenix_fish":
            return [("全缸最終產值", f"+{0.25 * mult * 100.0:.1f}%")]

        fixed_labels = {
            "pet_otter_trader": ("每日額外訂單", "+1 筆"),
            "pet_octo_post": ("自動交付訂單", "啟用中"),
            "pet_tanuki_shell": ("商店購魚折扣", "-10%"),
            "pet_frog_lotus": ("水質維持底線", "92%+"),
            "pet_narwhal_lance": ("Enter 暴擊傷害", "×2.0"),
            "pet_puffin_scout": ("訂單附贈珍珠", "+1 珍珠"),
            "pet_penguin_punch": ("自動擊退事件", "3 倍獎勵"),
            "pet_elephant_astral": ("圖鑑星等加成", "×2.0"),
            "pet_lobster_time": ("離線結算上限", "48 小時"),
        }
        rule_pair = fixed_labels.get(pet_id, ("夥伴效能係數", f"×{mult:.2f}"))
        return [rule_pair, aura_row]

    def get_pet_upgrade_preview(self, pet_id: str, level: int | None = None) -> dict[str, Any]:
        spec = self.pets_by_id.get(pet_id) or {}
        cur_lv = self.get_pet_level(pet_id) if level is None else max(1, min(PET_MAX_LEVEL, int(level or 1)))
        is_max = cur_lv >= PET_MAX_LEVEL
        next_lv = PET_MAX_LEVEL if is_max else cur_lv + 1
        cur_mult = self.get_pet_level_mult(cur_lv)
        next_mult = self.get_pet_level_mult(next_lv)
        cur_stats = self._pet_stats_at_level(pet_id, cur_lv)
        next_stats = self._pet_stats_at_level(pet_id, next_lv)
        stat_rows = [
            {"label": label, "current": cur_val, "next": next_val}
            for (label, cur_val), (_nl, next_val) in zip(cur_stats, next_stats)
        ]

        milestones = (
            (5, "Lv.5 星銀光環"),
            (10, "Lv.10 金環光環"),
            (15, "Lv.15 星輝雙軌"),
            (20, "Lv.20 神話雙環"),
        )
        next_milestone = ""
        milestone_unlocks_now = False
        for m_lv, m_name in milestones:
            if cur_lv < m_lv:
                next_milestone = m_name
                milestone_unlocks_now = (not is_max and next_lv == m_lv)
                break
        if not next_milestone:
            next_milestone = "已解鎖全部神話光環"

        return {
            "id": pet_id,
            "name": spec.get("name", pet_id),
            "level": cur_lv,
            "next_level": next_lv,
            "is_max": is_max,
            "power_pct": int(round(cur_mult * 100)),
            "next_power_pct": int(round(next_mult * 100)),
            "stats": stat_rows,
            "cost": None if is_max else self.get_pet_upgrade_cost(pet_id),
            "milestone": next_milestone,
            "milestone_unlocks_now": milestone_unlocks_now,
        }

    def get_pet_upgrade_cost(self, pet_id: str) -> dict[str, int]:
        spec = self.pets_by_id.get(pet_id)
        if not spec:
            return {"shells": 999999, "star_pearls": 0}
        lv = self.get_pet_level(pet_id)
        base_shells = max(200, int(round(int((spec.get("cost") or {}).get("shells", 300)) * 0.6)))
        shells_cost = int(round(base_shells * (1.35 ** (lv - 1))))
        pearl_cost = max(1, lv // 3) if lv >= 5 else 0
        return {"shells": shells_cost, "star_pearls": pearl_cost}

    def upgrade_pet(self, pet_id: str) -> tuple[bool, str]:
        spec = self.pets_by_id.get(pet_id)
        if not spec:
            return False, "找不到寵物"
        if pet_id not in self.state.get("owned_pets", []):
            return False, "尚未擁有此特殊寵物"
        cur_lv = self.get_pet_level(pet_id)
        if cur_lv >= PET_MAX_LEVEL:
            return False, f"{spec['name']} 已達最高等級 Lv.{PET_MAX_LEVEL}"
        cost = self.get_pet_upgrade_cost(pet_id)
        if not self.economy.spend(self.state, cost):
            return False, f"貨幣不足（需要 {cost['shells']} 海貝" + (f" + {cost['star_pearls']} 珍珠）" if cost["star_pearls"] else "）")
        levels = self.state.setdefault("pet_levels", {})
        levels[pet_id] = cur_lv + 1
        return True, f"{spec['name']} 升級至 Lv.{cur_lv + 1}！"

    def _daily_order_extra_slots(self) -> int:
        return 1 if self.has_pet_anywhere("pet_otter_trader") else 0

    def get_beauty_score(self, tank_id: str | None = None) -> int:
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"].get(tid, {})
        counts: dict[str, int] = {}
        for did in bucket.get("equipped_decor", []):
            if did in self.decor_by_id:
                counts[did] = max(1, counts.get(did, 0))
        placed_counts: dict[str, int] = {}
        for inst in bucket.get("placed_decor", []):
            did = inst.get("decor_id")
            if did in self.decor_by_id:
                placed_counts[did] = placed_counts.get(did, 0) + 1
                counts[did] = max(counts.get(did, 0), placed_counts[did])
        total = 0
        for did, qty in counts.items():
            d = self.decor_by_id.get(did)
            if d:
                total += int(d.get("beauty_score", 0))
                if qty > 1:
                    total += min(10, (qty - 1) * 2)
        return total

    def get_active_sets(self, tank_id: str | None = None) -> list[str]:
        """Return set_ids where >= 3 distinct equipped/placed decor items share the same theme set."""
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"].get(tid, {})
        unique_ids = set(bucket.get("equipped_decor", []))
        for inst in bucket.get("placed_decor", []):
            did = inst.get("decor_id")
            if did:
                unique_ids.add(did)
        counts: dict[str, int] = {}
        for did in unique_ids:
            d = self.decor_by_id.get(did)
            sid = d.get("set_id") if d else None
            if sid:
                counts[sid] = counts.get(sid, 0) + 1
        return sorted([sid for sid, cnt in counts.items() if cnt >= 3])

    def get_value_breakdown(self, tank_id: str | None = None) -> dict[str, Any]:
        tid = tank_id or self.state["active_tank"]
        b = self.state["tanks"][tid]
        water_bonus = 0.0
        if b.get("water_quality", 100.0) >= 90.0:
            water_bonus = (
                0.10 + 0.05 * self.get_pet_power_mult("pet_shrimp_bubbles")
                if self.has_equipped_pet("pet_shrimp_bubbles", tid)
                else 0.10
            )
        beauty = self.get_beauty_score(tid)
        beauty_base = 0.15 if beauty >= 120 else (0.08 if beauty >= 60 else 0.0)
        beauty_bonus = beauty_base * (1.0 + self.talents.get_bonus(self.state, "w3_decor_aura"))
        tspec = self.tanks_by_id.get(tid, {})
        tank_bonus = float(tspec.get("value_bonus", 0.0))
        sets_bonus = len(self.get_active_sets(tid)) * 0.12
        # v5.1 Star Chart value bonuses
        shell_tide_bonus = self.talents.get_bonus(self.state, "e1_shell_tide")
        crown_count = sum(1 for f in b.get("fish", []) if int(f.get("stage", 0) or 0) >= 2)
        crown_glory_bonus = min(0.30, crown_count * self.talents.get_bonus(self.state, "e6_crown_glory"))
        reserve_crowns = sum(1 for f in (self.state.get("reserve_pool") or []) if int(f.get("stage", 0) or 0) >= 2)
        reserve_harmony_bonus = min(0.20, (reserve_crowns // 10) * self.talents.get_bonus(self.state, "w5_reserve_harmony"))
        talent_bonus = shell_tide_bonus + crown_glory_bonus + reserve_harmony_bonus
        trans_bonus = int(self.state.get("transcendence_level", 0) or 0) * 0.01

        pet_bonus = 0.0
        if self.has_equipped_pet("pet_nautilus_sage", tid):
            pet_bonus += 0.10 * self.get_pet_power_mult("pet_nautilus_sage")
        if self.has_equipped_pet("pet_orb_spirit", tid):
            pet_bonus += 0.12 * self.get_pet_power_mult("pet_orb_spirit")
        if self.has_equipped_pet("pet_jelly_prism", tid):
            pet_bonus += 0.05 * self.get_pet_power_mult("pet_jelly_prism")
        if self.has_equipped_pet("pet_phoenix_fish", tid):
            pet_bonus += 0.25 * self.get_pet_power_mult("pet_phoenix_fish")
        if self.has_equipped_pet("pet_seal_clapper", tid) and self.input_proc.fever_remaining > 0.0:
            pet_bonus += 0.18 * self.get_pet_power_mult("pet_seal_clapper")
        if self.has_pet_anywhere("pet_wyrm_aurora"):
            pet_bonus += 0.20 * self.get_pet_power_mult("pet_wyrm_aurora")
        for fp_id in _FIXED_RULE_PETS:
            if self.has_equipped_pet(fp_id, tid):
                fp_lv = self.get_pet_level(fp_id)
                if fp_lv > 1:
                    pet_bonus += 0.01 * (fp_lv - 1)

        total = 1.0 + water_bonus + beauty_bonus + tank_bonus + sets_bonus + talent_bonus + trans_bonus + pet_bonus
        return {
            "total": round(total, 2),
            "water": round(water_bonus, 2),
            "beauty": round(beauty_bonus, 2),
            "tank": round(tank_bonus, 2),
            "sets": round(sets_bonus, 2),
            "talent": round(talent_bonus, 2),
            "transcendence": round(trans_bonus, 2),
            "pets": round(pet_bonus, 2),
        }

    def get_value_multiplier(self, tank_id: str | None = None) -> float:
        bd = self.get_value_breakdown(tank_id)
        return float(
            1.0
            + bd["water"]
            + bd["beauty"]
            + bd["tank"]
            + bd["sets"]
            + bd["talent"]
            + bd["transcendence"]
            + bd["pets"]
        )

    def upgrade_talent(self, talent_id: str) -> tuple[bool, str]:
        return self.talents.upgrade(self.state, talent_id)

    def respec_talents(self) -> tuple[bool, str]:
        return self.talents.respec(self.state, self.economy)

    def is_shop_fish(self, spec: dict[str, Any] | None) -> bool:
        if not spec:
            return False
        if bool(spec.get("fusion_only")) or str(spec.get("acquisition") or "") == "fusion":
            return False
        return str(spec.get("pavilion") or "") not in FUSION_ONLY_PAVILIONS

    def get_species_ecology_layer(self, species_id: str) -> str:
        spec = self.fish_by_id.get(species_id) or {}
        layer = str(spec.get("ecology_layer") or "mid")
        if layer in ("benthic", "mid_glider", "pelagic_show"):
            return layer
        return "mid"

    def get_slot_kind_for_species(self, species_id: str) -> str:
        layer = self.get_species_ecology_layer(species_id)
        if layer == "benthic":
            return "benthic"
        if layer == "pelagic_show":
            return "pelagic_show"
        return "fish"

    def count_tank_slots(self, tank_id: str | None = None) -> dict[str, int]:
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"].get(tid) or {}
        counts = {"fish": 0, "benthic": 0, "pelagic_show": 0}
        for f in bucket.get("fish") or []:
            kind = self.get_slot_kind_for_species(str(f.get("species_id") or ""))
            counts[kind] += 1
        return counts

    def get_effective_benthic_cap(self, tank_id: str | None = None) -> int:
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"].get(tid) or {}
        try:
            raw = int(bucket.get("benthic_slots", BENTHIC_SLOTS_DEFAULT))
        except (TypeError, ValueError):
            raw = BENTHIC_SLOTS_DEFAULT
        return max(BENTHIC_SLOTS_DEFAULT, min(BENTHIC_SLOTS_MAX, raw))

    def get_effective_pelagic_show_cap(self, tank_id: str | None = None) -> int:
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"].get(tid) or {}
        try:
            raw = int(bucket.get("pelagic_show_slots", PELAGIC_SHOW_SLOTS_DEFAULT))
        except (TypeError, ValueError):
            raw = PELAGIC_SHOW_SLOTS_DEFAULT
        return max(PELAGIC_SHOW_SLOTS_DEFAULT, min(PELAGIC_SHOW_SLOTS_MAX, raw))

    def _check_slot_capacity(self, tank_id: str, species_id: str) -> tuple[bool, str]:
        counts = self.count_tank_slots(tank_id)
        kind = self.get_slot_kind_for_species(species_id)
        if kind == "benthic":
            cap = self.get_effective_benthic_cap(tank_id)
            if counts["benthic"] >= cap:
                return False, f"此水箱底棲生態位已滿 ({counts['benthic']}/{cap} 格)"
            return True, ""
        if kind == "pelagic_show":
            cap = self.get_effective_pelagic_show_cap(tank_id)
            if counts["pelagic_show"] >= cap:
                return False, f"此水箱海域巡遊主秀位已滿 ({counts['pelagic_show']}/{cap} 席)"
            return True, ""
        cap = self.get_effective_fish_cap(tank_id)
        if counts["fish"] >= cap:
            return False, f"目前水箱已達上限 ({cap} 隻)"
        return True, ""

    def get_quality_probabilities(
        self,
        species_id: str | None = None,
        tank_id: str | None = None,
    ) -> dict[str, float]:
        """Compute current 5-tier blind-raise quality probabilities (normalized to sum 1.0)."""
        tid = tank_id or self.state["active_tank"]
        food_lv = self.get_food_level()
        food_t = max(0.0, min(1.0, (food_lv - 1) / float(max(1, FOOD_MAX_LEVEL - 1))))

        # Base weights: normal 55 / jade 26 / azure 12 / astral 5.5 / prism 1.5
        w_normal = QUALITY_BASE_WEIGHTS["normal"] * (1.0 - 0.35 * food_t)
        w_jade = QUALITY_BASE_WEIGHTS["jade"] * (1.0 + 0.15 * food_t)
        w_azure = QUALITY_BASE_WEIGHTS["azure"] * (1.0 + 0.55 * food_t)
        w_astral = QUALITY_BASE_WEIGHTS["astral"] * (1.0 + 0.85 * food_t)
        w_prism = QUALITY_BASE_WEIGHTS["prism"] * (1.0 + 1.40 * food_t)

        # Star Chart South branch buffs
        prism_sense = self.talents.get_bonus(self.state, "s1_prism_sense")
        star_bless = self.talents.get_bonus(self.state, "s2_star_blessing")
        w_jade *= (1.0 + prism_sense)
        w_azure *= (1.0 + prism_sense)
        w_astral *= (1.0 + star_bless)
        w_prism *= (1.0 + star_bless)

        # Tank & pet gentle luck bonuses
        if tid == "tank04_sakura":
            w_azure *= 1.15
            w_astral *= 1.15
            w_prism *= 1.25
        if self.has_equipped_pet("pet_crane_shrine", tid):
            mult = 1.15 + 0.05 * self.get_pet_power_mult("pet_crane_shrine")
            w_astral *= mult
            w_prism *= mult
        if self.has_equipped_pet("pet_phoenix_fish", tid):
            w_astral *= 1.35
            w_prism *= 1.50
        if self.has_pet_anywhere("pet_wyrm_aurora"):
            w_prism *= 1.20

        weights = {
            "normal": max(1.0, w_normal),
            "jade": max(0.5, w_jade),
            "azure": max(0.5, w_azure),
            "astral": max(0.2, w_astral),
            "prism": max(0.1, w_prism),
        }
        total = sum(weights.values())
        probs = {q: weights[q] / total for q in QUALITY_TIERS}

        # Soft species pity adds directly to prism probability, trimmed from normal
        if species_id:
            rec_v2 = (self.state.get("codex_v2") or {}).get(species_id)
            if isinstance(rec_v2, dict):
                pity = max(0.0, float(rec_v2.get("pity_prism_bonus", 0.0) or 0.0))
                if pity > 0.0:
                    add_p = min(pity, max(0.0, probs["normal"] - 0.05))
                    probs["prism"] += add_p
                    probs["normal"] -= add_p
        return probs

    def _quality_to_legacy_variant(self, quality: str | None) -> str:
        if quality in ("astral", "prism"):
            return "crystal"
        if quality in ("jade", "azure"):
            return "shiny"
        return "normal"

    def _record_codex_v2(
        self,
        species_id: str,
        quality: str | None,
        crowned: bool = False,
        update_pity: bool = False,
    ) -> None:
        codex_v2 = self.state.setdefault("codex_v2", {})
        rec = codex_v2.setdefault(
            species_id,
            {"seen_qualities": [], "crowned_qualities": [], "pity_prism_bonus": 0.0},
        )
        seen = list(rec.get("seen_qualities") or [])
        cr = list(rec.get("crowned_qualities") or [])
        if quality in QUALITY_TIERS:
            if quality not in seen:
                seen.append(quality)
            if crowned and quality not in cr:
                cr.append(quality)
        rec["seen_qualities"] = [q for q in QUALITY_TIERS if q in seen]
        rec["crowned_qualities"] = [q for q in QUALITY_TIERS if q in cr]
        if update_pity and quality in QUALITY_TIERS:
            if quality == "prism":
                rec["pity_prism_bonus"] = 0.0
            else:
                step = self.talents.get_bonus(self.state, "s3_pity_warmth") or 0.003
                rec["pity_prism_bonus"] = round(min(0.50, float(rec.get("pity_prism_bonus", 0.0) or 0.0) + step), 4)

    def _reveal_fish_quality(self, fish: dict[str, Any], tank_id: str) -> dict[str, Any]:
        """Unveil a baby fish's blind-raise quality upon growing into an adult."""
        if fish.get("quality_revealed") and fish.get("quality") in QUALITY_TIERS:
            return {"quality": fish["quality"], "quality_name": QUALITY_NAMES[fish["quality"]], "already": True}
        sid = str(fish["species_id"])
        hidden = fish.get("hidden_quality")
        is_fused = bool(fish.get("from_fusion"))
        if hidden in QUALITY_TIERS:
            chosen = str(hidden)
        else:
            probs = self.get_quality_probabilities(species_id=sid, tank_id=tank_id)
            if is_fused and self.talents.is_keystone_active(self.state, "s7_keystone_creator"):
                # Guaranteed >= jade for fused fish
                rem = max(1e-6, 1.0 - probs["normal"])
                probs = {
                    "normal": 0.0,
                    "jade": probs["jade"] / rem,
                    "azure": probs["azure"] / rem,
                    "astral": probs["astral"] / rem,
                    "prism": probs["prism"] / rem,
                }
            r = self.rng.random()
            acc = 0.0
            chosen = "normal"
            for q in QUALITY_TIERS:
                acc += probs[q]
                if r <= acc:
                    chosen = q
                    break
        fish["quality"] = chosen
        fish["quality_revealed"] = True
        fish["hidden_quality"] = None
        fish["variant"] = self._quality_to_legacy_variant(chosen)
        self._record_codex_v2(sid, chosen, crowned=False, update_pity=(hidden not in QUALITY_TIERS))
        self._record_codex(sid, variant=fish["variant"], stage=int(fish.get("stage", 1) or 1))
        return {
            "fish_uid": fish.get("uid"),
            "species_id": sid,
            "quality": chosen,
            "quality_name": QUALITY_NAMES[chosen],
            "already": False,
        }

    def get_fish_upgrade_info(self, fish_uid: str) -> dict[str, Any] | None:
        fish = next((f for f in self._active_bucket()["fish"] if f.get("uid") == fish_uid), None)
        if not fish:
            return None
        spec = self.fish_by_id.get(fish["species_id"], {})
        drop_spec = spec.get("drop") or {}
        drop_item_id = str(drop_spec.get("item_id") or "")
        drop_item_name = str(drop_spec.get("item_name") or "掉落素材")
        star_lv = max(0, min(5, int(fish.get("star_level", 0) or 0)))
        quality = fish.get("quality") if fish.get("quality_revealed") else None
        q_idx = QUALITY_TIERS.index(quality) if quality in QUALITY_TIERS else -1
        pity = max(0, min(100, int(fish.get("upgrade_pity", 0) or 0)))
        grace = self.talents.get_bonus(self.state, "s5_upgrade_grace")
        pity_mult = 1.0 + self.talents.get_bonus(self.state, "s6_pity_surge")
        base_shells = max(1200, int(((spec.get("cost") or {}).get("shells", 1000)) or 1000))

        star_info: dict[str, Any]
        if star_lv >= 5:
            star_info = {"can_upgrade": False, "maxed": True}
        else:
            rate = 1.0 if pity >= 100 else min(1.0, UPGRADE_STAR_RATES[star_lv] + grace)
            shells_cost = int(round(base_shells * (0.45 * (1.8 ** star_lv))))
            pearls_cost = 1 + star_lv
            item_qty = 1 + star_lv
            star_info = {
                "can_upgrade": True,
                "maxed": False,
                "target_star": star_lv + 1,
                "rate_pct": int(round(rate * 100)),
                "cost_shells": shells_cost,
                "cost_pearls": pearls_cost,
                "cost_item_id": drop_item_id,
                "cost_item_name": drop_item_name,
                "cost_item_qty": item_qty,
                "have_item_qty": int((self.state.get("inventory") or {}).get(drop_item_id, 0)),
                "pity_on_fail": int(round(20 * pity_mult)),
            }

        qual_info: dict[str, Any]
        if not fish.get("quality_revealed") or q_idx < 0:
            qual_info = {"can_upgrade": False, "maxed": False, "reason": "請先將幼魚養至成魚完成鑑定"}
        elif q_idx >= len(QUALITY_TIERS) - 1:
            qual_info = {"can_upgrade": False, "maxed": True}
        else:
            target_q = QUALITY_TIERS[q_idx + 1]
            rate = 1.0 if pity >= 100 else min(1.0, UPGRADE_QUALITY_RATES[q_idx] + grace)
            shells_cost = int(round(base_shells * (0.85 * (2.1 ** q_idx))))
            pearls_cost = 2 + q_idx * 2
            item_qty = 2 + q_idx
            qual_info = {
                "can_upgrade": True,
                "maxed": False,
                "current_quality": quality,
                "current_quality_name": QUALITY_NAMES[quality],
                "target_quality": target_q,
                "target_quality_name": QUALITY_NAMES[target_q],
                "rate_pct": int(round(rate * 100)),
                "cost_shells": shells_cost,
                "cost_pearls": pearls_cost,
                "cost_item_id": drop_item_id,
                "cost_item_name": drop_item_name,
                "cost_item_qty": item_qty,
                "have_item_qty": int((self.state.get("inventory") or {}).get(drop_item_id, 0)),
                "pity_on_fail": int(round(20 * pity_mult)),
            }

        return {
            "fish_uid": fish_uid,
            "star_level": star_lv,
            "upgrade_pity": pity,
            "quality": quality,
            "quality_revealed": bool(fish.get("quality_revealed")),
            "star": star_info,
            "quality_upgrade": qual_info,
        }

    def upgrade_fish_workshop(self, fish_uid: str, mode: str = "star") -> tuple[bool, str, dict[str, Any]]:
        """Mstar-style non-destructive upgrade workshop (never breaks fish, pity 100% guarantee)."""
        fish = next((f for f in self._active_bucket()["fish"] if f.get("uid") == fish_uid), None)
        if not fish:
            return False, "找不到該條魚", {"success": False}
        info = self.get_fish_upgrade_info(fish_uid)
        if info is None:
            return False, "找不到該條魚", {"success": False}

        spec = self.fish_by_id.get(fish["species_id"], {})
        name = (fish.get("nickname") or "").strip() or spec.get("name", fish["species_id"])
        branch = info["quality_upgrade"] if mode == "quality" else info["star"]
        if not branch.get("can_upgrade"):
            return False, branch.get("reason") or "已達最高階級", {"success": False}

        cost = {"shells": branch["cost_shells"], "star_pearls": branch["cost_pearls"]}
        if not self.economy.can_afford(self.state, cost):
            return False, f"貨幣不足（需要 {cost['shells']:,} 海貝 + {cost['star_pearls']} 珍珠）", {"success": False}
        item_id = branch["cost_item_id"]
        item_qty = int(branch["cost_item_qty"])
        inv = self.state.setdefault("inventory", {})
        if item_id and int(inv.get(item_id, 0)) < item_qty:
            return False, f"{branch['cost_item_name']} 不足 ({int(inv.get(item_id, 0))}/{item_qty})", {"success": False}

        self.economy.spend(self.state, cost)
        if item_id:
            inv[item_id] = int(inv.get(item_id, 0)) - item_qty
            if inv[item_id] <= 0:
                inv.pop(item_id, None)

        pity = int(fish.get("upgrade_pity", 0) or 0)
        rate = float(branch["rate_pct"]) / 100.0
        guaranteed = pity >= 100
        success = guaranteed or (self.rng.random() < rate)

        if not success:
            gain = int(branch["pity_on_fail"])
            fish["upgrade_pity"] = min(100, pity + gain)
            self._sync_active_mirrors()
            return (
                True,
                f"{name} 凝萃差一點點！魚兒平安無恙，祝福值 +{gain}%（目前 {fish['upgrade_pity']}%）",
                {"success": False, "mode": mode, "pity_gain": gain, "upgrade_pity": fish["upgrade_pity"]},
            )

        fish["upgrade_pity"] = 0
        if mode == "quality":
            target_q = str(branch["target_quality"])
            fish["quality"] = target_q
            fish["quality_revealed"] = True
            fish["variant"] = self._quality_to_legacy_variant(target_q)
            self._record_codex_v2(fish["species_id"], target_q, crowned=(int(fish.get("stage", 0)) >= 2))
            self._record_codex(fish["species_id"], variant=fish["variant"], stage=int(fish.get("stage", 0)))
            self._sync_active_mirrors()
            return (
                True,
                f"突破成功！{name} 蛻變為【{QUALITY_NAMES[target_q]}】！",
                {"success": True, "mode": "quality", "quality": target_q, "quality_name": QUALITY_NAMES[target_q], "upgrade_pity": 0},
            )

        jump = 2 if (
            self.talents.is_keystone_active(self.state, "s7_keystone_creator")
            and int(fish.get("star_level", 0) or 0) < 4
            and self.rng.random() < 0.20
        ) else 1
        new_star = min(5, int(fish.get("star_level", 0) or 0) + jump)
        fish["star_level"] = new_star
        self._sync_active_mirrors()
        jump_note = "（虹霓奇蹟連跳 2 星！）" if jump == 2 else ""
        return (
            True,
            f"強化成功！{name} 升至 {new_star} 星！{jump_note}",
            {"success": True, "mode": "star", "star_level": new_star, "jump": jump, "upgrade_pity": 0},
        )

    def get_reserve_pool_next_expand(self) -> dict[str, int] | None:
        cur_cap = max(30, int(self.state.get("reserve_pool_cap", 30) or 30))
        for cap, cost in RESERVE_POOL_TIERS:
            if cap > cur_cap:
                return {"target_cap": cap, "cost_shells": cost}
        return None

    def expand_reserve_pool(self) -> tuple[bool, str]:
        nxt = self.get_reserve_pool_next_expand()
        if nxt is None:
            return False, "備用水池已擴充至最大容量 500 格"
        if not self.economy.spend(self.state, {"shells": nxt["cost_shells"]}):
            return False, f"海貝不足（需要 {nxt['cost_shells']:,} 海貝）"
        self.state["reserve_pool_cap"] = nxt["target_cap"]
        return True, f"備用水池已擴充至 {nxt['target_cap']} 格！"

    def store_fish_in_reserve(self, fish_uid: str) -> tuple[bool, str]:
        pool = self.state.setdefault("reserve_pool", [])
        cap = max(30, int(self.state.get("reserve_pool_cap", 30) or 30))
        if len(pool) >= cap:
            return False, f"備用水池已滿 ({len(pool)}/{cap})，請先擴充容量"
        total_active = sum(
            len((self.state["tanks"].get(tid) or {}).get("fish") or [])
            for tid in self.state.get("unlocked_tanks", [])
        )
        if total_active <= 1:
            return False, "展示水箱至少須保留 1 條魚"
        b = self._active_bucket()
        for idx, fish in enumerate(b["fish"]):
            if fish.get("uid") != fish_uid:
                continue
            moved = b["fish"].pop(idx)
            pool.append(moved)
            name = (moved.get("nickname") or "").strip() or self.fish_by_id[moved["species_id"]]["name"]
            self._sync_active_mirrors()
            return True, f"已將 {name} 溫柔移入備用水池收藏"
        return False, "找不到該條魚"

    def store_fish_batch_in_reserve(self, fish_uids: list[str]) -> tuple[bool, str, list[str]]:
        if not fish_uids:
            return False, "尚未選取任何魚隻", []
        seen: set[str] = set()
        ordered_uids: list[str] = []
        for raw_uid in fish_uids:
            uid = str(raw_uid or "")
            if uid and uid not in seen:
                seen.add(uid)
                ordered_uids.append(uid)
        if not ordered_uids:
            return False, "尚未選取任何魚隻", []

        b = self._active_bucket()
        uid_set = set(ordered_uids)
        matched = [f for f in b["fish"] if f.get("uid") in uid_set]
        if not matched:
            return False, "找不到選取的魚隻", []

        pool = self.state.setdefault("reserve_pool", [])
        cap = max(30, int(self.state.get("reserve_pool_cap", 30) or 30))
        if len(pool) + len(matched) > cap:
            remain = max(0, cap - len(pool))
            return False, f"備用水池空間不足（剩餘 {remain} 格，需要 {len(matched)} 格）", []

        total_active = sum(
            len((self.state["tanks"].get(tid) or {}).get("fish") or [])
            for tid in self.state.get("unlocked_tanks", [])
        )
        if total_active - len(matched) < 1:
            return False, "展示水箱至少須保留 1 條魚", []

        matched_ids = {f["uid"] for f in matched}
        b["fish"] = [f for f in b["fish"] if f.get("uid") not in matched_ids]
        moved_uids: list[str] = []
        for f in matched:
            pool.append(f)
            moved_uids.append(str(f["uid"]))
        self._sync_active_mirrors()
        return True, f"已將 {len(moved_uids)} 條魚溫柔移入備用水池收藏", moved_uids

    def retrieve_fish_from_reserve(self, fish_uid: str, target_tank_id: str | None = None) -> tuple[bool, str]:
        tid = target_tank_id or self.state["active_tank"]
        if tid not in self.state.get("unlocked_tanks", []):
            return False, "目標水箱尚未解鎖"
        pool = self.state.setdefault("reserve_pool", [])
        target_idx = next((i for i, f in enumerate(pool) if f.get("uid") == fish_uid), -1)
        if target_idx < 0:
            return False, "備用水池中找不到該條魚"
        candidate = pool[target_idx]
        ok_slot, slot_msg = self._check_slot_capacity(tid, str(candidate.get("species_id") or ""))
        if not ok_slot:
            return False, slot_msg
        dest = self.state["tanks"][tid]
        moved = pool.pop(target_idx)
        dest["fish"].append(moved)
        name = (moved.get("nickname") or "").strip() or self.fish_by_id[moved["species_id"]]["name"]
        tname = self.tanks_by_id.get(tid, {}).get("name", tid)
        self._sync_active_mirrors()
        return True, f"已將 {name} 放回 {tname}"

    def build_pavilion_recipe(self, species_id: str) -> dict[str, Any] | None:
        """Deterministically synthesize a Fusion Lab recipe for any theme-pavilion species (lazy)."""
        spec = self.fish_by_id.get(species_id)
        if not spec or spec.get("pavilion") not in FUSION_ONLY_PAVILIONS:
            return None
        tier = max(1, min(6, int(spec.get("tier", 3) or 3)))
        unlock_lv = max(1, int(spec.get("unlock_level", 20) or 20))
        sig = sum((i + 1) * ord(ch) for i, ch in enumerate(species_id))
        t_low = self._drop_items_by_tier.get(max(1, min(tier - 1, 3))) or self._drop_items_by_tier.get(1) or []
        t_mid = self._drop_items_by_tier.get(min(tier, 4)) or self._drop_items_by_tier.get(1) or []
        pool_all = t_low + t_mid
        if not pool_all:
            return None
        ingredients: list[str] = [
            pool_all[sig % len(pool_all)],
            pool_all[(sig + 3) % len(pool_all)],
            pool_all[(sig + 7) % len(pool_all)],
        ]
        cost_shells = max(15000, int(round(12000 * (2.6 ** (tier - 1)))))
        cost_pearls = max(0, tier - 2)
        return {
            "id": f"pav_{species_id}",
            "result_species_id": species_id,
            "result_name": spec.get("name", species_id),
            "pavilion": spec.get("pavilion"),
            "tier": tier,
            "unlock_level": unlock_lv,
            "ingredients": ingredients,
            "cost_shells": cost_shells,
            "cost_pearls": cost_pearls,
            "hatch_sec": 1200 + tier * 600,
        }

    def get_pavilion_fusion_recipes(
        self,
        pavilion: str,
        limit: int = 80,
        search: str = "",
    ) -> list[dict[str, Any]]:
        if pavilion not in FUSION_ONLY_PAVILIONS:
            return []
        q = str(search or "").strip().lower()
        lv = int(self.state.get("level", 1) or 1)
        out: list[dict[str, Any]] = []
        for spec in self.fish_list:
            if spec.get("pavilion") != pavilion:
                continue
            if q and q not in str(spec.get("name", "")).lower() and q not in str(spec.get("id", "")).lower():
                continue
            rec = self.build_pavilion_recipe(spec["id"])
            if rec is None:
                continue
            rec["unlocked"] = lv >= rec["unlock_level"]
            out.append(rec)
            if len(out) >= limit:
                break
        return out

    def start_pavilion_fusion(self, species_id: str) -> tuple[bool, str]:
        rec = self.build_pavilion_recipe(species_id)
        if rec is None:
            return False, "找不到該主題分館合成配方"
        lv = int(self.state.get("level", 1) or 1)
        if lv < int(rec["unlock_level"]):
            return False, f"需要 Lv.{rec['unlock_level']} 解鎖合成公式"
        pods = self.state.setdefault("fusion_pods", [])
        if len(pods) >= 3:
            return False, "融合槽位已滿 (3/3)"
        inv = self.state.setdefault("inventory", {})
        needed: dict[str, int] = {}
        for iid in rec["ingredients"]:
            needed[iid] = needed.get(iid, 0) + 1
        for iid, qty in needed.items():
            if int(inv.get(iid, 0)) < qty:
                return False, f"融合素材不足（{iid}）"
        cost = {"shells": rec["cost_shells"], "star_pearls": rec["cost_pearls"]}
        if not self.economy.can_afford(self.state, cost):
            return False, f"貨幣不足（需要 {cost['shells']:,} 海貝 + {cost['star_pearls']} 珍珠）"
        self.economy.spend(self.state, cost)
        for iid in rec["ingredients"]:
            inv[iid] = int(inv.get(iid, 0)) - 1
            if inv[iid] <= 0:
                inv.pop(iid, None)
        eff_sec = max(60.0, float(rec["hatch_sec"]) / max(0.5, self._get_fusion_speed_mult()))
        pod = {
            "pod_id": f"pod_{self.rng.randint(100000, 999999)}",
            "recipe_id": rec["id"],
            "result_species_id": rec["result_species_id"],
            "result_name": rec["result_name"],
            "duration_sec": round(eff_sec, 1),
            "remain_sec": round(eff_sec, 1),
            "ready": False,
        }
        pods.append(pod)
        return True, f"已投入分館融合：{pod['result_name']}"

    def claim_v51_welcome_gift(self) -> tuple[bool, str]:
        self.state["v51_migration_notice_seen"] = True
        if self.state.get("v51_welcome_gift_claimed"):
            return True, "改版歡迎禮包已領取過"
        self.state["v51_welcome_gift_claimed"] = True
        self.economy.add_currency(self.state, shells=5000, star_pearls=5)
        return True, "已領取 v5.1 改版禮包：+5,000 海貝 + 5 星輝珍珠！"

    def get_fish_effective_cost(self, species_id: str) -> dict[str, int]:
        spec = self.fish_by_id.get(species_id)
        if not spec:
            return {"shells": 0, "star_pearls": 0}
        raw_cost = spec.get("cost") or {}
        shells = int(raw_cost.get("shells", 0))
        pearls = int(raw_cost.get("star_pearls", raw_cost.get("pearls", 0)))
        if self.has_pet_anywhere("pet_tanuki_shell") and shells > 0:
            shells = max(1, int(round(shells * 0.90)))
        return {"shells": shells, "star_pearls": pearls}

    def _get_species_star_mult(self, species_id: str, tank_id: str) -> float:
        stars = int((self.state.get("species_stars") or {}).get(species_id, 0) or 0)
        if stars <= 0:
            return 1.0
        per_star = 0.05 + (
            0.02 * self.get_pet_power_mult("pet_phoenix_koi")
            if self.has_equipped_pet("pet_phoenix_koi", tank_id)
            else 0.0
        )
        if self.has_equipped_pet("pet_elephant_astral", tank_id):
            per_star *= 2.0
        return 1.0 + stars * per_star

    def _get_effective_season(self) -> str:
        mode = (self.state.get("settings") or {}).get("season_mode", "auto")
        if mode in ("spring", "summer", "autumn", "winter"):
            return str(mode)
        month = time.localtime().tm_mon
        if 3 <= month <= 5:
            return "spring"
        if 6 <= month <= 8:
            return "summer"
        if 9 <= month <= 11:
            return "autumn"
        return "winter"

    def _get_fish_drop_value(self, tank_id: str, fish: dict[str, Any]) -> int:
        spec = self.fish_by_id[fish["species_id"]]
        drop_spec = spec["drop"]
        stage = int(fish.get("stage", 0))
        val_mult = self.get_value_multiplier(tank_id)
        star_mult = self._get_species_star_mult(fish["species_id"], tank_id)

        # v5.1 quality + crown scaling (preserves legacy variant ordering when quality absent)
        q_revealed = bool(fish.get("quality_revealed"))
        quality = fish.get("quality") if (q_revealed and fish.get("quality") in QUALITY_TIERS) else None
        if quality is not None:
            if stage >= 3:
                stage_q_mult = QUALITY_CROWN_MULT[quality] * 1.4
            elif stage >= 2:
                stage_q_mult = QUALITY_CROWN_MULT[quality]
            else:
                stage_q_mult = QUALITY_VALUE_MULT[quality]
            # Preserve legacy variant ordering if a test directly mutates variant
            variant = str(fish.get("variant") or "normal")
            if variant == "crystal" and quality == "normal":
                stage_q_mult *= 2.0
            elif variant == "shiny" and quality == "normal":
                stage_q_mult *= 1.5
        else:
            stage_mult = 3.5 if stage >= 3 else (2.5 if stage >= 2 else 1.0)
            variant = str(fish.get("variant") or "normal")
            var_mult = 2.0 if variant == "crystal" else (1.5 if variant == "shiny" else 1.0)
            stage_q_mult = stage_mult * var_mult

        fish_star_lv = max(0, min(5, int(fish.get("star_level", 0) or 0)))
        fish_star_mult = 1.0 + 0.12 * fish_star_lv

        synergy_mult = 1.12 if spec.get("synergy_tank") == tank_id else 1.0
        if tank_id == "tank04_sakura" and (
            "koi" in fish["species_id"] or "錦鯉" in str(spec.get("name", ""))
        ):
            synergy_mult += 0.30
        season_tag = spec.get("season_tag")
        if season_tag and season_tag == self._get_effective_season():
            synergy_mult += 0.20

        return int(
            round(int(drop_spec["base_value_shells"]) * stage_q_mult * fish_star_mult * val_mult * star_mult * synergy_mult)
        )

    def _create_drop(
        self,
        tank_id: str,
        fish: dict[str, Any],
        double_drop: bool = False,
    ) -> list[dict[str, Any]]:
        bucket = self.state["tanks"][tank_id]
        spec = self.fish_by_id[fish["species_id"]]
        drop_spec = spec["drop"]
        stage = int(fish.get("stage", 0))
        pearl_chance = float(drop_spec.get("crown_pearl_chance", 0.08)) + self.talents.get_bonus(self.state, "e2_pearl_luster")
        if tank_id == "tank05_nebula":
            pearl_chance *= 1.30
        shell_value = self._get_fish_drop_value(tank_id, fish)

        # East Keystone: Harvest Tide God (18% double drop + extra same-tier material)
        harvest_bonus_item = False
        if not double_drop and self.talents.is_keystone_active(self.state, "e7_keystone_harvest"):
            if self.rng.random() < self.talents.get_bonus(self.state, "e7_keystone_harvest"):
                double_drop = True
                harvest_bonus_item = True

        count = 2 if double_drop else 1
        created: list[dict[str, Any]] = []

        for _ in range(count):
            did = f"d_{self.next_drop_id}"
            self.next_drop_id += 1
            is_star_pearl = stage >= 2 and self.rng.random() < pearl_chance
            base_exp = max(1, int(drop_spec.get("exp_reward", 8)))
            stage_exp_mult = 2.0 if stage >= 3 else (1.5 if stage >= 2 else 1.0)
            if is_star_pearl:
                stage_exp_mult *= 1.25
            exp_reward = max(1, int(round(base_exp * stage_exp_mult)))
            lv_events = self.progression.add_exp(self.state, exp_reward)
            drop = {
                "drop_id": did,
                "tank_id": tank_id,
                "fish_uid": fish["uid"],
                "item_id": "star_pearl" if is_star_pearl else drop_spec["item_id"],
                "item_name": "星輝珍珠" if is_star_pearl else drop_spec["item_name"],
                "is_star_pearl": is_star_pearl,
                "is_crown": stage >= 2,
                "shell_value": shell_value,
                "exp_reward": exp_reward,
                "exp_awarded": True,
                "level_events": lv_events,
                "x_norm": float(fish.get("x_norm", 0.5)),
                "y_norm": float(fish.get("y_norm", 0.4)),
            }
            bucket["pending_drops"].append(drop)
            created.append(drop)
            fish["drops_produced"] = int(fish.get("drops_produced", 0)) + 1
            fish["total_drops"] = int(fish.get("total_drops", 0)) + 1
            if stage == 1 and fish["drops_produced"] >= int(spec.get("crown_drops_needed", 12)):
                fish["stage"] = 2
                q = fish.get("quality") if fish.get("quality_revealed") else "normal"
                self._record_codex_v2(fish["species_id"], q, crowned=True)
                self._record_codex(fish["species_id"], variant=str(fish.get("variant", "normal")), stage=2)
        if harvest_bonus_item:
            tier_num = max(1, min(6, int(spec.get("tier", 1) or 1)))
            mat_pool = self._drop_items_by_tier.get(tier_num) or self._drop_items_by_tier.get(1) or []
            if mat_pool:
                bonus_iid = self.rng.choice(mat_pool)
                self.economy.add_item(self.state, bonus_iid, 1)
        return created

    def _record_daily_history(self, keys: int = 0, clicks: int = 0, pomodoros: int = 0) -> None:
        today = EconomyManager.today_key()
        stats = self.state.setdefault("stats", {})
        history = stats.setdefault("daily_history", [])
        entry = None
        for row in history:
            if isinstance(row, dict) and row.get("date") == today:
                entry = row
                break
        if entry is None:
            entry = {"date": today, "keys": 0, "clicks": 0, "pomodoros": 0}
            history.append(entry)
        entry["keys"] = int(entry.get("keys", 0) or 0) + int(keys)
        entry["clicks"] = int(entry.get("clicks", 0) or 0) + int(clicks)
        entry["pomodoros"] = int(entry.get("pomodoros", 0) or 0) + int(pomodoros)
        if len(history) > 14:
            del history[:-14]

    def save_decor_preset(self, slot: int) -> tuple[bool, str]:
        s = int(slot)
        if s not in (1, 2, 3):
            return False, "配置槽位無效（限 1-3）"
        active = self.state["active_tank"]
        b = self._active_bucket()
        presets = self.state.setdefault("decor_presets", {})
        tank_presets = presets.setdefault(active, {})
        tank_presets[str(s)] = {
            "equipped_decor": list(b.get("equipped_decor") or []),
            "placed_decor": [dict(p) for p in (b.get("placed_decor") or [])],
        }
        return True, f"已儲存造景配置 #{s}"

    def apply_decor_preset(self, slot: int) -> tuple[bool, str]:
        s = int(slot)
        if s not in (1, 2, 3):
            return False, "配置槽位無效（限 1-3）"
        active = self.state["active_tank"]
        saved = ((self.state.get("decor_presets") or {}).get(active) or {}).get(str(s))
        if not saved:
            return False, f"造景配置 #{s} 尚未儲存"
        owned = set(self.state.get("owned_decor") or [])
        inv = self.state.get("decor_inventory") or {}

        if isinstance(saved, dict):
            raw_eq = list(saved.get("equipped_decor") or [])
            raw_placed = list(saved.get("placed_decor") or [])
        elif isinstance(saved, list):
            raw_eq = list(saved)
            raw_placed = []
        else:
            return False, f"造景配置 #{s} 格式無效"

        valid_eq = [did for did in raw_eq if did in owned and did in self.decor_by_id]
        if not any(self.decor_by_id[did].get("slot_layer") == "substrate" for did in valid_eq):
            fallback = next((did for did in self._active_bucket().get("equipped_decor", []) if self.decor_by_id.get(did, {}).get("slot_layer") == "substrate"), None)
            if fallback:
                valid_eq.insert(0, fallback)

        valid_placed: list[dict[str, Any]] = []
        used_counts: dict[str, int] = {}
        next_uid = int(self.state.get("next_decor_uid", 1) or 1)
        if raw_placed:
            for inst in raw_placed:
                if not isinstance(inst, dict):
                    continue
                did = str(inst.get("decor_id") or "")
                spec = self.decor_by_id.get(did)
                if not spec or spec.get("slot_layer") not in PLACEABLE_DECOR_LAYERS:
                    continue
                have_qty = int(inv.get(did, 1 if did in owned else 0) or 0)
                if used_counts.get(did, 0) >= have_qty:
                    continue
                if len(valid_placed) >= MAX_PLACED_DECOR_PER_TANK:
                    break
                used_counts[did] = used_counts.get(did, 0) + 1
                uid = str(inst.get("uid") or f"dec_{next_uid}")
                if not inst.get("uid"):
                    next_uid += 1
                valid_placed.append({
                    "uid": uid,
                    "decor_id": did,
                    "monitor_index": max(0, int(inst.get("monitor_index", 0) or 0)),
                    "x_norm": max(0.02, min(0.98, float(inst.get("x_norm", 0.5)))),
                    "y_norm": max(0.14, min(0.99, float(inst.get("y_norm", 0.87)))),
                    "scale": max(0.55, min(1.65, float(inst.get("scale", 1.0)))),
                    "flip_x": bool(inst.get("flip_x", False)),
                })
                if did not in valid_eq:
                    valid_eq.append(did)
        else:
            for did in valid_eq:
                spec = self.decor_by_id.get(did)
                if not spec or spec.get("slot_layer") not in PLACEABLE_DECOR_LAYERS:
                    continue
                is_mid = spec.get("slot_layer") == "midground"
                norms = _MID_DECOR_X_NORMS if is_mid else _FG_DECOR_X_NORMS
                idx = max(0, min(len(norms) - 1, int(spec.get("slot_index", 0) or 0)))
                valid_placed.append({
                    "uid": f"dec_{next_uid}",
                    "decor_id": did,
                    "monitor_index": 0,
                    "x_norm": float(norms[idx]),
                    "y_norm": 0.87 if is_mid else 0.90,
                    "scale": 1.0,
                    "flip_x": False,
                })
                next_uid += 1
        self.state["next_decor_uid"] = next_uid
        self._active_bucket()["equipped_decor"] = valid_eq
        self._active_bucket()["placed_decor"] = valid_placed
        self._sync_active_mirrors()
        return True, f"已套用造景配置 #{s}"

    def get_tank_expansion(self, tank_id: str | None = None) -> dict[str, int]:
        tid = tank_id or self.state["active_tank"]
        raw = (self.state.get("tank_expansions") or {}).get(tid) or {}
        return {
            "fish_bonus": max(0, min(TANK_MAX_FISH_BONUS, int(raw.get("fish_bonus", 0) or 0))),
            "pet_bonus": max(0, min(TANK_MAX_PET_BONUS, int(raw.get("pet_bonus", 0) or 0))),
        }

    def get_effective_fish_cap(self, tank_id: str | None = None) -> int:
        lv = int(self.state["level"])
        return self.progression.get_fish_cap(lv) + self.get_tank_expansion(tank_id)["fish_bonus"]

    def get_effective_pet_cap(self, tank_id: str | None = None) -> int:
        lv = int(self.state["level"])
        fleet_bonus = 1 if self.talents.is_keystone_active(self.state, "w6_keystone_fleet") else 0
        return self.progression.get_pet_cap(lv) + self.get_tank_expansion(tank_id)["pet_bonus"] + fleet_bonus

    def get_tank_expansion_cost(self, tank_id: str, kind: str) -> dict[str, int] | None:
        exp = self.get_tank_expansion(tank_id)
        if kind == "fish":
            cur = exp["fish_bonus"]
            if cur >= TANK_MAX_FISH_BONUS:
                return None
            return {
                "shells": int(round(1200 * (1.35 ** cur))),
                "star_pearls": max(0, cur - 1),
            }
        if kind == "pet":
            cur = exp["pet_bonus"]
            if cur >= TANK_MAX_PET_BONUS:
                return None
            return {
                "shells": int(round(3500 * (1.35 ** cur))),
                "star_pearls": 3 * (cur + 1),
            }
        if kind == "benthic":
            return self.economy.get_benthic_slot_expand_cost(self.get_effective_benthic_cap(tank_id))
        if kind == "pelagic_show":
            return self.economy.get_pelagic_show_slot_expand_cost(self.get_effective_pelagic_show_cap(tank_id))
        return None

    def expand_tank_capacity(self, tank_id: str, kind: str) -> tuple[bool, str]:
        if tank_id not in self.state.get("unlocked_tanks", []):
            return False, "該水箱尚未解鎖"
        if kind not in ("fish", "pet", "benthic", "pelagic_show"):
            return False, "無效的擴容類型"
        cost = self.get_tank_expansion_cost(tank_id, kind)
        if cost is None:
            return False, "該水箱此項容量已擴充至上限"
        if not self.economy.spend(self.state, cost):
            return False, "海貝幣或星輝珍珠不足"
        tname = self.tanks_by_id.get(tank_id, {}).get("name", tank_id)
        if kind == "benthic":
            bucket = self.state["tanks"][tank_id]
            new_val = min(BENTHIC_SLOTS_MAX, self.get_effective_benthic_cap(tank_id) + 1)
            bucket["benthic_slots"] = new_val
            self._sync_active_mirrors()
            return True, f"{tname} 擴容成功！（底棲位 {new_val}/{BENTHIC_SLOTS_MAX}）"
        if kind == "pelagic_show":
            bucket = self.state["tanks"][tank_id]
            new_val = min(PELAGIC_SHOW_SLOTS_MAX, self.get_effective_pelagic_show_cap(tank_id) + 1)
            bucket["pelagic_show_slots"] = new_val
            self._sync_active_mirrors()
            return True, f"{tname} 擴容成功！（巡遊位 {new_val}/{PELAGIC_SHOW_SLOTS_MAX}）"
        exps = self.state.setdefault("tank_expansions", {})
        cur = self.get_tank_expansion(tank_id)
        if kind == "fish":
            cur["fish_bonus"] = min(TANK_MAX_FISH_BONUS, cur["fish_bonus"] + 1)
            label = f"魚位 +{cur['fish_bonus']}/{TANK_MAX_FISH_BONUS}"
        else:
            cur["pet_bonus"] = min(TANK_MAX_PET_BONUS, cur["pet_bonus"] + 1)
            label = f"寵物槽 +{cur['pet_bonus']}/{TANK_MAX_PET_BONUS}"
        exps[tank_id] = cur
        self._sync_active_mirrors()
        return True, f"{tname} 擴容成功！（{label}）"

    def get_food_level(self) -> int:
        return max(1, min(FOOD_MAX_LEVEL, int(self.state.get("food_level", 1) or 1)))

    def get_food_upgrade_cost(self) -> dict[str, int]:
        lv = self.get_food_level()
        shells = int(round(250 * (1.35 ** (lv - 1))))
        pearls = max(1, lv - 4) if lv >= 6 else 0
        return {"shells": shells, "star_pearls": pearls}

    def upgrade_food_quality(self) -> tuple[bool, str]:
        lv = self.get_food_level()
        if lv >= FOOD_MAX_LEVEL:
            return False, f"飼料品質已達最高等級 Lv.{FOOD_MAX_LEVEL}"
        cost = self.get_food_upgrade_cost()
        if not self.economy.spend(self.state, cost):
            extra = f" + {cost['star_pearls']} 珍珠" if cost["star_pearls"] else ""
            return False, f"貨幣不足（需要 {cost['shells']} 海貝{extra}）"
        self.state["food_level"] = lv + 1
        self.progression.add_exp(self.state, 25 * lv)
        return True, f"飼料品質升級至 Lv.{lv + 1}！"

    def _get_global_speed_mult(self, tank_id: str) -> float:
        mult = 1.0 + self.talents.get_bonus(self.state, "core_lumina")
        if self.has_equipped_pet("pet_ray_glide", tank_id):
            mult += 0.06 * self.get_pet_power_mult("pet_ray_glide")
        if self.has_equipped_pet("pet_turtle_chrono", tank_id):
            mult += 0.10 * self.get_pet_power_mult("pet_turtle_chrono")
        return mult

    def _advance_fish_cooldowns(
        self,
        seconds: float,
        tank_id: str | None = None,
        double_chance: float = 0.0,
    ) -> list[dict[str, Any]]:
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"][tid]
        eff_seconds = float(seconds) * self._get_global_speed_mult(tid)
        created_all: list[dict[str, Any]] = []
        for fish in bucket["fish"]:
            if int(fish.get("stage", 0)) < 1 or fish.get("hungry"):
                continue
            spec = self.fish_by_id[fish["species_id"]]
            base_cd = float(spec["drop"]["base_cooldown_sec"])
            fish["cooldown_remain"] = float(fish.get("cooldown_remain", base_cd)) - eff_seconds
            while fish["cooldown_remain"] <= 0.0:
                fish["cooldown_remain"] += base_cd
                dbl = double_chance > 0.0 and self.rng.random() < double_chance
                created_all.extend(self._create_drop(tid, fish, double_drop=dbl))
        return created_all

    def _get_offline_params(self) -> tuple[float, float]:
        cap = OFFLINE_MAX_SEC_EXT if self.has_pet_anywhere("pet_lobster_time") else OFFLINE_MAX_SEC
        cap += self.talents.get_bonus(self.state, "e4_offline_harbor") * 3600.0
        eff = OFFLINE_EFFICIENCY
        if self.has_pet_anywhere("pet_whale_mini"):
            eff += 0.10 * self.get_pet_power_mult("pet_whale_mini")
        if self.has_pet_anywhere("pet_turtle_chrono"):
            eff += 0.10
        return float(cap), min(1.0, eff)

    def _apply_offline_settlement(self, last_saved_at: Any) -> int:
        if not isinstance(last_saved_at, (int, float)):
            return 0
        max_sec, eff = self._get_offline_params()
        elapsed = max(0.0, min(max_sec, time.time() - float(last_saved_at)))
        if elapsed < 30.0:
            return 0
        effective_dt = elapsed * eff
        total_drops = 0
        total_shells = 0
        for tid in self.state["unlocked_tanks"]:
            created = self._advance_fish_cooldowns(effective_dt, tank_id=tid)
            total_drops += len(created)
            total_shells += sum(int(d["shell_value"]) for d in created)
        if total_drops > 0 or elapsed >= 1800.0:
            self.last_offline_summary = {
                "elapsed_sec": int(elapsed),
                "drops_produced": total_drops,
                "estimated_shells": total_shells,
                "efficiency_pct": int(round(eff * 100)),
            }
        return total_drops

    def dismiss_offline_summary(self) -> None:
        self.last_offline_summary = None

    def update_settings(self, patch: dict[str, Any] | None) -> dict[str, Any]:
        settings = dict(
            self.state.get("settings")
            or {
                "display_fish_limit": 30,
                "auto_rotate_min": 0,
                "daylight_mode": "auto",
                "season_mode": "auto",
                "startup_enabled": False,
            }
        )
        if isinstance(patch, dict):
            if "display_fish_limit" in patch:
                try:
                    val = int(round(float(patch["display_fish_limit"])))
                except (TypeError, ValueError):
                    val = 30
                settings["display_fish_limit"] = max(15, min(150, val))
            if "auto_rotate_min" in patch:
                try:
                    settings["auto_rotate_min"] = max(0, min(240, int(patch["auto_rotate_min"])))
                except (TypeError, ValueError):
                    settings["auto_rotate_min"] = 0
                self._auto_rotate_elapsed = 0.0
            if "daylight_mode" in patch and patch["daylight_mode"] in ("auto", "day", "night"):
                settings["daylight_mode"] = patch["daylight_mode"]
            if "season_mode" in patch and patch["season_mode"] in ("auto", "spring", "summer", "autumn", "winter"):
                settings["season_mode"] = patch["season_mode"]
            if "startup_enabled" in patch:
                settings["startup_enabled"] = bool(patch["startup_enabled"])
            if "open_ocean_roaming" in patch:
                settings["open_ocean_roaming"] = bool(patch["open_ocean_roaming"])
            if "sound_enabled" in patch:
                settings["sound_enabled"] = bool(patch["sound_enabled"])
            if "desktop_clock" in patch:
                settings["desktop_clock"] = bool(patch["desktop_clock"])
            if "parallax_enabled" in patch:
                settings["parallax_enabled"] = bool(patch["parallax_enabled"])
            if "target_fps" in patch:
                settings["target_fps"] = normalize_target_fps(patch["target_fps"])
            if "low_power_mode" in patch:
                settings["low_power_mode"] = bool(patch["low_power_mode"])
            if "typing_fx_enabled" in patch:
                settings["typing_fx_enabled"] = bool(patch["typing_fx_enabled"])
            if "combo_hud_enabled" in patch:
                settings["combo_hud_enabled"] = bool(patch["combo_hud_enabled"])
            # v5.1: silently ignore deprecated auto-sell keys
            for dep_key in DEPRECATED_SETTING_KEYS:
                settings.pop(dep_key, None)
        self.state["settings"] = settings
        return dict(settings)

    def _roll_variant(self, tank_id: str, species_id: str = "", allow_crystal: bool = True) -> str:
        spec = self.fish_by_id.get(species_id) or {}
        shiny_chance = 0.04 + self.talents.get_bonus(self.state, "tal_shiny_luck")
        if tank_id == "tank04_sakura":
            shiny_chance *= 1.5
        if self.has_equipped_pet("pet_crane_shrine", tank_id):
            shiny_chance *= 2.0 * self.get_pet_power_mult("pet_crane_shrine")
        if self.has_equipped_pet("pet_phoenix_fish", tank_id):
            shiny_chance *= 3.0
        if self.has_pet_anywhere("pet_wyrm_aurora"):
            shiny_chance += 0.10

        if self.input_proc.fever_remaining > 0.0 and (
            self.has_equipped_pet("pet_crane_shrine", tank_id)
            or self.has_equipped_pet("pet_phoenix_fish", tank_id)
        ):
            shiny_chance = 1.0

        crystal_ok = allow_crystal and (
            spec.get("pavilion") == "crystal_matrix" or int(self.state.get("level", 1)) >= 45
        )
        if crystal_ok:
            crystal_chance = 0.02 + self.talents.get_bonus(self.state, "tal_shiny_luck") * 0.5
            if self.has_pet_anywhere("pet_wyrm_aurora"):
                crystal_chance += 0.08
            if self.rng.random() < crystal_chance:
                return "crystal"

        if self.rng.random() < min(1.0, shiny_chance):
            return "shiny"
        return "normal"

    def _record_codex(self, species_id: str, variant: str = "normal", stage: int = 0, astral: bool = False) -> None:
        codex = self.state.setdefault("codex", {})
        rec = codex.setdefault(species_id, {"normal": False, "shiny": False, "crystal": False, "crown": False, "astral": False})
        rec["normal"] = True
        if variant == "shiny":
            rec["shiny"] = True
        elif variant == "crystal":
            rec["crystal"] = True
        if stage >= 2:
            rec["crown"] = True
        if astral:
            rec["astral"] = True

    def get_active_synergies(self, tank_id: str | None = None) -> list[str]:
        tid = tank_id or self.state["active_tank"]
        eq = set(self.state["tanks"].get(tid, {}).get("equipped_pets", []))
        syns: list[str] = []
        if {"pet_jelly_volt", "pet_jelly_prism"}.issubset(eq):
            syns.append("超導電網")
        if {"pet_clam_niko", "pet_turtle_chrono"}.issubset(eq):
            syns.append("深海長眠")
        if {"pet_seahorse_alche", "pet_anemone_catalyst"}.issubset(eq):
            syns.append("真理工坊")
        return syns

    def _get_fusion_speed_mult(self) -> float:
        cut = min(0.65, self.talents.get_bonus(self.state, "s4_fusion_swift"))
        spd = 1.0 / max(0.35, 1.0 - cut)
        if self.has_equipped_pet("pet_anemone_catalyst"):
            spd += 0.25 * self.get_pet_power_mult("pet_anemone_catalyst")
        if self.has_equipped_pet("pet_mecha_octo"):
            spd += 0.40 * self.get_pet_power_mult("pet_mecha_octo")
        if "真理工坊" in self.get_active_synergies():
            spd += 0.25 * (1.0 + self.talents.get_bonus(self.state, "w2_pet_bond"))
        return spd

    def start_fusion(self, recipe_id: str) -> tuple[bool, str]:
        ok, msg, _pod = self.fusion.start_recipe(
            self.state, recipe_id, speed_mult=self._get_fusion_speed_mult()
        )
        return ok, msg

    def _get_dynamic_fusion_pool(self, items: list[str] | None = None) -> tuple[list[dict[str, Any]], int]:
        dynamic_pavilions = {
            "crystal_matrix",
            "botanical",
            "steampunk",
            "patisserie",
            "art_gallery",
            "mythology",
            "biolum",
            "seasonal",
            "evolution_branch",
            "ocean_kingdom",
            "celestial",
        }
        base_pool = [
            f
            for f in self.fish_list
            if f.get("pavilion") in dynamic_pavilions or int(f.get("tier", 1)) == 5
        ]
        if not base_pool:
            base_pool = list(self.fish_list)
        player_lv = int(self.state.get("level", 1) or 1)
        max_ing_lv = 1
        if items:
            drop_to_lv = {
                str((f.get("drop") or {}).get("item_id") or ""): int(f.get("unlock_level", 1) or 1)
                for f in self.fish_list
                if isinstance(f.get("drop"), dict)
            }
            for iid in items:
                max_ing_lv = max(max_ing_lv, drop_to_lv.get(str(iid), 1))
        cap_lv = max(player_lv + 8, 18, max_ing_lv + 5)
        gated = [f for f in base_pool if int(f.get("unlock_level", 1) or 1) <= cap_lv]
        if not gated:
            min_lv = min(int(f.get("unlock_level", 1) or 1) for f in base_pool)
            gated = [f for f in base_pool if int(f.get("unlock_level", 1) or 1) <= min_lv]
        return gated, cap_lv

    def start_dynamic_fusion(self, items: list[str]) -> tuple[bool, str]:
        pool, cap_lv = self._get_dynamic_fusion_pool(items)
        ok, msg, _pod = self.fusion.start_dynamic_matrix(
            self.state,
            items,
            pool,
            speed_mult=self._get_fusion_speed_mult(),
        )
        if ok:
            msg = f"{msg}（依目前進度解鎖上限 Lv.{cap_lv}）"
        return ok, msg

    def ascend_fish_to_astral(self, fish_uid: str) -> tuple[bool, str]:
        """Promote a Crown fish (stage 2) to Astral Prestige (stage 3) and keep it in the tank."""
        b = self._active_bucket()
        for fish in b["fish"]:
            if fish.get("uid") != fish_uid:
                continue
            stage = int(fish.get("stage", 0))
            if stage >= 3:
                return False, "此魚已為星輝昇華魚"
            if stage < 2:
                return False, "僅皇冠魚可進行留缸星輝昇華"
            cost = {"star_pearls": 15}
            if not self.economy.spend(self.state, cost):
                return False, "星輝珍珠不足（需要 15 顆）"
            fish["stage"] = 3
            self._record_codex(fish["species_id"], variant=str(fish.get("variant", "normal")), stage=3, astral=True)
            self.progression.add_exp(self.state, 120)
            self._sync_active_mirrors()
            return True, "星輝昇華成功！保留於缸中並享有 3.5x 產值"
        return False, "找不到該條魚"

    def transfer_fish(self, fish_uid: str, target_tank_id: str) -> tuple[bool, str]:
        """Move an owned fish with full lifetime history to another unlocked tank."""
        active = self.state["active_tank"]
        if target_tank_id not in self.state.get("unlocked_tanks", []):
            return False, "目標水箱尚未解鎖"
        if target_tank_id == active:
            return False, "魚兒已經在該水箱中"
        src_bucket = self._active_bucket()
        target_idx = next((i for i, f in enumerate(src_bucket["fish"]) if f.get("uid") == fish_uid), -1)
        if target_idx < 0:
            return False, "找不到該條魚"
        candidate = src_bucket["fish"][target_idx]
        ok_slot, slot_msg = self._check_slot_capacity(target_tank_id, str(candidate.get("species_id") or ""))
        if not ok_slot:
            return False, slot_msg
        dest_bucket = self.state["tanks"][target_tank_id]
        moved = src_bucket["fish"].pop(target_idx)
        dest_bucket["fish"].append(moved)
        name = (moved.get("nickname") or "").strip() or self.fish_by_id[moved["species_id"]]["name"]
        tname = self.tanks_by_id.get(target_tank_id, {}).get("name", target_tank_id)
        self._sync_active_mirrors()
        return True, f"已將 {name} 移至 {tname}"

    def get_evolution_options(self, fish_uid: str) -> list[dict[str, Any]]:
        b = self._active_bucket()
        fish = next((f for f in b["fish"] if f.get("uid") == fish_uid), None)
        if not fish or int(fish.get("stage", 0)) < 2:
            return []
        spec = self.fish_by_id.get(fish["species_id"])
        if not spec:
            return []
        explicit = spec.get("evolves_to")
        if isinstance(explicit, list) and explicit:
            picks = [self.fish_by_id[sid] for sid in explicit if sid in self.fish_by_id][:2]
        else:
            branch_pool = [
                f for f in self.fish_list
                if f.get("pavilion") == "evolution_branch" and f["id"] != fish["species_id"]
            ]
            if not branch_pool:
                branch_pool = [
                    f for f in self.fish_list
                    if int(f.get("tier", 1)) >= min(6, int(spec.get("tier", 1)) + 1) and f["id"] != fish["species_id"]
                ]
            if not branch_pool:
                return []
            h = sum((i + 1) * ord(ch) for i, ch in enumerate(fish["species_id"]))
            first = branch_pool[h % len(branch_pool)]
            second = branch_pool[(h + 7) % len(branch_pool)]
            picks = [first] if second["id"] == first["id"] else [first, second]
        return [
            {
                "id": p["id"],
                "name": p["name"],
                "tier": p.get("tier", 4),
                "drop_name": (p.get("drop") or {}).get("item_name", "珍珠"),
                "drop_value": (p.get("drop") or {}).get("base_value_shells", 0),
            }
            for p in picks
        ]

    def evolve_fish(self, fish_uid: str, target_species_id: str) -> tuple[bool, str]:
        opts = self.get_evolution_options(fish_uid)
        if not any(o["id"] == target_species_id for o in opts):
            return False, "不符合分支進化條件"
        cost = {"shells": 2500, "star_pearls": 3}
        if not self.economy.spend(self.state, cost):
            return False, "貨幣不足（需要 2,500 海貝 + 3 珍珠）"
        b = self._active_bucket()
        for fish in b["fish"]:
            if fish.get("uid") != fish_uid:
                continue
            new_spec = self.fish_by_id[target_species_id]
            fish["species_id"] = target_species_id
            fish["cooldown_remain"] = float(new_spec["drop"]["base_cooldown_sec"])
            self._record_codex(
                target_species_id,
                variant=str(fish.get("variant", "normal")),
                stage=int(fish.get("stage", 2)),
                astral=(int(fish.get("stage", 2)) >= 3),
            )
            self.progression.add_exp(self.state, 85)
            stats = self.state.setdefault("stats", {})
            stats["evolve_count"] = int(stats.get("evolve_count", 0) or 0) + 1
            self._sync_active_mirrors()
            return True, f"分支進化成功！蛻變為 {new_spec['name']}"
        return False, "找不到該條魚"

    def collect_all_drops(self) -> dict[str, Any]:
        b = self._active_bucket()
        drops = list(b["pending_drops"])
        if not drops:
            return {"ok": False, "count": 0, "shells": 0, "star_pearls": 0, "msg": "目前沒有可收成的寶物"}
        shells_sum = 0
        pearls_sum = 0
        for d in drops:
            ok, payload = self.collect_drop(d["drop_id"])
            if ok and payload:
                if payload.get("is_star_pearl"):
                    pearls_sum += 1
                else:
                    shells_sum += int(payload.get("shell_value", 0))
        return {
            "ok": True,
            "count": len(drops),
            "shells": shells_sum,
            "star_pearls": pearls_sum,
            "msg": f"一鍵收成 {len(drops)} 件！+{shells_sum} 海貝" + (f" / +{pearls_sum} 珍珠" if pearls_sum else ""),
        }

    def trigger_pet_active_skill(self, pet_id: str) -> tuple[bool, str, list[dict[str, Any]]]:
        active = self.state["active_tank"]
        spec = self.pets_by_id.get(pet_id)
        if not spec or not self.has_equipped_pet(pet_id, active):
            return False, "此寵物目前未進駐", []
        pss = self.state.setdefault("pet_skill_state", {"lobster_tide_date": "", "sneezy_last_ts": 0.0})
        today = EconomyManager.today_key()
        now = time.time()
        emitted: list[dict[str, Any]] = []

        if pet_id == "pet_lobster_time":
            if pss.get("lobster_tide_date") == today:
                return False, "今日已發動過時間潮汐，明天再試！", []
            pss["lobster_tide_date"] = today
            new_drops = self._advance_fish_cooldowns(7200.0, tank_id=active)
            for d in new_drops:
                emitted.append({"type": "drop_spawned", "drop": d})
            self.state["time_springs"] = int(self.state.get("time_springs", 0) or 0) + 1
            emitted.append({"type": "lobster_time_tide", "time_springs": 1})
            self._sync_active_mirrors()
            return True, "時光龍蝦發動時間潮汐！全缸推進 2 小時，並獲得 1 枚時光微縮發條", emitted

        if pet_id == "pet_sneezy_prophet":
            last_ts = float(pss.get("sneezy_last_ts", 0.0) or 0.0)
            if (now - last_ts) < 600.0:
                rem_m = max(1, int((600.0 - (now - last_ts)) // 60) + 1)
                return False, f"噴嚏技能冷卻中（剩餘約 {rem_m} 分鐘）", []
            pss["sneezy_last_ts"] = now
            if self.input_proc.fever_remaining > 0.0:
                self.input_proc.fever_remaining += 5.0
            for f in self._active_bucket()["fish"]:
                if int(f.get("stage", 0)) >= 1:
                    base_cd = float(self.fish_by_id[f["species_id"]]["drop"]["base_cooldown_sec"])
                    f["cooldown_remain"] = max(1.0, float(f.get("cooldown_remain", base_cd)) - base_cd * 0.03)
            emitted.append({"type": "sneezy_burst"})
            self._sync_active_mirrors()
            return True, "預言噴嚏魚打了一個大噴嚏！全缸冷卻 -3%", emitted

        if pet_id == "pet_dolphin_echo":
            mins = int(self._focus_sec // 60)
            return True, f"海豚領航員：專注進度 {mins} / 25 分鐘", []

        return True, f"{spec['name']} 開心地蹭了蹭你！", []

    def use_time_spring(self, fish_uid: str) -> tuple[bool, str, list[dict[str, Any]]]:
        springs = int(self.state.get("time_springs", 0) or 0)
        if springs < 1:
            return False, "目前沒有時光微縮發條（可由時空龍蝦或漂流瓶獲得）", []
        active = self.state["active_tank"]
        b = self._active_bucket()
        target = next((f for f in b["fish"] if f.get("uid") == fish_uid), None)
        if target is None:
            return False, "找不到該魚隻", []

        self.state["time_springs"] = springs - 1
        spec = self.fish_by_id[target["species_id"]]
        base_cd = float(spec["drop"]["base_cooldown_sec"])
        emitted: list[dict[str, Any]] = []
        display_name = target.get("nickname") or spec["name"]

        if int(target.get("stage", 0)) == 0:
            target["growth_exp"] = int(target.get("growth_exp", 0)) + 3
            target["food_eaten"] = int(target.get("food_eaten", 0)) + 3
            target["total_feeds"] = int(target.get("total_feeds", 0)) + 3
            need = int(spec.get("growth_food_needed", 4))
            if target["growth_exp"] >= need:
                target["stage"] = 1
                target["cooldown_remain"] = base_cd
                rev = self._reveal_fish_quality(target, active)
                emitted.append({"type": "quality_revealed", **rev})
                msg = f"使用時光發條！{display_name} 成長為成魚並鑑定出【{rev['quality_name']}】"
            else:
                msg = f"使用時光發條！{display_name} 成長 +3 ({target['growth_exp']}/{need})"
            emitted.append({"type": "time_spring_used", "fish_uid": fish_uid, "stage": target["stage"]})
            self._sync_active_mirrors()
            return True, msg, emitted

        target["cooldown_remain"] = float(target.get("cooldown_remain", base_cd)) - 7200.0
        drops_created: list[dict[str, Any]] = []
        while target["cooldown_remain"] <= 0.0:
            target["cooldown_remain"] += base_cd
            created = self._create_drop(active, target)
            drops_created.extend(created)
            for d in created:
                emitted.append({"type": "drop_spawned", "drop": d})
        if int(target.get("stage", 0)) == 1 and int(target.get("drops_produced", 0)) >= int(spec.get("crown_drops_needed", 12)):
            target["stage"] = 2
            q = target.get("quality") if target.get("quality_revealed") else "normal"
            self._record_codex_v2(target["species_id"], q, crowned=True)
            self._record_codex(target["species_id"], variant=str(target.get("variant", "normal")), stage=2)
        emitted.append({"type": "time_spring_used", "fish_uid": fish_uid, "drops": len(drops_created)})
        self._sync_active_mirrors()
        if drops_created:
            return True, f"使用時光發條！{display_name} 推進 2 小時並產出 {len(drops_created)} 件寶物", emitted
        return True, f"使用時光發條！{display_name} 產出倒數推進 2 小時", emitted

    def claim_achievement(self, ach_id: str) -> tuple[bool, str, list[dict[str, Any]]]:
        return self.achievements.claim(
            self.state,
            ach_id,
            self.economy,
            self.progression,
            beauty_score=self.get_beauty_score(),
        )

    def get_codex_milestone_status(self) -> list[dict[str, Any]]:
        codex = self.state.get("codex") or {}
        discovered = sum(1 for rec in codex.values() if isinstance(rec, dict) and rec.get("normal"))
        claimed_set = {int(x) for x in (self.state.get("codex_milestones_claimed") or [])}
        out: list[dict[str, Any]] = []
        for count, pearls, essence, exp_rw in CODEX_MILESTONES:
            out.append(
                {
                    "count": count,
                    "discovered": discovered,
                    "reward_pearls": pearls,
                    "reward_essence": essence,
                    "reward_exp": exp_rw,
                    "ready": discovered >= count and count not in claimed_set,
                    "claimed": count in claimed_set,
                }
            )
        return out

    def claim_codex_milestone(self, threshold: int) -> tuple[bool, str, list[dict[str, Any]]]:
        target = int(threshold)
        codex = self.state.get("codex") or {}
        discovered = sum(1 for rec in codex.values() if isinstance(rec, dict) and rec.get("normal"))
        claimed = self.state.setdefault("codex_milestones_claimed", [])
        if target in claimed:
            return False, "此圖鑑里程碑已領取", []
        for count, pearls, essence, exp_rw in CODEX_MILESTONES:
            if count != target:
                continue
            if discovered < count:
                return False, f"尚未達標（{discovered}/{count}）", []
            claimed.append(count)
            self.economy.add_currency(self.state, star_pearls=pearls, abyssal_essence=essence)
            lv_ev = self.progression.add_exp(self.state, exp_rw)
            return True, f"圖鑑里程碑 {count} 種達成！+{pearls} 珍珠 / +{essence} 晶粹", lv_ev
        return False, "找不到該圖鑑里程碑", []

    def claim_fusion(self, pod_id: str) -> tuple[bool, str, dict[str, Any] | None]:
        active = self.state["active_tank"]
        pods = self.state.get("fusion_pods") or []
        pre_pod = next((p for p in pods if p.get("pod_id") == pod_id), None)
        if pre_pod is None:
            return False, "找不到融合槽", None
        if not pre_pod.get("ready") and float(pre_pod.get("remain_sec", 1.0)) > 0.0:
            return False, "融合孵化尚未完成", None
        pre_sid = str(pre_pod.get("result_species_id") or "")
        if pre_sid not in self.fish_by_id:
            return False, "孵化魚種不存在", None
        ok_slot, slot_msg = self._check_slot_capacity(active, pre_sid)
        if not ok_slot:
            return False, slot_msg, None

        ok, msg, pod = self.fusion.claim_pod(self.state, pod_id)
        if not ok or not pod:
            return False, msg, None
        sid = pod["result_species_id"]
        spec = self.fish_by_id.get(sid)
        if not spec:
            return False, "孵化魚種不存在", None
        variant = self._roll_variant(active, species_id=sid, allow_crystal=True)
        uid = f"f_{self.state['next_fish_uid']}"
        self.state["next_fish_uid"] = int(self.state["next_fish_uid"]) + 1
        fish = _ensure_fish_profile({
            "uid": uid, "species_id": sid, "stage": 0, "variant": "normal",
            "quality": None, "quality_revealed": False, "hidden_quality": None,
            "from_fusion": True, "star_level": 0, "upgrade_pity": 0,
            "food_eaten": 0, "drops_produced": 0,
            "cooldown_remain": float(spec["drop"]["base_cooldown_sec"]),
            "idle_hunger_sec": 0.0, "hungry": False,
            "x_norm": self.rng.uniform(0.2, 0.8), "y_norm": self.rng.uniform(0.25, 0.62),
        }, time.time())
        self._active_bucket()["fish"].append(fish)
        self._record_codex(sid, variant="normal", stage=0)
        stats = self.state.setdefault("stats", {})
        stats["fusion_count"] = int(stats.get("fusion_count", 0) or 0) + 1

        extra_note = "（未鑑定幼魚，長大揭曉品質！）"

        # Elder Alchemy Turtle: 15% base twin hatch (scales with pet level up to 40%)
        twin_chance = min(0.40, 0.15 * self.get_pet_power_mult("pet_turtle_master"))
        if self.has_equipped_pet("pet_turtle_master", active) and self.rng.random() < twin_chance:
            twin_ok, _twin_msg = self._check_slot_capacity(active, sid)
            if twin_ok:
                uid2 = f"f_{self.state['next_fish_uid']}"
                self.state["next_fish_uid"] = int(self.state["next_fish_uid"]) + 1
                twin = _ensure_fish_profile({
                    "uid": uid2, "species_id": sid, "stage": 0, "variant": "normal",
                    "quality": None, "quality_revealed": False, "hidden_quality": None,
                    "from_fusion": True, "star_level": 0, "upgrade_pity": 0,
                    "food_eaten": 0, "drops_produced": 0,
                    "cooldown_remain": float(spec["drop"]["base_cooldown_sec"]),
                    "idle_hunger_sec": 0.0, "hungry": False,
                    "x_norm": self.rng.uniform(0.2, 0.8), "y_norm": self.rng.uniform(0.25, 0.62),
                }, time.time())
                self._active_bucket()["fish"].append(twin)
                self._record_codex(sid, variant="normal", stage=0)
                extra_note += "（鍊金龜雙生奇蹟！）"
            else:
                self.economy.add_currency(self.state, shells=1500)
                extra_note += "（雙生滿缸折現 +1,500 海貝）"

        self._sync_active_mirrors()
        return True, msg + extra_note, fish

    def get_fish_sell_value(self, fish: dict[str, Any]) -> dict[str, int]:
        spec = self.fish_by_id.get(fish.get("species_id", ""), {})
        raw_shells = int(((spec.get("cost") or {}).get("shells", 0)) or 0)
        base = max(60, raw_shells)
        stage = int(fish.get("stage", 0) or 0)
        if stage >= 3:
            mult, pearls = 2.60, 3
        elif stage == 2:
            mult, pearls = 1.85, 1
        elif stage == 1:
            mult, pearls = 1.15, 0
        else:
            mult, pearls = 0.60, 0
        variant = str(fish.get("variant") or "normal")
        if variant == "crystal":
            mult *= 1.60
        elif variant == "shiny":
            mult *= 1.35
        shells = max(30, int(round(base * mult)))
        return {"shells": shells, "star_pearls": pearls}

    def sell_fish(self, fish_uid: str) -> tuple[bool, str, dict[str, int] | None]:
        total_fish = sum(
            len((self.state["tanks"].get(tid) or {}).get("fish") or [])
            for tid in self.state.get("unlocked_tanks", [])
        )
        if total_fish <= 1:
            return False, "最後一條魚不能販售，請先購買新魚再出售", None
        b = self._active_bucket()
        for idx, fish in enumerate(b["fish"]):
            if fish.get("uid") != fish_uid:
                continue
            spec = self.fish_by_id.get(fish["species_id"], {})
            payout = self.get_fish_sell_value(fish)
            name = (fish.get("nickname") or "").strip() or spec.get("name", fish["species_id"])
            b["fish"].pop(idx)
            self.economy.add_currency(
                self.state,
                shells=payout["shells"],
                star_pearls=payout["star_pearls"],
            )
            self._sync_active_mirrors()
            extra = f" + {payout['star_pearls']} 星輝珍珠" if payout["star_pearls"] > 0 else ""
            return True, f"已販售 {name}！獲得 {payout['shells']} 海貝幣{extra}", payout
        return False, "找不到該條魚", None

    def sell_fish_batch(self, fish_uids: list[str]) -> tuple[bool, str, dict[str, Any] | None]:
        """Batch-sell selected fish from the active tank with last-fish protection."""
        wanted: list[str] = []
        seen: set[str] = set()
        for raw_uid in fish_uids or []:
            uid = str(raw_uid or "").strip()
            if uid and uid not in seen:
                seen.add(uid)
                wanted.append(uid)
        if not wanted:
            return False, "請先選取至少 1 條魚", None

        b = self._active_bucket()
        matched = [f for f in b["fish"] if f.get("uid") in seen]
        if not matched:
            return False, "找不到可販售的魚隻", None

        total_fish = sum(
            len((self.state["tanks"].get(tid) or {}).get("fish") or [])
            for tid in self.state.get("unlocked_tanks", [])
        )
        if total_fish - len(matched) < 1:
            return False, "至少須保留 1 條魚，請取消勾選至少 1 條再販售", None

        total_shells = 0
        total_pearls = 0
        sold_uids: set[str] = set()
        for fish in matched:
            payout = self.get_fish_sell_value(fish)
            total_shells += int(payout["shells"])
            total_pearls += int(payout["star_pearls"])
            sold_uids.add(str(fish["uid"]))

        b["fish"] = [f for f in b["fish"] if str(f.get("uid")) not in sold_uids]
        self.economy.add_currency(
            self.state,
            shells=total_shells,
            star_pearls=total_pearls,
        )
        self._sync_active_mirrors()
        extra = f" + {total_pearls} 星輝珍珠" if total_pearls > 0 else ""
        msg = f"已批次放生販售 {len(sold_uids)} 條魚！獲得 {total_shells:,} 海貝幣{extra}"
        return True, msg, {
            "sold_count": len(sold_uids),
            "shells": total_shells,
            "star_pearls": total_pearls,
            "sold_uids": sorted(sold_uids),
        }

    def release_fish_for_astral(self, fish_uid: str) -> tuple[bool, str]:
        active = self.state["active_tank"]
        b = self._active_bucket()
        for idx, fish in enumerate(b["fish"]):
            if fish.get("uid") != fish_uid:
                continue
            if int(fish.get("stage", 0)) < 2:
                return False, "僅皇冠魚可放歸大海昇華星輝"
            sid = fish["species_id"]
            b["fish"].pop(idx)
            essence_gain = 10 + (5 if fish.get("variant") in ("shiny", "crystal") else 0)
            if self.has_equipped_pet("pet_shrimp_artisan", active):
                essence_gain = int(round(essence_gain * (1.0 + 0.20 * self.get_pet_power_mult("pet_shrimp_artisan"))))
            shell_refund = 0
            if self.has_equipped_pet("pet_phoenix_fish", active):
                essence_gain += 1
                shell_refund = 2000
            self.economy.add_currency(self.state, shells=shell_refund, abyssal_essence=essence_gain)
            stars = self.state.setdefault("species_stars", {})
            stars[sid] = int(stars.get(sid, 0)) + 1
            self._record_codex(sid, variant=fish.get("variant", "normal"), stage=2, astral=True)
            self._sync_active_mirrors()
            extra = f"、返還 {shell_refund} 海貝" if shell_refund > 0 else ""
            return True, f"已放歸大海！獲得 {essence_gain} 深淵精華{extra}，該魚種永久 +5% 產值"
        return False, "找不到該條魚"

    def _auto_claim_ready_orders(self, active: str) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        extra = self._daily_order_extra_slots()
        orders = self.economy.ensure_daily_orders(self.state, extra_slots=extra)
        inv = self.state.get("inventory") or {}
        for ord_item in orders:
            if ord_item.get("claimed"):
                continue
            if int(inv.get(ord_item["item_id"], 0)) >= int(ord_item["required_qty"]):
                ok, msg, lv_ev = self.claim_order(ord_item["order_id"])
                if ok:
                    out.append({
                        "type": "order_auto_claimed",
                        "order_id": ord_item["order_id"],
                        "msg": msg,
                        "level_events": lv_ev,
                    })
        return out

    def tick(self, dt: float) -> list[dict[str, Any]]:
        """Headless tick across ALL unlocked tanks; emit UI events for active tank."""
        step = max(0.0, min(5.0, float(dt)))
        out: list[dict[str, Any]] = []
        self.input_proc.tick(step)
        active = self.state["active_tank"]

        for tid in self.state["unlocked_tanks"]:
            b = self.state["tanks"][tid]
            if self.has_equipped_pet("pet_orb_spirit", tid):
                b["water_quality"] = 100.0
                b["algae_level"] = 0.0
            else:
                decay_rate = 0.04 * (0.45 if self.has_equipped_pet("pet_shrimp_bubbles", tid) else 1.0)
                b["water_quality"] = max(35.0, float(b["water_quality"]) - decay_rate * step)
                if b["water_quality"] < 85.0:
                    b["algae_level"] = min(100.0, float(b["algae_level"]) + 0.08 * step)
                if self.has_equipped_pet("pet_frog_lotus", tid):
                    b["water_quality"] = max(92.0, float(b["water_quality"]))
                    b["algae_level"] = min(5.0, float(b["algae_level"]))

            new_drops = self._advance_fish_cooldowns(step, tank_id=tid)
            if tid == active:
                for drop in new_drops:
                    out.append({"type": "drop_spawned", "drop": drop})

            hunger_rate = 0.5 if self.has_equipped_pet("pet_turtle_chrono", tid) else 1.0
            for fish in b["fish"]:
                fish["idle_hunger_sec"] = float(fish.get("idle_hunger_sec", 0.0)) + step * hunger_rate
                if fish["idle_hunger_sec"] >= HUNGER_IDLE_SEC:
                    fish["hungry"] = True

            # Auto-collectors: Stinky, Porter Crab, Mecha Octo, Orb Spirit
            if (
                self.has_equipped_pet("pet_snail_stinky", tid)
                or self.has_equipped_pet("pet_crab_porter", tid)
                or self.has_equipped_pet("pet_mecha_octo", tid)
                or self.has_equipped_pet("pet_orb_spirit", tid)
            ) and b["pending_drops"]:
                drop = b["pending_drops"][0]
                ok, payload = self.collect_drop(drop["drop_id"], tank_id=tid)
                if ok and payload:
                    if self.has_equipped_pet("pet_snail_stinky", tid) and not payload.get("is_star_pearl"):
                        snail_lv = self.get_pet_level("pet_snail_stinky")
                        if snail_lv > 1:
                            bonus = max(1, int(round(int(payload.get("shell_value", 0)) * 0.02 * (snail_lv - 1))))
                            self.economy.add_currency(self.state, shells=bonus)
                            payload["shell_value"] = int(payload.get("shell_value", 0)) + bonus
                            payload["snail_bonus_shells"] = bonus
                    if tid == active:
                        out.append({"type": "auto_collect", **payload})

            # Oyster Mama / clam_niko giant pearl periodic incubation
            if self.has_equipped_pet("pet_clam_niko", tid):
                self._oyster_cd -= step * self.get_pet_power_mult("pet_clam_niko")
                if self._oyster_cd <= 0.0:
                    self._oyster_cd = float(self.pets_by_id["pet_clam_niko"]["params"].get("giant_pearl_cd_sec", 14400))
                    val = int(round(int(self.pets_by_id["pet_clam_niko"]["params"].get("giant_pearl_value", 2400)) * self.get_pet_power_mult("pet_clam_niko")))
                    self.economy.add_currency(self.state, shells=val, star_pearls=1)
                    if tid == active:
                        out.append({"type": "oyster_giant_pearl", "shells": val})

            # Magnet starfish periodic full-tank collect
            if self.has_equipped_pet("pet_starfish_magnet", tid) and b["pending_drops"]:
                self._magnet_cd -= step
                if self._magnet_cd <= 0.0:
                    base_pull = float(self.pets_by_id["pet_starfish_magnet"]["params"].get("pull_interval_sec", 35))
                    self._magnet_cd = max(15.0, base_pull / self.get_pet_power_mult("pet_starfish_magnet"))
                    for d in list(b["pending_drops"]):
                        self.collect_drop(d["drop_id"], tank_id=tid)
                    if tid == active:
                        out.append({"type": "magnet_pull"})

            # Seahorse Feeder periodic auto-feed pellets
            if tid == active and self.has_equipped_pet("pet_seahorse_feeder", tid):
                self._feeder_cd -= step * self.get_pet_power_mult("pet_seahorse_feeder")
                if self._feeder_cd <= 0.0:
                    self._feeder_cd = float(
                        self.pets_by_id["pet_seahorse_feeder"]["params"].get("auto_feed_interval_sec", 45)
                    )
                    out.append({"type": "auto_feed", "count": 1, "golden": self.input_proc.fever_remaining > 0.0})

            # Sakura Butterfly passive petal-to-shell trickle in Sakura Garden
            if tid == "tank04_sakura" and self.has_equipped_pet("pet_butterfly_sakura", tid):
                self._sakura_petal_cd -= step
                if self._sakura_petal_cd <= 0.0:
                    self._sakura_petal_cd = 20.0
                    gain = int(round(15 * self.get_pet_power_mult("pet_butterfly_sakura")))
                    self.economy.add_currency(self.state, shells=gain)
                    if tid == active:
                        out.append({"type": "sakura_petal_shells", "shells": gain})

            # Octo Post auto-claim ready daily orders
            if self.has_equipped_pet("pet_octo_post", tid):
                out.extend(self._auto_claim_ready_orders(active))

        # Advance treasure fusion pods
        out.extend(self.fusion.advance(self.state, step))

        # Random playful & drifting lucky events (accelerated by puffin scout; auto-chased by Blade, Punch Penguin, or Orb Spirit)
        ev_step = step * 1.35 if self.has_equipped_pet("pet_puffin_scout", active) else step
        ev_msgs = self.events.tick(ev_step)
        out.extend(ev_msgs)
        if self.events.active_events:
            ev = self.events.active_events[0]
            if self.has_equipped_pet("pet_penguin_punch", active):
                done, reward = self.events.hit_event(ev["uid"], bonus_mult=3)
                if done and reward:
                    self.economy.add_currency(self.state, shells=reward["shells"], star_pearls=reward["star_pearls"])
                    self.progression.add_exp(self.state, reward["exp"])
                    if int(reward.get("time_springs", 0)) > 0:
                        self.state["time_springs"] = int(self.state.get("time_springs", 0) or 0) + int(reward["time_springs"])
                    out.append({"type": "random_event_cleared", **reward})
            elif self.has_equipped_pet("pet_swordfish_blade", active) or self.has_equipped_pet("pet_orb_spirit", active):
                done, reward = self.events.hit_event(ev["uid"], bonus_mult=1)
                if done and reward:
                    self.economy.add_currency(self.state, shells=reward["shells"], star_pearls=reward["star_pearls"])
                    self.progression.add_exp(self.state, reward["exp"])
                    if int(reward.get("time_springs", 0)) > 0:
                        self.state["time_springs"] = int(self.state.get("time_springs", 0) or 0) + int(reward["time_springs"])
                    out.append({"type": "random_event_cleared", **reward})

        # Auto-rotate unlocked tanks if configured
        rotate_min = int((self.state.get("settings") or {}).get("auto_rotate_min", 0) or 0)
        unlocked = self.state.get("unlocked_tanks", [])
        if rotate_min > 0 and len(unlocked) >= 2:
            self._auto_rotate_elapsed += step
            if self._auto_rotate_elapsed >= rotate_min * 60.0:
                self._auto_rotate_elapsed = 0.0
                idx = unlocked.index(active) if active in unlocked else 0
                next_tid = unlocked[(idx + 1) % len(unlocked)]
                ok_sw, _ = self.switch_tank(next_tid)
                if ok_sw:
                    tname = self.tanks_by_id.get(next_tid, {}).get("name", next_tid)
                    out.append({"type": "tank_auto_rotated", "tank_id": next_tid, "tank_name": tname})

        self._sync_active_mirrors()
        return out

    def apply_input_event(
        self,
        event_type: str,
        now: float,
        value: float = 1.0,
        shortcut_id: str = "",
    ) -> dict[str, Any]:
        active = self.state["active_tank"]
        b = self._active_bucket()
        volt_bonus = (
            float(self.pets_by_id["pet_jelly_volt"]["params"].get("fever_bonus_sec", 3.0))
            * self.get_pet_power_mult("pet_jelly_volt")
            if self.has_equipped_pet("pet_jelly_volt", active)
            else 0.0
        )

        delta = self.input_proc.process_event(
            event_type=event_type,
            now=now,
            value=value,
            shortcut_id=shortcut_id,
            volt_bonus_sec=volt_bonus + self.talents.get_bonus(self.state, "n5_fever_extend"),
            combo_timeout_bonus=self.talents.get_bonus(self.state, "n2_combo_flow"),
            key_cdr_mult=1.0 + self.talents.get_bonus(self.state, "n1_breeze_key"),
            deep_current_mult=1.0 + self.talents.get_bonus(self.state, "n3_scroll_wave"),
        )
        ui_events: list[dict[str, Any]] = []
        if not delta["accepted"]:
            return {"delta": delta, "events": ui_events}
        # North n6_starlight_trail: typing bubbles occasionally crystallize into bonus shells
        trail_chance = self.talents.get_bonus(self.state, "n6_starlight_trail")
        if event_type == "key" and trail_chance > 0.0 and self.rng.random() < trail_chance:
            bonus_sh = max(5, int(self.state.get("level", 1) or 1) * 4)
            self.economy.add_currency(self.state, shells=bonus_sh)
            ui_events.append({"type": "starlight_trail_shell", "shells": bonus_sh})

        self._ensure_daily_rollover()
        stats = self.state.setdefault("stats", {})
        is_night = self._is_night_time()

        if event_type in ("key", "enter", "backspace"):
            stats["total_keys"] = int(stats.get("total_keys", 0)) + 1
            stats["daily_keys"] = int(stats.get("daily_keys", 0)) + 1
            self._record_daily_history(keys=1)
            if self.has_equipped_pet("pet_clam_niko", active):
                self._oyster_cd = max(0.0, self._oyster_cd - 8.0)
            if self.has_equipped_pet("pet_dolphin_echo", active):
                focus_gain = 1.2 * (
                    2.0 * self.get_pet_power_mult("pet_fox_lantern")
                    if (is_night and self.has_equipped_pet("pet_fox_lantern", active))
                    else 1.0
                )
                self._focus_sec += focus_gain
                goal = float(self.pets_by_id["pet_dolphin_echo"]["params"].get("focus_goal_sec", 1500))
                if self._focus_sec >= goal:
                    self._focus_sec -= goal
                    cs = int(round(
                        int(self.pets_by_id["pet_dolphin_echo"]["params"].get("chest_shells", 2200))
                        * self.get_pet_power_mult("pet_dolphin_echo")
                    ))
                    cp = int(self.pets_by_id["pet_dolphin_echo"]["params"].get("chest_pearls", 2))
                    self.economy.add_currency(self.state, shells=cs, star_pearls=cp)
                    stats["pomodoro_count"] = int(stats.get("pomodoro_count", 0)) + 1
                    self._record_daily_history(pomodoros=1)
                    ui_events.append({"type": "dolphin_chest", "shells": cs, "star_pearls": cp})
                    dm = self._award_daily_milestone("pomodoro", 360)
                    if dm:
                        ui_events.append(dm)
            if self.has_equipped_pet("pet_sneezy_prophet", active):
                self._sneezy_keys += 1
                if self._sneezy_keys >= 50:
                    self._sneezy_keys = 0
                    adults = [f for f in b["fish"] if int(f.get("stage", 0)) >= 1]
                    sneezy_pct = 0.01 * self.get_pet_power_mult("pet_sneezy_prophet")
                    for f in adults:
                        base_cd = float(self.fish_by_id[f["species_id"]]["drop"]["base_cooldown_sec"])
                        f["cooldown_remain"] = max(1.0, float(f.get("cooldown_remain", base_cd)) - base_cd * sneezy_pct)
                    ui_events.append({"type": "sneezy_burst"})
        elif event_type == "click":
            stats["total_clicks"] = int(stats.get("total_clicks", 0)) + 1
            stats["daily_clicks"] = int(stats.get("daily_clicks", 0)) + 1
            self._record_daily_history(clicks=1)
        elif event_type == "shortcut":
            ui_events.append({"type": "shortcut_pulse", "shortcut_id": shortcut_id})
            if shortcut_id in ("ctrl_s", "alt_tab") and self.has_pet_anywhere("pet_turtle_chrono"):
                for tid in self.state.get("unlocked_tanks", []):
                    if tid != active:
                        self._advance_fish_cooldowns(300.0, tank_id=tid)
            if shortcut_id in ("ctrl_c", "ctrl_v") and self.has_equipped_pet("pet_seahorse_alche", active):
                if self.state.get("fusion_pods"):
                    ui_events.extend(self.fusion.advance(self.state, 90.0))
            if shortcut_id == "alt_tab" and self.has_pet_anywhere("pet_octo_post"):
                for tid in self.state.get("unlocked_tanks", []):
                    if tid == active:
                        continue
                    tb = self.state["tanks"].get(tid) or {}
                    for d in list(tb.get("pending_drops") or []):
                        self.collect_drop(d["drop_id"], tank_id=tid)
        elif event_type == "mouse_move":
            if self.has_equipped_pet("pet_starfish_magnet", active):
                self._magnet_cd = max(0.0, self._magnet_cd - 3.5)
            ui_events.append({"type": "mouse_mote"})

        if delta["combo"] > int(stats.get("best_combo", 0)):
            stats["best_combo"] = delta["combo"]
        if delta["combo"] >= 30:
            dm = self._award_daily_milestone("combo30", 120)
            if dm:
                ui_events.append(dm)

        # Night IE boost when Angler Lumen equipped (20:00 - 06:00 or night mode)
        night_mult = 1.0
        if self.has_equipped_pet("pet_anglerfish_lumen", active) and is_night:
            night_mult = 1.0 + 0.30 * self.get_pet_power_mult("pet_anglerfish_lumen")
        if self.has_equipped_pet("pet_turtle_chrono", active):
            night_mult *= 1.10

        for fish in b["fish"]:
            if fish.get("hungry"):
                fish["idle_hunger_sec"] = max(0.0, float(fish.get("idle_hunger_sec", 0.0)) - 20.0)
                if fish["idle_hunger_sec"] < HUNGER_IDLE_SEC:
                    fish["hungry"] = False

        if delta["cdr_sec"] > 0.0:
            for drop in self._advance_fish_cooldowns(delta["cdr_sec"] * night_mult, tank_id=active):
                ui_events.append({"type": "drop_spawned", "drop": drop})
            if self.state.get("fusion_pods"):
                f_boost = delta["cdr_sec"] * (
                    1.0 + 0.50 * self.get_pet_power_mult("pet_seahorse_alche")
                    if self.has_equipped_pet("pet_seahorse_alche", active)
                    else 1.0
                )
                ui_events.extend(self.fusion.advance(self.state, f_boost))

        if delta["trigger_fever"]:
            stats["fever_count"] = int(stats.get("fever_count", 0)) + 1
            ui_events.append({"type": "fever", "duration": self.input_proc.fever_remaining})
            active_sets = self.get_active_sets(active)
            if active_sets:
                bonus_shells = 120 if "atlantis_ruins" in active_sets else 0
                if bonus_shells > 0:
                    self.economy.add_currency(self.state, shells=bonus_shells)
                ui_events.append({"type": "set_synergy_fx", "sets": active_sets, "bonus_shells": bonus_shells})
            dm = self._award_daily_milestone("fever", 240)
            if dm:
                ui_events.append(dm)

        if delta["auto_feed_count"] > 0:
            ui_events.append({"type": "auto_feed", "count": delta["auto_feed_count"], "golden": delta["fever_active"]})

        if delta["purify_power"] > 0.0:
            bonus_mult = (
                2.0 * self.get_pet_power_mult("pet_shrimp_bubbles")
                if self.has_equipped_pet("pet_shrimp_bubbles", active)
                else 1.0
            )
            gain = delta["purify_power"] * bonus_mult
            b["water_quality"] = min(100.0, float(b["water_quality"]) + gain)
            b["algae_level"] = max(0.0, float(b["algae_level"]) - gain * 2.5)
            ui_events.append({"type": "purify", "water_quality": round(b["water_quality"], 1)})

        if delta["trigger_enter_finisher"]:
            push_sec = max(30.0, min(180.0, 30.0 + delta["enter_combo"] * 3.0))
            if "超導電網" in self.get_active_synergies(active):
                push_sec *= 1.5 * (1.0 + self.talents.get_bonus(self.state, "w2_pet_bond"))
            crit_chance = 0.15
            crit = delta["enter_combo"] >= 25 and self.rng.random() < crit_chance
            # North n4_enter_bloom: grant bonus growth progress to babies on Enter firework
            bloom_pct = self.talents.get_bonus(self.state, "n4_enter_bloom")
            if bloom_pct > 0.0:
                for f in b["fish"]:
                    if int(f.get("stage", 0)) == 0:
                        f["growth_exp"] = int(f.get("growth_exp", 0)) + max(1, int(round(bloom_pct * 2)))
            clank_active = self.has_equipped_pet("pet_crab_clank", active)
            narwhal_active = self.has_equipped_pet("pet_narwhal_lance", active)
            dbl_chance = (
                min(
                    0.35,
                    float(self.pets_by_id["pet_crab_clank"]["params"].get("double_drop_chance", 0.10))
                    * self.get_pet_power_mult("pet_crab_clank"),
                )
                if clank_active
                else 0.0
            )
            if crit and narwhal_active:
                push_sec *= 2.0
                dbl_chance += 0.50
            adults = [f for f in b["fish"] if int(f.get("stage", 0)) >= 1]
            if adults:
                target = min(adults, key=lambda f: float(f.get("cooldown_remain", 99999)))
                target["cooldown_remain"] = 0.0 if crit else max(0.0, float(target["cooldown_remain"]) - push_sec)
                if target["cooldown_remain"] <= 0.0:
                    for drop in self._advance_fish_cooldowns(0.1, tank_id=active, double_chance=dbl_chance):
                        ui_events.append({"type": "drop_spawned", "drop": drop})
                ui_events.append({
                    "type": "enter_finisher",
                    "target_uid": target["uid"],
                    "push_sec": round(push_sec, 1),
                    "crit": crit,
                    "clank_sonar": clank_active,
                })
            # North Keystone: Tidal Duet (25% double golden tsunami: -30s all & 3-6 free shells)
            if self.talents.is_keystone_active(self.state, "n7_keystone_duet") and self.rng.random() < self.talents.get_bonus(self.state, "n7_keystone_duet"):
                for drop in self._advance_fish_cooldowns(30.0, tank_id=active):
                    ui_events.append({"type": "drop_spawned", "drop": drop})
                duet_count = self.rng.randint(3, 6)
                duet_shells = duet_count * max(20, int(self.state.get("level", 1) or 1) * 15)
                self.economy.add_currency(self.state, shells=duet_shells)
                ui_events.append({"type": "tidal_duet", "count": duet_count, "shells": duet_shells})
            if clank_active:
                pct = (
                    float(self.pets_by_id["pet_crab_clank"]["params"].get("cdr_percent", 0.01))
                    * self.get_pet_power_mult("pet_crab_clank")
                )
                for f in adults:
                    base_cd = float(self.fish_by_id[f["species_id"]]["drop"]["base_cooldown_sec"])
                    f["cooldown_remain"] = max(1.0, float(f["cooldown_remain"]) - base_cd * pct)

        if delta["trigger_volt_lightning"] and self.has_equipped_pet("pet_jelly_volt", active):
            params = self.pets_by_id["pet_jelly_volt"]["params"]
            cdr_sec = float(params.get("lightning_cdr_sec", 600)) * self.get_pet_power_mult("pet_jelly_volt")
            targets_n = int(params.get("lightning_targets", 2))
            adults = [f for f in b["fish"] if int(f.get("stage", 0)) >= 1]
            if adults:
                picked = self.rng.sample(adults, min(targets_n, len(adults)))
                for f in picked:
                    f["cooldown_remain"] = max(0.0, float(f["cooldown_remain"]) - cdr_sec)
                for drop in self._advance_fish_cooldowns(0.05, tank_id=active):
                    ui_events.append({"type": "drop_spawned", "drop": drop})
                ui_events.append({"type": "volt_lightning", "targets": [f["uid"] for f in picked], "cdr_sec": cdr_sec})

        if delta["trigger_deep_current"]:
            if self.has_equipped_pet("pet_dragonfly_dew", active):
                self.input_proc.deep_current_remaining += 5.0 * self.get_pet_power_mult("pet_dragonfly_dew")
            ui_events.append({
                "type": "deep_current",
                "duration": self.input_proc.deep_current_remaining,
                "snail_turbo": self.has_equipped_pet("pet_snail_stinky", active),
            })

        self._sync_active_mirrors()
        return {"delta": delta, "events": ui_events}

    def feed_fish(self, fish_uid: str, golden: bool = False) -> dict[str, Any]:
        b = self._active_bucket()
        active = self.state["active_tank"]
        now = time.time()
        for fish in b["fish"]:
            if fish["uid"] != fish_uid:
                continue
            cd_until = float(fish.get("feeding_cd_until", 0.0) or 0.0)
            if cd_until > now:
                return {
                    "ok": False,
                    "reason": "feeding_cd",
                    "fish_uid": fish_uid,
                    "cd_remaining": round(cd_until - now, 1),
                }

            food_lv = self.get_food_level()
            cd_shift = (food_lv - 1) * 0.5
            fish["idle_hunger_sec"] = 0.0
            fish["hungry"] = False
            cd_duration = self.rng.uniform(20.0 - cd_shift, 30.0 - cd_shift)
            fish["feeding_cd_until"] = now + cd_duration

            gain = 2 if golden else 1
            if food_lv >= 5:
                gain += 1
            if self.input_proc.deep_current_remaining > 0.0:
                gain += 2 if self.has_equipped_pet("pet_turtle_chrono", active) else 1
            if self.has_equipped_pet("pet_seahorse_feeder", active) and self.rng.random() < min(0.65, 0.28 * self.get_pet_power_mult("pet_seahorse_feeder")):
                gain *= 2
            if active == "tank04_sakura" and self.has_equipped_pet("pet_koi_spirit", active):
                if self.rng.random() < min(0.50, 0.20 * self.get_pet_power_mult("pet_koi_spirit")):
                    gain += 1
            fish["food_eaten"] = int(fish.get("food_eaten", 0)) + gain
            fish["growth_exp"] = int(fish.get("growth_exp", 0)) + gain
            fish["total_feeds"] = int(fish.get("total_feeds", 0)) + 1
            lv_events: list[dict[str, Any]] = []

            evolved = False
            cdr_sec = 0.0
            spawned_drops: list[dict[str, Any]] = []
            spec = self.fish_by_id[fish["species_id"]]
            base_cd = float(spec["drop"]["base_cooldown_sec"])
            prev_stage = int(fish.get("stage", 0))

            revealed_info = None
            if prev_stage == 0 and fish["growth_exp"] >= int(spec.get("growth_food_needed", 4)):
                fish["stage"] = 1
                fish["cooldown_remain"] = base_cd
                evolved = True
                revealed_info = self._reveal_fish_quality(fish, active)
            elif prev_stage >= 1:
                digest_mult = 1.0 + self.talents.get_bonus(self.state, "e5_feed_digest")
                base_cdr = self.rng.uniform(600.0, 900.0) if golden else self.rng.uniform(180.0, 300.0)
                cdr_sec = base_cdr * (1.0 + (food_lv - 1) * 0.08) * digest_mult
                fish["cooldown_remain"] = float(fish.get("cooldown_remain", base_cd)) - cdr_sec
                while fish["cooldown_remain"] <= 0.0:
                    fish["cooldown_remain"] += base_cd
                    created = self._create_drop(active, fish)
                    spawned_drops.extend(created)
                    for d in created:
                        lv_events.extend(d.get("level_events") or [])
                if int(fish.get("stage", 0)) == 1 and int(fish.get("drops_produced", 0)) >= int(spec.get("crown_drops_needed", 12)):
                    fish["stage"] = 2
                    evolved = True
                    q = fish.get("quality") if fish.get("quality_revealed") else "normal"
                    self._record_codex_v2(fish["species_id"], q, crowned=True)
                    self._record_codex(fish["species_id"], variant=str(fish.get("variant", "normal")), stage=2)

            self._sync_active_mirrors()
            return {
                "ok": True,
                "fish_uid": fish_uid,
                "stage": fish["stage"],
                "evolved": evolved,
                "quality_revealed": revealed_info,
                "feeding_cd_sec": round(cd_duration, 1),
                "feeding_cd_until": fish["feeding_cd_until"],
                "cdr_sec": round(cdr_sec, 1),
                "cdr_label": f"-{int(round(cdr_sec / 60.0))}m" if cdr_sec > 0.0 else "",
                "spawned_drops": spawned_drops,
                "level_events": lv_events,
            }
        return {"ok": False, "reason": "not_found"}

    def rename_fish(self, fish_uid: str, nickname: str) -> tuple[bool, str]:
        cleaned = str(nickname or "").strip()[:16]
        b = self._active_bucket()
        for fish in b["fish"]:
            if fish["uid"] == fish_uid:
                fish["nickname"] = cleaned
                self._sync_active_mirrors()
                label = cleaned if cleaned else self.fish_by_id[fish["species_id"]]["name"]
                return True, f"已更名為：{label}"
        return False, "找不到該條魚"

    def collect_drop(self, drop_id: str, tank_id: str | None = None) -> tuple[bool, dict[str, Any] | None]:
        tid = tank_id or self.state["active_tank"]
        bucket = self.state["tanks"][tid]
        drops = bucket["pending_drops"]
        for idx, drop in enumerate(drops):
            if drop["drop_id"] != drop_id:
                continue
            drops.pop(idx)
            owner_uid = drop.get("fish_uid")
            owner_fish = next((f for f in bucket["fish"] if f.get("uid") == owner_uid), None)
            if drop["is_star_pearl"]:
                self.economy.add_currency(self.state, star_pearls=1)
                if owner_fish is not None:
                    owner_fish["total_value_pearls"] = int(owner_fish.get("total_value_pearls", 0)) + 1
            else:
                val = int(drop["shell_value"])
                self.economy.add_currency(self.state, shells=val)
                self.economy.add_item(self.state, drop["item_id"], 1)
                if owner_fish is not None:
                    owner_fish["total_value_shells"] = int(owner_fish.get("total_value_shells", 0)) + val
            if drop.get("exp_awarded"):
                lv_events: list[dict[str, Any]] = []
            else:
                lv_events = self.progression.add_exp(self.state, int(drop.get("exp_reward", 0)))
            self._sync_active_mirrors()
            return True, {**drop, "level_events": lv_events}
        return False, None

    def buy_fish(self, species_id: str) -> tuple[bool, str, dict[str, Any] | None]:
        spec = self.fish_by_id.get(species_id)
        if not spec:
            return False, "找不到魚種", None
        if not self.is_shop_fish(spec):
            return False, "此主題分館魚種請至融合實驗室合成孵化", None
        lv = int(self.state["level"])
        if not self.progression.is_unlocked(lv, int(spec.get("unlock_level", 1))):
            return False, f"需要飼養員 Lv.{spec['unlock_level']} 解鎖", None
        b = self._active_bucket()
        ok_slot, slot_msg = self._check_slot_capacity(self.state["active_tank"], species_id)
        if not ok_slot:
            return False, slot_msg, None
        max_per_species = spec.get("max_owned_per_tank")
        if isinstance(max_per_species, int) and max_per_species > 0:
            owned_same = sum(1 for f in b["fish"] if f.get("species_id") == species_id)
            if owned_same >= max_per_species:
                return False, f"{spec['name']} 本缸持有已達上限 ({max_per_species} 隻)", None
        eff_cost = self.get_fish_effective_cost(species_id)
        if not self.economy.spend(self.state, eff_cost):
            return False, "海貝幣不足", None

        uid = f"f_{self.state['next_fish_uid']}"
        self.state["next_fish_uid"] = int(self.state["next_fish_uid"]) + 1
        fish = _ensure_fish_profile(
            {
                "uid": uid,
                "species_id": species_id,
                "stage": 0,
                "variant": "normal",
                "quality": None,
                "quality_revealed": False,
                "hidden_quality": None,
                "star_level": 0,
                "upgrade_pity": 0,
                "food_eaten": 0,
                "drops_produced": 0,
                "cooldown_remain": float(spec["drop"]["base_cooldown_sec"]),
                "idle_hunger_sec": 0.0,
                "hungry": False,
                "x_norm": self.rng.uniform(0.2, 0.8),
                "y_norm": self.rng.uniform(0.25, 0.62),
            },
            time.time(),
        )
        b["fish"].append(fish)
        self._sync_active_mirrors()
        return True, f"歡迎未鑑定幼魚：{spec['name']}（養大揭曉品質！）", fish

    def buy_pet(self, pet_id: str) -> tuple[bool, str]:
        spec = self.pets_by_id.get(pet_id)
        if not spec:
            return False, "找不到寵物"
        if pet_id in self.state["owned_pets"]:
            return False, "已擁有此特殊寵物"
        lv = int(self.state["level"])
        if not self.progression.is_unlocked(lv, int(spec.get("unlock_level", 1))):
            return False, f"需要 Lv.{spec['unlock_level']} 解鎖"
        if not self.economy.spend(self.state, spec.get("cost", {})):
            return False, "貨幣不足"
        self.state["owned_pets"].append(pet_id)
        self.state.setdefault("pet_levels", {})[pet_id] = 1
        b = self._active_bucket()
        if len(b["equipped_pets"]) < self.get_effective_pet_cap():
            b["equipped_pets"].append(pet_id)
        self._sync_active_mirrors()
        return True, f"已迎回 {spec['name']}！"

    def toggle_equip_pet(self, pet_id: str) -> tuple[bool, str]:
        if pet_id not in self.state["owned_pets"]:
            return False, "尚未擁有此寵物"
        b = self._active_bucket()
        eq = b["equipped_pets"]
        if pet_id in eq:
            eq.remove(pet_id)
            self._sync_active_mirrors()
            return True, "已讓寵物回巢休息"
        cap = self.get_effective_pet_cap()
        if len(eq) >= cap:
            return False, f"目前寵物槽位上限為 {cap} 隻"
        eq.append(pet_id)
        self._sync_active_mirrors()
        return True, "寵物已進駐水箱！"

    def buy_decor(self, decor_id: str) -> tuple[bool, str]:
        spec = self.decor_by_id.get(decor_id)
        if not spec:
            return False, "找不到裝飾"
        layer = spec.get("slot_layer")
        is_placeable = layer in PLACEABLE_DECOR_LAYERS
        if not is_placeable and decor_id in self.state["owned_decor"]:
            return False, "已擁有此裝飾"
        lv = int(self.state["level"])
        if not self.progression.is_unlocked(lv, int(spec.get("unlock_level", 1))):
            return False, f"需要 Lv.{spec['unlock_level']} 解鎖"
        if not self.economy.spend(self.state, spec.get("cost", {})):
            return False, "海貝幣不足"
        if decor_id not in self.state["owned_decor"]:
            self.state["owned_decor"].append(decor_id)
        inv = self.state.setdefault("decor_inventory", {})
        inv[decor_id] = int(inv.get(decor_id, 0) or 0) + 1
        if is_placeable:
            self.place_decor_instance(decor_id)
            return True, f"已購入並擺放：{spec['name']}（持有 {inv[decor_id]} 件）"
        self.toggle_equip_decor(decor_id)
        return True, f"已購入裝飾：{spec['name']}"

    def toggle_equip_decor(self, decor_id: str) -> tuple[bool, str]:
        if decor_id not in self.state["owned_decor"]:
            return False, "尚未擁有此裝飾"
        spec = self.decor_by_id[decor_id]
        b = self._active_bucket()
        eq = b["equipped_decor"]
        layer = spec["slot_layer"]
        if layer in PLACEABLE_DECOR_LAYERS:
            placed = b.setdefault("placed_decor", [])
            same = [p for p in placed if p.get("decor_id") == decor_id]
            if same:
                ok, msg = self.remove_decor_instance(same[-1]["uid"])
                return ok, msg
            ok, msg, _ = self.place_decor_instance(decor_id)
            return ok, msg

        if decor_id in eq:
            if layer == "substrate":
                return False, "底砂層必須保留一項"
            eq.remove(decor_id)
            self._sync_active_mirrors()
            return True, f"已收起：{spec['name']}"
        slot_idx = spec.get("slot_index", 0)
        eq[:] = [
            oid for oid in eq
            if not (
                self.decor_by_id.get(oid, {}).get("slot_layer") == layer
                and self.decor_by_id.get(oid, {}).get("slot_index", 0) == slot_idx
            )
        ]
        eq.append(decor_id)
        self._sync_active_mirrors()
        return True, f"已擺放：{spec['name']}"

    def place_decor_instance(
        self,
        decor_id: str,
        x_norm: float | None = None,
        y_norm: float | None = None,
        monitor_index: int = 0,
    ) -> tuple[bool, str, dict[str, Any] | None]:
        spec = self.decor_by_id.get(decor_id)
        if not spec or spec.get("slot_layer") not in PLACEABLE_DECOR_LAYERS:
            return False, "此裝飾不支援自由拖曳擺放", None
        inv = self.state.setdefault("decor_inventory", {})
        owned_qty = int(inv.get(decor_id, 1 if decor_id in self.state.get("owned_decor", []) else 0) or 0)
        if owned_qty <= 0:
            return False, "尚未擁有此裝飾", None
        b = self._active_bucket()
        placed = b.setdefault("placed_decor", [])
        if len(placed) >= MAX_PLACED_DECOR_PER_TANK:
            return False, f"單一水箱最多擺放 {MAX_PLACED_DECOR_PER_TANK} 件裝飾", None
        placed_qty = sum(1 for p in placed if p.get("decor_id") == decor_id)
        if placed_qty >= owned_qty:
            return False, f"{spec['name']} 已全部擺出（{placed_qty}/{owned_qty}），可再購買更多！", None

        if x_norm is None:
            spread = (len(placed) * 0.13 + placed_qty * 0.06) % 0.72
            px_norm = 0.14 + spread
        else:
            px_norm = max(0.02, min(0.98, float(x_norm)))
        if y_norm is None:
            py_norm = 0.87 if spec.get("slot_layer") == "midground" else 0.90
        else:
            py_norm = max(0.14, min(0.99, float(y_norm)))

        uid = f"dec_{int(self.state.get('next_decor_uid', 1) or 1)}"
        self.state["next_decor_uid"] = int(self.state.get("next_decor_uid", 1) or 1) + 1
        inst = {
            "uid": uid,
            "decor_id": decor_id,
            "monitor_index": max(0, int(monitor_index or 0)),
            "x_norm": round(px_norm, 4),
            "y_norm": round(py_norm, 4),
            "scale": 1.0,
            "flip_x": False,
        }
        placed.append(inst)
        if decor_id not in b["equipped_decor"]:
            b["equipped_decor"].append(decor_id)
        self._sync_active_mirrors()
        return True, f"已擺放：{spec['name']}（{placed_qty + 1}/{owned_qty}）", inst

    def move_decor_instance(
        self,
        uid: str,
        x_norm: float,
        y_norm: float,
        monitor_index: int | None = None,
    ) -> tuple[bool, str]:
        b = self._active_bucket()
        placed = b.setdefault("placed_decor", [])
        for inst in placed:
            if inst.get("uid") != uid:
                continue
            inst["x_norm"] = round(max(0.02, min(0.98, float(x_norm))), 4)
            inst["y_norm"] = round(max(0.14, min(0.99, float(y_norm))), 4)
            if monitor_index is not None:
                inst["monitor_index"] = max(0, int(monitor_index))
            self._sync_active_mirrors()
            return True, "已更新裝飾位置"
        return False, "找不到該裝飾實例"

    def transform_decor_instance(
        self,
        uid: str,
        scale: float | None = None,
        flip_x: bool | None = None,
    ) -> tuple[bool, str]:
        b = self._active_bucket()
        placed = b.setdefault("placed_decor", [])
        for inst in placed:
            if inst.get("uid") != uid:
                continue
            if scale is not None:
                inst["scale"] = round(max(0.55, min(1.65, float(scale))), 2)
            if flip_x is not None:
                inst["flip_x"] = bool(flip_x)
            self._sync_active_mirrors()
            spec = self.decor_by_id.get(inst.get("decor_id"), {})
            return True, f"已調整：{spec.get('name', '裝飾')}"
        return False, "找不到該裝飾實例"

    def remove_decor_instance(self, uid: str) -> tuple[bool, str]:
        b = self._active_bucket()
        placed = b.setdefault("placed_decor", [])
        for idx, inst in enumerate(placed):
            if inst.get("uid") != uid:
                continue
            removed = placed.pop(idx)
            did = removed.get("decor_id")
            if did and not any(p.get("decor_id") == did for p in placed):
                if did in b["equipped_decor"]:
                    b["equipped_decor"].remove(did)
            self._sync_active_mirrors()
            spec = self.decor_by_id.get(did, {})
            return True, f"已收回：{spec.get('name', '裝飾')}"
        return False, "找不到該裝飾實例"

    def unlock_tank(self, tank_id: str) -> tuple[bool, str]:
        spec = self.tanks_by_id.get(tank_id)
        if not spec:
            return False, "找不到水箱"
        if tank_id in self.state["unlocked_tanks"]:
            return self.switch_tank(tank_id)
        lv = int(self.state["level"])
        if not self.progression.is_unlocked(lv, int(spec.get("unlock_level", 1))):
            return False, f"需要 Lv.{spec['unlock_level']} 解鎖"
        if not self.economy.spend(self.state, spec.get("cost", {})):
            return False, "貨幣不足"
        self.state["unlocked_tanks"].append(tank_id)
        self.state["tanks"][tank_id] = self._new_tank_bucket(tank_id, include_starters=False)
        self.state["active_tank"] = tank_id
        self._sync_active_mirrors()
        return True, f"已開啟新水箱：{spec['name']}"

    def switch_tank(self, tank_id: str) -> tuple[bool, str]:
        if tank_id not in self.state["unlocked_tanks"]:
            return False, "尚未解鎖此水箱"
        self.state["active_tank"] = tank_id
        self._auto_rotate_elapsed = 0.0
        self._sync_active_mirrors()
        return True, f"已切換至：{self.tanks_by_id[tank_id]['name']}"

    def click_random_event(self, event_uid: str) -> tuple[bool, str, dict[str, Any] | None]:
        blade_active = self.has_equipped_pet("pet_swordfish_blade")
        mult = 3 if blade_active else 1
        done, payload = self.events.hit_event(event_uid, bonus_mult=mult)
        if payload is None:
            return False, "", None
        if done:
            if blade_active:
                payload["shells"] = int(round(payload["shells"] * self.get_pet_power_mult("pet_swordfish_blade")))
            self.economy.add_currency(self.state, shells=payload["shells"], star_pearls=payload["star_pearls"])
            self.progression.add_exp(self.state, payload["exp"])
            springs = int(payload.get("time_springs", 0) or 0)
            if springs > 0:
                self.state["time_springs"] = int(self.state.get("time_springs", 0) or 0) + springs
            if payload.get("kind") in ("drifting_chest", "lucky_merchant_bottle"):
                extra = f" / +{springs} 時光發條" if springs > 0 else ""
                return True, f"開啟{payload['name']}！+{payload['shells']} 海貝 / +{payload['star_pearls']} 珍珠{extra}", payload
            return True, f"趕跑{payload['name']}！+{payload['shells']} 海貝 / +{payload['star_pearls']} 珍珠", payload
        return False, f"{payload['name']} ({payload['hits']}/{payload['max_hits']})", payload

    def clean_algae_step(self) -> dict[str, Any]:
        b = self._active_bucket()
        b["water_quality"] = min(100.0, float(b["water_quality"]) + 6.0)
        b["algae_level"] = max(0.0, float(b["algae_level"]) - 18.0)
        self._sync_active_mirrors()
        return {"water_quality": round(b["water_quality"], 1), "algae_level": round(b["algae_level"], 1)}

    def claim_order(self, order_id: str) -> tuple[bool, str, list[dict[str, Any]]]:
        reward_mult = 1.0 + self.talents.get_bonus(self.state, "e3_merchant_favor")
        if self.has_pet_anywhere("pet_crab_porter"):
            reward_mult += 0.08 * self.get_pet_power_mult("pet_crab_porter")
        if self.state.get("active_tank") == "tank03_atlantis":
            reward_mult += 0.15
        bonus_pearls = 1 if self.has_pet_anywhere("pet_puffin_scout") else 0
        ok, msg, order = self.economy.claim_order(
            self.state,
            order_id,
            reward_mult=reward_mult,
            bonus_pearls=bonus_pearls,
            extra_slots=self._daily_order_extra_slots(),
        )
        if not ok or not order:
            return False, msg, []
        exp_mult = (
            1.0 + self.talents.get_bonus(self.state, "e3_merchant_favor") + (
                0.25 * self.get_pet_power_mult("pet_coral_scribe")
                if self.has_pet_anywhere("pet_coral_scribe")
                else 0.0
            )
        )
        lv_events = self.progression.add_exp(self.state, int(round(int(order["reward_exp"]) * exp_mult)))
        return True, msg, lv_events

    def claim_weekly_order(self, order_id: str) -> tuple[bool, str, list[dict[str, Any]]]:
        reward_mult = 1.0 + self.talents.get_bonus(self.state, "e3_merchant_favor")
        if self.has_pet_anywhere("pet_crab_porter"):
            reward_mult += 0.08 * self.get_pet_power_mult("pet_crab_porter")
        exp_mult = (
            1.0 + self.talents.get_bonus(self.state, "e3_merchant_favor") + (
                0.25 * self.get_pet_power_mult("pet_coral_scribe")
                if self.has_pet_anywhere("pet_coral_scribe")
                else 0.0
            )
        )
        bonus_pearls = 1 if self.has_pet_anywhere("pet_puffin_scout") else 0
        ok, msg, order = self.economy.claim_weekly_order(
            self.state,
            order_id,
            bonus_mult=reward_mult,
            exp_mult=exp_mult,
            bonus_pearls=bonus_pearls,
        )
        if not ok or not order:
            return False, msg, []
        lv_events = self.progression.add_exp(self.state, int(order.get("effective_exp", order["reward_exp"])))
        return True, msg, lv_events

    def build_snapshot(self, include_catalogs: bool = True) -> dict[str, Any]:
        self._sync_active_mirrors()
        self._ensure_daily_rollover()
        lv = int(self.state["level"])
        info = self.progression.get_level_info(lv)
        orders = self.economy.ensure_daily_orders(self.state, extra_slots=self._daily_order_extra_slots())
        weekly_orders = self.economy.ensure_weekly_orders(self.state)
        active_tank_spec = self.tanks_by_id.get(self.state["active_tank"], self.tanks_list[0])
        pet_upgrade_costs = {
            pid: self.get_pet_upgrade_cost(pid) for pid in self.state.get("owned_pets", [])
        }
        pet_upgrade_previews = {
            pid: self.get_pet_upgrade_preview(pid) for pid in self.state.get("owned_pets", [])
        }
        val_bd = self.get_value_breakdown()
        if include_catalogs:
            catalogs: dict[str, Any] = {
                "fish": self.fish_list,
                "pets": self.pets_list,
                "decor": self.decor_list,
                "tanks": self.tanks_list,
                "recipes": self.fusion.recipes,
                "talents": self.talents.talents,
                "talent_branches": self.talents.branches,
                "tank": active_tank_spec,
            }
        else:
            catalogs = {"tank": active_tank_spec}
        return {
            "state": {
                **self.state,
                "app_version": self.app_version,
                "talent_points": int(self.state.get("talent_points", 0) or 0),
                "talent_respec_cost": self.talents.get_respec_cost(self.state),
                "reserve_pool": list(self.state.get("reserve_pool") or []),
                "reserve_pool_cap": max(30, int(self.state.get("reserve_pool_cap", 30) or 30)),
                "reserve_pool_next_expand": self.get_reserve_pool_next_expand(),
                "quality_probs": self.get_quality_probabilities(),
                "quality_names": QUALITY_NAMES,
                "fusion_only_pavilions": sorted(FUSION_ONLY_PAVILIONS),
                "scout_speed_mult": round(1.0 + self.talents.get_bonus(self.state, "w4_auto_scout"), 2),
                "fish_upgrade_map": {
                    f["uid"]: self.get_fish_upgrade_info(f["uid"])
                    for f in self._active_bucket()["fish"]
                },
                "v51_migration_notice_seen": bool(self.state.get("v51_migration_notice_seen", True)),
                "v51_welcome_gift_claimed": bool(self.state.get("v51_welcome_gift_claimed", True)),
                "v51_migration_summary": dict(self.state.get("v51_migration_summary") or {}),
                "server_time": time.time(),
                "level_title": info.get("title", ""),
                "next_level_exp": (
                    self.progression.exp_for_next_level(lv + int(self.state.get("transcendence_level", 0) or 0))
                    if lv >= self.progression.max_level
                    else self.progression.exp_for_next_level(lv)
                ),
                "max_level": self.progression.max_level,
                "fish_cap": self.get_effective_fish_cap(),
                "pet_cap": self.get_effective_pet_cap(),
                "slot_counts": self.count_tank_slots(),
                "benthic_slots": self.get_effective_benthic_cap(),
                "benthic_slots_max": BENTHIC_SLOTS_MAX,
                "pelagic_show_slots": self.get_effective_pelagic_show_cap(),
                "pelagic_show_slots_max": PELAGIC_SHOW_SLOTS_MAX,
                "tank_expansion_info": {
                    tid: {
                        **self.get_tank_expansion(tid),
                        "fish_max": TANK_MAX_FISH_BONUS,
                        "pet_max": TANK_MAX_PET_BONUS,
                        "fish_cost": self.get_tank_expansion_cost(tid, "fish"),
                        "pet_cost": self.get_tank_expansion_cost(tid, "pet"),
                        "benthic_slots": self.get_effective_benthic_cap(tid),
                        "benthic_max": BENTHIC_SLOTS_MAX,
                        "benthic_cost": self.get_tank_expansion_cost(tid, "benthic"),
                        "pelagic_show_slots": self.get_effective_pelagic_show_cap(tid),
                        "pelagic_show_max": PELAGIC_SHOW_SLOTS_MAX,
                        "pelagic_show_cost": self.get_tank_expansion_cost(tid, "pelagic_show"),
                        "slot_counts": self.count_tank_slots(tid),
                    }
                    for tid in self.state.get("unlocked_tanks", ["tank01_reef"])
                },
                "beauty_score": self.get_beauty_score(),
                "active_sets": self.get_active_sets(),
                "active_synergies": self.get_active_synergies(),
                "dynamic_fusion_cap_level": self._get_dynamic_fusion_pool()[1],
                "dynamic_fusion_pool_count": len(self._get_dynamic_fusion_pool()[0]),
                "value_mult": val_bd["total"],
                "value_breakdown": val_bd,
                "fish_discount_pct": 10 if self.has_pet_anywhere("pet_tanuki_shell") else 0,
                "pet_upgrade_costs": pet_upgrade_costs,
                "pet_upgrade_previews": pet_upgrade_previews,
                "combo": self.input_proc.combo,
                "combo_mult": round(
                    1.0 if self.input_proc.combo < 10 else (
                        3.0 if self.input_proc.combo >= 100 else (
                            2.0 if self.input_proc.combo >= 60 else (
                                1.5 if self.input_proc.combo >= 30 else 1.2
                            )
                        )
                    ),
                    2,
                ),
                "feed_bar": round(self.input_proc.feed_bar, 1),
                "fever_remaining": round(self.input_proc.fever_remaining, 1),
                "deep_current_remaining": round(self.input_proc.deep_current_remaining, 1),
                "pending_drops": list(self.pending_drops),
                "orders": orders,
                "weekly_orders": weekly_orders,
                "codex_milestones": self.get_codex_milestone_status(),
                "achievements": self.achievements.get_status_list(self.state, self.get_beauty_score()),
                "food_level": self.get_food_level(),
                "food_upgrade_cost": self.get_food_upgrade_cost(),
                "time_springs": max(0, int(self.state.get("time_springs", 0) or 0)),
                "fish_evolution_map": {
                    f["uid"]: self.get_evolution_options(f["uid"])
                    for f in self._active_bucket()["fish"]
                    if int(f.get("stage", 0)) >= 2
                },
                "fish_sell_values": {
                    f["uid"]: self.get_fish_sell_value(f)
                    for f in self._active_bucket()["fish"]
                },
                "active_events": list(self.events.active_events),
                "offline_summary": self.last_offline_summary,
            },
            "catalogs": catalogs,
        }
