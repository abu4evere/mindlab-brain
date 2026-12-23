"""Analysis of the look inside, as plan.md's Reading section; committed before any run."""
import json
from pathlib import Path

import numpy as np

OUT = Path(r"D:\mindlab\portable\output\look_inside")


def ci(d):
    d = np.asarray(d, float)
    m = d[np.random.default_rng(0).integers(0, len(d), (10_000, len(d)))].mean(1)
    return "%+.3f [%+.3f, %+.3f]" % (d.mean(), *np.percentile(m, [2.5, 97.5])), np.percentile(m, 2.5) > 0


for body, seeds in (("eyes", range(200, 216)), ("noeyes", range(700, 716))):
    D = [json.loads((OUT / f"{body}_{s}.json").read_text("utf-8")) for s in seeds]
    print(f"\n== {body}: reruns match the saved runs {sum(d['match'] for d in D)}/{len(D)}")
    print(" after life | walls | turn-straight gap | hunger guess if straight | goes straight | drop at 1, 2, 3 cells")
    n = len(D[0]["reads"])
    for i in range(n):
        R = [d["reads"][i] for d in D]
        f = lambda k: np.mean([r[k] for r in R])
        print("  %8d | %5.1f | %+17.3f | %+24.3f | %13.2f | %+.3f %+.3f %+.3f" % (
            R[0]["after"], f("walls"), f("act_gap"), f("dn_straight"), f("p_straight"),
            *[np.mean([r["drop"][-j] for r in R]) for j in (1, 2, 3)]))
    A = np.array([[r["act_gap"] for r in d["reads"]] for d in D])
    P = np.array([[r["drop"][-1] for r in d["reads"]] for d in D])
    (a1, y1), (a2, y2), (p1, y3), (p2, _) = ci(A[:, -1]), ci(A[:, -1] - A[:, 0]), ci(P[:, -1] - P[:, 0]), ci(P[:, -1])
    print(" ACT   last", a1, "| growth since birth", a2, "->", "learned meaning" if y1 and y2 else "not shown")
    print(" PLACE last", p2, "| growth since birth", p1, "->", "learned meaning" if y3 else "not shown")
