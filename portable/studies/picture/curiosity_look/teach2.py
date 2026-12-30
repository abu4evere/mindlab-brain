"""How far could any signal come? The same next progress, counted on the odd and on the even moments: how well do the two halves agree. And where does what is left to learn sit: by move, by situation, or everywhere alike."""
import os; exec(open(os.environ["TEMP"] + "/curio/teach1.py").read().split("def rank")[0]); 
def rank(x): return np.argsort(np.argsort(x)).astype(float)
def halves(X, Y, A, R, lo, t):
    i = np.arange(lo, t); a0, a1 = np.zeros(len(i)), np.zeros(len(i))
    for q in range(K):
        j0, j1 = np.flatnonzero(A[:lo] == q), np.flatnonzero(A[:t] == q); w0, _ = fit(X[j0], Y[j0]); w1, I1 = fit(X[j1], Y[j1]); s = A[i] == q
        a0[s] = err(X[i][s], Y[i][s], w0); a1[s] = loo(X[j1], Y[j1], w1, I1)[j1 >= lo]
    g = a0 - a1; H = [np.full((8, K), np.nan) for _ in range(2)]; E1 = np.full((8, K), np.nan)
    for r in range(8):
        for q in range(K):
            s = np.flatnonzero((R[i] == r) & (A[i] == q))
            if len(s) >= 6: H[0][r, q], H[1][r, q], E1[r, q] = g[s[::2]].mean(), g[s[1::2]].mean(), a0[s].mean()
    return H, E1, g, a0
C, tot = [], defaultdict(list)
for s in map(int, sys.argv[1:]):
    for o in pickle.load(open(os.environ["TEMP"] + f"/log_{s}.pkl", "rb"))[0]:
        X, Y, A, R = table(o)
        for t in range(300, len(X) - 300, 300):
            H, E1, g, a0 = halves(X, Y, A, R, t, t + 300); u = np.isfinite(H[0])
            if u.sum() >= 8: C.append(np.corrcoef(rank(H[0][u]), rank(H[1][u]))[0, 1])
            tot[t].append((g.mean(), a0.mean()))
print("two halves of the same next progress agree:", round(np.mean(C), 2), "+-", round(np.std(C) / len(C) ** .5, 2), len(C))
for t, v in tot.items(): print(t, "progress in the next 300 steps, of the error before:", (np.mean([x[0] for x in v]) / np.mean([x[1] for x in v])).round(3))
