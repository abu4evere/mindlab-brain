"""To set the bar and the record (the Bobs of look 23, 4048-4095, who are not used in look 24): after 3,000 steps at home and 6,000 away, in how many exam rooms at home does the old rule speak at the first bite?
The score is shown too: these Bobs are only for setting.   python tune_look.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import settle as S

TRY = {"as in look 23": dict(fair=0, long=5, back=0), "bar 3 of 5": dict(fair=1, long=5, back=0), "bar, last 20": dict(fair=1, long=20, back=0), "bar, last 20, back 10": dict(fair=1, long=20, back=10)}


def one(a):
    seed, how = a
    L = S.bob(seed, "separate", **TRY[how])
    L.go((0,), 0, 3_000)
    L.go((1,), 1, 6_000)
    e, t = L.test_in(0), L.test_in(1)
    f = lambda x: 100 * ((x[:, 0] == 1).mean() - (x[:, 0] == 0).mean())
    return 100 * (e[:, 2] == 0).mean(), f(e), f(t), L.now()[2], len(L.notes())


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        for how in TRY:
            r = np.array(list(ex.map(one, [(s, how) for s in range(4048, 4096)])), float)
            print(f"{how:24s} old rule speaks at home {r[:, 0].mean():.0f}% (Bobs with less than 95%: {(r[:, 0] < 95).sum()}) | home {r[:, 1].mean():.1f}, there {r[:, 2].mean():.1f} | rules {r[:, 3].mean():.1f}, changes {r[:, 4].mean():.0f} (most {r[:, 4].max():.0f})", flush=True)
