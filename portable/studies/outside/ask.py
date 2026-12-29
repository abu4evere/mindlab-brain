"""Does what we saw in Bob hold outside of him? (design/memory_outside_v1.md) An ordinary net that sorts real pictures of digits, learns one moment after the other, and relives old moments. A look, no test.
  python ask.py run 2 12        workers, how many nets of each kind
  python ask.py show 12
The world: pictures come by, two at a time, with their right answer. After every 1,000 steps the world changes and later it comes back: home, away, home, away, home, away.
  turned   away, five of the ten digits have each other's names (the same picture, another answer); the other five keep theirs
  looks    away, every picture is a negative (dark for light), all names stay
Nobody tells the net that anything changed. Ways of reliving, always 32 old moments a step:
  none     nothing
  recent   from the last 200 moments
  all      from everything ever seen, evenly
  delete   from everything, but an old moment that the last 200 moments contradict is thrown away for ever
  ask      from everything, but an old moment that the last 200 moments contradict is passed over this time. It is kept and asked again the next time
  told     somebody tells it which old moments hold now (no fair way, only a mark for the best that passing over can be)
"Contradict": among the last 200 moments the one most like it (distance between pictures) is near enough (not farther than those 200 usually are from each other, times 1.25) and had another answer."""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from sklearn.datasets import load_digits  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "outside"
WAYS, WORLDS, PHASES, STEPS, NEW, OLD, LAST, LOOK = ("none", "recent", "all", "delete", "ask", "told"), ("turned", "looks"), 6, 1_000, 2, 32, 200, 20
file = lambda world, way, seed: OUT / world / way / f"{seed}.json"


class Net:
    """64 - 128 - 10, Adam."""
    def __init__(self, dice, n=(64, 128, 10), lr=1e-3):
        self.P = [dice.standard_normal((n[0], n[1])) * np.sqrt(2 / n[0]), np.zeros(n[1]), dice.standard_normal((n[1], n[2])) * np.sqrt(1 / n[1]), np.zeros(n[2])]
        self.M, self.V, self.t, self.lr = [np.zeros_like(p) for p in self.P], [np.zeros_like(p) for p in self.P], 0, lr

    def says(self, x):
        return (np.maximum(x @ self.P[0] + self.P[1], 0) @ self.P[2] + self.P[3]).argmax(1)

    def sees(self, x):
        """What it makes of pictures: its inner numbers."""
        return np.maximum(x @ self.P[0] + self.P[1], 0)

    def learn(self, x, y, w):
        W, b, U, c = self.P
        h = np.maximum(x @ W + b, 0)
        s = h @ U + c
        p = np.exp(s - s.max(1, keepdims=True))
        p /= p.sum(1, keepdims=True)
        p[np.arange(len(y)), y] -= 1
        p *= w[:, None]
        dh = (p @ U.T) * (h > 0)
        self.t += 1
        for i, g in enumerate((x.T @ dh, dh.sum(0), h.T @ p, p.sum(0))):
            self.M[i] += .1 * (g - self.M[i])
            self.V[i] += .001 * (g * g - self.V[i])
            self.P[i] -= self.lr * (self.M[i] / (1 - .9 ** self.t)) / (np.sqrt(self.V[i] / (1 - .999 ** self.t)) + 1e-8)


def usual(X):
    """How near the last moments usually are to their nearest among themselves, times 1.25 (as a square). Worked out anew every 20 steps."""
    q = (X ** 2).sum(1)
    return 1.25 ** 2 * np.median((q[:, None] - 2 * X @ X.T + q + 1e9 * np.eye(len(X))).min(1))


def contradicted(x, y, X, Y, near):
    """For old moments x, y: is the most alike of the last moments X, Y near enough, and did it have another answer?"""
    d = (x ** 2).sum(1)[:, None] - 2 * x @ X.T + (X ** 2).sum(1)
    i = d.argmin(1)
    return (d[np.arange(len(x)), i] <= near) & (Y[i] != y)


def live(world, way, seed):
    d = load_digits()
    dice, start, relive = (np.random.default_rng([seed, k]) for k in range(3))
    order = dice.permutation(len(d.data))
    X, y = d.data[order] / 16, d.target[order]
    test, train = slice(0, 500), slice(500, None)
    pairs = dice.permutation(10)[:5]                                        # five digits pass their names round
    turned = np.arange(10)
    turned[pairs] = np.roll(pairs, 1)
    net, T = Net(start), PHASES * STEPS * NEW
    mx, my, home, alive = np.zeros((T, 64)), np.zeros(T, int), np.zeros(T, bool), np.ones(T, bool)
    n, right, asked, near = 0, [], np.zeros((PHASES, 4)), None
    for t in range(PHASES * STEPS):
        ph = t // STEPS
        away = ph % 2 == 1
        see = (lambda q: 1 - q) if away and world == "looks" else (lambda q: q)
        name = turned if away and world == "turned" else np.arange(10)
        if t % LOOK == 0:
            ok = net.says(see(X[test])) == name[y[test]]
            changed = np.isin(y[test], pairs)
            right.append((100 * ok.mean(), 100 * ok[changed].mean(), 100 * ok[~changed].mean()))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = see(X[i]), name[y[i]]
        x, a, w = x1, y1, np.full(NEW, 1 / NEW)
        if way != "none" and n >= LAST:
            if way == "recent":
                j = relive.integers(n - LAST, n, OLD)
            else:
                j = np.zeros(0, int)
                RX, RY = mx[n - LAST:n], my[n - LAST:n]
                near = usual(RX) if near is None or t % 20 == 0 else near
                for _ in range(4):                                          # draws again when too many were passed over
                    pool = np.flatnonzero(alive[:n]) if way == "delete" else n
                    q = relive.choice(pool, 2 * OLD) if way == "delete" else relive.integers(0, n, 2 * OLD)
                    if way == "all":
                        ok = np.ones(len(q), bool)
                    elif way == "told":
                        ok = (home[q] != away) | (world == "looks") | ~np.isin(my[q], pairs)
                    else:
                        ok = ~contradicted(mx[q], my[q], RX, RY, near)
                        wrong = (home[q] == away) & (world == "turned") & np.isin(my[q], pairs)
                        asked[ph] += ((~ok & wrong).sum(), wrong.sum(), (~ok & ~wrong).sum(), (~wrong).sum())
                        if way == "delete":
                            alive[q[~ok]] = False
                    j = np.append(j, q[ok])
                    if len(j) >= OLD:
                        break
                j = j[:OLD]
            if len(j):
                x, a, w = np.vstack([x1, mx[j]]), np.append(y1, my[j]), np.append(np.full(NEW, .5 / NEW), np.full(len(j), .5 / len(j)))
        net.learn(x, a, w)
        mx[n:n + NEW], my[n:n + NEW], home[n:n + NEW] = x1, y1, not away
        n += NEW
    p = file(world, way, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dict(right=np.array(right).round(2).tolist(), asked=asked.tolist(), kept=float(alive.mean()))))


def show(n):
    pick, per = np.random.default_rng(0).integers(n, size=(10_000, n)), STEPS // LOOK
    for world in WORLDS:
        R = {w: np.array([json.loads(file(world, w, s).read_text())["right"] for s in range(n)]) for w in WAYS}
        f = lambda r, phases, a, b, c=0: np.mean([r[:, p * per + a:p * per + b, c] for p in phases], (0, 2))
        rows = {"end of the first time at home": lambda r: f(r, [0], per - 5, per), "whole time after that": lambda r: f(r, range(1, PHASES), 0, per), "  away, first 100 steps": lambda r: f(r, [1, 3, 5], 1, 6), "  away, last 100 steps": lambda r: f(r, [1, 3, 5], per - 5, per),
                "  home again, at the door": lambda r: f(r, [2, 4], 0, 1), "  home again, first 100 steps": lambda r: f(r, [2, 4], 1, 6), "  home again, last 100 steps": lambda r: f(r, [2, 4], per - 5, per)}
        print(f"\n{world}: right of 100 pictures never learned from, {n} nets" + "\n" + f"{'':34s}" + "".join(f"{w:>9s}" for w in WAYS) + "    ask minus: " + "".join(f"{w:>22s}" for w in ("recent", "all", "delete")))
        for name, g in rows.items():
            v = {w: g(R[w]) for w in WAYS}
            line = f"{name:34s}" + "".join(f"{v[w].mean():9.1f}" for w in WAYS) + "               "
            for w in ("recent", "all", "delete"):
                e = v["ask"] - v[w]
                lo, hi = np.percentile(e[pick].mean(1), [.5, 99.5])
                line += f"{f'{e.mean():+.1f} [{lo:+.1f}, {hi:+.1f}]':>22s}"
            print(line)
        for w in ("delete", "ask"):
            J = [json.loads(file(world, w, s).read_text()) for s in range(n)]
            a = np.sum([j["asked"] for j in J], 0)[1:].sum(0)
            print(f"  {w}: passed over {100 * a[0] / a[1] if a[1] else float('nan'):.0f}% of the old moments that were wrong then, {100 * a[2] / a[3]:.0f}% of those that were right; still has {100 * np.mean([j['kept'] for j in J]):.0f}% of all moments")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        t, n = time.time(), int(sys.argv[3])
        jobs = [(w, y, s) for s in range(n) for w in WORLDS for y in WAYS if not file(w, y, s).exists()]
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            list(ex.map(live, *zip(*jobs)))
        print(f"ALL DONE, {len(jobs)} nets in {time.time() - t:.0f} s")
    else:
        show(int(sys.argv[2]))
