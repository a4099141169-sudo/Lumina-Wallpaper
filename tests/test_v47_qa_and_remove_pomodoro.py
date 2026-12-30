"""v4.7 Tests: Verify complete removal of standalone focus timer & addition of Settings/MD Q&A."""

from __future__ import annotations

import inspect
import re
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.simulation_engine import SimulationEngine
from win32.tray_manager import TrayManager

BASE_DIR = Path(__file__).resolve().parent.parent

# Build forbidden tokens dynamically so this file stays residue-free.
FORBIDDEN_TOKENS = (
    "番茄" + "鐘",
    "start_focus" + "_session",
    "cancel_focus" + "_session",
    "clock-" + "focus",
    "focus_session" + "_complete",
    "toggle_focus" + "_from_tray",
    "on_toggle" + "_focus",
)


def _iter_repo_text_files() -> list[Path]:
    skip_dirs = {".git", "__pycache__", ".pytest_cache", "node_modules"}
    skip_files = {"save.json", "save.backup.json"}
    exts = {".py", ".js", ".html", ".css", ".json", ".md"}
    files: list[Path] = []
    for p in BASE_DIR.rglob("*"):
        if not p.is_file():
            continue
        if any(part in skip_dirs for part in p.parts):
            continue
        if p.name in skip_files or p.name.startswith("《微光深海桌布") or p.suffix.lower() not in exts:
            continue
        files.append(p)
    return files


def test_zero_pomodoro_residue_across_code_and_markdown() -> None:
    hits: list[str] = []
    for path in _iter_repo_text_files():
        text = path.read_text(encoding="utf-8", errors="ignore")
        for tok in FORBIDDEN_TOKENS:
            if tok in text:
                hits.append(f"{path.relative_to(BASE_DIR)} contains {tok}")
    assert not hits, f"Removed timer residue found:\n" + "\n".join(hits)


def test_focus_apis_removed_and_dolphin_echo_preserved() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert not hasattr(sim, "_focus_session")
    assert not hasattr(sim, "start_focus" + "_session")
    assert not hasattr(sim, "cancel_focus" + "_session")
    assert not hasattr(BridgeApi, "start_focus" + "_session")
    assert not hasattr(BridgeApi, "cancel_focus" + "_session")
    assert not hasattr(AppCoordinator, "is_focus" + "_active")
    assert not hasattr(AppCoordinator, "toggle_focus" + "_from_tray")

    tray_params = inspect.signature(TrayManager.__init__).parameters
    assert ("on_toggle" + "_focus") not in tray_params
    assert ("is_focus" + "_active") not in tray_params

    snap = sim.build_snapshot(include_catalogs=False)
    assert "focus_session" not in snap["state"]

    # Updated empty time-spring hint
    sim.state["time_springs"] = 0
    ok, msg, _ = sim.use_time_spring(sim._active_bucket()["fish"][0]["uid"])
    assert ok is False
    assert msg == "目前沒有時光微縮發條（可由時空龍蝦或漂流瓶獲得）"

    # Dolphin Echo passive chest + legacy save fields remain functional
    sim.state["owned_pets"].append("pet_dolphin_echo")
    sim._active_bucket()["equipped_pets"].append("pet_dolphin_echo")
    sim._focus_sec = 1499.0
    res = sim.apply_input_event("key", 10.0)
    assert any(e.get("type") == "dolphin_chest" for e in res["events"])
    assert sim.state["stats"]["pomodoro_count"] == 1
    assert sim.state["daily_milestones"]["pomodoro"] is True
    assert sim.state["star_pearls"] >= 2

    # UI stats page uses renamed Dolphin chest wording
    ui_text = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    assert '["海豚寶箱", s.pomodoro_count || 0]' in ui_text
    assert "觸發海豚領航員寶箱（獎勵 +360 海貝）" in ui_text


def test_ingame_settings_qa_structure_and_win11_compat() -> None:
    ui_text = (BASE_DIR / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")
    css_text = (BASE_DIR / "frontend" / "style.css").read_text(encoding="utf-8")

    expected_questions = [
        "Q1：珍珠怎麼取得？",
        "Q2：平常打字、Combo、Fever 與滑鼠對魚缸有什麼影響？",
        "Q3：海貝、珍珠、深淵精華三種貨幣分別用在哪裡？",
        "Q4：飼養員經驗（EXP）怎麼來？打字會直接加經驗嗎？",
        "Q5：Alt+H 穿透模式與互動模式差在哪？為什麼某些視窗打字沒感應？",
        "Q6：魚會餓死嗎？關閉程式還有進度嗎？",
        "Q7：時光微縮發條怎麼拿到？有什麼用？",
        "Q8：怎麼備份存檔或換到另一台電腦繼續玩？",
    ]
    assert "const FAQ_ITEMS =" in ui_text
    for q in expected_questions:
        assert q in ui_text, f"Missing in-game FAQ question: {q}"

    # Win11 24H2 onNativeMouse requires <button> trigger; Q1 opens by default
    assert '<button type="button" class="qa-q"' in ui_text
    assert 'class="qa-item${idx === 0 ? " open" : ""}"' in ui_text
    assert 'aria-expanded="${idx === 0 ? "true" : "false"}"' in ui_text
    assert 'settingsPanel.querySelectorAll(".qa-q")' in ui_text

    # Warm-glass styles present and zero pure black
    for sel in (".qa-list", ".qa-item", ".qa-q", ".qa-a"):
        assert sel in css_text, f"Missing CSS selector: {sel}"
    assert ("#" + "000000") not in css_text.lower()

    # No single-char currency units inside FAQ_ITEMS
    faq_block = ui_text.split("const FAQ_ITEMS =")[1].split("];")[0]
    single_char_hits = re.findall(r"[0-9}\)]\s?(?:貝|珠)(?![幣光母])", faq_block)
    assert not single_char_hits, f"Single-char currency unit in FAQ_ITEMS: {single_char_hits}"


def test_root_faq_md_and_readme_link() -> None:
    faq_path = BASE_DIR / "FAQ.md"
    readme_path = BASE_DIR / "README.md"
    assert faq_path.is_file(), "FAQ.md missing at project root"

    faq = faq_path.read_text(encoding="utf-8")
    readme = readme_path.read_text(encoding="utf-8")

    for i in range(1, 9):
        assert f"## Q{i}：" in faq, f"Missing Q{i} heading in FAQ.md"

    for token in (
        "12/s",
        "2.5 秒",
        "3,000px",
        "UIPI",
        "24 小時",
        "48 小時",
        "1.25",
        "1.3",
        "時空龍蝦王",
        "save.json",
        "Google Drive",
        "海貝",
        "珍珠",
        "深淵精華",
    ):
        assert token in faq, f"FAQ.md missing key detail: {token}"

    assert ("#" + "000000") not in faq.lower()
    single_char_hits = re.findall(r"[0-9}\)]\s?(?:貝|珠)(?![幣光母])", faq)
    assert not single_char_hits, f"Single-char currency unit in FAQ.md: {single_char_hits}"
    assert "FAQ.md" in readme, "README.md should link to FAQ.md"
