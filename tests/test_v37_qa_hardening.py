"""v3.7 Cross-layer runtime QA hardening & contract tests.

Strictly read-only on workspace save.json — uses isolated tmp_path for all writes.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_js_to_python_bridge_api_contract() -> None:
    ui_text = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    js_calls = set(re.findall(r"pywebview\.api\.([a-zA-Z0-9_]+)\s*\(", ui_text))
    assert js_calls, "Expected pywebview.api calls in ui_overlay.js"

    py_methods = {
        name for name in dir(BridgeApi) if not name.startswith("_") and callable(getattr(BridgeApi, name))
    }
    missing = sorted(js_calls - py_methods)
    assert not missing, f"JS calls missing on BridgeApi: {missing}"


def test_python_to_js_lumina_bridge_contract() -> None:
    bridge_text = (BASE_DIR / "core" / "bridge_api.py").read_text(encoding="utf-8")
    py_calls = set(re.findall(r"window\.LuminaBridge\.([a-zA-Z0-9_]+)", bridge_text))
    assert py_calls, "Expected window.LuminaBridge calls in bridge_api.py"

    ui_text = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    match = re.search(r"LuminaBridge\s*=\s*\{(.+?)\n\s*\};", ui_text, re.DOTALL)
    assert match, "Expected LuminaBridge object literal in ui_overlay.js"
    body = match.group(1)
    js_methods = set(re.findall(r"\b([a-zA-Z0-9_]+)\s*\(", body))
    missing = sorted(py_calls - js_methods)
    assert not missing, f"Python calls missing on window.LuminaBridge: {missing}"


def test_dom_element_id_integrity_and_drawer_order() -> None:
    html = (BASE_DIR / "frontend" / "index.html").read_text(encoding="utf-8")
    ui_text = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    # Drawer custom strips (Feed Workshop, Decor Presets, Codex Milestones) must precede grid
    idx_custom = html.find('id="drawer-custom"')
    idx_grid = html.find('id="drawer-grid"')
    assert idx_custom != -1 and idx_grid != -1
    assert idx_custom < idx_grid, "#drawer-custom must render above #drawer-grid"

    html_ids = set(re.findall(r'\bid="([^"]+)"', html))
    # Static IDs queried directly from index.html (dynamic IDs created in innerHTML excluded by allowlist check)
    static_core_ids = {
        "pixi-canvas",
        "status-hud",
        "hud-level",
        "hud-title",
        "hud-exp-text",
        "hud-exp-fill",
        "hud-shells",
        "hud-pearls",
        "hud-quality",
        "hud-essence",
        "hud-combo",
        "top-bar-wrap",
        "top-nav",
        "btn-collect-all",
        "collect-all-badge",
        "btn-snapshot",
        "btn-clean-algae",
        "btn-lock-mode",
        "drawer-panel",
        "drawer-header",
        "drawer-title",
        "drawer-meta",
        "drawer-toolbar",
        "drawer-body",
        "drawer-custom",
        "drawer-grid",
        "settings-panel",
        "fish-inspector",
        "inspector-close",
        "inspector-feed-btn",
        "inspector-ascend-btn",
        "inspector-evolve-btn",
        "inspector-release-btn",
        "inspector-transfer-row",
        "inspector-transfer-select",
        "inspector-transfer-btn",
        "inspector-evolve-list",
        "offline-modal",
        "offline-body",
        "offline-dismiss",
        "desktop-clock",
        "clock-time",
        "clock-date",
        "toast-msg",
        "mode-toast",
        "mode-toast-text",
    }
    missing = sorted(static_core_ids - html_ids)
    assert not missing, f"Core DOM IDs missing in index.html: {missing}"
    assert "shortcut-table" in ui_text, "Settings shortcut cheat sheet should be present"


def test_all_42_pets_referenced_and_zero_ghost_pets() -> None:
    pets_catalog = json.loads((BASE_DIR / "data" / "pets_catalog.json").read_text(encoding="utf-8"))
    real_pet_ids = {p["id"] for p in pets_catalog["pets"]}
    assert len(real_pet_ids) == 42

    sim_text = (BASE_DIR / "core" / "simulation_engine.py").read_text(encoding="utf-8")
    unreferenced = sorted(pid for pid in real_pet_ids if pid not in sim_text)
    assert not unreferenced, f"Unreferenced pets in simulation_engine.py: {unreferenced}"

    non_pet_keys = {
        "pet_cap",
        "pet_levels",
        "pet_skill_state",
        "pet_upgrade_costs",
        "pet_upgrade_previews",
        "pet_bonus",
        "pet_cost",
        "pet_max",
    }
    referenced_pet_tokens = {
        tok
        for tok in re.findall(r'"(pet_[a-z0-9_]+)"', sim_text)
        if tok not in non_pet_keys
    }
    ghost_ids = sorted(referenced_pet_tokens - real_pet_ids)
    assert not ghost_ids, f"Ghost pet IDs found in simulation_engine.py: {ghost_ids}"


def test_bridge_api_full_roundtrip_isolated(tmp_path: Path) -> None:
    # Construct coordinator safely, then immediately bind isolated SaveManager & clean Sim
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = SimulationEngine(BASE_DIR, None)
    coord.sim.state["shells"] = 10_000
    coord.sim.state["star_pearls"] = 50
    coord.sim.state["level"] = 20
    api = BridgeApi(coord)

    # 1. Bootstrap & app info
    boot = api.get_bootstrap()
    assert boot["snapshot"]["state"]["schema_version"] == SCHEMA_VERSION
    assert len(boot["snapshot"]["catalogs"]["fish"]) == 3500
    info = api.get_app_info()
    assert info["version"] == (BASE_DIR / "version.txt").read_text(encoding="utf-8").strip()

    # 2. Settings round-trip
    upd = api.update_settings({"display_fish_limit": 45, "desktop_clock": True, "open_ocean_roaming": True})
    assert upd["ok"] is True
    assert upd["snapshot"]["state"]["settings"]["display_fish_limit"] == 45
    assert upd["snapshot"]["state"]["settings"]["desktop_clock"] is True

    # 3. Feed quality upgrade
    fu = api.upgrade_food_quality()
    assert fu["ok"] is True
    assert fu["snapshot"]["state"]["food_level"] == 2

    # 4. Decor preset save & apply (slots are 1-indexed: 1..3)
    ps = api.save_decor_preset(1)
    assert ps["ok"] is True
    pa = api.apply_decor_preset(1)
    assert pa["ok"] is True

    # 6. Collect all drops (empty tank -> ok=False; seeded drop -> ok=True) & save to isolated tmp_path ONLY
    ca_empty = api.collect_all_drops()
    assert ca_empty["ok"] is False and ca_empty["count"] == 0
    first_fish = coord.sim._active_bucket()["fish"][0]
    coord.sim._active_bucket()["pending_drops"].append(
        {
            "drop_id": "qa_drop_1",
            "fish_uid": first_fish["uid"],
            "species_id": first_fish["species_id"],
            "item_id": "scale_azure_mist",
            "item_name": "蔚藍霧鱗",
            "shell_value": 120,
            "exp_reward": 10,
            "is_star_pearl": False,
        }
    )
    ca = api.collect_all_drops()
    assert ca["ok"] is True and ca["count"] == 1
    sv = api.save_now()
    assert sv["ok"] is True
    assert isolated_save.is_file()
    persisted = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert persisted["schema_version"] == SCHEMA_VERSION
    assert persisted["food_level"] == 2
    assert persisted["settings"]["display_fish_limit"] == 45
