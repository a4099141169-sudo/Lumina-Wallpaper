"""Data-driven achievement manager (v3.4+)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class AchievementManager:
    """Evaluates long-term milestones across stats, codex, tanks, and beauty score."""

    def __init__(self, catalog_path: Path) -> None:
        self.catalog_path = Path(catalog_path)
        self.achievements: list[dict[str, Any]] = []
        self.by_id: dict[str, dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.catalog_path.is_file():
            self.achievements = []
            self.by_id = {}
            return
        doc = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        self.achievements = list(doc.get("achievements", []))
        self.by_id = {a["id"]: a for a in self.achievements if a.get("id")}

    @staticmethod
    def _all_fish(state: dict[str, Any]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        tanks = state.get("tanks") or {}
        for bucket in tanks.values():
            if isinstance(bucket, dict):
                for f in bucket.get("fish") or []:
                    if isinstance(f, dict):
                        out.append(f)
        return out

    def compute_metric(self, state: dict[str, Any], metric: str, beauty_score: int = 0) -> int:
        stats = state.get("stats") or {}
        codex = state.get("codex") or {}
        if metric in ("total_keys", "best_combo", "fever_count", "fusion_count", "evolve_count"):
            return int(stats.get(metric, 0) or 0)
        if metric == "codex_count":
            return sum(1 for rec in codex.values() if isinstance(rec, dict) and rec.get("normal"))
        if metric == "unlocked_tanks":
            return len(state.get("unlocked_tanks") or [])
        if metric == "beauty_score":
            return int(beauty_score)

        fish_list = self._all_fish(state)
        if metric == "has_adult":
            return 1 if any(int(f.get("stage", 0)) >= 1 for f in fish_list) else 0
        if metric == "has_crown":
            if any(int(f.get("stage", 0)) >= 2 for f in fish_list):
                return 1
            return 1 if any(isinstance(r, dict) and r.get("crown") for r in codex.values()) else 0
        if metric == "has_astral":
            if any(int(f.get("stage", 0)) >= 3 for f in fish_list):
                return 1
            return 1 if any(isinstance(r, dict) and r.get("astral") for r in codex.values()) else 0
        if metric == "has_shiny":
            if any(f.get("variant") == "shiny" for f in fish_list):
                return 1
            return 1 if any(isinstance(r, dict) and r.get("shiny") for r in codex.values()) else 0
        if metric == "has_crystal":
            if any(f.get("variant") == "crystal" for f in fish_list):
                return 1
            return 1 if any(isinstance(r, dict) and r.get("crystal") for r in codex.values()) else 0
        return 0

    def get_status_list(self, state: dict[str, Any], beauty_score: int = 0) -> list[dict[str, Any]]:
        claimed_set = set(state.get("achievements_claimed") or [])
        out: list[dict[str, Any]] = []
        for a in self.achievements:
            target = max(1, int(a.get("target", 1)))
            cur = self.compute_metric(state, str(a.get("metric", "")), beauty_score=beauty_score)
            is_claimed = a["id"] in claimed_set
            out.append(
                {
                    "id": a["id"],
                    "name": a.get("name", a["id"]),
                    "desc": a.get("desc", ""),
                    "accent": a.get("accent", "#8CE8DF"),
                    "current": min(cur, target),
                    "target": target,
                    "reward_pearls": int(a.get("reward_pearls", 0)),
                    "reward_essence": int(a.get("reward_essence", 0)),
                    "reward_exp": int(a.get("reward_exp", 0)),
                    "ready": cur >= target and not is_claimed,
                    "claimed": is_claimed,
                }
            )
        return out

    def claim(
        self,
        state: dict[str, Any],
        ach_id: str,
        economy: Any,
        progression: Any,
        beauty_score: int = 0,
    ) -> tuple[bool, str, list[dict[str, Any]]]:
        spec = self.by_id.get(ach_id)
        if not spec:
            return False, "找不到該成就", []
        claimed = state.setdefault("achievements_claimed", [])
        if ach_id in claimed:
            return False, "此成就獎勵已領取", []
        target = max(1, int(spec.get("target", 1)))
        cur = self.compute_metric(state, str(spec.get("metric", "")), beauty_score=beauty_score)
        if cur < target:
            return False, f"尚未達成條件（{cur}/{target}）", []
        claimed.append(ach_id)
        pearls = int(spec.get("reward_pearls", 0))
        essence = int(spec.get("reward_essence", 0))
        exp_rw = int(spec.get("reward_exp", 0))
        economy.add_currency(state, star_pearls=pearls, abyssal_essence=essence)
        lv_ev = progression.add_exp(state, exp_rw)
        return True, f"成就達成：{spec['name']}！+{pearls} 珠 / +{essence} 晶粹", lv_ev
