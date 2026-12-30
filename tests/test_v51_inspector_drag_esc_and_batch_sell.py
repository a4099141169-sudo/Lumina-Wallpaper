"""v5.1 tests: Centered draggable fish inspector, global Esc hotkey & roster batch selling.

Strictly read-only on workspace save.json — uses isolated tmp_path for all writes.
"""

from __future__ import annotations

from pathlib import Path

from pynput import keyboard

from core.bridge_api import AppCoordinator, BridgeApi
from core.input_engine import GlobalInputListener
from core.save_manager import SaveManager
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def test_sell_fish_batch_pricing_dedup_and_last_fish_guard() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    sim.state["level"] = 30
    sim.state["shells"] = 10000
    for _ in range(3):
        ok_b, _m, _f = sim.buy_fish("t1_guppy_sun")
        assert ok_b
    fish_list = list(sim.state["fish"])
    assert len(fish_list) >= 5

    # Empty selection blocked
    ok_empty, _me, pay_empty = sim.sell_fish_batch([])
    assert not ok_empty and pay_empty is None

    # Selecting ALL fish must be blocked (keep at least 1)
    all_uids = [f["uid"] for f in fish_list]
    ok_all, msg_all, pay_all = sim.sell_fish_batch(all_uids)
    assert not ok_all and pay_all is None
    assert "至少須保留 1 條魚" in msg_all

    # Batch sell 3 fish (with duplicate uid included to verify dedup)
    to_sell = fish_list[1:4]
    expected_shells = sum(sim.get_fish_sell_value(f)["shells"] for f in to_sell)
    expected_pearls = sum(sim.get_fish_sell_value(f)["star_pearls"] for f in to_sell)
    before_shells = sim.state["shells"]
    before_pearls = sim.state["star_pearls"]

    uids_with_dup = [f["uid"] for f in to_sell] + [to_sell[0]["uid"]]
    ok_s, _ms, payout = sim.sell_fish_batch(uids_with_dup)
    assert ok_s and payout is not None
    assert payout["sold_count"] == 3
    assert payout["shells"] == expected_shells
    assert payout["star_pearls"] == expected_pearls
    assert sim.state["shells"] == before_shells + expected_shells
    assert sim.state["star_pearls"] == before_pearls + expected_pearls
    assert len(sim.state["fish"]) == len(fish_list) - 3


def test_bridge_api_sell_fish_batch_isolated(tmp_path: Path) -> None:
    layout = {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 48, "monitors": []}
    coord = AppCoordinator(BASE_DIR, layout)
    coord.save_mgr = SaveManager(tmp_path / "save.json")
    coord.sim = SimulationEngine(BASE_DIR, None)
    coord.sim.state["level"] = 20
    coord.sim.state["shells"] = 10000
    coord.sim.buy_fish("t1_guppy_sun")
    coord.sim.buy_fish("t1_guppy_sakura")
    api = BridgeApi(coord)

    uids = [f["uid"] for f in coord.sim.state["fish"][1:3]]
    res = api.sell_fish_batch(uids)
    assert res["ok"] is True
    assert res["payout"]["sold_count"] == 2
    assert (tmp_path / "save.json").is_file()


def test_global_escape_listener_drain() -> None:
    listener = GlobalInputListener(on_toggle_mode=lambda: None)
    assert listener.drain_escape() is False
    listener._on_key_press(keyboard.Key.esc)
    toggle, events = listener.drain()
    assert toggle is False
    assert events == []  # Esc must NOT be counted as normal typing
    assert listener.drain_escape() is True
    assert listener.drain_escape() is False


def test_inspector_center_drag_esc_and_roster_batch_ui_contracts() -> None:
    css = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")
    ui = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    bridge = (BASE_DIR / "core" / "bridge_api.py").read_text(encoding="utf-8")

    # Inspector centered, wider 2-col actions, draggable
    assert "grid-template-columns: repeat(2, minmax(0, 1fr));" in css
    assert "#fish-inspector.dragging" in css
    assert "function centerInspector(" in ui
    assert "function beginInspectorDrag(" in ui
    assert "function moveInspectorDrag(" in ui
    assert "function endInspectorDrag(" in ui
    assert "function handleEscapeAction(" in ui

    # Win11 native Esc bridge contract
    assert "drain_escape" in bridge
    assert "LuminaBridge.onNativeEscape" in bridge
    assert "onNativeEscape()" in ui

    # Roster multi-select & batch sell UI contract
    assert ".roster-fish-card.selected" in css
    assert ".roster-batch-bar" in css
    assert "selectedRosterUids" in ui
    assert "btn-roster-batch-sell" in ui
    assert "sell_fish_batch" in ui
