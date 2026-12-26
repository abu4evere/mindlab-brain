"""Counts looks 33 and 34 of design/portable_brain/keep_look_v1.md from the raw files.   python show_keep.py houses | trips | trial      (committed before the first life of both looks)"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import keep as N

K = N.K
import show_looks as S  # noqa: E402  (of studies/half: ci, s)

ci, s, NAMES = S.ci, S.s, {"half": "HALF", "keep": "KEEP", "both": "BOTH", "new": "NEW", "today": "TODAY"}


def houses(seeds=K.HOUSES, out=N.OUT / "houses"):
    import analyse_houses as A
    seeds = list(seeds)
    rnd = A.load("random", "random", seeds, K.H.OUT)
    ra, rb = A.rooms(rnd, A.A1), A.rooms(rnd, A.B1)
    where = {"today": K.H.OUT, "new": K.H.OUT, "half": K.OUT / "houses", "keep": out, "both": out}
    sh, good, fine = {}, {}, {}
    print(f"LOOK 33, two houses, {len(seeds)} old Bobs, 15,000 steps in each house; right first bites in %, by the rules of the locked test")
    for v, d in where.items():
        bob, stayed = (A.load(v, a, seeds, d) for a in ("bob", "stayed"))
        r = {p: A.rooms(bob, p) for p in (A.A1, A.B1, A.A2, A.B2)}
        fine[v], why = A.learned(r[A.A1], r[A.B2], ra, rb)
        say, _ = A.answer(r[A.A1][0], r[A.A2][0])
        sh[v] = {n: A.share(r[p][0]) for n, p in (("home before", A.A1), ("second house", A.B2), ("home after", A.A2))}
        sh[v]["the one who stayed, home after"] = A.share(A.rooms(stayed, A.A2)[0])
        good[v] = {n: r[p][1].mean(1) for n, p in (("home before", A.A1), ("second house", A.B2), ("home after", A.A2))}
        mem = []
        for x in seeds:
            with np.load(K.H.path(d, v, "bob", x)) as f:
                i = json.loads(str(f["info"]))
            kept = np.unpackbits(np.frombuffer(bytes.fromhex(i["kept"]), np.uint8))
            mem.append(100 * kept[:i["first"]].sum() / kept.sum())
        print(f"{NAMES[v]:6s}" + "  ".join(f"{n} {s(x, '.1f')}" for n, x in sh[v].items()) + f"\n       learned both: {'YES' if fine[v] else 'NO'}, {why}\n       home: {say}   memories from home when he comes home: {np.mean(mem):.0f}%")
    for a, b in (("keep", "half"), ("both", "half"), ("keep", "both"), ("keep", "new"), ("keep", "today")):
        print(f"{NAMES[a]} minus {NAMES[b]}: " + " | ".join(f"{q} {s(sh[a][q] - sh[b][q], '+.1f')}" + (f", good food {s(good[a][q] - good[b][q], '+.1f')}" if q in good[a] else "") for q in sh[a]))
    for a in ("keep", "both"):
        up = ci(sh[a]["home after"] - sh["half"]["home after"])[1] > 0
        pays = ci(sh[a]["second house"] - sh["half"]["second house"])[2] < 0
        print(f"{NAMES[a]}: keeps more of home than HALF: {up}   still learned both houses: {fine[a]}   -> it helps here: {up and fine[a]}   (clearly worse than HALF in the second house: {pays})")


def one(job):
    """Of one life: apples (school 31-40, exam after school, 4 exams after trips, 4 times home, all 80 normal lives), Button World survived % (4), and walls and bites with their chances over the four exams after trips."""
    p, seed = job
    with np.load(p) as f:
        L, a = f["lives"], f["moves"]
    m = lambda part, lo=0, hi=10**6: L[(L[:, 0] == part) & (L[:, 1] >= lo) & (L[:, 1] < hi), 4].mean()  # noqa: E731
    i, c = np.r_[0, np.cumsum(L[:, 2])], np.zeros((2, 2))
    for q in np.flatnonzero((L[:, 0] % 10 == 3) & (L[:, 1] >= 2)):
        w = K.W.SnakeWorld(size=10, n_apples=2, life=600)
        w.reset(K.R.board(seed, 2, int(L[q, 1])))
        for x in a[i[q]:i[q + 1]]:
            F = K.R.fates(w)
            for n, kind in ((0, 1), (1, 2)):
                if kind in F and 0 in F:
                    c[n] += F[x] == kind, 1
            w.step(int(x))
        assert w.apples_eaten == L[q, 4]
    return [m(0, 30), m(1, 2)] + [m(10 * r + 3, 2) for r in range(4)] + [m(10 * r + 4) for r in range(4)] + [L[(L[:, 0] == 0) | (L[:, 0] % 10 == 4), 4].mean()] + [100 * (L[L[:, 0] == 10 * r + 2, 3] == 0).mean() for r in range(4)] + list(c.ravel())


def trips(seeds=K.TRIPS, new=("keep", "both"), out=N.OUT / "trips"):
    seeds = list(seeds)
    new = [a for a in new if all(K.R.path(out, a, x).exists() for x in seeds)]
    where = {"today": K.OUT / "trips", "new": K.OUT / "trips", "half": K.OUT / "trips"} | {a: out for a in new}
    with ProcessPoolExecutor(6) as ex:
        Q = {a: np.array(list(ex.map(one, [(K.R.path(d, a, x), x) for x in seeds], chunksize=8)), float) for a, d in where.items()}
    W = np.stack([np.bincount(d, minlength=len(seeds)) for d in np.random.default_rng(0).integers(0, len(seeds), (10_000, len(seeds)))]).astype(float)
    risk = lambda a, k: np.r_[1000 * Q[a][:, k].sum() / Q[a][:, k + 1].sum(), 1000 * (W @ Q[a][:, k]) / (W @ Q[a][:, k + 1])]  # noqa: E731
    r = lambda x, f=".1f": "{:{f}} [{:{f}}, {:{f}}]".format(x[0], *np.quantile(x[1:], [.025, .975]), f=f)  # noqa: E731
    print(f"LOOK 34, school, then four times away and home again, {len(seeds)} old Bobs")
    rows = [("school 31-40", [0]), ("exam after school", [1])] + [(f"exam after trip {q + 1}", [2 + q]) for q in range(4)] + [("exam after a trip, all four", [2, 3, 4, 5]), ("home, all four", [6, 7, 8, 9]), ("home 1", [6]), ("home 4", [9]), ("all 80 normal Snake lives", [10]), ("Button World, % survived", [11, 12, 13, 14])]
    v = {a: {n: q[:, c].mean(1) for n, c in rows} for a, q in Q.items()}
    for n, _ in rows:
        f = ".1f" if "%" in n else ".2f"
        print(f"{n:28s}" + "  ".join(f"{NAMES[a]} {s(v[a][n], f)}" for a in Q))
        for a in new:
            print(f"{'':12s}{NAMES[a]} minus " + "   ".join(f"{NAMES[b]} {s(v[a][n] - v[b][n], '+' + f)}" for b in Q if b != a))
    for n, k in (("walls per 1,000 chances", 15), ("bites per 1,000 chances", 17)):
        g = {a: risk(a, k) for a in Q}
        print(f"{n:28s}" + "  ".join(f"{NAMES[a]} {r(g[a])}" for a in Q))
        for a in new:
            print(f"{'':12s}{NAMES[a]} minus " + "   ".join(f"{NAMES[b]} {r(g[a] - g[b], '+.1f')}" for b in Q if b != a))
    for a in new:
        d = {n: v[a][n] - v["half"][n] for n, _ in rows}
        ok = ci(d["exam after a trip, all four"])[1] > 0, ci(d["home, all four"])[1] > -0.5, ci(d["Button World, % survived"])[1] > -5
        print(f"{NAMES[a]}: 1 knows more than HALF after a trip: {ok[0]}   2 at home not clearly worse: {ok[1]}   3 Button World no worse than 5 points: {ok[2]}   -> takes HALF's place: {all(ok)}")


def trial(out=N.OUT / "trial"):
    print("Snake exam (20 boards, learning off), apples a life, 24 old Bobs")
    for k in ("keep", "both"):
        print(f"  {NAMES[k]}: " + "   ".join(f"{w} {s([np.mean(json.loads((out / f'{k}_{w}_{x}.json').read_text())[2:]) for x in K.W.TRIAL], '.2f')}" for w in ("newborn", "liar")))


if __name__ == "__main__":
    {"houses": houses, "trips": trips, "trial": trial}[sys.argv[1]]()
