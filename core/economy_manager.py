"""Three-currency economy ledger, daily orders, and weekly epic orders."""

from __future__ import annotations

import datetime
import random
from typing import Any


BENTHIC_EXPAND_COSTS: tuple[int, ...] = (15000, 45000, 120000)
PELAGIC_SHOW_EXPAND_COST: dict[str, int] = {"shells": 500000, "star_pearls": 35}


class EconomyManager:
    """Manages Shells, Star Pearls, Abyssal Essence, inventory, daily & weekly orders."""

    @staticmethod
    def get_benthic_slot_expand_cost(current_slots: int) -> dict[str, int] | None:
        """Return Shell cost to expand benthic slots by +1 (3->4->5->6), or None if maxed."""
        idx = int(current_slots) - 3
        if idx < 0:
            idx = 0
        if idx >= len(BENTHIC_EXPAND_COSTS):
            return None
        return {"shells": BENTHIC_EXPAND_COSTS[idx], "star_pearls": 0}

    @staticmethod
    def get_pelagic_show_slot_expand_cost(current_slots: int) -> dict[str, int] | None:
        """Return Shells + Star Pearls cost to expand pelagic show slots (1->2), or None if maxed."""
        if int(current_slots) >= 2:
            return None
        return dict(PELAGIC_SHOW_EXPAND_COST)

    def __init__(self, fish_by_id: dict[str, dict[str, Any]]) -> None:
        self.fish_by_id = fish_by_id

    @staticmethod
    def today_key() -> str:
        return datetime.date.today().isoformat()

    @staticmethod
    def week_key(dt: datetime.date | None = None) -> str:
        d = dt or datetime.date.today()
        iso_year, iso_week, _ = d.isocalendar()
        return f"{iso_year}-W{iso_week:02d}"

    def _build_single_daily_order(
        self,
        key: str,
        idx: int,
        fish: dict[str, Any],
        is_bonus: bool = False,
    ) -> dict[str, Any]:
        drop = fish["drop"]
        qty = (2 + idx) if not is_bonus else 4
        base_val = int(drop.get("base_value_shells", 50))
        mult = (1.35 + idx * 0.15) if not is_bonus else 2.05
        reward_shells = int(round(base_val * qty * mult))
        reward_exp = (45 + idx * 25 + int(fish.get("unlock_level", 1)) * 12) + (45 if is_bonus else 0)
        reward_pearls = 1 if (idx == 2 or is_bonus) else 0
        return {
            "order_id": f"{key}_{idx + 1}",
            "item_id": drop["item_id"],
            "item_name": drop["item_name"],
            "required_qty": qty,
            "reward_shells": reward_shells,
            "reward_pearls": reward_pearls,
            "reward_exp": reward_exp,
            "is_bonus": is_bonus,
            "claimed": False,
        }

    def ensure_daily_orders(
        self,
        state: dict[str, Any],
        date_key: str | None = None,
        extra_slots: int = 0,
    ) -> list[dict[str, Any]]:
        """Ensure 3 deterministic daily merchant orders (plus optional bonus slots)."""
        key = date_key or self.today_key()
        target_count = 3 + max(0, int(extra_slots))
        bundle = state.get("daily_orders")
        level = max(1, int(state.get("level", 1)))

        candidates = [
            f for f in self.fish_by_id.values() if int(f.get("unlock_level", 1)) <= level
        ]
        if not candidates:
            candidates = list(self.fish_by_id.values())
        candidates.sort(key=lambda f: f["id"])

        rng = random.Random(f"lumina-orders-{key}-{level}")
        chosen = list(candidates)
        rng.shuffle(chosen)

        if isinstance(bundle, dict) and bundle.get("date") == key and isinstance(bundle.get("orders"), list):
            existing = bundle["orders"]
            if len(existing) == target_count:
                return existing
            if 3 <= len(existing) < target_count:
                for idx in range(len(existing), target_count):
                    fish = chosen[idx % len(chosen)]
                    existing.append(self._build_single_daily_order(key, idx, fish, is_bonus=True))
                bundle["orders"] = existing
                return existing
            if len(existing) > target_count:
                # Preserve base orders and any already-claimed bonus orders
                kept = [o for i, o in enumerate(existing) if i < target_count or o.get("claimed")]
                return kept

        orders: list[dict[str, Any]] = []
        for idx in range(target_count):
            fish = chosen[idx % len(chosen)]
            orders.append(self._build_single_daily_order(key, idx, fish, is_bonus=(idx >= 3)))

        state["daily_orders"] = {"date": key, "orders": orders}
        return orders

    def ensure_weekly_orders(
        self,
        state: dict[str, Any],
        week_key: str | None = None,
    ) -> list[dict[str, Any]]:
        """Ensure 2 deterministic cross-tier Weekly Epic Orders awarding Abyssal Essence."""
        key = week_key or self.week_key()
        bundle = state.get("weekly_orders")
        if isinstance(bundle, dict) and bundle.get("week") == key and len(bundle.get("orders", [])) == 2:
            return bundle["orders"]

        level = max(1, int(state.get("level", 1)))
        unlocked = [
            f for f in self.fish_by_id.values() if int(f.get("unlock_level", 1)) <= level
        ]
        if not unlocked:
            unlocked = list(self.fish_by_id.values())

        # Group by unique drop item_id for clean cross-tier bundles
        by_item: dict[str, dict[str, Any]] = {}
        for f in sorted(unlocked, key=lambda x: (int(x.get("unlock_level", 1)), x["id"])):
            d = f.get("drop") or {}
            iid = d.get("item_id")
            if iid and iid not in by_item:
                by_item[iid] = {
                    "item_id": iid,
                    "item_name": d.get("item_name", iid),
                    "base_value": int(d.get("base_value_shells", 50)),
                    "tier": int(f.get("tier", 1)),
                }
        pool = list(by_item.values())
        rng = random.Random(f"lumina-weekly-{key}-{level}")
        rng.shuffle(pool)

        orders: list[dict[str, Any]] = []
        for idx in range(2):
            pick_count = min(2, max(1, len(pool)))
            selected = [pool[(idx * 2 + j) % len(pool)] for j in range(pick_count)]
            req_items: list[dict[str, Any]] = []
            seen_ids: set[str] = set()
            total_val = 0
            for j, entry in enumerate(selected):
                if entry["item_id"] in seen_ids:
                    continue
                seen_ids.add(entry["item_id"])
                qty = 4 + idx * 2 + (0 if j == 0 else 1)
                req_items.append(
                    {
                        "item_id": entry["item_id"],
                        "item_name": entry["item_name"],
                        "qty": qty,
                    }
                )
                total_val += entry["base_value"] * qty

            reward_shells = int(round(total_val * (2.2 + idx * 0.4)))
            reward_pearls = 3 + idx * 2
            reward_essence = 8 + idx * 6
            reward_exp = 220 + idx * 140 + level * 15
            orders.append(
                {
                    "order_id": f"{key}_W{idx + 1}",
                    "title": "深海商隊委託" if idx == 0 else "遠古珍品徵集",
                    "required_items": req_items,
                    "reward_shells": reward_shells,
                    "reward_pearls": reward_pearls,
                    "reward_essence": reward_essence,
                    "reward_exp": reward_exp,
                    "claimed": False,
                }
            )

        state["weekly_orders"] = {"week": key, "orders": orders}
        return orders

    def add_currency(
        self,
        state: dict[str, Any],
        shells: int = 0,
        star_pearls: int = 0,
        abyssal_essence: int = 0,
    ) -> None:
        state["shells"] = max(0, int(state.get("shells", 0)) + int(shells))
        state["star_pearls"] = max(0, int(state.get("star_pearls", 0)) + int(star_pearls))
        state["abyssal_essence"] = max(0, int(state.get("abyssal_essence", 0)) + int(abyssal_essence))

    def can_afford(self, state: dict[str, Any], cost: dict[str, Any]) -> bool:
        shells_cost = int(cost.get("shells", 0))
        pearl_cost = int(cost.get("star_pearls", cost.get("pearls", 0)))
        essence_cost = int(cost.get("abyssal_essence", 0))
        return (
            int(state.get("shells", 0)) >= shells_cost
            and int(state.get("star_pearls", 0)) >= pearl_cost
            and int(state.get("abyssal_essence", 0)) >= essence_cost
        )

    def spend(self, state: dict[str, Any], cost: dict[str, Any]) -> bool:
        if not self.can_afford(state, cost):
            return False
        shells_cost = int(cost.get("shells", 0))
        pearl_cost = int(cost.get("star_pearls", cost.get("pearls", 0)))
        essence_cost = int(cost.get("abyssal_essence", 0))
        state["shells"] = int(state.get("shells", 0)) - shells_cost
        state["star_pearls"] = int(state.get("star_pearls", 0)) - pearl_cost
        state["abyssal_essence"] = int(state.get("abyssal_essence", 0)) - essence_cost
        return True

    def add_item(self, state: dict[str, Any], item_id: str, qty: int = 1) -> int:
        inv = state.setdefault("inventory", {})
        inv[item_id] = max(0, int(inv.get(item_id, 0)) + int(qty))
        return inv[item_id]

    def claim_order(
        self,
        state: dict[str, Any],
        order_id: str,
        reward_mult: float = 1.0,
        bonus_pearls: int = 0,
        extra_slots: int = 0,
    ) -> tuple[bool, str, dict[str, Any] | None]:
        orders = self.ensure_daily_orders(state, extra_slots=extra_slots)
        inv = state.setdefault("inventory", {})
        for order in orders:
            if order["order_id"] != order_id:
                continue
            if order.get("claimed"):
                return False, "此訂單已領取", None
            item_id = order["item_id"]
            need = int(order["required_qty"])
            have = int(inv.get(item_id, 0))
            if have < need:
                return False, f"{order['item_name']} 不足 ({have}/{need})", None

            inv[item_id] = have - need
            if inv[item_id] <= 0:
                inv.pop(item_id, None)
            shells_gain = int(round(int(order["reward_shells"]) * max(1.0, float(reward_mult))))
            pearls_gain = int(order["reward_pearls"]) + max(0, int(bonus_pearls))
            self.add_currency(state, shells=shells_gain, star_pearls=pearls_gain)
            order["claimed"] = True
            return True, "訂單交付完成！", order
        return False, "找不到該訂單", None

    def claim_weekly_order(
        self,
        state: dict[str, Any],
        order_id: str,
        bonus_mult: float = 1.0,
        exp_mult: float = 1.0,
        bonus_pearls: int = 0,
    ) -> tuple[bool, str, dict[str, Any] | None]:
        orders = self.ensure_weekly_orders(state)
        inv = state.setdefault("inventory", {})
        for order in orders:
            if order["order_id"] != order_id:
                continue
            if order.get("claimed"):
                return False, "此每週委託已領取", None
            reqs = list(order.get("required_items") or [])
            for req in reqs:
                have = int(inv.get(req["item_id"], 0))
                need = int(req["qty"])
                if have < need:
                    return False, f"{req['item_name']} 不足 ({have}/{need})", None
            for req in reqs:
                rem = int(inv.get(req["item_id"], 0)) - int(req["qty"])
                if rem <= 0:
                    inv.pop(req["item_id"], None)
                else:
                    inv[req["item_id"]] = rem
            shells_gain = int(round(int(order["reward_shells"]) * max(1.0, float(bonus_mult))))
            pearls_gain = int(order["reward_pearls"]) + max(0, int(bonus_pearls))
            essence_gain = int(order.get("reward_essence", 0))
            self.add_currency(
                state,
                shells=shells_gain,
                star_pearls=pearls_gain,
                abyssal_essence=essence_gain,
            )
            order["claimed"] = True
            out_order = dict(order)
            out_order["effective_exp"] = int(round(int(order["reward_exp"]) * max(1.0, float(exp_mult))))
            return True, f"每週委託完成！+{essence_gain} 深淵精華", out_order
        return False, "找不到該每週委託", None
