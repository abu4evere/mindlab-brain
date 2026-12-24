"""Look 4 (24 Dec 2026): can he hold two opposite rules at all? Old numbers only (4000-4047). Not a test, no rule.   python two_rules_look.py 6
From birth he lives in both houses, one life here, one life there (each up to 600 steps): his walls with his rule, the other walls with the other rule. The walls tell him which rule holds. Nothing is ever long ago, so nothing can be forgotten.
If he learns both, the trouble is the order in which he meets them. If he does not, the trouble is that he cannot tie a rule to a place.
Beside it: the same, but the rule is the same in both houses (then there is only one rule to learn)."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import wrong as X

MARKS = (3_000, 6_000, 10_000, 15_000)


def one(a):
    seed, other = a
    L, out, n = X.Life(seed), [], 0
    for m in MARKS:
        L.go((0, other), 0, m - n)
        n = m
        e = [L.test_in(h)[:, 0] for h in (0, other)]
        out.append([100 * ((x == 1).mean() - (x == 0).mean()) for x in e] + [100 * ((e[0] == 1) & (e[1] == 1)).mean()] + [100 * (x == -1).mean() for x in e])
    return out


if __name__ == "__main__":
    seeds, show, iv = range(4000, 4048), X.H.show, X.H.interval
    houses = (X.T.TURNED,) if "short" in sys.argv else (X.T.TURNED, X.T.SAME)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        E = np.array(list(ex.map(one, [(s, h) for h in houses for s in seeds]))).reshape(len(houses), len(seeds), len(MARKS), 5)
    for i, h in enumerate(houses):
        print("both houses in turn,", "opposite rules" if h == X.T.TURNED else "the same rule")
        for k, name in enumerate(("balance at home", "balance in the other house", "rooms right in both, %", "no bite at home, %", "no bite in the other, %")):
            print(f"   {name:30s}" + "".join(f"{f'{m} steps: ' + show(iv(E[i, :, j, k])):34s}" for j, m in enumerate(MARKS)))
