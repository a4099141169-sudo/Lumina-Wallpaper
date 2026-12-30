"""Tests for Lumina Wallpaper Tank v3.4: Achievements, Photo Snapshot, Parallax & Desktop Clock."""

from __future__ import annotations

import base64
import shutil
from pathlib import Path

from core.bridge_api import save_snapshot_png
from core.save_manager import SCHEMA_VERSION, SaveManager
from core.simulation_engine import SimulationEngine
from tools.validate_catalog import validate_all

BASE_DIR = Path(__file__).resolve().parent.parent

# Minimal valid 1x1 transparent PNG payload
TINY_PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII="
)


def test_schema_v11_migration_real_save_copy(tmp_path: Path) -> None:
    real_save = BASE_DIR / "save.json"
    copy_path = tmp_path / "save.json"
    shutil.copy2(real_save, copy_path)
    mgr = SaveManager(copy_path)
    migrated, src = mgr.load()
    assert src == "save.json"
    assert migrated is not None
    assert migrated["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 11
    assert "achievements_claimed" in migrated
    assert "desktop_clock" in migrated["settings"]
    assert "parallax_enabled" in migrated["settings"]


def test_achievements_catalog_and_claim_lifecycle() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    achs = sim.achievements.get_status_list(sim.state, sim.get_beauty_score())
    assert len(achs) == 18

    sim.state["stats"]["total_keys"] = 1200
    sim.state["fish"][0]["stage"] = 1
    status = {a["id"]: a for a in sim.achievements.get_status_list(sim.state, sim.get_beauty_score())}
    assert status["ach_keys_1k"]["ready"] is True
    assert status["ach_first_adult"]["ready"] is True

    pre_p = sim.state["star_pearls"]
    pre_e = sim.state["abyssal_essence"]
    ok, msg, _ = sim.claim_achievement("ach_keys_1k")
    assert ok is True, msg
    assert sim.state["star_pearls"] == pre_p + 2
    assert sim.state["abyssal_essence"] == pre_e + 5

    ok2, _, _ = sim.claim_achievement("ach_keys_1k")
    assert ok2 is False


def test_save_snapshot_png_validation_and_write(tmp_path: Path) -> None:
    # Reject invalid prefix
    ok_bad, _, _ = save_snapshot_png("not-a-data-url", output_dir=tmp_path)
    assert ok_bad is False

    # Reject non-PNG bytes
    fake = "data:image/png;base64," + base64.b64encode(b"NOTPNGDATA").decode("ascii")
    ok_fake, _, _ = save_snapshot_png(fake, output_dir=tmp_path)
    assert ok_fake is False

    # Accept valid PNG and write atomically
    good = "data:image/png;base64," + base64.b64encode(TINY_PNG_BYTES).decode("ascii")
    ok, dest, _ = save_snapshot_png(good, output_dir=tmp_path)
    assert ok is True and dest is not None and dest.is_file()
    assert dest.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_settings_desktop_clock_and_parallax() -> None:
    sim = SimulationEngine(BASE_DIR, None)
    assert sim.state["settings"]["desktop_clock"] is False
    assert sim.state["settings"]["parallax_enabled"] is True

    updated = sim.update_settings({"desktop_clock": True, "parallax_enabled": False})
    assert updated["desktop_clock"] is True
    assert updated["parallax_enabled"] is False


def test_validate_catalog_includes_achievements() -> None:
    ok, errors, stats = validate_all(BASE_DIR)
    assert ok is True, f"Catalog errors: {errors}"
    assert stats["achievements"] == 18
