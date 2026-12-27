"""For the draft of the worm exam: how many of the 24 old Bobs would pass alone, and what share they kept (looks 36 and 37).   python alone.py
A Bob passes alone when his first bite is the good one in at least 27 of 40 rooms at home (by luck: 2 of 100), before he leaves AND after he lived elsewhere, and he found more good food in his home life than random moves in the same rooms."""
import json
from math import comb
from pathlib import Path

import numpy as np

print("27 or more of 40 by luck:", round(100 * sum(comb(40, k) for k in range(27, 41)) / 2 ** 40, 1), "%")
for name in ("worm_look", "worm_look_mixed"):
    R = lambda a: [json.loads((Path(__file__).resolve().parents[2] / "output" / name / f"{a}_{s}.json").read_text()) for s in range(4096, 4120)]
    W, D = R("worm"), R("random")
    e = lambda n: np.array([d["exams"][n] for d in W], float)[..., 0]
    a, b, q = e("home, after 6,000"), e("home, after 12,000"), "first 6,000 steps, the last 2,000"
    food = np.array([w["lived"][q][2] > r["lived"][q][2] for w, r in zip(W, D)])
    one, two = (a == 1).sum(1) >= 27, (b == 1).sum(1) >= 27
    bal = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1))
    i = np.random.default_rng(0).integers(24, size=(10_000, 24))
    k = bal(b)[i].mean(1) / bal(a)[i].mean(1)
    print(f"{name:16s} food {food.sum()}, before {one.sum()}, after {two.sum()}, all three {(food & one & two).sum()} of 24 | kept {100 * bal(b).mean() / bal(a).mean():.0f}% [{100 * np.percentile(k, 2.5):.0f}, {100 * np.percentile(k, 97.5):.0f}]")
