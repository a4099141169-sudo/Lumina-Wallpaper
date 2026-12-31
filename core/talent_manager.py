"""Coral Island Tide Star Chart (28-node talent tree, schema v17)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class TalentManager:
    """Tracks the 28-node Tide Star Chart powered by level-earned talent points."""

    def __init__(self, catalog_path: Path) -> None:
        self.catalog_path = Path(catalog_path)
        self.branches: dict[str, dict[str, Any]] = {}
        self.talents: list[dict[str, Any]] = []
        self.talents_by_id: dict[str, dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.catalog_path.is_file():
            self.branches = {}
            self.talents = []
            self.talents_by_id = {}
            return
        data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        self.branches = dict(data.get("branches") or {})
        self.talents = list(data.get("talents", []))
        self.talents_by_id = {t["id"]: t for t in self.talents}

    def ensure_core_unlocked(self, state: dict[str, Any]) -> None:
        talents = state.setdefault("talents", {})
        if "core_lumina" in self.talents_by_id and int(talents.get("core_lumina", 0) or 0) < 1:
            talents["core_lumina"] = 1

    def get_rank(self, state: dict[str, Any], talent_id: str) -> int:
        if talent_id == "core_lumina":
            return max(1, int((state.get("talents") or {}).get(talent_id, 1) or 0))
        return max(0, int((state.get("talents") or {}).get(talent_id, 0) or 0))

    def get_bonus(self, state: dict[str, Any], talent_id: str) -> float:
        spec = self.talents_by_id.get(talent_id)
        if not spec:
            return 0.0
        rank = self.get_rank(state, talent_id)
        if rank <= 0:
            return 0.0
        values = spec.get("values")
        if isinstance(values, list) and values:
            idx = min(len(values) - 1, rank - 1)
            return float(values[idx])
        return float(spec.get("per_rank", 0.0)) * rank

    def is_keystone_active(self, state: dict[str, Any], talent_id: str) -> bool:
        spec = self.talents_by_id.get(talent_id)
        if not spec or not spec.get("is_keystone"):
            return False
        return self.get_rank(state, talent_id) >= 1

    def get_spent_points(self, state: dict[str, Any]) -> int:
        talents = state.get("talents") or {}
        total = 0
        for tid, spec in self.talents_by_id.items():
            if spec.get("free_core") or tid == "core_lumina":
                continue
            rank = max(0, int(talents.get(tid, 0) or 0))
            max_rank = int(spec.get("max_rank", 1))
            total += min(rank, max_rank)
        return total

    def get_cost(self, talent_id: str, current_rank: int = 0) -> int:
        spec = self.talents_by_id.get(talent_id)
        if not spec or spec.get("free_core"):
            return 0
        return 1

    def prerequisites_met(self, state: dict[str, Any], talent_id: str) -> bool:
        spec = self.talents_by_id.get(talent_id)
        if not spec:
            return False
        reqs = list(spec.get("requires") or [])
        if not reqs:
            return True
        if spec.get("requires_any"):
            return any(self.get_rank(state, r) >= 1 for r in reqs)
        return all(self.get_rank(state, r) >= 1 for r in reqs)

    def can_upgrade(self, state: dict[str, Any], talent_id: str) -> tuple[bool, str]:
        self.ensure_core_unlocked(state)
        spec = self.talents_by_id.get(talent_id)
        if not spec:
            return False, "找不到星盤節點"
        cur = self.get_rank(state, talent_id)
        max_rank = int(spec.get("max_rank", 1))
        if cur >= max_rank:
            return False, "已達最高等級"
        if not self.prerequisites_met(state, talent_id):
            return False, "請先點亮前置星盤節點"
        cost = self.get_cost(talent_id, cur)
        have = int(state.get("talent_points", 0) or 0)
        if have < cost:
            return False, f"星辰點數不足（需要 {cost} 點）"
        return True, ""

    def upgrade(self, state: dict[str, Any], talent_id: str) -> tuple[bool, str]:
        ok, reason = self.can_upgrade(state, talent_id)
        if not ok:
            return False, reason
        spec = self.talents_by_id[talent_id]
        cur = self.get_rank(state, talent_id)
        cost = self.get_cost(talent_id, cur)
        state["talent_points"] = int(state.get("talent_points", 0) or 0) - cost
        talents = state.setdefault("talents", {})
        talents[talent_id] = cur + 1
        return True, f"點亮成功：{spec['name']} Lv.{cur + 1}"

    def get_respec_cost(self, state: dict[str, Any]) -> int:
        spent = self.get_spent_points(state)
        if spent <= 0:
            return 0
        return max(2000, spent * 1500)

    def respec(self, state: dict[str, Any], economy: Any) -> tuple[bool, str]:
        spent = self.get_spent_points(state)
        if spent <= 0:
            return False, "目前沒有可重置的星盤節點"
        cost = self.get_respec_cost(state)
        if not economy.spend(state, {"shells": cost}):
            return False, f"海貝不足（需要 {cost:,} 海貝）"
        state["talents"] = {"core_lumina": 1}
        state["talent_points"] = int(state.get("talent_points", 0) or 0) + spent
        return True, f"星辰重置完成！已返還 {spent} 點星辰點數"
