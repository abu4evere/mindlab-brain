"""Sums with a walker of ours before any Bob: only the lines (his raw senses of now and a moment ago, and the move between), no inner state, no curiosity; one move in ten by dice. Does a lesson that reaches back help AT ALL in the scenes of the half call, and in the holes? Seeds 0, 1, ..: never a Bob.
  python sums.py call|holes b seed [steps]"""
import json
import sys

import back as K
import numpy as np

sys.path[:0] = [str(K.HERE.parent / "voice"), str(K.HERE.parent / "ahead")]
import scene2 as S  # noqa: E402


class Lines:
    def __init__(self, k, b, seed, room=5_000):
        self.k, self.b, self.d, self.R, self.room = k, b, np.random.default_rng([seed, 95]), None, room
        self.S, self.B, self.P, self.A, self.G, self.L, self.O = [], [], [], [], [], [], []
        self.last, self.prev = None, -1

    def see(self, s, b, p):
        f = lambda X: np.stack([np.searchsorted(self.known[:, j], X[:, j], "right") / len(self.known) for j in range(X.shape[1])], 1)
        return np.hstack([f(s), f(b), np.vstack([np.eye(self.k), np.zeros(self.k)])[p]])

    def act(self, s, dice=.1, keep=True):
        s, b = np.array(s, float), np.zeros(len(s)) if self.last is None else self.last
        if self.R is None or self.d.random() < dice:
            a = int(self.d.integers(self.k))
        else:
            v = self.R @ np.r_[(self.see(s[None], b[None], np.array([self.prev]))[0] - self.mid) / self.wide, 1.0]
            a = int(np.argmax(v + 1e-9 * self.d.random(self.k)))
        if keep:
            self.S.append(s), self.B.append(b), self.P.append(self.prev), self.A.append(a)
        self.last, self.prev = s, a
        return a

    def felt(self, g, live):
        self.G.append(g), self.L.append(live)
        if len(self.G) % 50 == 0:
            lo = max(0, len(self.G) - self.room)
            s, b, p, a, g, l = (np.array(q[lo:]) for q in (self.S, self.B, self.P, self.A, self.G, self.L))
            self.known = np.sort(s, 0)
            X = self.see(s, b, p)
            self.mid, self.wide = X.mean(0), X.std(0) + 1e-6
            X = np.c_[(X - self.mid) / self.wide, np.ones(len(X))]
            goes, hold = (l > 0), K.HOLD
            goes[-1] = False
            nxt = X[np.minimum(np.arange(len(X)) + 1, len(X) - 1)]
            use = np.ones(len(X), bool)
            use[-1] = l[-1] == 0                                            # the last moment: nobody knows yet what comes
            if not use[-1]:
                X, a, g, nxt, l, goes = X[:-1], a[:-1], g[:-1], nxt[:-1], l[:-1], np.r_[goes[:-2], False]
            while True:
                self.R = K.worths(X, a, g, nxt, l.astype(float), goes, self.k, hold, self.b)
                if hold > 10 or np.abs(X @ self.R.T).max() <= np.abs(g).max() / (1 - K.FAR) + 1e-9:
                    break
                hold *= 10


def life(w, b, land, steps, back):
    k, o, h = 0, None, None
    o = b.reset(0)
    for t in range(steps):
        h = b.hunger
        a = w.act(o.senses)
        o = b.step(a)
        w.felt(10 * (h ** 2 - b.hunger ** 2), 0 if b.ended else 1)
        if b.ended:
            k += 1
            o = b.reset(k)
            w.last, w.prev = None, -1
    return k


def call(back, seed, steps, long):
    S.LONG["call"] = long
    land = S.Scene(seed, "call", "now")
    w, b = Lines(4, back, seed), land.bodies[0]
    k = life(w, b, land, steps, back)
    s = np.array(land.scenes[:-1])
    s = s[s[:, 0] >= steps - 2_000]
    c, r = s[s[:, 4] == 1], s[s[:, 4] == 0]
    called = land.told[1][-len(c) - 1:]
    return [100 * c[:, 2].mean(), 100 * r[:, 2].mean(), 100 * np.mean([q is not None and q <= 2 for q in called]), k]


def holes(back, seed, steps, way, cold, fed):
    from portable.worlds.holes import Holed
    from portable.worlds.seeds import Laws
    land = Holed(seed, way, .10 * cold, .7 * fed, laws=Laws(ripen=1_600))
    w, b = Lines(3, back, seed), land.bodies[0]
    n = [0, 0]
    k, o = 0, b.reset(0)
    for t in range(steps):
        h, side = b.hunger, b.beside()
        a = w.act(o.senses)
        o = b.step(a)
        w.felt(10 * (h ** 2 - b.hunger ** 2), 0 if b.ended else 1)
        if side >= 0 and t >= steps - 2_000 and .1 <= h <= .6:
            n[0] += 1
            n[1] += b.into
        if b.ended:
            k += 1
            o = b.reset(k)
            w.last, w.prev = None, -1
    return [n[0], n[1], k]


def one(q):
    what, back, seed, steps, *more = q
    return q, (call if what == "call" else holes)(back, seed, steps, *more)


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    what, workers, seeds = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    BACKS = (0.0, .5, .9, 1.0)
    if what == "call":
        jobs = [("call", b, s, 10_000, n) for n in (9, 12) for b in BACKS for s in range(seeds)]
    else:
        jobs = [("holes", b, s, 8_000, way, *kind) for way in (5, 20) for b in BACKS for kind in ((1, 1), (1, 0), (0, 0)) for s in range(seeds)]
    with ProcessPoolExecutor(workers) as ex:
        R = dict(ex.map(one, jobs))
    if what == "call":
        for n in (9, 12):
            for b in BACKS:
                x = np.array([R["call", b, s, 10_000, n] for s in range(seeds)])
                print(f"scene of {n} steps, b {b}: of 100 closed scenes eats {x[:, 0].mean():.0f}, ripe {x[:, 1].mean():.0f}; called within two steps {x[:, 2].mean():.0f} (dice 44); starved {x[:, 3].mean():.0f}", [round(v) for v in x[:, 2]], flush=True)
    else:
        for way in (5, 20):
            for b in BACKS:
                v = [np.array([R["holes", b, s, 8_000, way, *kind] for s in range(seeds)]) for kind in ((1, 1), (1, 0), (0, 0))]
                print(f"meal after {way}, b {b}: goes in, of 100 moments beside a hole: cold and meal / cold and empty / harmless and empty " + " / ".join(f"{100 * x[:, 1].sum() / x[:, 0].sum():.0f}" for x in v) + "   starved " + " / ".join(f"{x[:, 2].mean():.0f}" for x in v), flush=True)
