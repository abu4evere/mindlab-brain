"""Second count of the long look (long_look_v1.md), written before any build was read (29 Dec 2026, about 07:50). Own counting of the wires, own dice, own way through the family tree.
  python long_second.py 200 216 [folder]        the builds of the last tenth of the time against dice on the same tree
  python long_second.py newborns 400 496        the newborns"""
import json, math, os, random, sys
import numpy as np
OUT = "D:/mindlab/portable/output/growing_long"
START, LO, HI = (24, 5000, 1.0, 1.0, 1.0), (4, 600, .05, 0.0, 0.0), (96, 40000, 20.0, 20.0, math.inf)
NAMES = ("SIZE", "cells", "memory", "speed", "curious", "nothing")

def wires(z, d_in=16, d_a=6, h=32):
    gate = (d_in + d_a) * z + z * z + z                                     # three gates of the memory cell; they get the senses and the last move
    model = (z * h + h) + (d_a * h + h) + (h * z + z) + ((z + d_a) * z + z)
    return 3 * gate + model + (z * h + h) + (h + 1)

def doublings(cells, memory, speed, curious, nothing):
    size = (wires(cells) / wires(24) + memory / 5000) / 2
    return [np.log2(size), np.log2(cells / 24), np.log2(memory / 5000), np.log2(speed), np.log2(np.maximum(curious, 1e-9)), np.log2(nothing)]

def shares(r):
    a = r["end"] - r["steps"] / 10
    return np.array([max(0.0, min(x["born"] + x["lived"], r["end"]) - max(x["born"], a)) for x in r["lives"]])

def thrown(r, n, seed):
    """n family trees at once, generation by generation (long.py goes name by name)."""
    g, L = np.random.Generator(np.random.PCG64(seed)), r["lives"]; row = {x["name"]: i for i, x in enumerate(L)}
    v = np.zeros((5, len(L), n)); todo = {}
    for i, x in enumerate(L): todo.setdefault(x["generation"], []).append(i)
    for k in sorted(todo):
        me = np.array(todo[k]); first = np.array([L[i]["parent"] < 0 for i in me])
        for q in range(5): v[q, me[first]] = START[q]
        kids = me[~first]
        if not len(kids): continue
        p = np.array([row[L[i]["parent"]] for i in kids])
        for q in range(5):
            y = np.clip(v[q, p] * np.exp(.15 * g.standard_normal((len(kids), n))), LO[q], HI[q])
            if q < 2: y = np.floor(y + g.random(y.shape))                   # a cell or a moment more or less by dice
            v[q, kids] = y
    return v

def builds(a, b, out=OUT, n=1500):
    ans = {}
    for price in ("0", "0.05", "0.2"):
        real, luck = [], []
        for s in range(a, b):
            f = f"{out}/price_{price}/{s}.json"
            if not os.path.exists(f): continue
            r = json.load(open(f))
            if not r["alive"]: continue
            w = shares(r); w = w / w.sum(); B = np.array([[*x["build"], x["nothing"]] for x in r["lives"]], float).T
            real.append([float(np.dot(w, d)) for d in doublings(*B)]); T = thrown(r, n, 7000 + s)
            luck.append([w @ d for d in doublings(*T)])
        if len(real) < 2: continue
        m, D = np.mean(real, 0), np.mean(luck, 0)                           # (6,), (6, n)
        ans[price] = (len(real), {k: (float(m[i]), *np.sort(D[i])[[int(.005 * n), int(.995 * n) - 1]].tolist()) for i, k in enumerate(NAMES)})
    return ans

def newborns(a, b, out=OUT):
    rng, ans = random.Random(21), {}
    for price in ("0", "0.05", "0.2"):
        R = [json.load(open(f"{out}/newborns_{price}/{s}.json")) for s in range(a, b) if os.path.exists(f"{out}/newborns_{price}/{s}.json")]
        if not R: continue
        for what, f in (("steps lived", lambda x: x["lived"]), ("had a child", lambda x: 100 * (x["children"] > 0))):
            m = [{g: [f(x) for x in r["lives"] if x["parent"] < 0 and x["group"] == g] for g in ("late", "first", "dice")} for r in R]; m = [{g: sum(v) / len(v) for g, v in q.items()} for q in m]
            for h in ("first", "dice"):
                d = [q["late"] - q[h] for q in m]; t = sorted(sum(rng.choices(d, k=len(d))) / len(d) for _ in range(6000)); ans[price, what, "late - " + h] = (sum(d) / len(d), t[30], t[5969])
    return ans

if __name__ == "__main__":
    if sys.argv[1] == "newborns":
        for k, v in newborns(int(sys.argv[2]), int(sys.argv[3])).items(): print(*k, "%+.2f [%+.2f, %+.2f]" % v, "clear" if v[1] * v[2] > 0 else "")
    else:
        for p, (n, d) in builds(int(sys.argv[1]), int(sys.argv[2]), *sys.argv[3:4]).items():
            print("price", p, n, "lands"); [print(f"  {k:8s}%+.2f | %+.2f to %+.2f" % v, "" if v[1] <= v[0] <= v[2] else "clear") for k, v in d.items()]
