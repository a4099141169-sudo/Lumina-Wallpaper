"""Slice 3x3 UI & Star Chart icon sheets into 512x512 transparent RGBA PNGs.

Usage:
  python tools/slice_ui_grid.py --sheet U1 path/to/U1.png
  python tools/slice_ui_grid.py --all path/to/folder_with_U1_to_T4
"""

from __future__ import annotations

import argparse
import sys
from collections import deque
from pathlib import Path
from typing import Iterable

from PIL import Image

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_OUT_DIR = BASE_DIR / "assets" / "ui"

SHEET_MAP: dict[str, list[str | None]] = {
    "U1": [
        "nav_shop", "nav_pets", "nav_orders",
        "nav_decor", "nav_tanks", "nav_reserve",
        "nav_fusion", "nav_upgrade", "nav_codex",
    ],
    "U2": [
        "nav_talents", "nav_stats", "nav_settings",
        "nav_aquascape", "nav_harvest", "nav_photo",
        "nav_clean", "nav_passthrough", "currency_shell",
    ],
    "U3": [
        "currency_pearl", "currency_crystal", "crown_normal",
        "crown_jade", "crown_azure", "crown_astral",
        "crown_prism", None, None,
    ],
    "T1": [
        "talent_core_node", "talent_n1_breeze_key", "talent_n2_combo_flow",
        "talent_n3_scroll_wave", "talent_n4_enter_bloom", "talent_n5_fever_extend",
        "talent_n6_starlight_trail", "talent_keystone_north", None,
    ],
    "T2": [
        "talent_e1_shell_tide", "talent_e2_pearl_luster", "talent_e3_merchant_favor",
        "talent_e4_offline_harbor", "talent_e5_feed_digest", "talent_e6_crown_glory",
        "talent_keystone_east", None, None,
    ],
    "T3": [
        "talent_s1_prism_sense", "talent_s2_star_blessing", "talent_s3_pity_warmth",
        "talent_s4_fusion_swift", "talent_s5_upgrade_grace", "talent_s6_pity_surge",
        "talent_keystone_south", None, None,
    ],
    "T4": [
        "talent_w1_pet_haste", "talent_w2_pet_bond", "talent_w3_decor_aura",
        "talent_w4_auto_scout", "talent_w5_reserve_harmony", "talent_keystone_west",
        None, None, None,
    ],
}


def all_mapped_icon_names() -> list[str]:
    names: list[str] = []
    for cells in SHEET_MAP.values():
        for name in cells:
            if name:
                names.append(name)
    return names


def _remove_white_border_bg(rgba: Image.Image, white_thresh: int = 236, feather_low: int = 206) -> Image.Image:
    """Flood-fill opaque near-white background connected to image borders."""
    px = rgba.load()
    w, h = rgba.size
    corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
    if all(c[3] < 20 for c in corners):
        return rgba

    visited = [[False] * w for _ in range(h)]
    q: deque[tuple[int, int]] = deque()

    def is_bg_like(r: int, g: int, b: int, a: int) -> bool:
        if a < 20:
            return True
        hi = max(r, g, b)
        lo = min(r, g, b)
        return lo >= white_thresh and (hi - lo) <= 22

    for x in range(w):
        for y in (0, h - 1):
            if not visited[y][x] and is_bg_like(*px[x, y]):
                visited[y][x] = True
                q.append((x, y))
    for y in range(h):
        for x in (0, w - 1):
            if not visited[y][x] and is_bg_like(*px[x, y]):
                visited[y][x] = True
                q.append((x, y))

    while q:
        cx, cy = q.popleft()
        r, g, b, _ = px[cx, cy]
        px[cx, cy] = (r, g, b, 0)
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < w and 0 <= ny < h and not visited[ny][nx]:
                if is_bg_like(*px[nx, ny]):
                    visited[ny][nx] = True
                    q.append((nx, ny))

    # Soft feather strictly on pixels bordering transparent background
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            near_clear = (
                px[x - 1, y][3] == 0
                or px[x + 1, y][3] == 0
                or px[x, y - 1][3] == 0
                or px[x, y + 1][3] == 0
            )
            if not near_clear:
                continue
            lo = min(r, g, b)
            hi = max(r, g, b)
            if lo >= feather_low and (hi - lo) <= 28:
                t = (white_thresh - lo) / float(max(1, white_thresh - feather_low))
                new_a = max(0, min(a, int(round(a * max(0.0, min(1.0, t))))))
                px[x, y] = (r, g, b, new_a)
    return rgba


def _fit_centered_square(rgba: Image.Image, target_size: int = 512, margin_ratio: float = 0.08) -> Image.Image:
    alpha = rgba.getchannel("A")
    bbox = alpha.point(lambda a: 255 if a >= 16 else 0).getbbox()
    if bbox is None:
        return Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    cropped = rgba.crop(bbox)
    cw, ch = cropped.size
    inner = max(16, int(round(target_size * (1.0 - margin_ratio * 2.0))))
    scale = inner / float(max(cw, ch))
    nw = max(1, int(round(cw * scale)))
    nh = max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", (target_size, target_size), (0, 0, 0, 0))
    canvas.paste(resized, ((target_size - nw) // 2, (target_size - nh) // 2), resized)
    return canvas


def slice_sheet(
    sheet_code: str,
    image_path: Path,
    out_dir: Path = DEFAULT_OUT_DIR,
    target_size: int = 512,
) -> list[Path]:
    code = sheet_code.upper()
    if code not in SHEET_MAP:
        raise ValueError(f"Unknown sheet code: {sheet_code} (expected one of {sorted(SHEET_MAP)})")
    names = SHEET_MAP[code]
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    with Image.open(image_path) as raw:
        rgba = raw.convert("RGBA")
        w, h = rgba.size
        cell_w = w / 3.0
        cell_h = h / 3.0
        for idx, stem in enumerate(names):
            if not stem:
                continue
            row = idx // 3
            col = idx % 3
            x0 = int(round(col * cell_w))
            y0 = int(round(row * cell_h))
            x1 = int(round((col + 1) * cell_w))
            y1 = int(round((row + 1) * cell_h))
            cell = rgba.crop((x0, y0, x1, y1))
            cell = _remove_white_border_bg(cell)
            out_img = _fit_centered_square(cell, target_size=target_size)
            dest = out_dir / f"{stem}.png"
            out_img.save(dest, format="PNG")
            written.append(dest)
    return written


def _discover_sheet_files(folder: Path) -> Iterable[tuple[str, Path]]:
    for code in SHEET_MAP:
        for ext in (".png", ".webp", ".jpg", ".jpeg"):
            for cand in (folder / f"{code}{ext}", folder / f"{code.lower()}{ext}", folder / f"{code}_colored{ext}"):
                if cand.is_file():
                    yield code, cand
                    break
            else:
                continue
            break


def main() -> int:
    parser = argparse.ArgumentParser(description="Slice 3x3 Lumina Storybook UI & Star Chart icon sheets.")
    parser.add_argument("--sheet", choices=sorted(SHEET_MAP), help="Single sheet code (U1..U3, T1..T4).")
    parser.add_argument("input", nargs="?", type=Path, help="Input 3x3 sheet image path.")
    parser.add_argument("--all", dest="all_dir", type=Path, help="Directory containing U1..T4 images.")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT_DIR, help="Output directory (default: assets/ui).")
    parser.add_argument("--size", type=int, default=512, help="Output square icon size (default: 512).")
    args = parser.parse_args()

    if args.all_dir:
        found = list(_discover_sheet_files(args.all_dir))
        if not found:
            print(f"No U1..T4 sheet images found in {args.all_dir}")
            return 1
        total = 0
        for code, path in found:
            files = slice_sheet(code, path, out_dir=args.out, target_size=args.size)
            total += len(files)
            print(f"[{code}] {path.name} -> {len(files)} icons")
        print(f"Done: {total} icons written to {args.out}")
        return 0

    if not args.sheet or not args.input:
        parser.error("Provide --sheet <CODE> <image> or --all <dir>")
    files = slice_sheet(args.sheet, args.input, out_dir=args.out, target_size=args.size)
    print(f"[{args.sheet}] {args.input.name} -> {len(files)} icons written to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
