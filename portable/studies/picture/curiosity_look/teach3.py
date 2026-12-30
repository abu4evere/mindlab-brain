"""Which sign, known at step t, goes with what the next 300 steps teach (lines), kind of moment by kind of moment."""
import os; exec(open(os.environ["TEMP"] + "/curio/teach2.py").read().split("C, tot =")[0])
res = defaultdict(list)
for s in map(int, sys.argv[1:]):
    for o in pickle.load(open(os.environ["TEMP"] + f"/log_{s}.pkl", "rb"))[0]:
        X, Y, A, R = table(o)
        for t in range(600, len(X) - 300, 300):
            H, _, _, _ = halves(X, Y, A, R, t, t + 300); nxt = (H[0] + H[1]) / 2
            hb, _, _, _ = halves(X, Y, A, R, t - 300, t); now = (hb[0] + hb[1]) / 2
            wrong, far_, seen, turn = (np.full((8, K), np.nan) for _ in range(4)); wb, Ib = fit(X[:t], Y[:t]); eb = loo(X[:t], Y[:t], wb, Ib)
            blind = np.full((8, K), np.nan)
            for q in range(K):
                j = np.flatnonzero(A[:t] == q); w, I = fit(X[j], Y[j]); e, h = loo(X[j], Y[j], w, I), np.einsum("ij,jk,ik->i", X[j], I, X[j])
                for r in range(8):
                    k = (R[j] == r) & (j >= t - 300)
                    if k.sum() >= 3: wrong[r, q], far_[r, q], blind[r, q] = e[k].mean(), h[k].mean(), eb[j[k]].mean() - e[k].mean()
                    seen[r, q] = 1 / (1 + (R[j] == r).sum())
            sig = {"progress so far (lines)": now, "how wrong he still is": wrong, "how unlike his tries it is": far_, "wrong x unlike": wrong * far_, "how rarely tried": seen, "his pulls today": o["T"][t], "what the move adds": blind}
            u = np.isfinite(nxt) & np.all([np.isfinite(v) for v in sig.values()], 0)
            if u.sum() < 8: continue
            d = np.random.default_rng(t)
            for n, v in sig.items(): res[n].append(np.corrcoef(rank(v[u] + 1e-12 * d.random(u.sum())), rank(nxt[u]))[0, 1])
for n, v in res.items(): print(f"{n:28s}{np.mean(v):+.2f} +- {np.std(v) / len(v) ** .5:.2f}  ({len(v)})")
