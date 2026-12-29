"""Second count of the free time (stays_full_v1.md), written before anybody read a result. Step by step in plain Python, own dice."""
import math, os, random, sys
import numpy as np
B, ARMS = "D:/mindlab/portable/output/free/", ("goes on", "freed", "silent", "dice", "never")
N = ("curiosity", "cells", "loop", "vain", "good", "takes", "buries", "digs", "others", "straight", "place")
def loop(rows):
    q = [(int(r[0]), int(r[1]), int(r[2])) for r in rows]; n = 0
    for i in range(len(q)):
        n += any(i + 1 >= 2 * p and q[i - p + 1:i + 1] == q[i - 2 * p + 1:i - p + 1] for p in range(1, 13))
    return 100 * n / len(q)
def visits(path, to):
    n, away = 0, False
    for r, c in path:
        d = math.hypot(r - to[0], c - to[1])
        if d > 3: away = True
        elif d <= 1 and away: n += 1; away = False
    return n
def bob(x, k):
    y = x[-k:].tolist(); n = len(y); pc = lambda f: 100 * sum(1 for r in y if f(r)) / n
    cur = [r[10] for r in y if not math.isnan(r[10])]; place = float("nan")
    if len(x) >= 2 * k and k < len(x):
        old = [(int(a), int(b)) for a, b in x[-2 * k:-k, :2].tolist()]; count = {}
        for a, b in old:
            for i in range(-2, 3):
                for j in range(-2, 3): count[a + i, b + j] = count.get((a + i, b + j), 0) + 1
        top = max(count.values()); his = min(p for p, v in count.items() if v == top); path = [(r[0], r[1]) for r in y]
        rest = [v for v in old[::25] if math.hypot(v[0] - his[0], v[1] - his[1]) > 3]
        place = 1000 / k * (visits(path, his) - sum(visits(path, v) for v in rest) / len(rest)) if rest else 0.0
    return [100 * sum(cur) / len(cur) if cur else 0.0, 1000 * len({(r[0], r[1]) for r in y}) / n, loop(y), pc(lambda r: r[6] > 0), pc(lambda r: r[5] == 1), pc(lambda r: r[4] == 1), pc(lambda r: r[4] == 2), pc(lambda r: r[4] == 3), pc(lambda r: r[7] <= 3), pc(lambda r: r[3] == 1), place]
def main(a, b, base=B, after=3000):
    k = after // 3; R = {x: {} for x in (*ARMS, "before")}
    for s in range(a, b):
        for arm in ARMS:
            f = f"{base}{arm}/{s}.npz"
            if not os.path.exists(f): continue
            z = np.load(f)
            for n in z.files:
                if n[0] != "a": continue
                x = z[n]
                if len(x) < after or (arm != "goes on" and max(x[-k:, 8].tolist()) > 0): continue
                R[arm][s, n[1:]] = bob(x, k)
                if arm == "freed": v = z["b" + n[1:]]; R["before"][s, n[1:]] = bob(v, len(v))
    rng, out = random.Random(3), {"means": {x: [float(np.nanmean([v[i] for v in d.values()])) if d and any(not math.isnan(v[i]) for v in d.values()) else float("nan") for i in range(11)] for x, d in R.items()}, "n": {x: len(d) for x, d in R.items()}}
    for p, q in (("freed", "goes on"), ("silent", "goes on"), ("freed", "silent"), ("freed", "dice"), ("freed", "never"), ("silent", "dice"), ("silent", "never"), ("freed", "before")):
        L = {}
        for w in R[p]:
            if w in R[q]: L.setdefault(w[0], []).append([c - d for c, d in zip(R[p][w], R[q][w])])
        if not L: continue
        rows, res = [[sum(v[i] for v in g) / len(g) for i in range(11)] for g in L.values()], []
        for i in range(11):
            v = [r[i] for r in rows if not math.isnan(r[i])]
            if not v: res.append((float("nan"),) * 3); continue
            m = sorted(sum(rng.choices(v, k=len(v))) / len(v) for _ in range(6000)); res.append((sum(v) / len(v), m[30], m[5969]))
        out[p, q] = (sum(map(len, L.values())), len(L), res)
    return out
if __name__ == "__main__":
    o = main(int(sys.argv[1]), int(sys.argv[2])); print(o["n"])
    for i, n in enumerate(N): print(f"{n:10s}", "  ".join(f"{x} {v[i]:7.2f}" for x, v in o["means"].items()))
    for key, v in o.items():
        if isinstance(key, tuple): print(key, v[0], "pairs", v[1], "lands"); [print(f"   {n:10s} %+.2f [%+.2f, %+.2f]%s" % (*v[2][i], "*" if v[2][i][1] * v[2][i][2] > 0 else "")) for i, n in enumerate(N)]
