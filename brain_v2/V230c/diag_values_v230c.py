"""V2-30c manipulation check (committed before data): the planner's reward and value at a poison, a safe and an
ordinary food cell on one fixed map, for every saved brain (HAZ, SURE, MEAN; 16 seeds; both delays).
The map (15 x 15, all seen, no walls, staleness 0): food at (4, 7) with hurt 0.95 (the poison as HAZ marks it),
at (10, 7) with hurt 0.10 (the safe food), at (7, 3) with hurt 0 (the ordinary food); body levels (hunger, tiredness,
curiosity) = (0.3, 0.2, 0.5). Output: diag_values.json and a table: reward and value at each cell, and poison - safe.
python diag_values_v230c.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent.parent / "fast"))
sys.path.insert(0, str(HERE.parent.parent / "fast" / "S6"))
import adultcore  # noqa: E402
import c228  # noqa: E402

SRC = {"HAZ": HERE.parent / "V229b" / "output" / "adult", "SURE": HERE.parent / "V230b" / "output" / "adult",
       "MEAN": HERE / "output" / "adult"}
N = 15
CELLS = {"poison": (4, 7, 0.95), "safe": (10, 7, 0.10), "ordinary": (7, 3, 0.0)}   # (x, y, hurt)
LEVELS = np.array([0.3, 0.2, 0.5])


def the_map():
    m = np.zeros((6, N, N))                 # wall, unseen, food, shelter, staleness, hurt
    for x, y, h in CELLS.values():
        m[2, y, x] = 1.0
        m[5, y, x] = h
    return m


def main():
    out, rows = {}, []
    m = the_map()
    for arm, d in SRC.items():
        for dl in "SL":
            vals = []
            for s in range(1, 17):
                net = c228.load(d / f"{arm}-{dl}_{s}.npz")
                A = adultcore.Adult(net, "HAZ", 42, 50.0, np.random.default_rng(0), np.random.default_rng(1), 0, False)
                r, v = A.plan_rv(m.reshape(-1), LEVELS)
                vals.append({k: (float(r[y, x]), float(v[y, x])) for k, (x, y, _) in CELLS.items()})
            mean = {k: [float(np.mean([x[k][i] for x in vals])) for i in (0, 1)] for k in CELLS}
            gap = [float(np.mean([x["poison"][i] - x["safe"][i] for x in vals])) for i in (0, 1)]
            out[f"{arm}-{dl}"] = {"per_seed": vals, "mean": mean, "poison_minus_safe": gap}
            rows.append(f"| {arm}-{dl} | " + " | ".join(f"{mean[k][0]:+.3f} / {mean[k][1]:+.2f}" for k in CELLS)
                        + f" | {gap[0]:+.3f} / {gap[1]:+.2f} |")
    (HERE / "diag_values.json").write_text(json.dumps(out, indent=1))
    t = ["| arm | poison r / v | safe r / v | ordinary r / v | poison - safe r / v |", "|---|---|---|---|---|"] + rows
    (HERE / "diag_values.md").write_text("\n".join(t) + "\n")
    print("\n".join(t))


if __name__ == "__main__":
    main()
