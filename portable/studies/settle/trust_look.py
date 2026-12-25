"""Why do 15 of 48 Bobs of look 23 not take the old rule out at home? No exam: the same lives again (4048-4095, SEPARATE + glance, 3,000 steps at home, 6,000 away), and on the day he comes home: how did the old rule do in the last 5 bites of each home place he knows?   python trust_look.py"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import settle as S


def one(seed):
    L = S.bob(seed, "separate")
    L.go((0,), 0, 3_000)
    a = S.trusts(L)
    L.go((1,), 1, 6_000)
    b = S.trusts(L)
    return a, b, int(L.now()[0])


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(one, range(4048, 4096)))
    share = {}
    for s, (a, b, use) in zip(range(4048, 4096), R):
        n = len(a)                                                       # the places he knew when he left are the first ones
        home = b[:n]
        w = home[:, 0] * (home[:, 0] >= 30)
        rec = [("?" if x[2] < 4 else f"{int(x[3])}/{int(x[2])}") for x in home]
        first = [f"{int(x[3])}/{int(x[2])}" for x in a]
        print(s, f"rule now {use} of {(b.shape[1] - 2) // 2} |", "  ".join(f"{int(x[0])} times: {f} -> {r}" for x, f, r in zip(home, first, rec)))
        for x, k in zip(home, w):
            key = "not known" if x[2] < 4 else int(x[3])
            share[key] = share.get(key, 0) + k / max(1, w.sum()) / 48
    print("share of his home places, by how many of the last 5 bites the old rule had right:", {k: round(100 * v) for k, v in sorted(share.items(), key=str)})
