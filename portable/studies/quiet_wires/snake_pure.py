"""No Bob: what does taking apart (soft) do to what Snake shows? One frozen chance layer like his (16 lines), then the best straight guess of: is a wall / my body / an apple right ahead, left, right; how far is the nearest apple.
Explained share (100 = always right) on steps never used for the fit. Steps from a saved kind of life: random moves and a simple walker who turns away from what is right ahead."""
import sys

import numpy as np

import night as N
from portable.studies.quiet_wires.brain import Apart
from portable.worlds.snake import SnakeWorld

S = []
for s in range(6):
    w, d, k = SnakeWorld(life=600), np.random.default_rng(s), 0
    o = w.reset(s)
    for _ in range(4_000):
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
Y = {}
for name, col in (("wall next to him", 0), ("his body next to him", 1), ("apple in sight, straight or at his sides", 2)):
    Y[name] = np.stack([(S.reshape(-1, 8, 3)[:, r, col] >= 1) if col < 2 else S.reshape(-1, 8, 3)[:, r, col] for r in (0, 2, 6)], 1).astype(float)
cut = len(S) * 2 // 3
print("spread of the walls' numbers %.2f, of his body's %.2f, of the apples' %.2f" % tuple(S.reshape(-1, 8, 3).std(0).mean(0)))
for how in ("plain", "middle", "used soft", "half", "soft", "white"):
    a = Apart(24, how)
    if how != "plain":
        for x in S:
            a.feel(x)
    X = (S - a.felt) @ a.T.T
    parts = X.reshape(-1, 24)
    out = {n: [] for n in Y}
    for d in range(12):
        r = np.random.default_rng(d)
        Z = np.tanh(X @ r.standard_normal((24, 16)) * np.sqrt(2 / 41))
        Z = np.c_[Z, np.ones(len(Z))]
        for n, y in Y.items():
            b = np.linalg.solve(Z[:cut].T @ Z[:cut] + 1e-3 * np.eye(17), Z[:cut].T @ y[:cut])
            e = ((y[cut:] - Z[cut:] @ b) ** 2).sum(0) / ((y[cut:] - y[:cut].mean(0)) ** 2).sum(0)
            out[n].append(100 * (1 - e.mean()))
    print(f"{how:10s} together {np.sqrt(np.trace(np.cov(X.T))):.2f} |", " | ".join(f"{n} {np.mean(v):.0f}" for n, v in out.items()))
