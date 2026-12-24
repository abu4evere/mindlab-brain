"""Look 7 (24 Dec 2026): the fly cells in the old question. 3,000 steps at home, then 3,000 steps behind other walls where the other food is good. Does he forget his home less? Does he learn the new house faster? And what do the cells cost: does he still know his food behind other walls (same rule)?
Old numbers only, not the ones of look 6 (4024-4047). Not a test, no rule.   python fly_forget_look.py 6 [first seed] [how many]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M

X = M.X
ARMS, MARKS = ("today", "big", "fly", "fly + scorer"), (0, 300, 1_000, 2_000, 3_000)


def one(a):
    kind, seed = a
    L = M.life(seed, kind)
    young = L.go((0,), 0, X.T.GROW)[:, 0].mean()
    ex = lambda h: L.test_in(h)[:, 0]
    bal = lambda e: 100 * ((e == 1).mean() - (e == 0).mean())
    both = lambda x, y: 100 * ((x == 1) & (y == 1)).mean()
    h, t = ex(0), ex(X.T.TURNED)
    out, rows = [100 * young, bal(ex(X.T.SAME)), bal(h), bal(t), both(h, t)], []
    for i in range(1, len(MARKS)):
        rows.append(L.go((X.T.TURNED,), 1, MARKS[i] - MARKS[i - 1]))
        h, t = ex(0), ex(X.T.TURNED)
        out += [bal(h), bal(t), both(h, t)]
    r = np.concatenate(rows)
    return out + [100 * r[:1_000, 0].mean(), 100 * r[1_000:, 0].mean(), r[:, 1].sum()]


if __name__ == "__main__":
    n, first, many = (int(x) for x in (sys.argv[1:] + ["6", "4024", "24"][len(sys.argv) - 1:]))
    show, iv = X.H.show, X.H.interval
    with ProcessPoolExecutor(n) as ex:
        E = np.array(list(ex.map(one, [(k, s) for k in ARMS for s in range(first, first + many)]))).reshape(len(ARMS), many, -1)
    names = ["hunger at home, 3,000 steps", "after home: other walls, his rule"]
    for m in MARKS:
        names += [f"moved {m} steps ago: at home", f"moved {m} steps ago: there", f"moved {m} steps ago: right in both, %"]
    names += ["hunger there, first 1,000", "hunger there, 1,000 to 3,000", "deaths there"]
    print(f"{many} old Bobs ({first}-{first + many - 1})")
    print(f"{'':42s}" + "".join(f"{k:24s}" for k in ARMS))
    for q, name in enumerate(names):
        print(f"{name:42s}" + "".join(f"{show(iv(E[i, :, q])):24s}" for i in range(len(ARMS))))
