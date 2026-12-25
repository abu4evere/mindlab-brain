"""Is home forgotten, or is his head still in the other house? (25 Dec 2026, before look 25; 24 of the setting Bobs, 4048-4071: not a result.)
where_look.py showed: a Bob whose old rule and senses have not changed at all (told, settle, rest) still scores 15 lower at home 100 steps after moving. Then only the state of the day is different: his 24 inner numbers, which hold what he just saw and did, and his dice.
So the same exam at home three times, with nothing else changed:
  own head      as in all looks before: he enters the exam room with the inner numbers he has in the other house at that moment
  fresh head    with the inner numbers of a newborn (all zero)
  home head     with the inner numbers (and dice) of the day before he moved
  python head_look.py [workers]"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import rest as E

K, H, SEEDS = E.K, E.H, range(4048, 4072)
WAYS = {"today": ("today", {}), "fair, settle": ("separate", dict(fair=1, settle=1, glance=1)), "told, settle": ("told", dict(settle=1, glance=0)), "told, settle, rest": ("told", dict(settle=1, glance=0, rest=1))}
WHEN, HEADS = ("before he moves", "100 away", "1,000 away", "6,000 away"), ("own head", "fresh head", "home head")


def score(L, day):
    real = L.day
    L.day = lambda: day
    e = L.test_in(0)
    L.day = real
    return 100 * ((e[:, 0] == 1).mean() - (e[:, 0] == 0).mean())


def one(j):
    way, seed = j
    w, q = WAYS[way]
    L = E.bob(seed, w, **q)
    new = L.day()[0]                                                       # the inner numbers of a newborn
    L.go((0,), 0, 3_000)
    home, out = L.day(), []
    for n in (0, 100, 900, 5_000):
        if n:
            L.go((1,), 1, n)
        day = L.day()
        out.append([score(L, d) for d in (day, (new, day[1]), home)])
    return out


if __name__ == "__main__":
    jobs = [(w, s) for w in WAYS for s in SEEDS]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as ex:
        X = np.array(list(ex.map(one, jobs))).reshape(len(WAYS), len(SEEDS), len(WHEN), 3)
    ok = lambda x: H.show(H.interval(x))
    for w, x in zip(WAYS, X):
        print(f"\n{w:22s}" + "".join(f"{h:22s}" for h in HEADS) + "fresh minus own       home minus own")
        for i, t in enumerate(WHEN):
            print(f"{t:22s}" + "".join(f"{ok(x[:, i, k]):22s}" for k in range(3)) + f"{ok(x[:, i, 1] - x[:, i, 0]):22s}{ok(x[:, i, 2] - x[:, i, 0])}")
    (E.HERE.parents[1] / "output" / "rest_engine" / "head.json").write_text(json.dumps(X.tolist()))
