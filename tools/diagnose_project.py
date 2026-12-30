"""One-click project health & performance diagnostics for Lumina Wallpaper Tank.

Strictly read-only — never mutates save.json or project assets.
"""

from __future__ import annotations

import importlib
import json
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.simulation_engine import SimulationEngine
from core.updater import read_local_version
from tools.validate_catalog import validate_all


def run_diagnostics(base_dir: Path = BASE_DIR) -> tuple[bool, list[str]]:
    lines: list[str] = []
    ok_all = True

    lines.append(f"Python: {sys.version.split()[0]}")
    lines.append(f"App version: {read_local_version(base_dir)}")

    for mod in ("webview", "PIL", "pynput", "pystray"):
        try:
            importlib.import_module(mod)
            lines.append(f"Dependency {mod}: OK")
        except Exception as exc:
            lines.append(f"Dependency {mod}: MISSING ({exc})")
            ok_all = False

    save_path = base_dir / "save.json"
    if save_path.is_file():
        try:
            sv = json.loads(save_path.read_text(encoding="utf-8"))
            lines.append(
                f"save.json: OK (schema v{sv.get('schema_version')}, Lv.{sv.get('level')})"
            )
        except Exception as exc:
            lines.append(f"save.json: INVALID ({exc})")
            ok_all = False
    else:
        lines.append("save.json: not found (will start clean)")

    cat_ok, cat_errs, stats = validate_all(base_dir)
    lines.append(
        "Catalog: "
        + ("PASS" if cat_ok else f"FAIL ({len(cat_errs)} errors)")
        + f" | fish={stats.get('fish', 0)} pets={stats.get('pets', 0)}"
        + f" decor={stats.get('decor', 0)} tanks={stats.get('tanks', 0)}"
        + f" talents={stats.get('talents', 0)} recipes={stats.get('recipes', 0)}"
        + f" achievements={stats.get('achievements', 0)}"
    )
    if not cat_ok:
        ok_all = False

    t0 = time.perf_counter()
    sim = SimulationEngine(base_dir, None)
    load_ms = (time.perf_counter() - t0) * 1000.0
    lines.append(f"Engine load time: {load_ms:.1f} ms ({len(sim.fish_list)} fish)")
    if load_ms >= 500.0:
        lines.append("WARNING: Engine load exceeded 500ms budget")
        ok_all = False

    readme_path = base_dir / "README.md"
    if readme_path.is_file():
        readme_text = readme_path.read_text(encoding="utf-8")
        if "#000000" in readme_text.lower():
            lines.append("README.md: FAIL (contains pure-black literal)")
            ok_all = False
        else:
            lines.append("README.md: OK (0 pure-black occurrences)")
    else:
        lines.append("README.md: MISSING")
        ok_all = False

    black_offenders: list[str] = []
    scan_targets = list((base_dir / "data").rglob("*.json"))
    for ext in ("*.css", "*.js", "*.html"):
        scan_targets.extend((base_dir / "frontend").glob(ext))
    scan_targets.extend((base_dir / "core").glob("*.py"))
    scan_targets.extend((base_dir / "win32").glob("*.py"))
    pure_black_token = "#" + "000000"
    for p in scan_targets:
        if pure_black_token in p.read_text(encoding="utf-8").lower():
            black_offenders.append(str(p.relative_to(base_dir)))
    if black_offenders:
        lines.append(f"Pure-black scan: FAIL ({black_offenders})")
        ok_all = False
    else:
        lines.append("Pure-black scan: PASS (0 occurrences)")

    lines.append(f"OVERALL: {'PASS' if ok_all else 'FAIL'}")
    return ok_all, lines


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ok, lines = run_diagnostics(BASE_DIR)
    print("=== Lumina Wallpaper Tank Diagnostics ===")
    for ln in lines:
        print(f"  {ln}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
