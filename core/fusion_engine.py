"""Treasure Fusion Laboratory engine (v0.3 curated recipes + v3.0 dynamic matrix ready)."""

from __future__ import annotations

import json
import random
from pathlib import Path
from typing import Any

MAX_FUSION_PODS = 3


class FusionEngine:
    """Manages up to 3 concurrent treasure-to-fish incubation pods."""

    def __init__(self, recipes_path: Path, rng: random.Random | None = None) -> None:
        self.recipes_path = Path(recipes_path)
        self.rng = rng or random.Random()
        self.recipes: list[dict[str, Any]] = []
        self.recipes_by_id: dict[str, dict[str, Any]] = {}
        self.load()

    def load(self) -> None:
        if not self.recipes_path.is_file():
            self.recipes = []
            self.recipes_by_id = {}
            return
        data = json.loads(self.recipes_path.read_text(encoding="utf-8"))
        self.recipes = list(data.get("recipes", []))
        self.recipes_by_id = {r["id"]: r for r in self.recipes}

    def match_recipe(self, items: list[str]) -> dict[str, Any] | None:
        if len(items) != 3:
            return None
        target_sig = sorted(items)
        for r in self.recipes:
            if sorted(r.get("ingredients", [])) == target_sig:
                return r
        return None

    def can_craft(self, recipe: dict[str, Any], inventory: dict[str, int]) -> bool:
        needed: dict[str, int] = {}
        for iid in recipe.get("ingredients", []):
            needed[iid] = needed.get(iid, 0) + 1
        return all(int(inventory.get(k, 0)) >= v for k, v in needed.items())

    def start_recipe(
        self,
        state: dict[str, Any],
        recipe_id: str,
        speed_mult: float = 1.0,
    ) -> tuple[bool, str, dict[str, Any] | None]:
        recipe = self.recipes_by_id.get(recipe_id)
        if not recipe:
            return False, "找不到融合配方", None
        lv = int(state.get("level", 1))
        if lv < int(recipe.get("unlock_level", 20)):
            return False, f"需要 Lv.{recipe.get('unlock_level', 20)} 解鎖融合配方", None
        pods = state.setdefault("fusion_pods", [])
        if len(pods) >= MAX_FUSION_PODS:
            return False, f"融合槽位已滿 ({MAX_FUSION_PODS}/{MAX_FUSION_PODS})", None
        inv = state.setdefault("inventory", {})
        if not self.can_craft(recipe, inv):
            return False, "融合素材不足", None

        for iid in recipe["ingredients"]:
            inv[iid] = int(inv.get(iid, 0)) - 1
            if inv[iid] <= 0:
                inv.pop(iid, None)

        base_sec = float(recipe.get("hatch_sec", 3600))
        eff_sec = max(60.0, base_sec / max(0.5, float(speed_mult)))
        pod = {
            "pod_id": f"pod_{self.rng.randint(100000, 999999)}",
            "recipe_id": recipe["id"],
            "result_species_id": recipe["result_species_id"],
            "result_name": recipe.get("result_name", recipe["result_species_id"]),
            "duration_sec": round(eff_sec, 1),
            "remain_sec": round(eff_sec, 1),
            "ready": False,
        }
        pods.append(pod)
        return True, f"已投入融合：{pod['result_name']}", pod

    def advance(self, state: dict[str, Any], seconds: float) -> list[dict[str, Any]]:
        pods = state.setdefault("fusion_pods", [])
        ready_events: list[dict[str, Any]] = []
        for pod in pods:
            if pod.get("ready"):
                continue
            pod["remain_sec"] = max(0.0, float(pod.get("remain_sec", 0.0)) - seconds)
            if pod["remain_sec"] <= 0.0:
                pod["ready"] = True
                ready_events.append({"type": "fusion_ready", "pod_id": pod["pod_id"], "result_name": pod["result_name"]})
        return ready_events

    def claim_pod(self, state: dict[str, Any], pod_id: str) -> tuple[bool, str, dict[str, Any] | None]:
        pods = state.setdefault("fusion_pods", [])
        for idx, pod in enumerate(pods):
            if pod.get("pod_id") != pod_id:
                continue
            if not pod.get("ready") and float(pod.get("remain_sec", 1.0)) > 0.0:
                return False, "融合孵化尚未完成", None
            pods.pop(idx)
            return True, f"孵化成功：{pod['result_name']}！", pod
        return False, "找不到融合槽", None

    def start_dynamic_matrix(
        self,
        state: dict[str, Any],
        items: list[str],
        candidate_species: list[dict[str, Any]],
        speed_mult: float = 1.0,
    ) -> tuple[bool, str, dict[str, Any] | None]:
        """v3.0 Dynamic 3-Item Fusion Matrix synthesizing any 3 inventory items into a species."""
        if len(items) != 3:
            return False, "請投入剛好 3 件素材", None
        exact = self.match_recipe(items)
        if exact is not None:
            return self.start_recipe(state, exact["id"], speed_mult=speed_mult)
        if not candidate_species:
            return False, "無可合成的魚種池", None
        pods = state.setdefault("fusion_pods", [])
        if len(pods) >= MAX_FUSION_PODS:
            return False, f"融合槽位已滿 ({MAX_FUSION_PODS}/{MAX_FUSION_PODS})", None
        inv = state.setdefault("inventory", {})
        needed: dict[str, int] = {}
        for iid in items:
            needed[iid] = needed.get(iid, 0) + 1
        if not all(int(inv.get(k, 0)) >= v for k, v in needed.items()):
            return False, "素材數量不足", None

        for iid in items:
            inv[iid] = int(inv.get(iid, 0)) - 1
            if inv[iid] <= 0:
                inv.pop(iid, None)

        sig = "|".join(sorted(items))
        h = sum((i + 1) * ord(ch) for i, ch in enumerate(sig))
        chosen = candidate_species[h % len(candidate_species)]
        eff_sec = max(60.0, 2400.0 / max(0.5, float(speed_mult)))
        pod = {
            "pod_id": f"pod_{self.rng.randint(100000, 999999)}",
            "recipe_id": "dynamic_matrix",
            "result_species_id": chosen["id"],
            "result_name": chosen.get("name", chosen["id"]),
            "duration_sec": round(eff_sec, 1),
            "remain_sec": round(eff_sec, 1),
            "ready": False,
        }
        pods.append(pod)
        return True, f"動態矩陣融合啟動：{pod['result_name']}", pod
