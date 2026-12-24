"""Look 11 (24 Dec 2026): what in the fly's way does it? FLY differs from ALL SPEAK in two things: each cell hears only 7 of the 24 numbers, and only the strongest tenth speaks. Here one thing at a time.
The same old Bobs as look 6 (life A, 4000-4023) and look 7 (life B, 4024-4047), so FLY, today and tanh stand there. Not a test, no rule.   python parts_look.py 6"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M
import mixing_look as A
import fly_forget_look as F

#         wires, how many speak (0: all, tanh)
PARTS = {"hears 24, tenth speaks": (24, 20), "hears 7, half speak": (7, 100), "hears 7, all speak": (7, 0)}
plain = M.cells


def cells(kind, n, seed):
    if kind not in PARTS:
        return plain(kind, n, seed)
    wires, k = PARTS[kind]
    g = np.random.default_rng([seed, 77])
    W = g.normal(size=(24, n))
    if wires < 24:
        for j in range(n):
            W[g.permutation(24)[wires:], j] = 0
    if k:
        return W * np.sqrt(7 / wires), np.zeros(n), k  # as strong as the fly's
    return 4 * W / np.sqrt(wires), g.uniform(-1, 1, n), 0  # as strong as ALL SPEAK


def one(a):
    what, kind, seed = a
    M.cells = cells
    M.KINDS.update({k: (k, 200, False, 0) for k in PARTS})
    return A.one((kind, seed, 10_000)) if what == "A" else F.one((kind, seed))


if __name__ == "__main__":
    show, iv = M.X.H.show, M.X.H.interval
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        R = list(ex.map(one, [(w, k, s) for w, f in (("A", 4000), ("B", 4024)) for k in PARTS for s in range(f, f + 24)]))
    n = 24 * len(PARTS)
    E, G = np.array(R[:n]).reshape(len(PARTS), 24, 4, 4), np.array(R[n:]).reshape(len(PARTS), 24, -1)
    print("24 + 24 old Bobs\n" + " " * 44 + "".join(f"{k:26s}" for k in PARTS))
    for q, name in ((2, "both houses: right in both, %, after 10,000"), (0, "both houses: balance at home"), (1, "both houses: balance in the other")):
        print(f"{name:44s}" + "".join(f"{show(iv(E[i, :, 3, q])):26s}" for i in range(len(PARTS))))
    for q, name in ((1, "moves: other walls, his rule"), (2, "moves: at home, grown up"), (14, "moves: at home after 3,000"), (15, "moves: there after 3,000"), (16, "moves: right in both, %, after 3,000")):
        print(f"{name:44s}" + "".join(f"{show(iv(G[i, :, q])):26s}" for i in range(len(PARTS))))
