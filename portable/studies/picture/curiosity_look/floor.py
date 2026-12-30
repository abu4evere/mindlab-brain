"""Is there anything left in the land for his curiosity? Lines through ONE life against lines through ALL lives of the land (about 10 times as many moments), on moments nobody lived; also with squares of the senses, to see whether more could be known at all."""
import os, sys, pickle, numpy as np
K = 4
def look(S, P): return np.c_[S, np.vstack([np.zeros(S.shape[1]), S[:-1]]), np.vstack([np.eye(K), np.zeros(K)])[P], np.ones(len(S))]
def bent(X):
    Q = X[:, :28]; i, j = np.triu_indices(28); return np.hstack([X, Q[:, i] * Q[:, j]])
def score(XY, U, Y, a, f, hold):
    F = np.zeros_like(Y)
    for q in range(K):
        x, y = np.vstack([f(X[A == q]) for X, A, _ in XY]), np.vstack([T[A == q] for _, A, T in XY])
        F[a == q] = f(U[a == q]) @ np.linalg.solve(x.T @ x + np.eye(x.shape[1]) * hold * len(x), x.T @ y)
    return 100 * np.square(F - Y).mean(0).sum() / Y.var(0).sum()
for s in range(77, 82):
    lives, un = pickle.load(open(os.environ["TEMP"] + f"/log_{s}.pkl", "rb"))
    XY = [(look(o["S"], o["P"])[:-1], o["A"][:-1], np.c_[o["S"][1:], o["N"][1:] - o["N"][:-1]]) for o in lives]
    U, Y, a = np.vstack([look(m[0], m[2]) for m in un]), np.vstack([m[4] for m in un]), np.concatenate([m[3] for m in un])
    one = np.mean([score([z], U, Y, a, lambda x: x, 1e-2) for z in XY]); print(s, "one life", round(one, 1), "| all", len(XY), "lives", round(score(XY, U, Y, a, lambda x: x, 1e-2), 1), "| bent lines: one life", round(np.mean([score([z], U, Y, a, bent, 1e-2) for z in XY[:3]]), 1), "all lives", round(score(XY, U, Y, a, bent, 1e-3), 1), flush=True)
