"""Atomic dual-backup save manager with forward-compatible schema migrations (v1 -> v2)."""

from __future__ import annotations

import json
import os
import shutil
import threading
import time
from pathlib import Path
from typing import Any, Callable

SCHEMA_VERSION = 16
ALLOWED_TARGET_FPS = (60, 30, 24)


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


def _ensure_fish_profile(fish: dict[str, Any], default_ts: float) -> dict[str, Any]:
    """Backfill raising-profile fields on any legacy fish record with zero data loss."""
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
    return f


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
}


def migrate_save(data: dict[str, Any]) -> dict[str, Any]:
    payload = dict(data)
    version = int(payload.get("schema_version", 0) or 0)
    while version < SCHEMA_VERSION:
        fn = MIGRATIONS.get(version)
        if fn is None:
            payload["schema_version"] = SCHEMA_VERSION
            break
        payload = fn(payload)
        version = int(payload.get("schema_version", version + 1))

    # Backfill raising-profile fields on ALL fish across top-level mirror & every tank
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
            b = dict(bucket)
            if isinstance(b.get("fish"), list):
                b["fish"] = [
                    _ensure_fish_profile(f, now_ts) for f in b["fish"] if isinstance(f, dict)
                ]
            new_tanks[tid] = b
        payload["tanks"] = new_tanks

    settings = dict(payload.get("settings") or {})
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
    """Thread-safe atomic writer with automatic backup & corruption recovery."""

    def __init__(self, save_path: Path) -> None:
        self.save_path = Path(save_path)
        self.tmp_path = self.save_path.with_suffix(".tmp")
        self.bak_path = self.save_path.with_suffix(".bak")
        self._lock = threading.Lock()

    def _read_and_validate(self, path: Path) -> dict[str, Any] | None:
        if not path.is_file():
            return None
        try:
            with path.open("r", encoding="utf-8") as fh:
                data = json.load(fh)
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def load(self) -> tuple[dict[str, Any] | None, str]:
        with self._lock:
            primary = self._read_and_validate(self.save_path)
            if primary is not None:
                return migrate_save(primary), "save.json"
            backup = self._read_and_validate(self.bak_path)
            if backup is not None:
                return migrate_save(backup), "save.bak"
            return None, "new"

    def save(self, state: dict[str, Any]) -> bool:
        if not isinstance(state, dict):
            return False
        payload = dict(state)
        payload["schema_version"] = SCHEMA_VERSION
        payload["last_saved_at"] = time.time()

        with self._lock:
            try:
                self.save_path.parent.mkdir(parents=True, exist_ok=True)
                with self.tmp_path.open("w", encoding="utf-8") as fh:
                    json.dump(payload, fh, ensure_ascii=False, indent=2)
                    fh.flush()
                    os.fsync(fh.fileno())
                if self._read_and_validate(self.tmp_path) is None:
                    if self.tmp_path.exists():
                        self.tmp_path.unlink()
                    return False
                if self.save_path.is_file() and self._read_and_validate(self.save_path) is not None:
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

    def backup_to_appdata(
        self,
        state: dict[str, Any],
        backup_dir: Path | None = None,
        max_keep: int = 5,
    ) -> tuple[bool, Path | None]:
        """Write a rolling backup snapshot to %APPDATA% without touching self.save_path."""
        if not isinstance(state, dict):
            return False, None
        target_dir = (
            Path(backup_dir)
            if backup_dir is not None
            else (
                Path(os.environ.get("APPDATA") or Path.home())
                / "LuminaWallpaperTank"
                / "backups"
            )
        )
        payload = dict(state)
        payload["schema_version"] = SCHEMA_VERSION
        payload["last_saved_at"] = time.time()
        stamp = time.strftime("%Y%m%d_%H%M%S")
        dest = target_dir / f"save_backup_{stamp}.json"
        latest = target_dir / "save_backup.json"
        with self._lock:
            try:
                target_dir.mkdir(parents=True, exist_ok=True)
                raw = json.dumps(payload, ensure_ascii=False, indent=2)
                tmp = target_dir / f".backup_{os.getpid()}_{threading.get_ident()}.tmp"
                tmp.write_text(raw, encoding="utf-8")
                if self._read_and_validate(tmp) is None:
                    tmp.unlink(missing_ok=True)
                    return False, None
                os.replace(tmp, latest)
                shutil.copy2(latest, dest)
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
