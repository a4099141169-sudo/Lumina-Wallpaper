"""v5.2 tests: Coral Island item icons pipeline & missing-ingredient source-fish tooltip."""

from __future__ import annotations

import io
import re
import urllib.request
from pathlib import Path

from PIL import Image

from core.asset_server import ALLOWED_ASSET_CATS, LocalAssetServer
from core.bridge_api import AppCoordinator

ROOT = Path(__file__).resolve().parent.parent

SCREENSHOT_ITEMS = [
    "pearl_silver_mini",
    "pearl_sakura_dew",
    "scale_azure_mist",
    "scale_neon_spark",
    "shell_ruby_tiny",
    "dew_blossom",
    "shell_morning_dew",
]


def test_item_png_assets_served_transparent_and_resized(tmp_path: Path) -> None:
    assert "items" in ALLOWED_ASSET_CATS
    srv = LocalAssetServer(ROOT, cache_dir=tmp_path / "cache")
    port = srv.start()
    try:
        for item_id in SCREENSHOT_ITEMS:
            disk_path = ROOT / "assets" / "items" / f"{item_id}.png"
            assert disk_path.is_file(), f"Missing item PNG: {disk_path}"

            url = f"http://127.0.0.1:{port}/opt-asset/items/{item_id}.png"
            with urllib.request.urlopen(url, timeout=5) as resp:
                assert resp.status == 200
                assert resp.headers.get("Content-Type") == "image/png"
                data = resp.read()

            with Image.open(io.BytesIO(data)) as im:
                assert im.mode == "RGBA"
                assert max(im.size) <= 256
                # Corners must be transparent (cleanly matted, no white box)
                w, h = im.size
                for cx, cy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
                    assert im.getpixel((cx, cy))[3] == 0, f"{item_id} corner ({cx},{cy}) opaque"
    finally:
        srv.stop()


def test_scan_asset_manifest_discovers_all_7_items() -> None:
    coord = AppCoordinator(
        ROOT,
        {"vx": 0, "vy": 0, "vw": 1920, "vh": 1080, "safeBottom": 64},
        asset_base_url="http://127.0.0.1:0",
    )
    manifest = coord.scan_asset_manifest()
    for item_id in SCREENSHOT_ITEMS:
        assert item_id in manifest, f"{item_id} missing from scan_asset_manifest()"
        assert "/opt-asset/items/" in manifest[item_id] or manifest[item_id].startswith("data:image/png;base64,")


def test_frontend_visual_items_and_source_tooltip_contracts() -> None:
    html = (ROOT / "frontend" / "index.html").read_text(encoding="utf-8")
    css = (ROOT / "frontend" / "style.css").read_text(encoding="utf-8")
    renderer = (ROOT / "frontend" / "renderer.js").read_text(encoding="utf-8")
    overlay = (ROOT / "frontend" / "ui_overlay.js").read_text(encoding="utf-8")

    # HTML & CSS contracts
    assert 'id="item-source-tooltip"' in html
    assert "body.mode-passthrough #item-source-tooltip" in css
    assert "#item-source-tooltip" in css
    assert ".item-tile" in css
    assert ".ing-pill.missing" in css
    assert ".ing-pill-img" in css
    assert ".order-item-img" in css

    # Renderer fallback contract
    assert "function buildItemFallbackCanvas(" in renderer
    assert 'kind === "item"' in renderer
    assert "buildItemFallbackCanvas(id, spec)" in renderer

    # UI overlay source-fish tooltip & dual hover paths (native + Win11 24H2)
    assert "let itemSourceMap = new Map();" in overlay
    assert "function getItemPreviewUrl(itemId)" in overlay
    assert "function showItemSourceTooltip(" in overlay
    assert "function updateItemSourceTooltipAt(cx, cy)" in overlay
    assert overlay.count("updateItemSourceTooltipAt(") >= 3  # definition + pointermove + onNativeMouse
    assert 'btn.className = "item-tile";' in overlay
    assert 'class="ing-pill' in overlay
    assert "data-item-id=" in overlay
    assert 'class="src-tip-fish-img"' in overlay
    assert 'class="src-tip-item-img"' in overlay

    # Quality & style guardrails: zero pure black, zero shadowBlur, zero bare single-char currency
    assert "#000000" not in css.lower()
    assert "#000000" not in renderer.lower()
    assert "#000000" not in overlay.lower()
    assert ".shadowBlur" not in renderer
    assert re.search(r"[\d\}\)](?:貝|珠)", overlay) is None
    assert re.search(r"[\d\}\)](?:貝|珠)", renderer) is None
