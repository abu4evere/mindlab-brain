"""Checks of the wires that get harder.   python check_practice.py"""
import numpy as np
import practice as R

S, OUT = 4024, R.HERE.parents[1] / "output" / "wrong_rule"


def ok(name, good, more=""):
    print(f"{'ok  ' if good else 'BAD '} {name}  {more}", flush=True)


def live(L):
    a = L.go((0,), 0, R.T.GROW)
    return np.concatenate([a] + [L.go((R.T.TURNED,), 1, n) for n in (300, 200, 500)])


# the learning rule against the same rule written in numpy
L, g = R.lib(), np.random.default_rng(1).normal(size=(400, 50)) * np.random.default_rng(2).random((400, 50)) ** 4 * (np.random.default_rng(3).random((400, 50)) < np.linspace(0.02, 1, 50))
for K, even in ((0, 0), (30, 0), (30, 1)):
    p, m, v, use = (np.zeros(50) for _ in range(4))
    L.pb_hard(K, even)
    g = np.ascontiguousarray(g)
    L.pb_adam(50, 400, 1e-3, *(R.P(x) for x in (g, p, m, v, use)))
    q, a, b, u = (np.zeros(50) for _ in range(4))
    for t in range(1, 401):
        a, b = 0.9 * a + 0.1 * g[t - 1], 0.999 * b + 0.001 * g[t - 1] ** 2
        d = a / (1 - 0.9**t) / (np.sqrt(b / (1 - 0.999**t)) + 1e-8)
        f = 1 / (1 + u / K) if K else np.ones(50)
        q -= 1e-3 * d * ((np.abs(d) * f).sum() / np.abs(d).sum() if even and np.abs(d).sum() else f)
        u += np.abs(d)
    ok(f"the learning rule by hand, K={K} even={even}", np.allclose(p, q, atol=1e-12) and (not K or np.allclose(use, u)), f"practice {u.min():.1f} to {u.max():.1f}")

soft = R.bob(S)
r0 = live(soft)
old = np.load(OUT / "rest_look.npy")
ok("off: the same life as in look 12", abs(old[1, 0, 0, -3] - 100 * r0[3_000:4_000, 0].mean()) < 1e-9, f"{100 * r0[3_000:4_000, 0].mean():.4f}")
x = R.bob(S, 1e300)
r1 = live(x)
ok("on, but never hard: the same life, 4,000 steps, every number", np.array_equal(r0, r1))
print("     practice of the wires after 4,000 steps (full steps of learning)")
for name, u in R.practised(x).items():
    print(f"     {name:12s} {len(u):6d} wires   least {u.min():8.0f}   10% {np.percentile(u, 10):8.0f}   middle {np.median(u):8.0f}   90% {np.percentile(u, 90):8.0f}   most {u.max():8.0f}")
