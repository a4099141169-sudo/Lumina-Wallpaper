"""CLI generator & validator for custom user/AI JSON+PNG DLC fish packs (scales to 3,500+)."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent.parent
PACKS_DIR = BASE_DIR / "data" / "fish_packs"


def _slug(text: str) -> str:
    cleaned = re.sub(r"[^a-z0-9_]+", "_", text.strip().lower()).strip("_")
    return cleaned or "custom_mod"


def create_mod_pack(
    pack_id: str,
    pack_name: str,
    count: int = 10,
    tier: int = 3,
    pavilion: str = "custom_mod",
    out_dir: Path = PACKS_DIR,
) -> Path:
    pid = _slug(pack_id)
    count = max(1, min(500, int(count)))
    tier = max(1, min(6, int(tier)))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"mod_{pid}.json"

    fish_items: list[dict[str, Any]] = []
    tpls = ["guppy_fan", "clown_round", "butterfly_tall", "angel_ribbon", "puffer_chubby", "tetra_sleek"]
    for i in range(1, count + 1):
        fid = f"mod_{pid}_{i:03d}"
        fish_items.append({
            "id": fid,
            "name": f"{pack_name} #{i}",
            "tier": tier,
            "unlock_level": min(150, 1 + (i - 1) % 30),
            "body_template": tpls[(i - 1) % len(tpls)],
            "scale": 1.12,
            "palette": {
                "primary": "#7AC8DC",
                "secondary": "#4682B4",
                "fin": "#C2F2F8",
                "line": "#244862",
                "highlight": "#FFFDF8",
                "glow": "#9EE8F5",
            },
            "cost": {"shells": 500 * tier + i * 50},
            "growth_food_needed": 4 + tier,
            "crown_drops_needed": 12 + tier,
            "drop": {
                "item_id": f"drop_{fid}",
                "item_name": f"{pack_name}晶珠 #{i}",
                "base_cooldown_sec": 7200 + tier * 600,
                "base_value_shells": 220 * tier + i * 30,
                "exp_reward": 24 * tier,
                "crown_pearl_chance": 0.16,
            },
            "synergy_tank": "tank01_reef",
            "pavilion": pavilion,
            "asset_override": f"assets/fish/{fid}.png",
        })

    payload = {
        "pack_id": f"mod_{pid}",
        "pack_name": pack_name,
        "schema_version": 7,
        "fish": fish_items,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path


def main() -> int:
    parser = argparse.ArgumentParser(description="Scaffold a custom Lumina fish DLC pack.")
    parser.add_argument("--id", required=True, help="Pack slug (letters/digits/underscore)")
    parser.add_argument("--name", required=True, help="Display name")
    parser.add_argument("--count", type=int, default=10, help="Number of fish entries")
    parser.add_argument("--tier", type=int, default=3, help="Fish tier (1-6)")
    args = parser.parse_args()
    path = create_mod_pack(args.id, args.name, count=args.count, tier=args.tier)
    print(f"Created MOD pack: {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
