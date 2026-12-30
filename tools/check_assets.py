"""Asset validator for Lumina Wallpaper Tank (version-grouped summary)."""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
MANIFEST_PATH = BASE_DIR / "assets" / "assets_manifest.json"


def _is_white_pixel(px: tuple[int, int, int, int]) -> bool:
    r, g, b, a = px
    return a > 230 and r > 242 and g > 242 and b > 242


def inspect_image(path: Path, requires_alpha: bool) -> list[str]:
    warnings: list[str] = []
    try:
        with Image.open(path) as raw:
            w, h = raw.size
            rgba = raw.convert("RGBA")
            has_alpha_mode = raw.mode in ("RGBA", "LA", "PA")
    except Exception as exc:
        return [f"無法讀取圖片: {exc}"]

    if w < 128 or h < 128:
        warnings.append(f"解析度偏低 ({w}x{h})")

    if requires_alpha:
        if not has_alpha_mode:
            warnings.append("缺乏 Alpha 透明通道（請改為去背 RGBA PNG）")

        corners = [
            rgba.getpixel((0, 0)),
            rgba.getpixel((w - 1, 0)),
            rgba.getpixel((0, h - 1)),
            rgba.getpixel((w - 1, h - 1)),
        ]
        if sum(1 for c in corners if _is_white_pixel(c)) >= 3:
            warnings.append("四角為純白不透明背景，疑似尚未去背")

        alpha_band = rgba.getchannel("A")
        bbox = alpha_band.point(lambda a: 255 if a >= 16 else 0).getbbox()
        if bbox is None:
            warnings.append("整張圖片完全透明")
        else:
            left, top, right, bottom = bbox
            pad_x = min(left, w - right) / max(1, w)
            pad_y = min(top, h - bottom) / max(1, h)
            occ_w = (right - left) / max(1, w)
            occ_h = (bottom - top) / max(1, h)
            if pad_x < 0.02 or pad_y < 0.02:
                warnings.append("主體貼近邊緣 (<2% 留白)，魚鰭可能遭到裁切")
            if occ_w < 0.25 and occ_h < 0.25:
                warnings.append("主體佔比過小 (<25%)，建議重新裁切放大")

        step = max(1, min(w, h) // 160)
        semi_total = 0
        semi_white = 0
        for y in range(0, h, step):
            for x in range(0, w, step):
                r, g, b, a = rgba.getpixel((x, y))
                if 20 < a < 210:
                    semi_total += 1
                    if r > 238 and g > 238 and b > 238:
                        semi_white += 1
        if semi_total >= 12 and (semi_white / semi_total) > 0.38:
            warnings.append(f"邊緣疑似殘留白邊 ({int(semi_white * 100 / semi_total)}%)")

    return warnings


def run_check() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass

    if not MANIFEST_PATH.is_file():
        print(f"[ERROR] 找不到素材清單: {MANIFEST_PATH}")
        return 1

    manifest: dict[str, Any] = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    assets = manifest.get("assets", [])
    by_ver_total: dict[str, int] = defaultdict(int)
    by_ver_ok: dict[str, int] = defaultdict(int)
    warn_count = 0

    print(f"=== Lumina Wallpaper Tank 素材檢測 ({manifest.get('version', 'v0.2')}) ===")
    print(f"清單總數: {len(assets)} 張")

    for entry in assets:
        ver = entry.get("version", "v0.1")
        by_ver_total[ver] += 1
        full_path = BASE_DIR / entry["path"]
        if not full_path.is_file():
            continue
        by_ver_ok[ver] += 1
        warnings = inspect_image(full_path, bool(entry.get("requires_alpha", True)))
        if warnings:
            warn_count += 1
            print(f"[WARN] [{ver}] {entry['path']} ({entry['name']})")
            for w in warnings:
                print(f"       - {w}")

    print("\n--- 版本素材就緒摘要 ---")
    for ver in sorted(by_ver_total.keys()):
        print(f"  {ver}: {by_ver_ok[ver]}/{by_ver_total[ver]} 就緒")
    print(f"品質警告: {warn_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(run_check())
