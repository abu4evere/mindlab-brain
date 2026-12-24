"""Look 1 (24 Dec 2026): why does he take so long to see that what he knows is wrong? Old numbers only (4000-4047). Not a test, no rule.   python why_slow_look.py 6
He grew up at home (3,000 steps). Now other walls, and the other food is good. 1,000 steps, learning on. On moving day WE change one thing in him (help from outside, to find the cause):
today          nothing
new days       from now on he relives only the days since he moved
half           his scorer takes every second relived moment from his newest 500 (his predictor does that already)
new scorer     his scorer is as in a newborn again
new predictor  his predictor and his need head are as in a newborn again
new know-how   both
both + days    both, and he relives only the days since he moved
newborn        born there"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import wrong as X

ARMS, AGES = ("today", "new days", "half", "new scorer", "new predictor", "new know-how", "both + days", "newborn"), (0, 100, 300, 1_000)
PARTS = {"new scorer": ("scorer",), "new predictor": ("predictor", "need head"), "new know-how": ("scorer", "predictor", "need head"), "both + days": ("scorer", "predictor", "need head")}


def one(a):
    seed, arm, house = a
    L = X.Life(seed)
    if arm != "newborn":
        L.go((0,), 0, X.T.GROW)
    if arm in PARTS:
        L.reborn(*PARTS[arm])
    if arm in ("new days", "both + days"):
        L.only_new_days()
    if arm == "half":
        L.half()
    ex, rows = [L.test_in(house)], []
    for i in (1, 2, 3):
        rows.append(L.go((house,), 1, AGES[i] - AGES[i - 1]))
        ex.append(L.test_in(house))
    ex = np.array(ex)[..., 0]
    return np.concatenate(rows), 100 * ((ex == 1).mean(1) - (ex == 0).mean(1))


if __name__ == "__main__":
    seeds, show, iv = range(4000, 4048), X.H.show, X.H.interval
    house = X.T.SAME if "same" in sys.argv else X.T.TURNED
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        got = list(ex.map(one, [(s, a, house) for a in ARMS for s in seeds]))
    R = np.array([g[0] for g in got]).reshape(len(ARMS), len(seeds), 1_000, 5)
    B = np.array([g[1] for g in got]).reshape(len(ARMS), len(seeds), len(AGES))
    print(f"{len(seeds)} old Bobs, other walls,", "his rule" if house == X.T.SAME else "the other food is good")
    print(f"{'':32s}" + "".join(f"{a:22s}" for a in ARMS))
    for t in (100, 300, 1_000):
        for c, name, f in ((0, "hunger", 100), (1, "deaths", t), (2, "good bites", t), (3, "bad bites", t), (4, "stood still, per 100", 100)):
            print(f"{f'first {t}: {name}':32s}" + "".join(f"{show(iv(f * R[i, :, :t, c].mean(1))):22s}" for i in range(len(ARMS))))
    print(f"{'last 300: hunger':32s}" + "".join(f"{show(iv(100 * R[i, :, 700:, 0].mean(1))):22s}" for i in range(len(ARMS))))
    for j, n in enumerate(AGES):
        print(f"{f'exam there after {n}':32s}" + "".join(f"{show(iv(B[i, :, j])):22s}" for i in range(len(ARMS))))
    print(f"{'hunger 1,000, minus today':32s}{'':22s}" + "".join(f"{show(iv(100 * (R[i, :, :, 0] - R[0, :, :, 0]).mean(1))):22s}" for i in range(1, len(ARMS))))
