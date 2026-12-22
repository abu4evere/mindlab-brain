"""Analysis of the diagnosis probes, exactly as plan.md's Reading section; committed before any probe run."""
import json
from pathlib import Path

import numpy as np

CHECK, OUT = Path(r"D:\mindlab\portable\output\curiosity_v12_check"), Path(r"D:\mindlab\portable\output\button_random")
SEEDS = range(400, 416)


def lives(arm, s):
    f = {"base": CHECK / f"v11-real_{s}.json", "floor": CHECK / f"v11-sham_{s}.json"}.get(arm, OUT / f"{arm}_{s}.json")
    return json.loads(f.read_text(encoding="utf-8"))["lives"]


def table(arm, which=range(5)):
    rows = []
    for s in SEEDS:
        L = [lives(arm, s)[k] for k in which]
        rows.append((np.mean([x["survived"] for x in L]), np.mean([x["felt_mean"] for x in L]),
                     1000 * sum(x["meals"] for x in L) / sum(x["steps"] for x in L)))
    return np.array(rows, float)


def ci(d):
    m = d[np.random.default_rng(0).integers(0, len(d), (10_000, len(d)))].mean(1)
    return d.mean(), *np.percentile(m, [2.5, 97.5])


r = json.loads((OUT / "base_400.json").read_text(encoding="utf-8"))["lives"]
print("BASE rerun of seed 400 matches the saved run:",
      [(x["steps"], x["meals"], x["survived"]) for x in r] == [(x["steps"], x["meals"], x["survived"]) for x in lives("base", 400)])
base = table("base")
for arm in ("base", "calm", "try", "same", "floor"):
    t = table(arm)
    print(f"{arm:5s} survival {t[:, 0].mean():.3f} (life 1 {table(arm, [0])[:, 0].mean():.2f}, lives 2-5 "
          f"{table(arm, range(1, 5))[:, 0].mean():.2f})  felt {t[:, 1].mean():.4f}  meals/1000 {t[:, 2].mean():.1f}")
    if arm != "base":
        for i, n in enumerate(("survival", "felt", "meals/1000")):
            print("        - base, %-10s %+.4f [%+.4f, %+.4f]" % (n, *ci(t[:, i] - base[:, i])))
        lo = ci(t[:, 0] - base[:, 0])[1]
        print("        reading:", "explains part of the gap" + (" and closes it" if t[:, 0].mean() >= 0.95 else "")
              if lo > 0 else "not shown to explain the gap")
