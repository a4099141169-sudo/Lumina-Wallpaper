"""Low-pressure random events engine (mischievous octopus & pirate crab)."""

from __future__ import annotations

import random
from typing import Any


class EventEngine:
    """Spawns occasional playful tank events with zero punishing failure states."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self.rng = rng or random.Random()
        self.next_uid = 1
        self.spawn_timer = self.rng.uniform(300.0, 600.0)
        self.active_events: list[dict[str, Any]] = []

    def tick(self, dt: float) -> list[dict[str, Any]]:
        emitted: list[dict[str, Any]] = []
        self.spawn_timer -= dt
        if self.spawn_timer <= 0.0 and len(self.active_events) < 1:
            ev = self.spawn_event()
            emitted.append({"type": "random_event_spawned", "event": ev})
            self.spawn_timer = self.rng.uniform(300.0, 600.0)

        for i in range(len(self.active_events) - 1, -1, -1):
            ev = self.active_events[i]
            ev["ttl"] -= dt
            if ev["ttl"] <= 0.0:
                self.active_events.pop(i)
                emitted.append({"type": "random_event_left", "event_uid": ev["uid"]})
        return emitted

    def spawn_event(self, kind: str | None = None) -> dict[str, Any]:
        specs: dict[str, dict[str, Any]] = {
            "mischievous_octopus": {
                "name": "淘氣小章魚",
                "max_hits": 3,
                "ttl": 35.0,
                "reward_shells": 280,
                "reward_pearls": 1,
                "reward_time_springs": 0,
                "exp": 45,
                "y_range": (0.28, 0.56),
            },
            "pirate_crab": {
                "name": "海盜蟹",
                "max_hits": 3,
                "ttl": 35.0,
                "reward_shells": 420,
                "reward_pearls": 1,
                "reward_time_springs": 0,
                "exp": 45,
                "y_range": (0.84, 0.84),
            },
            "drifting_chest": {
                "name": "漂流深海寶箱",
                "max_hits": 1,
                "ttl": 40.0,
                "reward_shells": 360,
                "reward_pearls": 2,
                "reward_time_springs": 0,
                "exp": 60,
                "y_range": (0.32, 0.58),
            },
            "lucky_merchant_bottle": {
                "name": "幸運瓶中信",
                "max_hits": 1,
                "ttl": 40.0,
                "reward_shells": 220,
                "reward_pearls": 1,
                "reward_time_springs": 1,
                "exp": 50,
                "y_range": (0.24, 0.50),
            },
        }
        if kind in specs:
            chosen = kind
        else:
            chosen = self.rng.choices(
                ["mischievous_octopus", "pirate_crab", "drifting_chest", "lucky_merchant_bottle"],
                weights=[0.35, 0.30, 0.20, 0.15],
                k=1,
            )[0]
        cfg = specs[chosen]
        y_lo, y_hi = cfg["y_range"]
        ev = {
            "uid": f"ev_{self.next_uid}",
            "kind": chosen,
            "name": cfg["name"],
            "hits": 0,
            "max_hits": cfg["max_hits"],
            "ttl": cfg["ttl"],
            "reward_shells": cfg["reward_shells"],
            "reward_pearls": cfg["reward_pearls"],
            "reward_time_springs": cfg["reward_time_springs"],
            "reward_exp": cfg["exp"],
            "y_norm": y_lo if y_lo == y_hi else self.rng.uniform(y_lo, y_hi),
            "dir": 1 if self.rng.random() < 0.5 else -1,
        }
        self.next_uid += 1
        self.active_events.append(ev)
        return ev

    def hit_event(self, event_uid: str, bonus_mult: int = 1) -> tuple[bool, dict[str, Any] | None]:
        for i, ev in enumerate(self.active_events):
            if ev["uid"] != event_uid:
                continue
            ev["hits"] += 1
            if ev["hits"] >= ev["max_hits"]:
                self.active_events.pop(i)
                kind = ev["kind"]
                exp_val = 60 if kind == "drifting_chest" else (50 if kind == "lucky_merchant_bottle" else 45)
                return True, {
                    "event_uid": ev["uid"],
                    "kind": kind,
                    "name": ev["name"],
                    "shells": int(ev["reward_shells"] * max(1, bonus_mult)),
                    "star_pearls": int(ev["reward_pearls"] * max(1, 1 if bonus_mult < 3 else 2)),
                    "time_springs": int(ev.get("reward_time_springs", 0)),
                    "exp": exp_val,
                }
            return False, {
                "event_uid": ev["uid"],
                "kind": ev["kind"],
                "name": ev["name"],
                "hits": ev["hits"],
                "max_hits": ev["max_hits"],
            }
        return False, None
