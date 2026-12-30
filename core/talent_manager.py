"""Global Reef Tech Tree powered by Abyssal Essence (v0.5+)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class TalentManager:
    """Tracks permanent Abyssal Essence upgrades across all tanks."""

    def __init__(self, catalog_path: Path) -> None:
        self.catalog_path = Path(catalog_path)
        self.talents: list[dict[str, Any]] = []
        self.talents_by_id: dict[str, dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.catalog_path.is_file():
            self.talents = []
            self.talents_by_id = {}
            return
        data = json.loads(self.catalog_path.read_text(encoding="utf-8"))
        self.talents = list(data.get("talents", []))
        self.talents_by_id = {t["id"]: t for t in self.talents}

    def get_rank(self, state: dict[str, Any], talent_id: str) -> int:
        return int((state.get("talents") or {}).get(talent_id, 0) or 0)

    def get_cost(self, talent_id: str, current_rank: int) -> int:
        spec = self.talents_by_id.get(talent_id)
        if not spec:
            return 999999
        base = int(spec.get("base_cost", 10))
        step = int(spec.get("cost_step", 10))
        return base + current_rank * step

    def upgrade(self, state: dict[str, Any], talent_id: str) -> tuple[bool, str]:
        spec = self.talents_by_id.get(talent_id)
        if not spec:
            return False, "找不到科技節點"
        cur = self.get_rank(state, talent_id)
        max_rank = int(spec.get("max_rank", 5))
        if cur >= max_rank:
            return False, "已達最高等級"
        cost = self.get_cost(talent_id, cur)
        have = int(state.get("abyssal_essence", 0))
        if have < cost:
            return False, f"深淵精華不足（需要 {cost}）"
        state["abyssal_essence"] = have - cost
        talents = state.setdefault("talents", {})
        talents[talent_id] = cur + 1
        return True, f"升級成功：{spec['name']} Lv.{cur + 1}"

    def get_bonus(self, state: dict[str, Any], talent_id: str) -> float:
        spec = self.talents_by_id.get(talent_id)
        if not spec:
            return 0.0
        return float(spec.get("per_rank", 0.0)) * self.get_rank(state, talent_id)
