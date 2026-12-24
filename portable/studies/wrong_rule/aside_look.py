"""Look 2 (24 Dec 2026): old days at rest. In look 1 it was the reliving of old days that held him in the wrong rule. What if they only rest for a while and are not thrown away? Old numbers only (4000-4047). Not a test, no rule.   python aside_look.py 6
3,000 steps at home, then 3,000 steps behind other walls where the other food is good. WE say on moving day (help from outside) how long the old days rest:
today      never
300        300 steps, then he relives all his days again
1,000      1,000 steps, then all days again
always     always
Exams (learning off) there and at home, every 500 steps. Does he fall back into the old rule when the old days come back? Does he lose his home?"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import wrong as X

ARMS, REST = ("today", "rest 300", "rest 1,000", "always"), (0, 300, 1_000, 10**9)
MARKS = (0, 300, 500, 1_000, 1_500, 2_000, 2_500, 3_000)


def one(a):
    seed, rest = a
    L = X.Life(seed)
    L.go((0,), 0, X.T.GROW)
    if rest:
        L.only_new_days()
    bal = lambda h: (lambda e: 100 * ((e == 1).mean() - (e == 0).mean()))(L.test_in(h)[:, 0])
    ex, rows = [(bal(X.T.TURNED), bal(X.T.HOME))], []
    for i in range(1, len(MARKS)):
        rows.append(L.go((X.T.TURNED,), 1, MARKS[i] - MARKS[i - 1]))
        if MARKS[i] == rest:
            L.L.pb_since(L.ag._c, 0)
        ex.append((bal(X.T.TURNED), bal(X.T.HOME)))
    return np.concatenate(rows), np.array(ex)


if __name__ == "__main__":
    seeds, show, iv = range(4000, 4048), X.H.show, X.H.interval
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        got = list(ex.map(one, [(s, r) for r in REST for s in seeds]))
    R = np.array([g[0] for g in got]).reshape(len(ARMS), len(seeds), MARKS[-1], 5)
    B = np.array([g[1] for g in got]).reshape(len(ARMS), len(seeds), len(MARKS), 2)
    print(f"{len(seeds)} old Bobs, other walls, the other food is good")
    print(f"{'':32s}" + "".join(f"{a:22s}" for a in ARMS))
    for a, b in ((0, 300), (300, 1_000), (1_000, 2_000), (2_000, 3_000)):
        print(f"{f'hunger, steps {a} to {b}':32s}" + "".join(f"{show(iv(100 * R[i, :, a:b, 0].mean(1))):22s}" for i in range(len(ARMS))))
    print(f"{'deaths in 3,000 steps':32s}" + "".join(f"{show(iv(R[i, :, :, 1].sum(1))):22s}" for i in range(len(ARMS))))
    for k, name in ((0, "there"), (1, "at home")):
        for j, n in enumerate(MARKS):
            print(f"{f'exam {name} after {n}':32s}" + "".join(f"{show(iv(B[i, :, j, k])):22s}" for i in range(len(ARMS))))
    print(f"{'both houses, mean, after 3,000':32s}" + "".join(f"{show(iv(B[i, :, -1].mean(1))):22s}" for i in range(len(ARMS))))
