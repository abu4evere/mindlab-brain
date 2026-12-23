"""The pilot's one question (design/portable_brain/curiosity_wake_draft_v2.md, "Setting T and q"): Button World, same jobs, seeds
800-807, 5 lives. Cost of a setting = the share of his choices after step 1,500 of a life that differ from what today's pull would
have chosen at that moment (per Bob over all his lives, then the mean of the 8 Bobs). T = the smallest of 100/300/1,000 and q = the
smallest of 3/4/5 with a cost of at most 10%. If none fits, that arm stops. Survival is not used here and not printed."""
import json
from pathlib import Path

import numpy as np

OUT, SEEDS, LIMIT = Path("D:/mindlab/portable/output/curiosity_wake_pilot"), range(800, 808), 0.10
for arm, name, values in (("stale", "T", (100, 300, 1000)), ("surprise", "q", (3, 4, 5))):
    fits = []
    for v in values:
        cost, alarms = [], []
        for s in SEEDS:
            d = np.load(OUT / f"{name}{v}" / f"same_{arm}_{s}.npz")
            R, info = d["rows"], json.loads(str(d["info"]))
            assert info["t" if name == "T" else "q"] == v and len(info["lives"]) == 5 and len(R) == sum(x["steps"] for x in info["lives"])
            L = R[R[:, 1] > 1500]
            cost.append(float(np.mean(L[:, 3] != L[:, 4])) if len(L) else np.nan)
            alarms.append(1000 * info["alarms"] / len(R))
        assert not np.isnan(cost).any(), "a Bob with no settled steps: look before choosing"
        ok = float(np.mean(cost)) <= LIMIT
        fits += [v] if ok else []
        print(f"{arm:8s} {name} {v:5d}: cost {np.mean(cost):.1%} {'fits' if ok else 'too much'} | per Bob {np.round(np.array(cost) * 100, 1)}"
              + (f" | alarms per 1,000 steps {np.mean(alarms):.2f}" if arm == "surprise" else ""))
    print(f"-> {arm}: {name} = {min(fits)}" if fits else f"-> {arm}: no value fits; this arm stops and goes back to the creator")
