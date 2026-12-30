"""v4.1 Regression tests: asymmetric dual-monitor cover, toolbar visibility & reliable drop pickup."""

from __future__ import annotations

import json
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_drop_id_persists_uniquely_across_restarts() -> None:
    base_sim = SimulationEngine(BASE_DIR, None)
    fish = base_sim._active_bucket()["fish"][0]
    fish["stage"] = 1
    saved = json.loads(json.dumps(base_sim.state))
    saved["tanks"]["tank01_reef"]["pending_drops"] = [
        {
            "drop_id": "d_1",
            "tank_id": "tank01_reef",
            "fish_uid": fish["uid"],
            "item_id": "scale_azure_mist",
            "item_name": "蔚藍霧鱗",
            "is_star_pearl": False,
            "shell_value": 100,
            "exp_reward": 8,
            "x_norm": 0.4,
            "y_norm": 0.4,
        },
        {
            "drop_id": "d_5",
            "tank_id": "tank01_reef",
            "fish_uid": fish["uid"],
            "item_id": "star_pearl",
            "item_name": "星輝珍珠",
            "is_star_pearl": True,
            "shell_value": 250,
            "exp_reward": 12,
            "x_norm": 0.6,
            "y_norm": 0.4,
        },
    ]

    reloaded = SimulationEngine(BASE_DIR, saved)
    assert reloaded.next_drop_id >= 6
    new_drops = reloaded._create_drop("tank01_reef", reloaded._active_bucket()["fish"][0])
    assert new_drops and new_drops[0]["drop_id"] == "d_6"


def test_collect_drop_updates_mirrors_and_persists_isolated(tmp_path: Path) -> None:
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 4480, "vh": 1440, "safeBottom": 56},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = SimulationEngine(BASE_DIR, None)
    coord.sim.state["shells"] = 100
    coord.sim.state["star_pearls"] = 0
    fish = coord.sim._active_bucket()["fish"][0]
    coord.sim._active_bucket()["pending_drops"].append(
        {
            "drop_id": "d_test_pearl",
            "tank_id": "tank01_reef",
            "fish_uid": fish["uid"],
            "item_id": "star_pearl",
            "item_name": "星輝珍珠",
            "is_star_pearl": True,
            "shell_value": 250,
            "exp_reward": 15,
            "x_norm": 0.5,
            "y_norm": 0.4,
        }
    )
    coord.sim._sync_active_mirrors()
    api = BridgeApi(coord)

    res = api.collect_drop("d_test_pearl")
    assert res["ok"] is True
    assert res["snapshot"]["state"]["star_pearls"] == 1
    assert res["snapshot"]["state"]["pending_drops"] == []
    assert isolated_save.is_file()
    persisted = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert persisted["star_pearls"] == 1
    assert persisted["tanks"]["tank01_reef"]["pending_drops"] == []

    # Duplicate pickup must be safely ignored with zero double payout
    dup = api.collect_drop("d_test_pearl")
    assert dup["ok"] is False
    assert dup["snapshot"]["state"]["star_pearls"] == 1


def test_frontend_asymmetric_multimonitor_and_toolbar_contracts() -> None:
    aqua = (BASE_DIR / "frontend" / "aquascape.js").read_text(encoding="utf-8")
    css = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")
    renderer = (BASE_DIR / "frontend" / "renderer.js").read_text(encoding="utf-8")
    particles = (BASE_DIR / "frontend" / "particles.js").read_text(encoding="utf-8")
    html = (BASE_DIR / "frontend" / "index.html").read_text(encoding="utf-8")

    assert "_addPerMonitorCover" in aqua
    assert "causticsMeshes" in aqua
    assert "getLocalBounds" in aqua
    assert "setBackdropParallax" in aqua

    assert "--topbar-top" in css
    assert "body.mode-interactive #top-bar-wrap," in css
    assert "card-tier-1" in css
    assert "card-spec-grid" in css

    assert "tryCollectDropAt" in renderer
    assert "item.collecting" in renderer
    assert "this.primaryRect.left" in renderer
    assert "this.primaryRect.w *" not in renderer

    assert "this.rayLayer.addChild(this.surfaceGfx);" in particles
    assert 'id="drawer-close-btn"' in html
