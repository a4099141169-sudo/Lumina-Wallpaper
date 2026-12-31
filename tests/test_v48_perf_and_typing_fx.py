"""Tests for v4.8 low-spec performance optimization & typing/combo/Enter/Volt FX.

Strictly isolated: uses tmp_path for all save writes, never mutates workspace save.json.
"""

from __future__ import annotations

import re
from pathlib import Path

from core.bridge_api import AppCoordinator, BridgeApi
from core.save_manager import SCHEMA_VERSION, SaveManager, migrate_save, normalize_target_fps
from core.simulation_engine import SimulationEngine

BASE_DIR = Path(__file__).resolve().parent.parent


def _read(rel_path: str) -> str:
    return (BASE_DIR / rel_path).read_text(encoding="utf-8")


def test_settings_defaults_validation_and_persistence(tmp_path: Path) -> None:
    assert normalize_target_fps(60) == 60
    assert normalize_target_fps(30) == 30
    assert normalize_target_fps(24) == 24
    assert normalize_target_fps(15) == 24
    assert normalize_target_fps(40) == 30
    assert normalize_target_fps(120) == 60
    assert normalize_target_fps("invalid") == 60

    # Legacy save migration preserves SCHEMA_VERSION and backfills all 4 new keys safely
    legacy = migrate_save({"schema_version": 15, "level": 3, "shells": 500, "settings": {"display_fish_limit": 25}})
    assert legacy["schema_version"] == SCHEMA_VERSION and SCHEMA_VERSION >= 16
    assert legacy["settings"]["display_fish_limit"] == 25
    assert legacy["settings"]["target_fps"] == 60
    assert legacy["settings"]["low_power_mode"] is False
    assert legacy["settings"]["typing_fx_enabled"] is True
    assert legacy["settings"]["combo_hud_enabled"] is True

    # Persistence round-trip in isolated tmp_path save.json
    save_file = tmp_path / "save.json"
    mgr = SaveManager(save_file)
    sim = SimulationEngine(BASE_DIR, None)
    updated = sim.update_settings({
        "target_fps": 30,
        "low_power_mode": True,
        "typing_fx_enabled": False,
        "combo_hud_enabled": False,
    })
    assert updated["target_fps"] == 30
    assert updated["low_power_mode"] is True
    assert updated["typing_fx_enabled"] is False
    assert updated["combo_hud_enabled"] is False

    # Out-of-range FPS snaps to closest valid preset
    snapped = sim.update_settings({"target_fps": 20})
    assert snapped["target_fps"] == 24

    assert mgr.save(sim.state) is True
    reloaded, src = mgr.load()
    assert src == "save.json" and reloaded is not None
    rs = reloaded["settings"]
    assert rs["target_fps"] == 24
    assert rs["low_power_mode"] is True
    assert rs["typing_fx_enabled"] is False
    assert rs["combo_hud_enabled"] is False


def test_occlusion_restores_user_configured_target_fps(tmp_path: Path) -> None:
    coord = AppCoordinator(
        BASE_DIR,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    coord.save_mgr = SaveManager(tmp_path / "save.json")
    coord.sim = SimulationEngine(BASE_DIR, None)
    api = BridgeApi(coord)

    scripts: list[str] = []
    coord._eval_js = lambda js: scripts.append(js)  # type: ignore[method-assign]

    # Setting target_fps=30 immediately pushes 30 when un-occluded
    api.update_settings({"target_fps": 30})
    assert any("setTargetFps(30)" in s for s in scripts)
    assert coord.get_configured_target_fps() == 30

    # Occluded -> drops to 5 FPS
    scripts.clear()
    fps_occ = coord.sync_occlusion_fps(True)
    assert fps_occ == 5
    assert any("setTargetFps(5)" in s for s in scripts)

    # Un-occluded -> restores user's configured 30 FPS (NOT hardcoded 60)
    scripts.clear()
    fps_unocc = coord.sync_occlusion_fps(False)
    assert fps_unocc == 30
    assert any("setTargetFps(30)" in s for s in scripts)

    # Switch to 24 FPS and verify occlusion round-trip restores 24 FPS
    api.update_settings({"target_fps": 24})
    scripts.clear()
    assert coord.sync_occlusion_fps(True) == 5
    assert coord.sync_occlusion_fps(False) == 24
    assert any("setTargetFps(24)" in s for s in scripts)


def test_frontend_perf_downscaling_and_particle_caps() -> None:
    mesh = _read("frontend/pixi_mesh_animator.js")
    aquascape = _read("frontend/aquascape.js")
    particles = _read("frontend/particles.js")
    renderer = _read("frontend/renderer.js")

    # Alternate-frame SimpleRope spine deformation
    assert "skipSpineUpdate" in mesh
    assert "if (!skipSpineUpdate)" in mesh
    assert "this.swimPhase = (this.swimPhase + dt * wagFreq)" in mesh
    assert "this._throttleFishMesh = this.lowPowerMode;" in renderer
    assert "this._throttleFishMesh = this.lowPowerMode ||" not in renderer
    assert "skipSpine" in renderer

    # Low-power caustics disable
    assert "setLowPowerMode(enabled)" in aquascape
    assert "this.causticsLayer.visible = !this.lowPowerMode" in aquascape
    assert "if (!this.lowPowerMode)" in aquascape

    # Particle/shockwave/floatingText hard caps
    assert "_getCaps()" in particles
    assert "maxParticles" in particles
    assert "maxShockwaves" in particles
    assert "maxFloatingTexts" in particles
    assert "maxBubbles" in particles
    assert "if (!m.sprite.visible) continue;" in particles

    # Low-power disables parallax
    assert "if (this.parallaxEnabled && !this.lowPowerMode)" in renderer


def test_frontend_snapshot_throttle_combo_hud_and_typing_fx() -> None:
    html = _read("frontend/index.html")
    css = _read("frontend/style.css")
    ui = _read("frontend/ui_overlay.js")
    renderer = _read("frontend/renderer.js")
    particles = _read("frontend/particles.js")

    # 300ms trailing snapshot throttle in ui_overlay.js
    assert "SNAPSHOT_THROTTLE_MS = 300" in ui
    assert "function scheduleThrottledSnapshot()" in ui
    assert "scheduleThrottledSnapshot();" in ui

    # #desktop-combo floating HUD anchored upper-right above safe-right & click-through, +50% scale
    assert 'id="desktop-combo"' in html
    assert 'id="dcombo-value"' in html
    assert 'id="dcombo-fill"' in html
    combo_css = css[css.index("#desktop-combo {") :]
    assert "pointer-events: none;" in combo_css
    assert "background: transparent;" in combo_css
    assert "border: none;" in combo_css
    assert "var(--pm-left)" in combo_css
    assert "var(--pm-top)" in combo_css
    assert "var(--pm-height)" in combo_css
    assert "var(--safe-right)" in combo_css
    assert "height: 84px;" in combo_css
    assert "safeRight" in _read("win32/wallpaper_window.py")
    assert "safeRight" in _read("core/bridge_api.py")
    for cls in ("stage-aqua", "stage-gold", "stage-coral", "stage-fever"):
        assert cls in css and cls in ui
    for unwanted in ("海沫青", "暖陽金", "珊瑚金"):
        assert unwanted not in ui
    assert "2500" in ui

    # Settings UI controls
    assert 'data-group="target-fps"' in ui
    assert "節能 24 FPS" in ui
    for btn_id in ("btn-low-power-toggle", "btn-typing-fx-toggle", "btn-combo-hud-toggle"):
        assert btn_id in ui

    # Keystroke energy motes (enlarged luminous orb + comet trail), Enter underwater firework (no crit text),
    # seabed-only tremor, Volt ev.targets arcs, Fever golden tide
    assert "_spawnKeystrokeMote" in renderer
    assert "this.lowPowerMode ? 12 : 24" in renderer
    assert "texEnergyOrbAqua" in particles and "texEnergyOrbGold" in particles
    assert "texFireworkPetal" in particles
    assert "spawnUnderwaterFirework" in particles and "spawnUnderwaterFirework" in renderer
    assert "m.trail" in renderer
    assert "triggerMoteArrival" in renderer
    assert "ev.target_uid" in renderer
    assert "enterBeams" in renderer
    assert "暴擊產出!" not in renderer
    assert "triggerSeabedShake" in renderer
    assert "this.aquascape.substrateLayer.position.set(shakeX" in renderer
    assert "this.aquascape.midLayer.position.set(" in renderer
    assert "this.aquascape.fgLayer.position.set(" in renderer
    assert "pent.sprite.position.set(pent.x + shakeX, sy + shakeY" in renderer
    assert "this.aquascape.bgLayer.position" not in renderer
    assert "this.fishLayer.position" not in renderer
    assert "ev.targets" in renderer
    assert "voltArcs" in renderer
    assert "this.synergyGfx" in renderer
    assert "bubble_digits/" in ui and "renderBubbleDigits" in ui
    assert "bubbleDigitPop" in css and ".bubble-digit" in css
    assert "feverRainLayer" in particles and "feverRainItems" in particles
    assert "spawnFeverCascade" in particles and "spawnFeverCascade" in renderer
    for tex in ("makeFeverShellTexture", "makeFeverKelpTexture", "makeFeverStarfishTexture"):
        assert tex in particles

    # Zero pure black & zero shadowBlur in executable JS
    for rel in ("frontend/index.html", "frontend/style.css", "frontend/ui_overlay.js", "frontend/renderer.js", "frontend/pixi_mesh_animator.js", "frontend/aquascape.js", "frontend/particles.js"):
        txt = _read(rel)
        assert "#000000" not in txt.lower(), f"Pure black found in {rel}"
    for rel in ("frontend/ui_overlay.js", "frontend/renderer.js", "frontend/pixi_mesh_animator.js", "frontend/aquascape.js", "frontend/particles.js"):
        no_comments = re.sub(r"//.*?$|/\*.*?\*/", "", _read(rel), flags=re.MULTILINE | re.DOTALL)
        assert "shadowBlur" not in no_comments, f"shadowBlur usage found in {rel}"


def test_bubble_digit_assets_0_to_9_valid_vivid_transparent() -> None:
    from PIL import Image

    digit_dir = BASE_DIR / "frontend" / "bubble_digits"
    for d in range(10):
        path = digit_dir / f"{d}.png"
        assert path.is_file(), f"Missing bubble digit PNG: {path}"
        with Image.open(path) as img:
            assert img.mode == "RGBA"
            assert img.height == 256 and 100 <= img.width <= 256
            w, h = img.size
            for cx, cy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
                assert img.getpixel((cx, cy))[3] == 0, f"Corner not transparent in {path.name}"
            alpha = img.getchannel("A")
            bbox = alpha.point(lambda a: 255 if a >= 24 else 0).getbbox()
            assert bbox is not None, f"Empty glyph in {path.name}"
            # Verify vivid colorful pixels (not monochrome/pure black)
            rgb_data = list(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata())
            vivid = sum(
                1 for r, g, b, a in rgb_data[::8]
                if a > 200 and (max(r, g, b) - min(r, g, b)) >= 80
            )
            assert vivid >= 400, f"Digit {d} lacks vivid colors ({vivid})"
            pure_black = sum(1 for r, g, b, a in rgb_data[::8] if a > 200 and r == 0 and g == 0 and b == 0)
            assert pure_black == 0, f"Pure black pixel found in {path.name}"
