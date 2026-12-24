"""Look 1 (23 Dec 2026): how fast does he grow up at home, and what does a half grown Bob get wrong? Old Bobs 4000-4023, today's Bob, house A only. Not a test, no rule.
  python growth_look.py 6"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import home as H

AGES = (0, 1_000, 2_000, 3_000, 4_000, 5_000, 6_000, 8_000, 10_000, 15_000)


def bob(seed):
    L, out = H.Life(seed), []
    kept = [(L.self_now(), L.day())]
    L.live(0, 0, AGES[-1], note=lambda n: kept.append((L.self_now(), L.day())) if len(L.moves) in AGES else None)
    for w, d in kept[:len(AGES)]:
        x = L.exam(w, d)
        out.append((H.balance(x), 100 * np.mean(x[:, 0] == 1), 100 * np.mean(x[:, 0] == 0), 100 * np.mean(x[:, 0] == -1), np.mean(x[x[:, 0] >= 0, 1]) if (x[:, 0] >= 0).any() else np.nan))
    return out


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, range(4000, 4024))))
    print("age (steps)  balance at home            good  bad  no bite (% of rooms)  steps to the first bite")
    for i, a in enumerate(AGES):
        print(f"{a:7d}      {H.show(H.interval(X[:, i, 0])):24s} {X[:, i, 1].mean():5.0f} {X[:, i, 2].mean():4.0f} {X[:, i, 3].mean():5.0f}                     {np.nanmean(X[:, i, 4]):5.1f}")
