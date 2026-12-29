"""Second count of the restless Bobs (design/portable_brain/restless_v1.md), written before any result was read (29 Dec 2026, 13:05). Own way of counting, own dice.
  python restless_second.py life 820 844 [folder]
  python restless_second.py people 850 882 [folder]"""
import json
import math
import os
import random
import sys

import numpy as np

GROUPS, LO, HI, MID = (0.0, .02, .06, .18), math.log(.001), math.log(.5), (math.log(.005) + math.log(.2)) / 2


def read(part, a, b, out):
    return [(s, json.load(open(f"{out}/{part}/{s}.json"))) for s in range(a, b) if os.path.exists(f"{out}/{part}/{s}.json")]


def life(R, n=6_000):
    """Every group minus the calm ones; whole lands are thrown again, sums first, then the share."""
    rng = random.Random(33)
    what = {"had a first lesson, of 100": lambda x: (100 if x["first"] >= 0 else 0, 1), "chances in a life": lambda x: (x["chances"], 1), "digs, of 100 chances": lambda x: (100 * x["meals"], x["chances"]),
            "afterwards by his own choice, of 100": lambda x: (100 * x["chosen"], x["after"]), "steps lived": lambda x: (x["lived"], 1), "had a child, of 100": lambda x: (100 if x["children"] else 0, 1)}
    throws = [[rng.randrange(len(R)) for _ in R] for _ in range(n)]
    print(len(R), "lands; limit of bodies reached in", sum(1 for _, r in R if r["full"]))
    for name, f in what.items():
        S = {}
        for g in GROUPS:
            S[g] = []
            for _, r in R:
                v = [f(x) for x in r["lives"] if x["parent"] == -1 and abs(x["share"] - g) < 1e-9]
                S[g].append((sum(a for a, _ in v), sum(b for _, b in v)))
        part = lambda g, w: sum(S[g][i][0] for i in w) / max(1e-9, sum(S[g][i][1] for i in w))
        every = range(len(R))
        text = f"{name}: " + ", ".join(f"{100 * g:.0f}: {part(g, every):.2f}" for g in GROUPS)
        for g in GROUPS[1:]:
            d = sorted(part(g, w) - part(0.0, w) for w in throws)
            lo, hi = d[int(.005 * n)], d[int(.995 * n) - 1]
            text += f" | {100 * g:.0f}: {part(g, every) - part(0.0, every):+.2f} [{lo:+.2f}, {hi:+.2f}]{' clear' if lo * hi > 0 else ''}"
        print(text)


def people(R, n=1_500):
    on = [(s, r) for s, r in R if r["alive"] > 0]
    print(len(R), "lands,", len(on), "live on; limit of bodies reached in", sum(1 for _, r in R if r["full"]))
    for key in ("share", "nothing"):
        real, luck = [], []
        for s, r in on:
            L, end, a = r["lives"], r["end"], r["end"] - r["steps"] / 10
            w = np.array([max(0, min(x["born"] + x["lived"], end) - max(x["born"], a)) for x in L], float)
            w /= w.sum()
            row, g = {x["name"]: i for i, x in enumerate(L)}, np.random.Generator(np.random.PCG64(9_000 + s))
            v = np.zeros((len(L), n))
            by = {}
            for i, x in enumerate(L):
                by.setdefault(x["generation"], []).append(i)
            for k in sorted(by):                                            # generation by generation
                roots, kids = [i for i in by[k] if L[i]["parent"] == -1], [i for i in by[k] if L[i]["parent"] != -1]
                if roots:
                    first = np.log([L[i][key] for i in roots])
                    v[roots] = first[np.argsort(g.random((n, len(roots))), 1)].T
                if kids:
                    v[kids] = np.clip(v[[row[L[i]["parent"]] for i in kids]] + .15 * g.standard_normal((len(kids), n)), LO, HI)
            real.append((w @ np.log([x[key] for x in L]) - MID) / math.log(2))
            luck.append((w @ v - MID) / math.log(2))
        m, d = float(np.mean(real)), np.sort(np.mean(luck, 0))
        lo, hi = d[int(.005 * n)], d[int(.995 * n) - 1]
        print(f"{'restless' if key == 'share' else key}: {m:+.2f} doublings, {100 * math.exp(MID + m * math.log(2)):.2f} of 100 moves | dice {lo:+.2f} to {hi:+.2f}{' clear' if m < lo or m > hi else ''}")


if __name__ == "__main__":
    R = read(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "D:/mindlab/portable/output/restless")
    (life if sys.argv[1] == "life" else people)(R)
