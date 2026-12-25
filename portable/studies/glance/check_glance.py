"""Checks of the glance.   python check_glance.py [workers]
1  switched off, he lives look 22's lives again, number for number (the files of studies/keep_rule, Bob 4000: both ways, both roads)
2  switched on without rules (today's Bob), nothing changes at all
3  the mark "still": from that moment the senses part and the in-and-out part stay as they are, the rules go on learning"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import glance as G
import glance_look as LOOK

K, S = G.K, 4000


def lives(j):
    kind, a = j
    if kind == "again":
        way, road = a
        old = json.loads((G.HERE.parents[1] / "output" / "keep_rule" / f"{way}_{road}_{S}.json").read_text())
        L, ex = G.bob(S, way, 0), {}
        L.go((K.HOME,), 0, 3_000)
        if road == "moves":
            ex["home, before the change"] = LOOK.bal(L, K.HOME)
            L.go((K.MOVED,), 1, 1_000)
            ex["home, 1,000 away"], ex["there, 1,000"] = LOOK.bal(L, K.HOME), LOOK.bal(L, K.MOVED)
        else:
            for n, k in ((300, "300"), (700, "1,000")):
                L.go((K.TURNED,), 1, n)
                ex[f"turned rule, after {k}"] = LOOK.bal(L, K.TURNED)
        end = 4_000
        return all(ex[n] == old[n] for n in ex) and L.notes().tolist() == [x for x in old["notes"] if x[0] < end], f"{len(ex)} exams, {len(L.notes())} notes"
    if kind == "today":
        out = []
        for on in (0, 1):
            L = G.bob(S, "today", on)
            out.append((L.go((K.HOME,), 0, 1_500), L.go((K.MOVED,), 1, 300), L.test_in(0)))
        return all(np.array_equal(x, y) for x, y in zip(*out)), ""
    L = G.bob(S, "told", 0)
    L.go((K.HOME,), 0, 1_000)
    G.still(L)
    parts = lambda: {q: {n: a.copy() for n, a in w.items()} for q, w in L.self_now().items()}
    a = parts()
    L.go((K.MOVED,), 1, 300)
    b = parts()
    return a, b


if __name__ == "__main__":
    J = [("again", (w, r)) for w in ("separate", "revise") for r in ("moves", "turned")] + [("today", None), ("still", None)]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        r = list(ex.map(lives, J))
    for j, x in zip(J[:-1], r):
        print("ok " if x[0] else "NOT", j[0], j[1] or "", x[1])
    a, b = r[-1]
    for q in a:
        for n in a[q]:
            print("   still:", q, n, "same" if np.array_equal(a[q][n], b[q][n]) else "changed", a[q][n].shape)
