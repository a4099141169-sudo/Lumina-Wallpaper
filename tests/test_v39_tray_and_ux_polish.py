"""v3.9 Tests: System tray quick actions, isolated coordinator tray hooks & full-repo pure-black scan."""

from __future__ import annotations

import json
from pathlib import Path

from core.bridge_api import AppCoordinator
from core.save_manager import SaveManager
from core.simulation_engine import SimulationEngine
from win32.tray_manager import TrayManager

BASE_DIR = Path(__file__).resolve().parent.parent


def test_tray_manager_quick_actions_and_backward_compat() -> None:
    # Legacy call without new callbacks must remain 100% backward compatible
    legacy_tray = TrayManager(
        is_interactive=lambda: False,
        on_toggle_mode=lambda: None,
        on_rescan_assets=lambda: None,
        on_reset_save=lambda: None,
        on_exit=lambda: None,
        on_save_now=lambda: True,
    )
    legacy_texts = [i.text for i in legacy_tray._build_menu().items if hasattr(i, "text") and i.text]
    assert "立即存檔" in legacy_texts
    assert "一鍵收成全缸寶物" not in legacy_texts

    # Full quick actions menu
    calls = {"collect": 0, "clock": 0}
    state = {"clock": False}

    def on_collect() -> None:
        calls["collect"] += 1

    def on_clock() -> None:
        calls["clock"] += 1
        state["clock"] = not state["clock"]

    tray = TrayManager(
        is_interactive=lambda: False,
        on_toggle_mode=lambda: None,
        on_rescan_assets=lambda: None,
        on_reset_save=lambda: None,
        on_exit=lambda: None,
        on_save_now=lambda: True,
        on_collect_all=on_collect,
        on_toggle_clock=on_clock,
        is_clock_enabled=lambda: state["clock"],
    )
    items = list(tray._build_menu().items)
    by_text = {i.text: i for i in items if hasattr(i, "text") and i.text}
    assert "一鍵收成全缸寶物" not in by_text
    assert "重新掃描 assets 素材" not in by_text
    assert "顯示桌面微光時鐘" in by_text
    assert "立即存檔" in by_text

    by_text["顯示桌面微光時鐘"](None)
    assert calls == {"collect": 0, "clock": 1}
    assert state["clock"] is True


def test_coordinator_tray_quick_actions_isolated(tmp_path: Path) -> None:
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    isolated_save = tmp_path / "save.json"
    coord.save_mgr = SaveManager(isolated_save)
    coord.sim = SimulationEngine(BASE_DIR, None)

    # Seed a pending drop and collect via tray hook
    fish = coord.sim._active_bucket()["fish"][0]
    coord.sim._active_bucket()["pending_drops"].append(
        {
            "drop_id": "tray_drop_1",
            "fish_uid": fish["uid"],
            "species_id": fish["species_id"],
            "item_id": "scale_azure_mist",
            "item_name": "蔚藍霧鱗",
            "shell_value": 150,
            "exp_reward": 12,
            "is_star_pearl": False,
        }
    )
    res = coord.collect_all_from_tray()
    assert res["ok"] is True and res["count"] == 1
    assert isolated_save.is_file()

    # Toggle desktop clock on/off & verify persistence to tmp_path only
    assert coord.is_clock_enabled() is False
    assert coord.toggle_clock_from_tray() is True
    assert coord.is_clock_enabled() is True
    saved_on = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert saved_on["settings"]["desktop_clock"] is True
    assert coord.toggle_clock_from_tray() is False
    assert coord.is_clock_enabled() is False
    saved_off = json.loads(isolated_save.read_text(encoding="utf-8"))
    assert saved_off["settings"]["desktop_clock"] is False


def test_zero_pure_black_including_core_and_win32() -> None:
    token = "#" + "000000"
    targets = list((BASE_DIR / "data").rglob("*.json"))
    for ext in ("*.css", "*.js", "*.html"):
        targets.extend((BASE_DIR / "frontend").glob(ext))
    targets.extend((BASE_DIR / "core").glob("*.py"))
    targets.extend((BASE_DIR / "win32").glob("*.py"))
    targets.append(BASE_DIR / "README.md")

    offenders = [str(p.relative_to(BASE_DIR)) for p in targets if token in p.read_text(encoding="utf-8").lower()]
    assert not offenders, f"Pure black literal found in: {offenders}"
