"""Aquarist level progression manager (v0.1 locked to Lv.1 - Lv.10)."""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


class ProgressionManager:
    """Data-driven EXP curve, level-up rewards, caps, and unlock checks."""

    def __init__(self, catalog_path: Path) -> None:
        with catalog_path.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
        self.max_level: int = int(data.get("max_level", 10))
        formula = data.get("formula", {})
        self.base: float = float(formula.get("base", 120))
        self.exponent: float = float(formula.get("exponent", 2.15))
        self.linear: float = float(formula.get("linear", 300))
        self.levels: dict[int, dict[str, Any]] = {
            int(row["level"]): row for row in data.get("levels", [])
        }

    def exp_for_next_level(self, level: int) -> int:
        lv = max(1, int(level))
        return math.floor(self.base * (lv ** self.exponent) + self.linear * lv)

    def get_level_info(self, level: int) -> dict[str, Any]:
        lv = max(1, min(self.max_level, int(level)))
        return self.levels.get(
            lv,
            {
                "level": lv,
                "title": "淺海飼主",
                "fish_cap": 8,
                "pet_cap": 2,
                "reward_shells": 0,
                "reward_pearls": 0,
            },
        )

    def get_fish_cap(self, level: int) -> int:
        return int(self.get_level_info(level).get("fish_cap", 8))

    def get_pet_cap(self, level: int) -> int:
        return int(self.get_level_info(level).get("pet_cap", 2))

    def is_unlocked(self, level: int, unlock_level: int) -> bool:
        return int(level) >= int(unlock_level)

    def add_exp(self, state: dict[str, Any], amount: int) -> list[dict[str, Any]]:
        """Award EXP, handle multi-level ups up to max_level, keep overflow EXP for v0.2."""
        gain = max(0, int(amount))
        if gain <= 0:
            return []

        state["exp"] = int(state.get("exp", 0)) + gain
        events: list[dict[str, Any]] = []

        while int(state.get("level", 1)) < self.max_level:
            cur_lv = int(state.get("level", 1))
            needed = self.exp_for_next_level(cur_lv)
            if state["exp"] < needed:
                break
            state["exp"] -= needed
            new_lv = cur_lv + 1
            state["level"] = new_lv
            info = self.get_level_info(new_lv)
            reward_shells = int(info.get("reward_shells", 0))
            reward_pearls = int(info.get("reward_pearls", 0))
            state["shells"] = int(state.get("shells", 0)) + reward_shells
            state["star_pearls"] = int(state.get("star_pearls", 0)) + reward_pearls
            pts_gain = 1 + (2 if new_lv % 10 == 0 else 0)
            if "talent_points" in state:
                state["talent_points"] = int(state.get("talent_points", 0) or 0) + pts_gain
            events.append(
                {
                    "type": "level_up",
                    "level": new_lv,
                    "title": info.get("title", ""),
                    "reward_shells": reward_shells,
                    "reward_pearls": reward_pearls,
                    "talent_points_gained": pts_gain,
                    "fish_cap": int(info.get("fish_cap", 8)),
                    "pet_cap": int(info.get("pet_cap", 2)),
                }
            )

        # Infinite Transcendence era (only when transcendence_level key is tracked)
        if "transcendence_level" in state and int(state.get("level", 1)) >= self.max_level:
            while True:
                cur_trans = int(state.get("transcendence_level", 0) or 0)
                needed = self.exp_for_next_level(self.max_level + cur_trans)
                if state["exp"] < needed:
                    break
                state["exp"] -= needed
                new_t = cur_trans + 1
                state["transcendence_level"] = new_t
                state["abyssal_essence"] = int(state.get("abyssal_essence", 0)) + 15
                state["star_pearls"] = int(state.get("star_pearls", 0)) + 10
                events.append(
                    {
                        "type": "transcendence_up",
                        "transcendence_level": new_t,
                        "reward_essence": 15,
                        "reward_pearls": 10,
                    }
                )

        return events
