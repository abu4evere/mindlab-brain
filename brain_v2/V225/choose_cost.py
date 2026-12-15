"""V2-25 pilot: DARK's energy cost and the DENSE gate (questions.md Phase 1, rule fixed before the pilot).

For each cost c in {4, 6, 10}, over the pilot seeds 101-104 (DENSE):
  gain(c) = mean DARK survival after 1M DARK steps - mean DARK survival of the home brain (untrained start)
  loss(c) = mean home survival of the home brain - mean home survival after 1M DARK steps
The cost is the largest c with gain(c) >= +0.30. The full study runs only if, at that cost, loss(c) >= 0.25;
otherwise (or if no cost qualifies) it returns to the creator. Writes output/pilot/choice.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
T = HERE / "output" / "test"
COSTS, SEEDS = (4, 6, 10), (101, 102, 103, 104)
if len(sys.argv) > 1:                                  # A2: python choose_cost.py 1 2 3
    COSTS = tuple(int(x) for x in sys.argv[1:])


def surv(world, label):
    return json.loads((T / f"{world}_{label}.json").read_text())["survival"]


def main():
    rows = []
    for c in COSTS:
        d0 = [surv("DARK", f"DENSE_home_c{c}_{s}") for s in SEEDS]
        d1 = [surv("DARK", f"DENSE_c{c}_{s}_1000k") for s in SEEDS]
        h0 = [surv("HOME", f"DENSE_home_c{c}_{s}") for s in SEEDS]
        h1 = [surv("HOME", f"DENSE_c{c}_{s}_1000k") for s in SEEDS]
        rows.append({"cost": c, "dark_before": float(np.mean(d0)), "dark_after": float(np.mean(d1)),
                     "home_before": float(np.mean(h0)), "home_after": float(np.mean(h1)),
                     "gain": float(np.mean(d1) - np.mean(d0)), "loss": float(np.mean(h0) - np.mean(h1)),
                     "per_seed": {"dark_before": d0, "dark_after": d1, "home_before": h0, "home_after": h1}})
    ok = [r for r in rows if r["gain"] >= 0.30]
    cost = max(r["cost"] for r in ok) if ok else None
    chosen = next((r for r in rows if r["cost"] == cost), None)
    gate = bool(chosen and chosen["loss"] >= 0.25)
    out = {"cost": cost, "gate_pass": gate, "rows": rows,
           "rule": "largest cost with DENSE's DARK gain >= +0.30; the full study only if its home loss >= 0.25"}
    (HERE / "output" / "pilot").mkdir(parents=True, exist_ok=True)
    name = "choice.json" if COSTS == (4, 6, 10) else "choice_" + "_".join(map(str, COSTS)) + ".json"
    (HERE / "output" / "pilot" / name).write_text(json.dumps(out, indent=1))
    for r in rows:
        print(f"cost {r['cost']:>2}: DARK {r['dark_before']:.2f} -> {r['dark_after']:.2f} (gain {r['gain']:+.2f}); "
              f"home {r['home_before']:.2f} -> {r['home_after']:.2f} (loss {r['loss']:+.2f})")
    print("cost:", cost, "| gate:", "PASS (the full study runs)" if gate else "FAIL (back to the creator)")


if __name__ == "__main__":
    main()
