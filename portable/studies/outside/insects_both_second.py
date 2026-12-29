"""Second count of v16, written before any result.   python insects_both_second.py <folder outside_insects_both>"""
import math
import sys

import numpy as np

F, NETS, N0, TURN = sys.argv[1], range(1200, 1208), 2000, 26568
score = {k: [] for k in ("long", "recent", "long twice", "recent twice", "evenly", "together")}
for s in NETS:
    a, b, c, d = (np.load(f"{F}/{k}/{s}.npz") for k in ("long", "recent", "long_twin", "recent_twin"))
    y = a["truth"]
    a, b, c, d = (v["said"].astype(np.float64) for v in (a, b, c, d))
    la = lb = 0.0
    mix = np.zeros_like(a)
    for t in range(0, len(y), 2):
        top = max(la, lb)
        mix[t:t + 2] = math.exp(la - top) * a[t:t + 2] + math.exp(lb - top) * b[t:t + 2]
        la, lb = (2 ** -.2 * l + sum(math.log(max(.01, p[i, y[i]])) for i in (t, t + 1)) for l, p in ((la, a), (lb, b)))
    for k, p in zip(score, (a, b, a + c, b + d, a + b, mix)):
        score[k].append((np.argmax(p, 1) == y) * 100.0)
S = {k: np.array(v) for k, v in score.items()}


def ends(v, seed):
    g = np.random.default_rng(seed)
    m = np.sort([v[g.integers(0, len(v), len(v))].mean() for _ in range(20_000)])
    return m[100], m[-101]


good = {}
for k, v in S.items():
    print(f"{k:13s} from the first {v.mean():.2f}  whole {v[:, N0:].mean():.2f}  new {v[:, N0:TURN].mean():.2f}  known again {v[:, TURN:].mean():.2f}")
for k in list(S)[:-1]:
    d = (S["together"] - S[k])[:, N0:]
    n, b = ends(d.mean(1), 3), ends(np.array([d[:, i:i + 2000].mean() for i in range(0, d.shape[1], 2000) if d.shape[1] - i >= 200]), 4)
    good[k] = n[0] > 0 and b[0] > 0
    print(f"together - {k:13s} whole {d.mean():+.2f}  nets {n[0]:+.2f} {n[1]:+.2f}  stretches {b[0]:+.2f} {b[1]:+.2f}  {'clearly better' if good[k] else 'clearly worse' if n[1] < 0 and b[1] < 0 else 'open'}")
print("better than each alone:", good["long"] and good["recent"], "| more than having two nets:", good["long twice"] and good["recent twice"], "| the choosing helps:", good["evenly"])
