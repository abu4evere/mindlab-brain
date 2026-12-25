"""Only to set the scales (Bobs 4000-4005): how far his pictures are from each other, how loud the fly's cells are, how hard and how one-sided the wires get.   python first_look.py"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import context as X


def one(seed):
    L = X.bob(seed, 1e300)
    z, act = [], L.ag.act

    def look(o):
        a = act(o)
        z.append((L.ag._pending["z"].copy(), o.senses[2::4].max(), o.senses[3::4].max()))
        return a
    L.ag.act = look
    L.go((0,), 0, 3_000)
    w0 = {p: L.felt(p) for p in X.PARTS}
    L.go((1,), 1, 300)
    w1 = {p: L.felt(p) for p in X.PARTS}
    L.go((1,), 1, 2_700)
    w2 = {p: L.felt(p) for p in X.PARTS}
    Z = np.array([x[0] for x in z])
    A, B, B1 = Z[2_000:3_000], Z[5_000:6_000], Z[3_000:3_300]
    d = lambda a, b: np.sqrt(np.maximum(0, (a**2).sum(1)[:, None] + (b**2).sum(1) - 2 * a @ b.T))
    W, _, k = X.old_cells("fly", 200, seed)
    g = A @ W
    g = np.maximum(g - np.sort(g, 1)[:, -k][:, None], 0)
    near = np.array([x[1] == 1 or x[2] == 1 for x in z])            # food one step away
    out = [f"\nBob {seed}   picture size {np.linalg.norm(A, axis=1).mean():.2f}   a speaking cell {g[g > 0].mean():.2f}, all together {g.sum(1).mean():.1f}"]
    for name, x, y in (("home to other home pictures", A, A), ("new house (first 300 steps) to home", B1, A), ("new house (last 1,000) to home", B, A), ("new house to new house", B, B)):
        D = d(x, y)
        out.append(f"   {name:38s} typical {np.median(D):.2f}   nearest 1% {np.percentile(D, 1):.2f}   nearest one {np.median(np.sort(D, 1)[:, 1]):.2f}")
    n = near[2_000:3_000], near[5_000:6_000]
    D = d(B[n[1]], A[n[0]])
    out.append(f"   food next to him: new house to home     typical {np.median(D):.2f}   nearest one {np.median(D.min(1)):.2f}; home to home typical {np.median(d(A[n[0]], A[n[0]])):.2f}")
    for p in X.PARTS:
        q = lambda v: " ".join(f"{np.percentile(v, t):7.0f}" for t in (10, 50, 90))
        r = lambda w: f"{100 * (w[1].__abs__() > 0.5)[w[0] > 0].mean():3.0f}% {100 * (np.abs(w[1]) > 0.7)[w[0] > 0].mean():3.0f}%"
        out.append(f"   {p:12s} hard at 3,000 steps (10, 50, 90%) {q(w0[p][0])}   one-sided > 0.5 and > 0.7: at home {r(w0[p])}, 300 after moving {r(w1[p])}, 3,000 after {r(w2[p])}")
    return "\n".join(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        print(*ex.map(one, range(4000, 4006)), sep="\n")
