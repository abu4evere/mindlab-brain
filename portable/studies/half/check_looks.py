"""Before the first life of looks 30 and 31: do the new runners live the lives that are already saved?   python check_looks.py      (old and practice Bobs; no score is printed)"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import looks as K

T = K.OUT / "check"


def first_round(a):
    """Look 31, cut after the first homecoming, against the saved life of the big test (or of look 1): every life, every move, every need."""
    arm, seed = a
    K.trips(arm, seed, T / "trips", 1)
    old = K.R.path(K.W.OUT if arm == "half" else K.W.OLD, arm, seed)
    with np.load(K.R.path(T / "trips", arm, seed)) as x, np.load(old) as y:
        return f"{arm} {seed}", all(np.array_equal(x[q], y[q]) for q in ("lives", "moves", "need"))


def second_round(a):
    """The first of two rounds is the life with one round, and in the second he lives on, on new boards."""
    arm, seed = a
    K.trips(arm, seed, T / "two", 2)
    with np.load(K.R.path(T / "trips", arm, seed)) as x, np.load(K.R.path(T / "two", arm, seed)) as y:
        n, L = len(x["lives"]), y["lives"]
        home, bw, ex = (L[L[:, 0] % 10 == q][:, :2] for q in (4, 2, 3))
        good = np.array_equal(x["lives"], L[:n]) and np.array_equal(x["moves"], y["moves"][:len(x["moves"])]) and home[:, 1].tolist() == list(range(20)) and bw[:, 1].tolist() == list(range(len(bw))) and ex[:, 1].tolist() == 2 * list(range(22))
        return f"{arm} {seed} two rounds", good and sorted(set(L[:, 0].tolist())) == [0, 1, 2, 3, 4, 12, 13, 14] and len(y["moves"]) == L[:, 2].sum()


def house(a):
    kind, arm, seed = a
    K.H.run(kind, arm, seed, K.H.TRIES[1][1], T / "houses", make=K.B.Bob)
    return f"houses {kind} {arm} {seed}", K.H.same(K.H.path(T / "houses", kind, arm, seed), K.H.path(K.H.OUT, kind, arm, seed))


if __name__ == "__main__":
    t, ok = time.time(), []
    with ProcessPoolExecutor(6) as ex:
        a = [ex.submit(first_round, j) for j in (("today", 3000), ("new", 3001), ("half", 3002))]
        b = [ex.submit(house, j) for j in (("today", "bob", 4000), ("new", "bob", 4001), ("new", "stayed", 4002))]
        for f in a + b:
            name, good = f.result()
            ok.append(good)
            print("ok   " if good else "WRONG", name, "as saved", flush=True)
        for f in [ex.submit(second_round, j) for j in (("today", 3000), ("new", 3001), ("half", 3002))]:
            name, good = f.result()
            ok.append(good)
            print("ok   " if good else "WRONG", name, flush=True)
    print("ALL OK" if all(ok) else "SOMETHING IS WRONG", f"{time.time() - t:.0f} s")
