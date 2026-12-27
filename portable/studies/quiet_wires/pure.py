"""No Bob: how far should senses be taken apart? One frozen chance layer like his (16 lines), then the best straight guess of what matters, in the nose's world and in Snake. Explained share of steps never used for the fit (100 = always right).
"how far": every direction is made louder by 1 / sqrt(its own loudness + k x the mean loudness), the whole stays as loud as before. k small: all the way apart (soft); k large: plain.
The nose is also read with some noise on every line (a fifth of what the lines move): a difference that is there but very quiet is lost in it, as for a slow learner."""
import numpy as np

import night as N
from portable.worlds.snake import SnakeWorld

BOBS = range(4400, 4408)


def snake(s):
    w, d, k, S = SnakeWorld(life=600), np.random.default_rng(s), 0, []
    o = w.reset(s)
    for _ in range(6_000):
        x = o.senses.reshape(8, 3)
        free = [a for a, r in ((0, 6), (1, 0), (2, 2)) if max(x[r, 0], x[r, 1]) < 1]
        see = [a for a in free if x[{0: 6, 1: 0, 2: 2}[a], 2] > 0]
        a = int(d.choice(see or free or [1])) if d.random() > .1 else int(d.integers(3))
        S.append(o.senses)
        o = w.step(a)
        if o.done:
            k += 1
            o = w.reset(1000 * s + k)
    S = np.array(S)
    X = S.reshape(-1, 8, 3)[:, (0, 2, 6)]
    return S, {"Snake: wall beside": (X[..., 0] >= 1) * 1., "Snake: body beside": (X[..., 1] >= 1) * 1., "Snake: apple seen": X[..., 2]}


def nose(s):
    w, d, k, S, G = N.Dial(s, N.by_dice(s)[0]), np.random.default_rng(s), 0, [], []
    o = w.reset(s)
    for _ in range(6_000):
        r = w.raw()[:, 2 * w.place:2 * w.place + 2]
        S.append(o.senses)
        G.append([r[0, w.good] - r[1, w.good], r[0, 1 - w.good] - r[1, 1 - w.good], r[:, w.good].sum() - r[:, 1 - w.good].sum()])
        o = w.step(int(d.integers(3)))
        if o.done:
            k += 1
            o = w.reset(1000 * s + k)
    G = np.array(G)
    return np.array(S), {"nose: good, which side": G[:, :1], "nose: good or bad": G[:, 2:]}


def way(C, k):
    if k is None:
        return np.eye(len(C))
    if k == "used":
        g = 1 / np.sqrt(np.diag(C) + 1e-3)
        return np.diag(g * np.sqrt(np.trace(C) / (g ** 2 * np.diag(C)).sum()))
    e, V = np.linalg.eigh(C)
    e = np.maximum(e, 0)
    g = (e + (1e-3 if k == 0 else k * e.mean())) ** -.5
    return V @ np.diag(g * np.sqrt(e.sum() / (g ** 2 * e).sum())) @ V.T


WAYS = {"plain": None, "used": "used", "k 10": 10, "k 3": 3, "k 1": 1, "k .3": .3, "k .1": .1, "k .03": .03, "soft (k 0)": 0}
if __name__ == "__main__":
    out = {n: {} for n in WAYS}
    for s in BOBS:
        for S, Y in (snake(s), nose(s)):
            C, cut, n = np.cov(S.T), 4_000, S.shape[1]
            for name, k in WAYS.items():
                X = (S - (S.mean(0) if k is not None else 0)) @ way(C, k)
                for d in range(3):
                    Z = np.tanh(X @ np.random.default_rng([s, d]).standard_normal((n, 16)) * np.sqrt(2 / (n + 17)))
                    Z = np.c_[Z, np.ones(len(Z))]
                    loud = Z + .2 * Z[:, :16].std() * np.random.default_rng([s, d, 1]).standard_normal(Z.shape)
                    jobs = [(t, y, Z) for t, y in Y.items()] + [(t + ", noise", y, loud) for t, y in Y.items() if t == "nose: good or bad" or t == "Snake: wall beside"]
                    for t, y, Z in jobs:
                        A = Z[:cut].T @ Z[:cut] + 1e-2 * np.eye(17)
                        e = ((y[cut:] - Z[cut:] @ np.linalg.solve(A, Z[:cut].T @ y[:cut])) ** 2).sum() / ((y[cut:] - y[:cut].mean(0)) ** 2).sum()
                        out[name].setdefault(t, []).append(100 * (1 - e))
    T = list(out["plain"])
    print(f"{'':12s}", *(f"{t:>26s}" for t in T))
    for n in WAYS:
        print(f"{n:12s}", *(f"{np.mean(out[n][t]):26.0f}" for t in T))
