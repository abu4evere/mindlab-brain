"""Look 12 (24 Dec 2026): the fly's cells and old days at rest, together. In look 2 today's Bob fell back into the old rule as soon as his old days came back: he has little room for two rules. A Bob with the fly's cells has the room.
So: does HE keep the new rule when the old days come back, and does he keep his home? WE say on moving day (help from outside) how long the old days rest: the best that noticing by himself could give.
Old numbers only (4024-4047, as in look 7). Not a test, no rule.   python rest_look.py 6
3,000 steps at home, then 3,000 steps behind other walls where the other food is good."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M

X = M.X
KINDS, REST = ("today", "fly"), (0, 300, 1_000, 10**9)
MARKS = (0, 300, 500, 1_000, 1_500, 2_000, 3_000)
SEEDS = range(4024, 4048)


def one(a):
    kind, rest, seed = a
    L = M.life(seed, kind)
    L.go((0,), 0, X.T.GROW)
    if rest:
        L.only_new_days()
    bal = lambda e: 100 * ((e == 1).mean() - (e == 0).mean())

    def exam():
        h, t = L.test_in(0)[:, 0], L.test_in(X.T.TURNED)[:, 0]
        return bal(h), bal(t), 100 * ((h == 1) & (t == 1)).mean()
    ex, rows = [exam()], []
    for i in range(1, len(MARKS)):
        rows.append(L.go((X.T.TURNED,), 1, MARKS[i] - MARKS[i - 1]))
        if MARKS[i] == rest:
            L.L.pb_since(L.ag._c, 0)
        ex.append(exam())
    r = np.concatenate(rows)
    return np.array([x for e in ex for x in e] + [100 * r[:1_000, 0].mean(), 100 * r[1_000:, 0].mean(), r[:, 1].sum()])


if __name__ == "__main__":
    show, iv, n = X.H.show, X.H.interval, len(SEEDS)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        E = np.array(list(ex.map(one, [(k, r, s) for k in KINDS for r in REST for s in SEEDS]))).reshape(len(KINDS), len(REST), n, -1)
    np.save(X.HERE.parents[1] / "output" / "wrong_rule" / "rest_look.npy", E)
    names = [f"{w} after {m}" for m in MARKS for w in ("at home", "there", "right in both, %")] + ["hunger there, first 1,000", "hunger there, 1,000 to 3,000", "deaths there"]
    for i, k in enumerate(KINDS):
        print(f"\n{k}, {n} old Bobs; the old days rest:")
        print(f"{'':32s}" + "".join(f"{x:24s}" for x in ("never", "300 steps", "1,000 steps", "always")))
        for q, name in enumerate(names):
            print(f"{name:32s}" + "".join(f"{show(iv(E[i, j, :, q])):24s}" for j in range(len(REST))))
    print("\nBob by Bob, fly: rest minus never")
    for q, name in enumerate(names):
        print(f"{name:32s}" + "".join(f"{show(iv(E[1, j, :, q] - E[1, 0, :, q])):24s}" for j in range(1, len(REST))))
