"""Checks of the two rules.   python check_context.py"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import context as X

S, OUT = 4024, X.HERE.parents[1] / "output" / "wrong_rule"


def live(L):
    a = L.go((0,), 0, X.T.GROW)
    return np.concatenate([a] + [L.go((X.T.TURNED,), 1, n) for n in (300, 200, 500)]), L.test_in(0), L.test_in(1)


def by_hand(_):
    out, L = [], X.lib()
    g = np.ascontiguousarray(np.random.default_rng(1).normal(size=(3000, 50)) * (np.random.default_rng(3).random((3000, 50)) < np.linspace(0.05, 1, 50)) + np.where(np.arange(3000)[:, None] % 1500 > 900, 0.8, 0) * (np.arange(50) % 2))
    for K, soften, use in ((0, 0, 1), (300, 0, 1), (300, 1, 1), (300, 1, 0)):
        p, m, v, h, s = (np.zeros(50) for _ in range(5))
        L.pb_rule(K, soften, use, 100, 0.5)
        L.pb_adam(50, 3000, 1e-3, *(X.P(x) for x in (g, p, m, v, h, s)))
        q, a, b, u, w = (np.zeros(50) for _ in range(5))
        top = u.copy()
        for t in range(1, 3001):
            a, b = 0.9 * a + 0.1 * g[t - 1], 0.999 * b + 0.001 * g[t - 1] ** 2
            d = a / (1 - 0.9**t) / (np.sqrt(b / (1 - 0.999**t)) + 1e-8)
            if K:
                w = w + (d - np.abs(d) * w) / 100
                q -= 1e-3 * d / (1 + u / K * use)
                bad = (np.abs(w) > 0.5) & bool(soften)
                u = np.where(bad, u - u * np.abs(d) / 100, u + np.abs(d) * (1 - np.abs(w)))
                top = np.maximum(top, u)
            else:
                q -= 1e-3 * d
        out.append((f"the learning rule by hand, K={K} soften={soften} use={use}", np.allclose(p, q, atol=1e-11) and (not K or np.allclose(h, u) and np.allclose(s, w)), f"hard {u.min():.0f} to {u.max():.0f}, one-sided {np.abs(w).min():.2f} to {np.abs(w).max():.2f}, most softened {np.min(u / np.maximum(top, 1e-9)):.2f} of its top"))
    return out


def lives(which):
    return live(X.bob(S, **[dict(), dict(K=1e300), dict(K=1e300, spare=True), dict(K=1e300, soften=True), dict(K=1e-9, spare=True, apply=False, big=1e300)][which]))


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        hand, r = ex.submit(by_hand, 0), list(ex.map(lives, range(5)))
        res = hand.result()
    same = lambda a, b: all(np.array_equal(x, y) for x, y in zip(a, b))
    old = np.load(OUT / "rest_look.npy")
    mine = 100 * r[0][0][3_000:4_000, 0].mean()
    res.append(("off: the same life as in look 12", abs(old[1, 0, 0, -3] - mine) < 1e-9, f"{mine:.4f}"))
    for i, t in ((1, "hardness on, but never hard"), (2, "with spare cells that never wake"), (3, "softening on, but never hard"), (4, "spare cells and hardness only counted, nothing is ever big enough")):
        res.append((t + ": the same life and exams, every number", same(r[0], r[i]), ""))
    for name, good, more in res:
        print(f"{'ok  ' if good else 'BAD '} {name}  {more}")
    sys.exit(not all(x[1] for x in res))
