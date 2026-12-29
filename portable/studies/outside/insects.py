"""The recipe on real data that drifts: what a light sensor hears of flying mosquitoes while the air gets warmer and colder (design/memory_outside_v12.md). A look, no test.
Data: INSECTS (Souza, Reis, Maletzke & Batista 2020), USP DS Repository, CC BY 4.0; the two files lie in ~/streams/insects.
  python insects.py same 900       the recipe in here must live the life of rivals.py to the last bit (EYES empty)
  python insects.py ready 4        practice file: how the 33 numbers are made ready, judged by plain
  python insects.py rivals 4       practice file: how long "recent" and a stretch of nse are, and everybody once
  python insects.py run 4 | show   the race
Ways: long, all, plain, throw, recent, sam, nse; see the plan."""
import json
import sys
import time

import calm  # first: it sets the threads and the eyes
import numpy as np
import known
import rivals as R
from ask import Net, usual
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

DATA, OUT = Path.home() / "streams" / "insects", Path(__file__).resolve().parents[2] / "output" / "outside_insects"
PRACTICE, RACE = "abrupt_balanced", "incremental_reoccurring_balanced"
EXTRA, SEEDS, WAYS = 300, range(1200, 1208), ("long", "all", "plain", "throw", "recent", "sam", "nse")
READY, RECENT, CHUNK = "first", 1_000, 500                                  # set after practice, see the plan's table
START, TURN, BLOCK = 2_000, 26_568, 2_000


class Recipe:
    """The recipe as a thing of its own: says(x), then learn(x, names). In the steps and the dice of rivals.py with MIND, OWN and 300 extra lessons."""
    def __init__(self, start, relive, wide, room, way="long", borrowed=(), recent=0):
        self.net, self.relive, self.way, self.borrowed, self.recent = Net(start, (wide, 128, 10)), relive, way, set(borrowed), recent
        self.x, self.y, self.d = np.zeros((room, wide), np.float32), np.zeros(room, int), np.zeros(room, int)
        self.n, self.t, self.a, self.near, self.fits, self.before, self.inner, self.caught, self.passed = 0, 0, 0, None, np.ones(0, bool), None, [], [], []

    def says(self, x):
        return self.net.says(x)

    def old(self, m):
        if self.way == "long":
            verdict = np.append(self.fits, np.ones(max(0, self.n // R.DAY + 1 - len(self.fits)), bool))
            return self.relive.choice(np.flatnonzero(verdict[self.d[:self.n]]), m)
        return self.relive.integers(max(self.a, self.n - self.recent if self.recent else 0), self.n, m)

    def judge(self):
        """Do the whole days fit what the last 40 moments say? True if most of the old ones changed their verdict."""
        n, D = self.n, self.n // R.DAY
        here = D * R.DAY
        Q, M, A = self.net.sees(self.x[n - R.HEAR:n]), self.net.sees(self.x[:here]), self.y[n - R.HEAR:n]
        dist = ((Q ** 2).sum(1)[:, None] - 2 * Q @ M.T + (M ** 2).sum(1)).reshape(R.HEAR, D, R.DAY)
        i = dist.argmin(2)
        low = np.take_along_axis(dist, i[:, :, None], 2)[:, :, 0]
        other, close = self.y[:here].reshape(D, R.DAY)[np.arange(D), i] != A[:, None], low <= self.near
        cnt, bad = close.sum(0), (close & other).sum(0)
        usually = float(np.median(self.inner[-10:])) if self.inner else 0.
        self.fits = (cnt < 4) | (bad <= (usually + R.AGAINST * (1 - usually)) * cnt)
        self.fits[-1] |= D * R.DAY > n - R.HEAR
        if self.before is None:
            self.before = self.fits
        k = len(self.before) - 1
        changed = (self.fits[:k] != self.before[:k]).mean() > .5 if k else False
        self.passed.append((self.t, int((~self.fits).sum()), D))
        if k >= 5 and changed:
            self.before = self.fits
            self.caught.append(self.t)
            return True
        if len(self.fits) > len(self.before):
            self.before = np.append(self.before, self.fits[len(self.before):])
        return False

    def learn(self, x1, y1):
        x, a, w, extra = x1, y1, np.full(R.NEW, 1 / R.NEW), self.t in self.borrowed
        if self.n >= R.LAST:
            if self.way == "long":
                if self.near is None or self.t % 20 == 0:
                    self.near = usual(self.net.sees(self.x[self.n - R.LAST:self.n]))
                if self.t % R.EVERY == 0:
                    extra = self.judge()
            if extra and self.way == "throw":
                self.a = self.n - R.LAST
            for _ in range(EXTRA if extra else 0):
                j = self.old(R.OLD)
                self.net.learn(self.x[j], self.y[j], np.full(R.OLD, 1 / R.OLD))
            j = self.old(R.OLD)
            x, a, w = np.vstack([x1, self.x[j]]), np.append(y1, self.y[j]), np.append(np.full(R.NEW, .5 / R.NEW), np.full(R.OLD, .5 / R.OLD))
        self.net.learn(x, a, w)
        s = slice(self.n, self.n + R.NEW)
        self.x[s], self.y[s], self.d[s] = x1, y1, self.n // R.DAY
        self.n, self.t = self.n + R.NEW, self.t + 1
        if self.n % R.DAY == 0:                                             # a day is over: how often does a moment of it disagree with the one most like it on the same day?
            P, y = self.net.sees(self.x[self.n - R.DAY:self.n]), self.y[self.n - R.DAY:self.n]
            q = (P ** 2).sum(1)
            self.inner.append(float((y[(q[:, None] - 2 * P @ P.T + q + 1e9 * np.eye(R.DAY)).argmin(1)] != y).mean()))


def stream(name, ready):
    """The moments in their order, made ready with nothing but what came before (the first 1,000 are used to find middle and spread; they are not counted)."""
    d = np.loadtxt(DATA / f"{name}.csv", delimiter=",")
    X, y = d[:, :33], np.unique(d[:, 33], return_inverse=True)[1]
    if ready == "log":
        X = np.log(np.maximum(X, 0) + 1e-3)
    if ready == "anew":                                                     # once a day, from everything so far; before the first 1,000 from those
        Z, sums, squares = np.zeros_like(X), np.cumsum(X, 0), np.cumsum(X ** 2, 0)
        for a in range(0, len(X), R.DAY):
            k = max(a, 1_000)
            mid = sums[k - 1] / k
            Z[a:a + R.DAY] = (X[a:a + R.DAY] - mid) / np.sqrt(np.maximum(squares[k - 1] / k - mid ** 2, 1e-12))
    else:
        Z = (X - X[:1_000].mean(0)) / X[:1_000].std(0)
    return (np.clip(Z, -10, 10) * np.sqrt(64 * .2 / 33)).astype(np.float32), y          # about as long as the pictures of the first looks


def file(name, way, seed, tag=""):
    return OUT / name / (way + tag) / f"{seed}.npz"


def life(job):
    name, way, seed, ready, recent, chunk, tag = job
    t0, p = time.time(), file(name, way, seed, tag)
    if not p.exists():
        X, y = stream(name, ready)
        start, relive = (np.random.default_rng([seed, k, 12]) for k in (1, 2))
        signs = np.load(file(name, "long", seed, ""))["caught"].tolist() if way in ("all", "throw") else ()
        if way == "sam":
            brain = known.Sam(33, 5_000)
        elif way == "nse":
            known.SETTING.update(chunk=chunk, lessons=300)
            brain = known.Nse(start, 33, relive)
        else:
            brain = Recipe(start, relive, 33, len(X) + R.NEW, way, signs, recent if way == "recent" else 0)
        right = np.zeros(len(X), bool)
        for a in range(0, len(X) - R.NEW + 1, R.NEW):
            x1, y1 = X[a:a + R.NEW], y[a:a + R.NEW]
            right[a:a + R.NEW] = brain.says(x1) == y1
            if way == "sam":
                brain.learn(x1[0], int(y1[0])), brain.learn(x1[1], int(y1[1]))
            else:
                brain.learn(x1, y1)
        p.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(p, right=right, caught=np.array(getattr(brain, "caught", [])), passed=np.array(getattr(brain, "passed", [])))
    z = np.load(p)
    return f"{name[:6]} {way + tag:12s} {seed}  from the first moment {100 * z['right'].mean():5.2f}  after 2,000 {100 * z['right'][START:].mean():5.2f}  signs {len(z['caught'])}  {time.time() - t0:.0f} s"


def go(jobs, workers):
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(life, jobs):
            print(r, flush=True)


def clear(d, dice):
    pick = dice.integers(len(d), size=(10_000, len(d)))
    return np.percentile(d[pick].mean(1), [.5, 99.5])


def show():
    y = np.unique(np.loadtxt(DATA / f"{RACE}.csv", delimiter=",", usecols=33), return_inverse=True)[1]
    n = len(y)
    edge = np.r_[0, np.flatnonzero(np.diff(y)) + 1, n]
    row = np.repeat(np.diff(edge), np.diff(edge))
    V = {w: np.array([np.load(file(RACE, w, s))["right"] for s in (SEEDS[:1] if w == "sam" else SEEDS)]) * 100. for w in WAYS}
    last = np.r_[False, y[1:] == y[:-1]] * 100.
    most = np.array([np.bincount(y[max(0, i - 1_000):i], minlength=6).argmax() == y[i] if i else False for i in range(n)]) * 100.
    at = np.arange(n)
    for view, may in (("all moments", np.ones(n, bool)), ("without the moments in rows of 20 or more", row < 20)):
        parts = {"from the first": may, "whole": may & (at >= START), "new": may & (at >= START) & (at < TURN), "known again": may & (at >= TURN)}
        print(f"\n{view}: named right of 100, before it was learned\n{'':16s}" + "".join(f"{w:>9s}" for w in WAYS) + "  last name  most frequent")
        for k, m in parts.items():
            print(f"{k:16s}" + "".join(f"{V[w][:, m].mean():9.2f}" for w in WAYS) + f"{last[m].mean():11.2f}{most[m].mean():15.2f}")
        for w in WAYS[1:]:
            out = []
            for k in ("whole", "new", "known again"):
                m = parts[k]
                D = V["long"] - V[w]
                nets = D[:, m].mean(1)
                b = at // BLOCK
                blocks = np.array([D[:, m & (b == c)].mean() for c in np.unique(b[m]) if (m & (b == c)).sum() >= 200])
                (a1, b1), (a2, b2) = clear(nets, np.random.default_rng(0)), clear(blocks, np.random.default_rng(1))
                word = "CLEAR" if a1 > 0 and a2 > 0 else "CLEARLY WORSE" if b1 < 0 and b2 < 0 else "-"
                out.append(f"{k} {nets.mean():+6.2f} nets [{a1:+.2f}, {b1:+.2f}] stretches [{a2:+.2f}, {b2:+.2f}] {word}")
            print(f"  long minus {w:7s}" + "   ".join(out))
    P = [np.load(file(RACE, "long", s)) for s in SEEDS]
    print("\nsigns:", [len(p["caught"]) for p in P], " passed over, of 100 days, on the average:", [round(100 * float((p["passed"][:, 1] / p["passed"][:, 2]).mean()), 1) for p in P])
    print("moments of the signs, first net:", (P[0]["caught"] * 2).tolist())


if __name__ == "__main__":
    what, workers = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4
    if what == "same":
        s = workers
        old = json.loads((calm.HOME.parent / f"{calm.HOME.name}_long" / "turned" / "catch" / f"{s}.json").read_text())
        L, right = known.Lives("turned", s), []
        b = Recipe(L.start, L.relive, L.X.shape[1], int(L.ends[-1]) * R.NEW, "long")
        for t, ph, x1, y1 in L.steps():
            if t % R.LOOK == 0:
                right.append(100 * float((b.says(L.X[:500]) == L.name[ph][L.y[:500]]).mean()))
            b.learn(x1, y1)
        print("same life:", np.round(right, 2).tolist() == old["right"], "same signs:", b.caught == old["caught"], len(b.caught))
    elif what == "ready":
        go([(PRACTICE, "plain", s, k, 0, 0, "_" + k) for k in ("first", "log", "anew") for s in (1190, 1191)], workers)
    elif what == "rivals":
        go([(PRACTICE, "recent", 1190, READY, k, 0, f"_{k}") for k in (200, 1_000, 5_000)] + [(PRACTICE, "nse", 1190, READY, 0, k, f"_{k}") for k in (200, 500, 1_000)] + [(PRACTICE, w, 1190, READY, 0, 0, "") for w in ("sam", "long")], workers)
        go([(PRACTICE, w, 1190, READY, 0, 0, "") for w in ("all", "throw")], workers)
    elif what == "run":
        go([(RACE, w, s, READY, RECENT, CHUNK, "") for w in ("long",) for s in SEEDS], workers)
        go([(RACE, "sam", SEEDS[0], READY, RECENT, CHUNK, "")] + [(RACE, w, s, READY, RECENT, CHUNK, "") for w in ("nse", "all", "plain", "throw", "recent") for s in SEEDS], workers)
        print("INSECTS DONE", flush=True)
    else:
        show()
