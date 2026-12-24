"""Look 6 (24 Dec 2026): with mixing cells, can he tie a rule to a place? Old numbers only. Not a test, no rule.   python mixing_look.py 6 [first seed] [how many] [last step]
From birth in both houses in turn, one life here, one there, opposite rules (as in look 4)."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M

X = M.X
MARKS = (1_000, 3_000, 6_000, 10_000, 15_000)


def one(a):
    kind, seed, last = a
    L, out, n = M.life(seed, kind), [], 0
    for m in MARKS:
        if m > last:
            break
        rows = L.go((0, X.T.TURNED), 0, m - n)
        n = m
        e = [L.test_in(h)[:, 0] for h in (0, X.T.TURNED)]
        out.append([100 * ((x == 1).mean() - (x == 0).mean()) for x in e] + [100 * ((e[0] == 1) & (e[1] == 1)).mean(), 100 * rows[:, 0].mean()])
    return out


if __name__ == "__main__":
    n, first, many, last = (int(x) for x in (sys.argv[1:] + ["6", "4000", "24", "10000"][len(sys.argv) - 1:]))
    seeds, show, iv, marks = range(first, first + many), X.H.show, X.H.interval, [m for m in MARKS if m <= last]
    with ProcessPoolExecutor(n) as ex:
        E = np.array(list(ex.map(one, [(k, s, last) for k in M.KINDS for s in seeds]))).reshape(len(M.KINDS), many, len(marks), 4)
    print(f"{many} old Bobs ({first}-{first + many - 1}), both houses in turn, opposite rules")
    for q, name in enumerate(("balance at home", "balance in the other house", "rooms right in both, %", "hunger in the steps before")):
        print(name)
        for i, k in enumerate(M.KINDS):
            print(f"   {k:16s}" + "".join(f"{f'{m}: ' + show(iv(E[i, :, j, q])):30s}" for j, m in enumerate(marks)))
