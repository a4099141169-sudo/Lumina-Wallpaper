"""v5.3 tests: Shop auto-sell toggles (normal & shiny) for shiny/crystal rolling."""

from __future__ import annotations

import json
import re
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SaveManager
from core.simulation_engine import SimulationEngine

ROOT = Path(__file__).resolve().parent.parent


def _make_sim() -> SimulationEngine:
    sim = SimulationEngine(ROOT, None)
    sim.state["level"] = 50
    sim.state["shells"] = 100_000
    return sim


def test_update_settings_persists_autosell_flags() -> None:
    sim = _make_sim()
    assert not (sim.state.get("settings") or {}).get("auto_sell_normal_on_buy")
    assert not (sim.state.get("settings") or {}).get("auto_sell_shiny_on_buy")

    out = sim.update_settings({"auto_sell_normal_on_buy": True, "auto_sell_shiny_on_buy": 1})
    assert out["auto_sell_normal_on_buy"] is True
    assert out["auto_sell_shiny_on_buy"] is True

    out2 = sim.update_settings({"auto_sell_shiny_on_buy": False})
    assert out2["auto_sell_normal_on_buy"] is True
    assert out2["auto_sell_shiny_on_buy"] is False


def test_auto_sell_normal_keeps_shiny_and_crystal_and_records_codex() -> None:
    sim = _make_sim()
    sim.update_settings({"auto_sell_normal_on_buy": True, "auto_sell_shiny_on_buy": False})
    species_id = "t1_guppy_sun"
    before_count = len(sim._active_bucket()["fish"])
    cost = int(sim.get_fish_effective_cost(species_id)["shells"])
    refund = int(sim.get_fish_sell_value({"species_id": species_id, "stage": 0, "variant": "normal"})["shells"])

    # Roll normal -> auto-sold, refunded, codex still lit
    sim._roll_variant = lambda *_a, **_kw: "normal"  # type: ignore[method-assign]
    shells_before = int(sim.state["shells"])
    ok, msg, fish = sim.buy_fish(species_id)
    assert ok is True and fish is None
    assert "自動出售" in msg
    assert len(sim._active_bucket()["fish"]) == before_count
    assert int(sim.state["shells"]) == shells_before - cost + refund
    assert sim.state["codex"][species_id]["normal"] is True

    # Roll shiny -> kept in tank
    sim._roll_variant = lambda *_a, **_kw: "shiny"  # type: ignore[method-assign]
    ok_s, msg_s, fish_s = sim.buy_fish(species_id)
    assert ok_s is True and fish_s is not None and fish_s["variant"] == "shiny"
    assert "流光異色" in msg_s
    assert len(sim._active_bucket()["fish"]) == before_count + 1
    assert sim.state["codex"][species_id]["shiny"] is True


def test_both_toggles_keep_only_crystal_and_last_fish_guard() -> None:
    sim = _make_sim()
    sim.update_settings({"auto_sell_normal_on_buy": True, "auto_sell_shiny_on_buy": True})
    species_id = "t1_guppy_sun"
    before_count = len(sim._active_bucket()["fish"])

    # Normal -> auto-sold
    sim._roll_variant = lambda *_a, **_kw: "normal"  # type: ignore[method-assign]
    ok_n, _, fish_n = sim.buy_fish(species_id)
    assert ok_n is True and fish_n is None

    # Shiny -> auto-sold & still recorded in codex
    sim._roll_variant = lambda *_a, **_kw: "shiny"  # type: ignore[method-assign]
    ok_sh, msg_sh, fish_sh = sim.buy_fish(species_id)
    assert ok_sh is True and fish_sh is None
    assert "流光異色" in msg_sh and "自動出售" in msg_sh
    assert sim.state["codex"][species_id]["shiny"] is True
    assert len(sim._active_bucket()["fish"]) == before_count

    # Crystal -> NEVER auto-sold
    sim._roll_variant = lambda *_a, **_kw: "crystal"  # type: ignore[method-assign]
    ok_c, msg_c, fish_c = sim.buy_fish(species_id)
    assert ok_c is True and fish_c is not None and fish_c["variant"] == "crystal"
    assert "水晶透明種" in msg_c
    assert len(sim._active_bucket()["fish"]) == before_count + 1
    assert sim.state["codex"][species_id]["crystal"] is True

    # Safety guard: if tank somehow has 0 total fish across all tanks, keep purchased fish
    sim._active_bucket()["fish"].clear()
    sim._roll_variant = lambda *_a, **_kw: "normal"  # type: ignore[method-assign]
    ok_g, _, fish_g = sim.buy_fish(species_id)
    assert ok_g is True and fish_g is not None
    assert len(sim._active_bucket()["fish"]) == 1


def test_bridge_api_buy_fish_auto_sold_persists(tmp_path: Path) -> None:
    coord = AppCoordinator(
        ROOT,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = _make_sim()
    coord.sim.update_settings({"auto_sell_normal_on_buy": True, "auto_sell_shiny_on_buy": True})
    coord.sim._roll_variant = lambda *_a, **_kw: "shiny"  # type: ignore[method-assign]
    api = BridgeApi(coord)

    res = api.buy_fish("t1_guppy_sun")
    assert res["ok"] is True
    assert res["fish"] is None
    assert res["auto_sold"] is True
    persisted = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert persisted["settings"]["auto_sell_normal_on_buy"] is True
    assert persisted["settings"]["auto_sell_shiny_on_buy"] is True
    assert persisted["codex"]["t1_guppy_sun"]["shiny"] is True


def test_frontend_shop_autosell_toggle_contracts() -> None:
    ui = (ROOT / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "style.css").read_text(encoding="utf-8")

    assert "btn-autosell-normal" in ui
    assert "btn-autosell-shiny" in ui
    assert "auto_sell_normal_on_buy" in ui
    assert "auto_sell_shiny_on_buy" in ui
    assert "shop-autosell-bar" in ui
    assert ".shop-autosell-bar" in css
    assert ".autosell-toggle.shiny.on" in css
    assert "#000000" not in css.lower()
    assert "#000000" not in ui.lower()
    assert re.search(r"[\d\}\)](?:貝|珠)", ui) is None
