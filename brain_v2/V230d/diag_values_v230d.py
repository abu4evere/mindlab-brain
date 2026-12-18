"""V2-30d secondary (amendment A1.11, run after the data): the planner's view of a never-eaten food.
V2-30c's fixed map (15 x 15, all seen, no walls, staleness 0; body levels 0.3, 0.2, 0.5) with two foods: at (4, 7) a
new food with hurt pi (the same seed's WARY final pi for MEAN, WARY and FLAT; 1/3 for FIXED) and at (10, 7) a trusted
food with hurt 0. For each brain: the planner's reward and value at both cells. Output: diag_values.json, a table.
python diag_values_v230d.py"""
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

SRC = {"MEAN": HERE.parent / "V230c" / "output" / "adult", "WARY": HERE / "output" / "adult",
       "FLAT": HERE / "output" / "adult", "FIXED": HERE / "output" / "adult"}
N = 15
NEW, OLD = (4, 7), (10, 7)
LEVELS = np.array([0.3, 0.2, 0.5])


def the_map(h):
    m = np.zeros((6, N, N))                 # wall, unseen, food, shelter, staleness, hurt
    for (x, y), hurt in ((NEW, h), (OLD, 0.0)):
        m[2, y, x] = 1.0
        m[5, y, x] = hurt
    return m


def main():
    out, rows = {}, []
    for arm, d in SRC.items():
        for dl in "SL":
            vals = []
            for s in range(1, 17):
                pi = 1.0 / 3.0 if arm == "FIXED" else json.loads(
                    (HERE / "output" / "adult" / f"trainlog_WARY-{dl}_{s}.json").read_text())["pi_final"]
                net = c228.load(d / f"{arm}-{dl}_{s}.npz")
                A = adultcore.Adult(net, "HAZ", 42, 50.0, np.random.default_rng(0), np.random.default_rng(1), 0, False)
                r, v = A.plan_rv(the_map(pi).reshape(-1), LEVELS)
                vals.append({"pi": pi, "new": (float(r[NEW[1], NEW[0]]), float(v[NEW[1], NEW[0]])),
                             "trusted": (float(r[OLD[1], OLD[0]]), float(v[OLD[1], OLD[0]]))})
            mean = {k: [float(np.mean([x[k][i] for x in vals])) for i in (0, 1)] for k in ("new", "trusted")}
            pos = int(sum(x["new"][0] > 0 for x in vals))
            out[f"{arm}-{dl}"] = {"per_seed": vals, "mean": mean, "new_reward_positive": pos}
            rows.append(f"| {arm}-{dl} | {np.mean([x['pi'] for x in vals]):.3f} | {mean['new'][0]:+.3f} / "
                        f"{mean['new'][1]:+.2f} | {mean['trusted'][0]:+.3f} / {mean['trusted'][1]:+.2f} | {pos}/16 |")
    (HERE / "diag_values.json").write_text(json.dumps(out, indent=1))
    t = ["| arm | hurt of the new food (pi) | new food r / v | trusted food r / v | brains with new-food reward > 0 |",
         "|---|---|---|---|---|"] + rows
    (HERE / "diag_values.md").write_text("\n".join(t) + "\n")
    print("\n".join(t))


if __name__ == "__main__":
    main()
