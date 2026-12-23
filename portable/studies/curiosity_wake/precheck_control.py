"""precheck.py's control: does the start of a life surprise him when the buttons keep their jobs? Same measure (window 20), the
same seeds and lives 2-3 in both; how much is surprise already up at the end of the life before?"""
import json
import numpy as np
from precheck import load, surprise
C = "D:/mindlab/portable/output/curiosity_wake/"


def same(s):
    d = json.load(open(C + f"same_{s}.json")); c = {k: i for i, k in enumerate(d["cols"])}
    return d, {k: np.array([r[c[k]] for r in d["rows"]]) for k in d["cols"]}


D = {"new jobs": [load("v11-real", s) for s in range(400, 414)], "same jobs": [same(s) for s in range(400, 414)]}
print("life 1 identical in both:", all(np.array_equal(a[1]["e_action"][a[1]["life"] == 0], b[1]["e_action"][b[1]["life"] == 0]) for a, b in zip(*D.values())))
for q in (2, 3, 4, 5):
    for name, runs in D.items():
        hit, first, quiet = [], [], []
        for d, x in runs:
            z = np.nan_to_num(surprise(x))
            for l in (1, 2):
                on = x["life"] == l; t, zz = x["t"][on], z[on]; before = z[x["life"] == l - 1][-1] > q
                al = t[(zz > q) & (t > 20) & (t <= 150)]          # the window (20 known steps) now lies in this life
                hit.append(len(al) > 0); first += list(al[:1])
                late = t > 1500
                if late.sum() > 500:
                    k, last = 0, -1e9
                    for u in t[(zz > q) & late]:
                        if u - last >= 100: k, last = k + 1, u
                    quiet.append(1000 * k / late.sum())
        print(f"z>{q} {name}: alarm in steps 21-150 of lives 2-3 in {np.mean(hit):.0%} of {len(hit)}, median step {np.median(first) if first else None}; alarms per 1,000 settled steps {np.mean(quiet):.2f}")
