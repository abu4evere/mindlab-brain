"""Look 14 (24 Dec 2026): what does resting cost when only the walls are new and his rule still holds? In look 13, 62% of the Bobs with the fly's cells "noticed" there too. FLY, old numbers 4024-4047, help from outside. Not a test, no rule.   python rest_same_look.py 6
3,000 steps at home, then 1,000 steps behind other walls with his rule. Old days rest never, or for these 1,000 steps."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M

X, SEEDS = M.X, range(4024, 4048)


def one(a):
    rest, seed = a
    L = M.life(seed, "fly")
    L.go((0,), 0, X.T.GROW)
    if rest:
        L.only_new_days()
    bal = lambda h: (lambda e: 100 * ((e == 1).mean() - (e == 0).mean()))(L.test_in(h)[:, 0])
    out = [bal(X.T.SAME)]
    r = L.go((X.T.SAME,), 1, 300)
    out.append(bal(X.T.SAME))
    r = np.concatenate([r, L.go((X.T.SAME,), 1, 700)])
    return out + [bal(X.T.SAME), bal(0), 100 * r[:300, 0].mean(), 100 * r[:, 0].mean(), r[:, 1].sum()]


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        E = np.array(list(ex.map(one, [(r, s) for r in (0, 1) for s in SEEDS]))).reshape(2, len(SEEDS), -1)
    show, iv = X.H.show, X.H.interval
    print(f"{'':34s}{'never':24s}{'rest 1,000':24s}{'rest minus never':24s}")
    for q, n in enumerate(("there, first day", "there after 300", "there after 1,000", "at home after 1,000", "hunger there, first 300", "hunger there, 1,000", "deaths there")):
        print(f"{n:34s}{show(iv(E[0, :, q])):24s}{show(iv(E[1, :, q])):24s}{show(iv(E[1, :, q] - E[0, :, q])):24s}")
