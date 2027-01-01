"""A look, no line, after the count of the mended memory: where does he lose on coming back, and does he catch up?  python look_mend.py"""
import json
import numpy as np
from count_mend import ALL, BOBS, FOOD, OUT, iv
def backs(r, a, b):
    o = []
    for p in range(1, len(r["plan"])):
        if r["plan"][p] in r["plan"][:p]:
            g = [x[2] for x in r["bites"] if x[1] == p]; g = g[a:b]
            if g: o.append(100 * (2 * sum(g) - len(g)) / len(g))
    return np.mean(o) if o else np.nan
R = {(w, a): [json.load(open(f"{OUT}/{w}/{a}/{b}.json")) for b in BOBS] for w in ALL for a in ("today", "forgets", "bank", "mended")}
for w in FOOD:
    print(w)
    for a in ("forgets", "bank", "mended"): print(f"  {a:8} back in bites", *(f"{i}-{j}: {np.nanmean([backs(r, i, j) for r in R[w, a]]):6.1f}" for i, j in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 80))))
    for i, j in ((0, 5), (20, 40)):
        d = np.array([backs(x, i, j) - backs(y, i, j) for x, y in zip(R[w, "mended"], R[w, "bank"])]); d = d[~np.isnan(d)]; print(f"  mended - bank, bites {i}-{j}: {d.mean():+.1f} [{iv(d, 95)[0]:+.1f}, {iv(d, 95)[1]:+.1f}]")
s = lambda r: 100 * (1 - sum(x[3] for x in r["deaths"] if x[1] >= 1) / max(1, sum(x[1] >= 1 for x in r["deaths"])))  # noqa: E731
d = np.array([s(x) - s(y) for x, y in zip(R["hidden_four", "bank"], R["hidden_four", "forgets"])]); print("hidden_four survive bank - forgets (the line missed the first time):", round(d.mean(), 1), [round(v, 1) for v in iv(d, 99)])
for a in ("today", "bank", "mended"): print("buttons", a, "starved lives per Bob", [sum(x[3] for x in r["deaths"] if x[1] >= 1) for r in R["buttons", a]])
