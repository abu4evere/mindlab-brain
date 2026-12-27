"""No Bob: how fast can a single layer that learns like his (Adam, 0.001, a few old moments each step) say, from what comes out of a front, how much stronger the good smell is than the bad one, left and right? 6,000 random steps once through; explained share of the last 2,000 (1 = all).
  python front_test.py"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from dial import Dial
from front import Both, Known, Parts, Used, White


def score(job):
    name, reach, s = job
    w, dice = Dial(s, ((7, 2, 2, reach),) * 2), np.random.default_rng(s)
    f = {"raw": None, "used": Used, "known": Known, "parts": Parts, "white": White, "used+known": Both(Known), "used+parts": Both(Parts)}[name]
    f = f(13, np.random.default_rng(s)) if f else None
    X, Y = [], []
    k = 0
    while len(X) < 6_000:
        o, k = w.reset(s * 1000 + k), k + 1
        while not w.ended and len(X) < 6_000:
            X.append(f(o.senses, True) if f else o.senses)
            g = w.raw()
            Y.append(g[:, w.good] - g[:, 1 - w.good])
            o = w.step(int(dice.integers(3)))
    X, Y = np.array(X), np.array(Y)
    Y = (Y - Y.mean(0)) / Y.std(0)
    n = X.shape[1] + 1
    W, m, v, err = np.zeros((2, n)), np.zeros((2, n)), np.zeros((2, n)), []
    for t in range(6_000):
        x = np.append(X[t], 1)
        err.append(W @ x - Y[t])
        for i in (t, *dice.integers(max(0, t - 5_000), t + 1, size=3)):  # and a few old moments, as he does
            xi = np.append(X[i], 1)
            g = np.outer(W @ xi - Y[i], xi)
            m, v = .9 * m + .1 * g, .999 * v + .001 * g * g
            W -= .001 * m / (np.sqrt(v) + 1e-8)
    return 1 - (np.array(err)[-2_000:] ** 2).mean() / Y[-2_000:].var()


if __name__ == "__main__":
    names, S = ("raw", "used", "known", "parts", "white", "used+known", "used+parts"), range(4096, 4102)
    jobs = [(n, r, s) for n in names for r in ("short", "normal", "far") for s in S]
    with ProcessPoolExecutor(6) as ex:
        R = dict(zip(jobs, ex.map(score, jobs)))
    for n in names:
        print(f"{n:12s}", "  ".join(f"{r} {np.mean([R[n, r, s] for s in S]):.2f}" for r in ("short", "normal", "far")))
