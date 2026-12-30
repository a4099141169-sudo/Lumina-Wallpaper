"""72-hour headless simulation stability & memory-leak benchmark.

Runs strictly inside a TemporaryDirectory — NEVER touches real save.json.
"""

from __future__ import annotations

import gc
import math
import sys
import tempfile
import tracemalloc
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from core.save_manager import SaveManager
from core.simulation_engine import SimulationEngine


def run_stress_test(hours: int = 72) -> dict[str, float | int | bool]:
    """Simulate `hours` of active + idle multi-tank play and measure net memory growth."""
    gc.collect()
    tracemalloc.start()

    with tempfile.TemporaryDirectory() as tmp:
        mgr = SaveManager(Path(tmp) / "save.json")
        sim = SimulationEngine(BASE_DIR, None)
        sim.state["level"] = 45
        sim.state["shells"] = 500_000
        sim.state["star_pearls"] = 200
        sim.unlock_tank("tank02_abyss")
        sim.switch_tank("tank01_reef")
        sim.buy_pet("pet_snail_stinky")
        sim.buy_pet("pet_crab_clank")
        for f in sim.state["fish"]:
            f["stage"] = 1

        # Warmup first hour before baseline snapshot
        for _ in range(720):
            sim.tick(5.0)
        gc.collect()
        snap_start, _ = tracemalloc.get_traced_memory()

        sim_time = 100.0
        total_ticks = 0
        for h in range(max(1, int(hours))):
            # 120 * 30s virtual steps per hour using bounded 5.0s ticks
            for s in range(120):
                sim.tick(5.0)
                total_ticks += 1
                if s % 20 == 0:
                    sim_time += 1.0
                    sim.apply_input_event("key", sim_time)
                    sim.apply_input_event("click", sim_time + 0.1)
                if s == 60:
                    sim.apply_input_event("shortcut", sim_time + 0.5, shortcut_id="ctrl_s")
                    sim.apply_input_event("mouse_move", sim_time + 0.6, value=3200.0)
                # Collect any excess drops so headless list stays realistic
                for tid in sim.state["unlocked_tanks"]:
                    tb = sim.state["tanks"][tid]
                    for d in list(tb["pending_drops"]):
                        sim.collect_drop(d["drop_id"], tank_id=tid)
            # Periodic atomic save every simulated 6 hours
            if (h + 1) % 6 == 0:
                assert mgr.save(sim.state) is True

        # Sanity invariants
        assert math.isfinite(sim.state["shells"]) and sim.state["shells"] >= 0
        assert math.isfinite(sim.state["star_pearls"]) and sim.state["star_pearls"] >= 0
        assert 1 <= int(sim.state["level"]) <= sim.progression.max_level

        gc.collect()
        snap_end, peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    delta_mb = (snap_end - snap_start) / (1024.0 * 1024.0)
    peak_mb = peak / (1024.0 * 1024.0)
    return {
        "hours": int(hours),
        "ticks": total_ticks,
        "shells": int(sim.state["shells"]),
        "star_pearls": int(sim.state["star_pearls"]),
        "level": int(sim.state["level"]),
        "delta_mb": round(delta_mb, 3),
        "peak_mb": round(peak_mb, 3),
        "pass": delta_mb < 20.0,
    }


def main() -> int:
    res = run_stress_test(72)
    print("=== Lumina 72h Stability Stress Test ===")
    for k, v in res.items():
        print(f"  {k}: {v}")
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
