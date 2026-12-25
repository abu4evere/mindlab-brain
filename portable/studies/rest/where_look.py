"""Where does his old rule lose home? (25 Dec 2026, before look 25; 24 of the setting Bobs, 4048-4071: not a result.)
In every exam at home here the old rule speaks in every room (we choose it, for the exam only), so that only the rule itself and his senses are looked at.
Asked: before he moves; at the end of the first 100 steps in which he had made his second rule (told Bobs: after 100 steps); after 1,000, 3,000 and 6,000 steps away.
  python where_look.py [workers]"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import rest as E

K, SEEDS = E.K, range(4048, 4072)
WAYS = [(w, s, r) for w in ("separate", "told") for s in (0, 1) for r in (0, 1)]
WHEN = ("before he moves", "just after noticing", "1,000 away", "3,000 away", "6,000 away")


def home(L):
    """The exam at home, with the old rule."""
    way, L.way = L.way, "told"
    lib = K.lib()
    lib.pb_ways2(K.WAYS["told"], K.RATE, K.NEAR, K.STRONG, K.ENOUGH, K.FRESH), lib.pb_glance(0, E.G.REAL)
    e = L.test_in(0)
    L.way = way
    lib.pb_ways2(K.WAYS[way], E.G.RATE, E.G.NEAR, K.STRONG, K.ENOUGH, K.FRESH), lib.pb_glance(int(way != "told"), E.G.REAL)
    assert (e[:, 2] == 0).all()
    return 100 * ((e[:, 0] == 1).mean() - (e[:, 0] == 0).mean())


def one(j):
    (way, settle, rest), seed = j
    fair = int(way == "separate")
    L = E.bob(seed, way, rest=rest, fair=fair, settle=settle, glance=fair)
    L.go((0,), 0, 3_000)
    out, done, n = [home(L)], 0, 0
    for stop in (1_000, 3_000, 6_000):
        while n < stop:
            step = 100 if not done else stop - n
            L.go((1,), 1, step)
            n += step
            if not done and (way == "told" or any(q[0] >= 3_000 and q[1] == 3 for q in L.notes()) or n == 1_000):
                done = n
                out.append(home(L))
        out.append(home(L))
    return out + [done]


if __name__ == "__main__":
    jobs = [(w, s) for w in WAYS for s in SEEDS]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 6) as ex:
        X = np.array(list(ex.map(one, jobs))).reshape(len(WAYS), len(SEEDS), -1)
    print(f"{'':30s}" + "".join(f"{w:22s}" for w in WHEN) + "steps until then, middle")
    for w, x in zip(WAYS, X):
        name = ("he notices himself" if w[0] == "separate" else "told") + (", settle" if w[1] else "") + (", rest" if w[2] else "")
        print(f"{name:30s}" + "".join(f"{x[:, i].mean():5.1f} +- {x[:, i].std(ddof=1) / len(x) ** .5:4.1f}        " for i in range(5)) + f"{np.median(x[:, 5]):.0f}", flush=True)
    (E.HERE.parents[1] / "output" / "rest_engine" / "where.json").write_text(json.dumps(X.tolist()))
