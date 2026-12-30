"""Practice, in lives already lived: does learning progress measured by lines tell where the NEXT 300 steps will teach something? Against: his own pulls of today, how rarely he tried it (newness), and dice."""
import sys, os, pickle, numpy as np
from collections import defaultdict
K, HOLD = 4, 1e-2
def table(o):
    S, P, A, N = o["S"], o["P"], o["A"], o["N"]; m = S.mean(0) + 1e-9; n = len(S)
    X = np.c_[S, np.vstack([np.zeros(S.shape[1]), S[:-1]]), np.vstack([np.eye(K), np.zeros(K)])[P], np.ones(n)][:-1]
    Y = np.c_[S[1:], N[1:] - N[:-1]]; ok = np.abs(N[1:] - N[:-1]).max(1) < 9
    return X, Y, A[:-1], o["Reg"][:-1]
def fit(X, Y):
    M = X.T @ X + np.eye(X.shape[1]) * HOLD * max(len(X), 1); I = np.linalg.inv(M); return I @ X.T @ Y, I
def err(X, Y, W): return np.square(X @ W - Y).sum(1)
def loo(X, Y, W, I): h = np.einsum("ij,jk,ik->i", X, I, X); return np.square((X @ W - Y) / np.maximum(1 - h, .05)[:, None]).sum(1)
def progress(X, Y, A, R, lo, t):
    """For each situation and move: how much better lines through his first t moments foretell his moments lo..t (each left out) than lines through his first lo moments; and the same for lines that do not know the move."""
    out = np.full((8, K), np.nan); cnt = np.zeros((8, K)); wb0, _ = fit(X[:lo], Y[:lo]); wb1, Ib = fit(X[:t], Y[:t]); i = np.arange(lo, t)
    b0, b1 = err(X[i], Y[i], wb0), loo(X[:t], Y[:t], wb1, Ib)[lo:]; a0, a1 = np.zeros(len(i)), np.zeros(len(i))
    for q in range(K):
        j0, j1 = np.flatnonzero(A[:lo] == q), np.flatnonzero(A[:t] == q); w0, _ = fit(X[j0], Y[j0]); w1, I1 = fit(X[j1], Y[j1]); s = A[i] == q
        a0[s] = err(X[i][s], Y[i][s], w0); a1[s] = loo(X[j1], Y[j1], w1, I1)[j1 >= lo]
    gain, share = a0 - a1, (b1 - a1) - (b0 - a0)
    for r in range(8):
        for q in range(K):
            s = (R[i] == r) & (A[i] == q); cnt[r, q] = s.sum()
            if s.sum() >= 3: out[r, q] = max(0, min(gain[s].mean(), share[s].mean())) if CAP else gain[s].mean()
    return out, cnt
def rank(x): return np.argsort(np.argsort(x)).astype(float)
res = defaultdict(list)
for CAP in (False, True):
  for s in map(int, sys.argv[1:]):
    lives, unseen = pickle.load(open(os.environ["TEMP"] + f"/log_{s}.pkl", "rb"))
    for o in lives:
        X, Y, A, R = table(o)
        for t in range(600, len(X) - 300, 300):
            now, c = progress(X, Y, A, R, t - 300, t); nxt, c2 = progress(X, Y, A, R, t, t + 300)
            seen = np.array([[((R[:t] == r) & (A[:t] == q)).sum() for q in range(K)] for r in range(8)]); his = o["T"][t]
            u = np.isfinite(now) & np.isfinite(nxt)
            if u.sum() < 8: continue
            for name, sig in (("lines' progress", now), ("his pulls today", his), ("newness 1/(1+tries)", 1 / (1 + seen))):
                a, b = rank(sig[u] + 1e-12 * np.random.default_rng(t).random(u.sum())), rank(nxt[u]); res[CAP, name].append(np.corrcoef(a, b)[0, 1])
for k, v in res.items(): print("only what the move adds" if k[0] else "all progress            ", f"{k[1]:22s} goes with the next 300 steps' progress: {np.mean(v):+.2f} +- {np.std(v) / len(v) ** .5:.2f} ({len(v)})")
