"""Look 15 (24 Dec 2026): when he notices, which of his old big moments would rest? Nothing rests here; we only ask. The fly's cells, old numbers 4024-4047. Not a test, no rule.   python who_look.py 6 (and: python who_look.py 6 same)
3,000 steps at home, then 1,000 behind other walls: with the other rule (every old lesson about food is wrong there) or with his rule (none is wrong).
Five ways to choose, none knows foods or places: an old big moment rests when ...
  factors   the most alike new one went the other way; alike = the angle between what his need head hears
  cells     the same; alike = shared speaking cells, same move
  view      the same; alike = the angle between what his senses said, same move
  expected  he expected wrongly in a new one (the other way round, and clearly), and the old one went as he expected there
  any       any new one went the other way
`5` = compared with the 5 moments that made him notice; `+300` = with all big moments of the 300 steps after that."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import fail as F

SEEDS, ROADS = range(4024, 4048), {"other rule": F.T.TURNED, "his rule": F.T.SAME}
if len(sys.argv) > 2 and sys.argv[2] == "same":  # a change he cannot see: his own walls, only the food is turned (asked by the council)
    ROADS = {"no: his own walls, the other rule": 3}


def one(a):
    seed, house = a
    b = F.Bob(seed)
    look, good = b.l.houses[0]
    b.l.houses = (*b.l.houses, (look, 1 - good))
    b.l.go((0,), 0, F.T.GROW)
    early = len([t for t in b.noticed if t < 1_500]), len([t for t in b.noticed if t >= 1_500])
    out, start, exp = [], None, []
    inner = b.moment

    def moment(t, d, u):
        nonlocal start
        n = len(b.noticed)
        inner(t, d, u)
        if t >= 3_000 and len(b.noticed) > n and start is None:
            start = t
            b.first, b.five = b.when[-F.K], np.array(b.when[-F.K:])
            out.append(ask("5"))

    def ask(name):
        q, d, a, z, v = b.big()
        food = np.array([b.food[i] for i in q])
        old, new = q < b.first, q >= b.first
        good = d[old] < 0
        r = {}
        for like in ("factors", "cells", "view"):
            b.like = like
            s = b.alike(z[old], a[old], v[old], z[new], a[new], v[new])
            j = s.argmax(1)
            r[like] = np.sign(d[old]) != np.sign(d[new][j]), food[old] == food[new][j]
        w = np.array([b.wants[i] for i in q[new]])
        wrong = (np.abs(w) > b.line()) & (np.sign(w) != np.sign(d[new]))
        r["expected"] = np.isin(np.sign(d[old]), np.sign(w[wrong])), None
        r["any"] = np.isin(-np.sign(d[old]), np.sign(d[new])), None
        res = {k: (100 * v[good].mean(), 100 * v[~good].mean(), np.nan if f is None else 100 * f.mean()) for k, (v, f) in r.items()}
        return name, int(new.sum()), int(good.sum()), int((~good).sum()), res, wrong.sum()

    b.wants, ex = [], b.expects

    def expects(z, a):
        v = ex(z, a)
        if np.ndim(v) == 0:
            b.wants.append(float(v))
        return v
    b.expects = expects
    return run(b, house, moment, ask, out, early, lambda: start)


def run(b, house, moment, ask, out, early, start):
    # the expectations of the first 3,000 steps were not kept: only new moments need them
    b.wants = [0.0] * len(b.did)
    b.moment = moment
    learn = b.ag.learn

    def step(o, a, x):
        learn(o, a, x)
        if start() is not None and len(out) == 1 and b.now == start() + 300:
            out.append(ask("+300"))
    b.ag.learn = step
    b.l.go((house,), 1, 1_000)
    return early, (start() - 3_000 if start() is not None else None), out


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        got = list(ex.map(one, [(s, h) for h in ROADS.values() for s in SEEDS]))
    n = len(SEEDS)
    print("noticed while growing up: before step 1,500 in", np.mean([g[0][0] > 0 for g in got[:n]]) * 100, "% of Bobs, after it in", np.mean([g[0][1] > 0 for g in got[:n]]) * 100, "%")
    for i, road in enumerate(ROADS):
        G = [g for g in got[i * n:(i + 1) * n] if g[1] is not None]
        print(f"\nother walls, {road}: {len(G)} of {n} notice, middle step {np.median([g[1] for g in G]):.0f}")
        for w in (0, 1):
            Q = [g[2][w] for g in G if len(g[2]) > w]
            if not Q:
                continue
            print(f"  compared with {Q[0][0]}: {np.mean([q[1] for q in Q]):.1f} new big moments ({np.mean([q[5] for q in Q]):.1f} expected clearly the other way), {np.mean([q[2] for q in Q]):.0f} old good bites, {np.mean([q[3] for q in Q]):.0f} old bad bites ({len(Q)} Bobs)")
            for k in ("factors", "cells", "view", "expected", "any"):
                a = np.array([q[4][k] for q in Q])
                print(f"     {k:10s} rest: old good bites {a[:, 0].mean():3.0f}%, old bad bites {np.nanmean(a[:, 1]):3.0f}%" + ("" if k in ("expected", "any") else f"   (the most alike one was the same food: {a[:, 2].mean():.0f}%)"))
