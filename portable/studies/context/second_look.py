"""Only to set the scales (Bobs 4000-4005): do the wires notice that experience goes against them, and when do spare cells wake?   python second_look.py soft|spare
The same grown Bob either stays at home or moves, or the rule at home is turned. A rule that notices must do more when he moves than when he stays."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import context as X

WAY = {0: "stays", 1: "moves", 3: "rule turned at home"}
if sys.argv[1] == "soft":
    SETS = [dict(K=K, soften=True, mem=m, line=l) for K, m, l in ((400, 100, 0.5), (400, 30, 0.5), (400, 100, 0.3), (400, 300, 0.3), (2_000, 100, 0.3))]
else:
    SETS = [dict(K=K, spare=True, radius=r, big=b) for K, r, b in ((400, 0.9, 4), (400, 0.7, 4), (400, 0.9, 8), (2_000, 0.9, 4), (2_000, 0.9, 2))]


def one(a):
    s, seed, h = a
    L, out = X.bob(seed, **SETS[s]), []
    L.go((0,), 0, 3_000)
    h0 = [L.felt(p)[0] for p in X.PARTS[1:3]]
    n0 = len(L.took())
    for n in (100, 200, 700):
        L.go((h,), 1, n)
        if s < len(SETS) and sys.argv[1] == "soft":
            for p, u in zip(X.PARTS[1:3], h0):
                v, top = L.felt(p), u > np.median(u[u > 0])
                out += [100 * np.median(v[0][top] / u[top]), 100 * (np.abs(v[1][top]) > SETS[s]["line"]).mean()]
        else:
            out.append(len(L.took()) - n0)
    return [n0] + out


if __name__ == "__main__":
    jobs = [(s, b, h) for s in range(len(SETS)) for b in range(4000, 4004) for h in WAY]
    with ProcessPoolExecutor(6) as ex:
        E = np.array(list(ex.map(one, jobs)), float).reshape(len(SETS), 4, 3, -1)
    for s, c in enumerate(SETS):
        print("\n", c)
        for i, w in enumerate(WAY.values()):
            m = E[s, :, i].mean(0)
            if sys.argv[1] == "soft":
                print(f"   {w:20s} hardness left in the harder half of the wires, and share one-sided, after 100 / 300 / 1,000 steps:   predictor " + "  ".join(f"{m[1 + 4 * k]:4.0f}% {m[2 + 4 * k]:3.0f}%" for k in range(3)) + "   need head " + "  ".join(f"{m[3 + 4 * k]:4.0f}% {m[4 + 4 * k]:3.0f}%" for k in range(3)))
            else:
                print(f"   {w:20s} spare cells awake after growing up {m[0]:5.1f}   more after 100 / 300 / 1,000 steps {m[1]:5.1f} {m[2]:5.1f} {m[3]:5.1f}   Bob by Bob {E[s, :, i, 3].astype(int)}")
