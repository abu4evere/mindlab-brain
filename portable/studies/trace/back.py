"""The copy that learns straight from his relief (own_eyes.py, "both alone again held"), with a lesson that reaches back over several steps. (design/portable_brain/lesson_back_v1.md) Bob himself is not changed.
Until now: a move is worth the relief of that one step + .9 x what he THINKS the next moment is worth. What comes later reaches the move only through what he thinks of every moment between.
Here: that thought is mixed with what really came after. With BACK = b, of the worth of the moment after, the share (1 - b) is what he thinks of it, the share b is what followed there, reckoned in the same way, and so on to the end of that stretch of life.
b = 0 is the copy as he was, number for number. b = 1 is only what really came. Nothing tells him which of his moves mattered: all he did in the steps before are given their share, less the longer ago (.9 b a step).
Solved at once, like before: least squares over all his kept moments, best move after best move.
Not ours: eligibility traces (Klopf; Sutton), their least-squares form (Bradtke and Barto; Boyan; with best moves Lagoudakis and Parr), traces not cut where he did not do the best (Peng and Williams)."""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "picture"), str(HERE.parent / "growing")]
FAR, HOLD, ROUNDS = .9, 1e-3, 6


def worths(X, a, g, nxt, live, goes, k, hold=HOLD, back=0.0, cut=False):
    """X moments, a moves, g relief, nxt the moments after, live 0 where life ended there; goes True where the next one in the list is the moment after.
    cut (Watkins): the lesson goes no further back than to where he did not do what he now thinks best; there it is again what he thinks."""
    if cut:
        return cut_(X, a, g, nxt, live, goes, k, hold, back)
    m, d = X.shape
    own = [np.flatnonzero(a == q) for q in range(k)]
    Z = np.zeros((m, k * d))                                                # what is lit up at each moment: this move here, and the moves before, fading
    for q, i in enumerate(own):
        Z[i, q * d:q * d + d] = X[i]
    FF = np.eye(k * d) * hold * m
    for q, i in enumerate(own):
        FF[q * d:q * d + d, q * d:q * d + d] += X[i].T @ X[i]
    if back:
        f = FAR * back
        for t in np.flatnonzero(goes[:-1]):
            Z[t + 1] += f * Z[t]
    b, nxt = Z.T @ g, nxt * (live * np.where(goes, 1 - back, 1.0))[:, None]
    w, best = np.linalg.solve(FF, b).reshape(k, d), None
    see = nxt if back < 1 else None
    for _ in range(ROUNDS):
        new = np.argmax(see @ w.T, 1) if see is not None else np.zeros(m, int)
        if best is not None and (new == best).all():
            break
        best, M = new, FF.copy()
        for r in np.unique(best):
            j = np.flatnonzero(best == r)
            M[:, r * d:r * d + d] -= FAR * Z[j].T @ nxt[j]
        w = np.linalg.solve(M, b).reshape(k, d)
    return w


def cut_(X, a, g, nxt, live, goes, k, hold, back):
    m, d = X.shape
    F = np.zeros((m, k * d))
    for q in range(k):
        F[a == q, q * d:q * d + d] = X[a == q]
    FF, was = F.T @ F + np.eye(k * d) * hold * m, None
    w, step = np.linalg.solve(FF, F.T @ g).reshape(k, d), np.arange(m - 1)
    for _ in range(ROUNDS):
        best = np.argmax((nxt * live[:, None]) @ w.T, 1)
        on = goes.copy()
        on[step] &= np.argmax(X[1:] @ w.T, 1) == a[1:]                      # did he do there what he now thinks best?
        if was is not None and (was[0] == best).all() and (was[1] == on).all():
            break
        was, Z = (best, on), F.copy()
        for t in np.flatnonzero(on[:-1]):
            Z[t + 1] += FAR * back * Z[t]
        to, M = nxt * (live * np.where(on, 1 - back, 1.0))[:, None], FF.copy()
        for r in np.unique(best):
            j = best == r
            M[:, r * d:r * d + d] -= FAR * Z[j].T @ to[j]
        w = np.linalg.solve(M, Z.T @ g).reshape(k, d)
    return w


if __name__ == "__main__":
    import own_eyes as O
    rng = np.random.default_rng(1)
    X = np.c_[rng.standard_normal((900, 7)), np.ones(900)]
    mv, g, live = rng.integers(4, size=899), rng.standard_normal(899), (rng.random(899) > .05).astype(float)
    goes = live > 0
    goes[-1] = False
    print("b = 0 is the copy as he was:", np.allclose(worths(X[:-1], mv, g, X[1:], live, goes, 4), O.worths(X[:-1], mv, g, X[1:], live, 4), rtol=1e-9, atol=1e-12))
    # b = 1: the plain sum of what really came, by hand
    G = np.zeros(899)
    for t in range(898, -1, -1):
        G[t] = g[t] + (FAR * G[t + 1] if goes[t] else 0.0)
    live2 = live.copy()
    live2[-1] = 0
    hand = np.stack([np.linalg.solve(X[:-1][mv == q].T @ X[:-1][mv == q] + np.eye(8) * HOLD * 899, X[:-1][mv == q].T @ G[mv == q]) for q in range(4)])
    print("b = 1 is the plain sum of what really came:", np.allclose(worths(X[:-1], mv, g, X[1:], live2, goes, 4, back=1.0), hand))
    print("cut with b = 0 is the copy as he was:", np.allclose(worths(X[:-1], mv, g, X[1:], live, goes, 4, cut=True), O.worths(X[:-1], mv, g, X[1:], live, 4), rtol=1e-9, atol=1e-12))
