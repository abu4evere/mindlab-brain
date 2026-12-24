"""Look 5b: which kind of mixing cells would let him put place and food together? Only the kept bites of look 5, no new lives.   python readers_look.py"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import wrong as X
from probe_look import KEEP, read

show, iv = X.H.show, X.H.interval


def cells(z, kind, n, gain, g):
    W = g.normal(size=(24, n))
    if kind == "fly":  # each cell listens to 7 of the 24 numbers; of all cells only the strongest tenth speaks
        for j in range(n):
            W[g.permutation(24)[7:], j] = 0
        u = z @ W
        cut = np.sort(u, 1)[:, [-max(1, n // 10)]]
        return np.maximum(u - cut, 0) * gain
    return np.tanh(gain * (z @ W) / np.sqrt(24) + g.uniform(-1, 1, n))


def one(seed):
    D = np.load(KEEP / f"bites_{seed}.npy")
    life, a, good, z = D[:, 0], D[:, 3].astype(int), D[:, 4], D[:, 5:]
    te, one_hot, out = life % 4 >= 2, np.eye(3)[a], [z.std(0).mean(), np.abs(z.mean(0)).mean()]
    zs = (z - z[~te].mean(0)) / (z[~te].std(0) + 1e-6)
    per = lambda F: np.concatenate([F * one_hot[:, [i]] for i in range(3)], 1)
    for src in (z, zs):
        lin = np.c_[per(src), one_hot]
        for kind, n, gain in VAR:
            m = cells(src, kind, n, gain, np.random.default_rng([seed, 6]))
            for F in (np.c_[lin, m], np.c_[lin, per(m)]):
                out.append(max(read(F, good, ~te, te, p) for p in (1, 10)))
    return out


VAR = [("tanh", 50, 1.5), ("tanh", 200, 1.5), ("tanh", 200, 4), ("fly", 100, 1), ("fly", 200, 1), ("fly", 400, 1)]
if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        E = np.array(list(ex.map(one, range(4000, 4048))))
    print(f"his numbers: spread {E[:, 0].mean():.2f}, distance of the middle from 0: {E[:, 1].mean():.2f}")
    k = 2
    for src in ("numbers as they are", "numbers brought to middle 0 and spread 1"):
        print(src, "| right out of 100: the cells read once for all moves / once per move")
        for v in VAR:
            print(f"   {v[0]:5s}{v[1]:5d} cells, gain {v[2]:<4}  {show(iv(100 * E[:, k])):22s}{show(iv(100 * E[:, k + 1]))}")
            k += 2
