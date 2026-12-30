"""Catalog & DLC pack validator for Lumina Wallpaper Tank.

Verifies unique IDs, valid unlock levels, recipe/talent integrity, and zero #000000.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent


def validate_all(base_dir: Path = BASE_DIR) -> tuple[bool, list[str], dict[str, int]]:
    errors: list[str] = []
    stats: dict[str, int] = {}

    data_dir = Path(base_dir) / "data"
    fish_ids: set[str] = set()
    fish_count = 0

    for pack_path in sorted((data_dir / "fish_packs").glob("*.json")):
        raw = pack_path.read_text(encoding="utf-8")
        if "#000000" in raw.lower():
            errors.append(f"PURE_BLACK in {pack_path.name}")
        doc: dict[str, Any] = json.loads(raw)
        for item in doc.get("fish", []):
            fid = item.get("id", "")
            if not fid:
                errors.append(f"EMPTY_FISH_ID in {pack_path.name}")
            elif fid in fish_ids:
                errors.append(f"DUPLICATE_FISH_ID: {fid} in {pack_path.name}")
            fish_ids.add(fid)
            fish_count += 1
            if int(item.get("unlock_level", 1)) < 1:
                errors.append(f"INVALID_UNLOCK_LEVEL: {fid}")
    stats["fish"] = fish_count

    for name, key in [
        ("pets_catalog.json", "pets"),
        ("decor_catalog.json", "decor"),
        ("tanks_catalog.json", "tanks"),
        ("talents_catalog.json", "talents"),
        ("fusion_recipes.json", "recipes"),
        ("achievements_catalog.json", "achievements"),
    ]:
        p = data_dir / name
        if not p.is_file():
            continue
        raw = p.read_text(encoding="utf-8")
        if "#000000" in raw.lower():
            errors.append(f"PURE_BLACK in {name}")
        doc = json.loads(raw)
        items = doc.get(key, [])
        seen: set[str] = set()
        for it in items:
            iid = it.get("id", "")
            if not iid:
                errors.append(f"EMPTY_ID in {name}")
            elif iid in seen:
                errors.append(f"DUPLICATE_ID: {iid} in {name}")
            seen.add(iid)
            if name == "fusion_recipes.json":
                res_id = it.get("result_species_id", "")
                if res_id not in fish_ids:
                    errors.append(f"RECIPE_UNKNOWN_SPECIES: {iid} -> {res_id}")
        stats[key] = len(items)

    return len(errors) == 0, errors, stats


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ok, errors, stats = validate_all(BASE_DIR)
    print("=== Lumina Catalog Validator ===")
    for k, v in stats.items():
        print(f"  {k}: {v}")
    if ok:
        print("RESULT: PASS (0 errors, 0 #000000)")
        return 0
    print(f"RESULT: FAIL ({len(errors)} errors)")
    for err in errors[:30]:
        print(f"  - {err}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
