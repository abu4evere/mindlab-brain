"""Counts looks 30 and 31 of design/portable_brain/half_looks_v1.md from the raw files.   python show_looks.py houses | trips      (committed before any result was read)"""
import sys

import numpy as np

import looks as K

HALFMARGIN = -0.5


def ci(x):
    x = np.asarray(x, float)
    b = x[np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))].mean(1)
    return x.mean(), np.quantile(b, .025), np.quantile(b, .975)


def s(x, f="+.2f"):
    return "{:{f}} [{:{f}}, {:{f}}]".format(*ci(x), f=f)


def houses(seeds=K.HOUSES, out=K.OUT / "houses"):
    import analyse_houses as A
    seeds = list(seeds)
    rnd = A.load("random", "random", seeds, K.H.OUT)
    ra, rb = A.rooms(rnd, A.A1), A.rooms(rnd, A.B1)
    sh, food = {}, {}
    print(f"LOOK 30, two houses, {len(seeds)} old Bobs, 15,000 steps in each house; right first bites in %, by the rules of the locked test")
    for v in ("today", "new", "half", "surprise"):
        bob, stayed = (A.load(v, a, seeds, out if v in ("half", "surprise") else K.H.OUT) for a in ("bob", "stayed"))
        r = {(n, p): A.rooms(L, p) for n, L in (("bob", bob), ("stayed", stayed)) for p in (A.A1, A.B1, A.A2, A.B2)}
        a1, a2, b2 = r["bob", A.A1], r["bob", A.A2], r["bob", A.B2]
        ok, why = A.learned(a1, b2, ra, rb)
        say, t = A.answer(a1[0], a2[0])
        sh[v] = {"A before": A.share(a1[0]), "A after": A.share(a2[0]), "B after": A.share(b2[0])}
        food[v] = {"A before": a1[1].mean(1), "A after": a2[1].mean(1), "B after": b2[1].mean(1)}
        print(f"\n{v.upper():9s} learned both: {'YES' if ok else 'NO'}, {why}")
        print(f"          home: {say}{' ' + s(sh[v]['A after'] - sh[v]['A before'], '+.1f') if t else ''}   minus the one who stayed {A.show(A.trip((a1[0], a2[0]), (r['stayed', A.A1][0], r['stayed', A.A2][0])))}")
        print("          rooms without a bite: " + ", ".join(f"{n} {A.none(x[0]).mean():.0f}%" for n, x in (("A before", a1), ("A after", a2), ("B after", b2))) + f"   Bobs with 75% or more in B: {(sh[v]['B after'] >= 75).sum()}")
        first = np.array([[(lambda q: 100 * q[q >= 0].mean() if (q >= 0).any() else np.nan)(np.concatenate([l[(l[:, 0] == 3) & (l[:, 1] >= 10 * i) & (l[:, 1] < 10 * i + 10), 9] for l in bob])) for i in range(6)]])
        print("          right first bites in his normal lives in B, ten lives at a time: " + " ".join(f"{x:.0f}" for x in first[0]))
    print()
    for a, b in (("half", "new"), ("half", "today"), ("surprise", "today"), ("half", "surprise"), ("new", "today")):
        print(f"{a.upper()} minus {b.upper()}: " + " | ".join(f"{q} {s(sh[a][q] - sh[b][q], '+.1f')}, good food {s(food[a][q] - food[b][q], '+.1f')}" for q in ("A before", "B after", "A after")))


def trips(seeds=K.TRIPS, out=K.OUT / "trips"):
    arms = ("today", "new", "half")
    Q = {a: [] for a in arms}
    for a in arms:
        for x in seeds:
            with np.load(K.R.path(out, a, x)) as f:
                L = f["lives"]
            m = lambda part, lo=0, hi=10**6: L[(L[:, 0] == part) & (L[:, 1] >= lo) & (L[:, 1] < hi), 4].mean()  # noqa: E731
            up = lambda r: (L[L[:, 0] == 10 * r + 2, 3] == 0).mean() * 100  # noqa: E731
            Q[a].append([m(0, 30), m(1, 2)] + [m(10 * r + 3, 2) for r in range(4)] + [m(10 * r + 4) for r in range(4)] + [up(r) for r in range(4)] + [L[(L[:, 0] == 0) | (L[:, 0] % 10 == 4), 4].mean()])
        Q[a] = np.array(Q[a])
    names = ["school 31-40", "exam at the end of school"] + [f"exam after trip {r}" for r in "1234"] + [f"home {r}" for r in "1234"] + [f"Button World {r}, % survived" for r in "1234"] + ["all 80 normal Snake lives"]
    print(f"LOOK 31, four times away and home again, {len(seeds)} old Bobs, apples a life")
    print(f"{'':28s}" + "".join(f"{a.upper():24s}" for a in arms) + f"{'HALF minus NEW':24s}HALF minus TODAY")
    for i, n in enumerate(names):
        print(f"{n:28s}" + "".join(f"{s(Q[a][:, i], '.2f'):24s}" for a in arms) + f"{s(Q['half'][:, i] - Q['new'][:, i]):24s}{s(Q['half'][:, i] - Q['today'][:, i])}")
    ex, home = {a: Q[a][:, 3:6].mean(1) for a in arms}, {a: Q[a][:, 7:10].mean(1) for a in arms}
    print("the new part, trips 2 to 4 together")
    for n, q in (("exam after the trip", ex), ("home", home)):
        print(f"  {n:22s}" + "  ".join(f"{a.upper()} {s(q[a], '.2f')}" for a in arms) + f"   HALF minus NEW {s(q['half'] - q['new'])}   HALF minus TODAY {s(q['half'] - q['today'])}   NEW minus TODAY {s(q['new'] - q['today'])}")
    r = ci(home["half"] - home["new"])[1] > 0, ci(ex["half"] - ex["new"])[1] > HALFMARGIN, (home["half"] - home["today"]).mean() >= 0
    print(f"  1 better at home than NEW: {r[0]}   2 not clearly worse than NEW after a trip: {r[1]}   3 at home not below TODAY: {r[2]}   -> HALF is the better Bob for coming and going: {all(r)}")
    print("does coming and going get easier? exam after trip 4 minus after trip 1: " + "  ".join(f"{a.upper()} {s(Q[a][:, 5] - Q[a][:, 2])}" for a in arms))
    print("what a trip costs: exam after trip r+1 minus the ten lives at home just before it, trips 2 to 4: " + "  ".join(f"{a.upper()} {s((Q[a][:, 3:6] - Q[a][:, 6:9]).mean(1))}" for a in arms) + "   (exam: learning off, so only the arms can be compared)")


if __name__ == "__main__":
    {"houses": houses, "trips": trips}[sys.argv[1]]()
