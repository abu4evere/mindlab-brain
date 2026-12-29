"""A copy of the first parent who learns, beside his imagination, straight from what he feels what each move ADDS to what he expected (design/portable_brain/picture_v1.md). Bob himself is not changed.
What it adds, for a moment of his life: the meal it brought (as he feels it) + how good he expects the moment after to be - how good he expected this one to be.
Every 50 steps, from his own last 5,000 moments and nothing else, one straight line for each move is laid anew through these numbers, out of what he smells now, what he smelled a moment ago and the move between.
  way "alone"   he takes the move that adds most (his curiosity counts as always); his imagination is left aside
  way "with"    what a move adds is laid upon what his imagination says of it
  way "watch"   the new part only looks on
taken in as: "raw" the smells as they come, "log" their logarithm (our hand), "rank" how often in his life it smelled weaker (his own yardstick), "felt" as his own wires get them,
"usual" against how strong it usually was in his life, s / (s + its mean), "curve" a bent line of his own for each smell, "chosen" one of four bends (s to the power 1, 1/2, 1/4, 1/8), the one that foretold best in his own life"""
import ctypes as C
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for p in (str(HERE.parent / "growing"), str(HERE.parents[2])):
    if p not in sys.path:
        sys.path.insert(0, p)
import build  # noqa: E402

EVERY, ROOM, BENDS = 50, 5_000, (1, 1 / 2, 1 / 4, 1 / 8)


def engine():
    """This study's engine: the one below, plus pb_practise and pb_through (build_core.py)."""
    import repair  # noqa: F401  sets the paths and its own engine
    from portable.fast import engine as E
    from portable.studies.picture import build_core
    from portable.studies.quiet_wires import brain
    if E.LIB != build_core.LIB:
        E.LIB, E._lib = build_core.LIB, None
        brain.engine.LIB = build_core.LIB
        L, V, i = brain.lib(), C.c_void_p, C.c_int
        L.pb_through.restype, L.pb_through.argtypes = None, [V, i, i, V, V, V, V, V, V]
        L.pb_practise.restype, L.pb_practise.argtypes = None, [V, i, V]


def born(b, seed, way="own", taken="usual", hold=1e-4):
    engine()
    ag = build.born(b, seed)
    if way == "nose":
        Nose(ag)
    elif way != "own":
        Adds(ag, way, taken, hold)
    return ag


class Nose:
    """No new way of learning: all of him gets each smell measured against how strong it usually was in his life so far, 2 m s / (s + m). As strong as usual stays as it is; the stronger, the more it is squeezed."""
    def __init__(self, ag):
        self.ag, self.n, self.m, self.was, self.got, self.act_, self.learn_ = ag, 0, 0.0, None, None, ag.act, ag.learn
        ag.act, ag.learn, ag.nose = self.act, self.learn, self

    def take(self, o):
        if o is not self.was:
            s = np.array(o.senses, float)
            if self.ag.learning:                                            # in the asked question he goes by the life he has lived
                self.n += 1
                self.m = self.m + (s - self.m) / self.n
            self.was, self.got = o, o._replace(senses=2 * self.m * s / (s + self.m + 1e-9))
        return self.got

    def act(self, o):
        return self.act_(self.take(o))

    def learn(self, before, a, after):
        self.learn_(self.take(before), a, self.take(after))


class Adds:
    def __init__(self, ag, way, taken, hold):
        self.ag, self.way, self.taken, self.hold, self.n, self.R, self.last, self.now, self.mixed, self.same = ag, way, taken, hold, 0, None, None, None, None, [0, 0]
        self.act_, self.learn_, self.scores = ag.act, ag.learn, ag.scores
        ag.act, ag.learn, ag.plan_fn, ag.adds = self.act, self.learn, self.plan, self

    def act(self, o):
        self.now, self.prev = np.array(o.senses, float), self.ag.prev_action
        a = self.act_(o)
        self.last = self.now
        return a

    def learn(self, before, a, after):
        ag, i = self.ag, self.n
        p = ag._pending
        s, n, n2 = np.array(before.senses, float), np.array(before.needs, float), np.array(after.needs, float)
        if i == 0:
            self.S, self.D, self.H = np.zeros((2 * ROOM, len(s))), np.zeros((2 * ROOM, len(n))), np.zeros((2 * ROOM, len(ag.h)))
            self.P, self.A, self.G = np.zeros(2 * ROOM, np.int64), np.zeros(2 * ROOM, np.int64), np.zeros(2 * ROOM)
        if i == 2 * ROOM:                                                   # the older half is let go
            for x in (self.S, self.D, self.H, self.P, self.A, self.G):
                x[:ROOM] = x[ROOM:].copy()
            i = self.n = ROOM
        self.S[i], self.D[i], self.H[i], self.P[i], self.A[i], self.G[i] = s, p["dneeds"], p["h_prev"], p["prev"], a, ag.cfg.reward_scale * float(np.square(n).sum() - np.square(n2).sum())
        self.n += 1
        self.learn_(before, a, after)
        if self.n % EVERY == 0:
            self.lay()

    def see(self, S, B, P):
        """What the straight lines get: the smells of now, of a moment ago, the move between."""
        k = self.k
        if self.taken == "rank":
            f = lambda X: np.stack([np.searchsorted(self.known[:, j], X[:, j], "right") / len(self.known) for j in range(X.shape[1])], 1)
        elif self.taken == "log":
            f = lambda X: np.log(np.maximum(X, 0) + 1e-3)
        elif self.taken == "felt":
            w = self.ag.ways[self.ag._attached_id]
            f = lambda X: np.clip((X - w.felt) @ w.T.T, -4, 4)
        elif self.taken == "usual":
            m = self.known.mean(0) + 1e-9
            f = lambda X: X / (X + m)
        elif self.taken == "curve":
            q = self.known[[int(x * (len(self.known) - 1)) for x in (.25, .5, .75, .9)]]
            f = lambda X: np.hstack([X] + [np.maximum(0, X - y) for y in q])
        elif self.taken == "chosen":
            f = lambda X: np.maximum(X, 0) ** self.bend
        else:
            f = lambda X: X
        return np.hstack([f(S), f(B), np.vstack([np.eye(k), np.zeros(k)])[P], np.ones((len(S), 1))])

    def lay(self):
        ag, lo = self.ag, max(0, self.n - ROOM)
        self.k, m = ag._bundles[ag._attached_id].n_actions, self.n - lo
        S, D, P, A = (np.ascontiguousarray(x[lo:self.n]) for x in (self.S, self.D, self.P, self.A))
        Z, v, h = np.zeros((m, self.H.shape[1])), np.zeros(m), self.H[lo].copy()
        q = lambda x: x.ctypes.data
        ag._L.pb_through(ag._c, ag._cbody[ag._attached_id], m, q(S), q(D), q(P), q(h), q(Z), q(v))
        B = np.vstack([self.S[lo - 1] if lo else np.zeros(S.shape[1]), S[:-1]])
        self.known = np.sort(S, 0)
        y = self.G[lo:self.n - 1] + ag.cfg.gamma * v[1:] - v[:-1]
        if self.mixed is not None:                                          # the control: the gain of another moment of his life
            y = y[self.mixed.permutation(len(y))]
        if self.taken == "chosen":                                          # which curve foretells best what moves added, in stretches of his life kept aside?
            part, errs = (np.arange(m - 1) // 50) % 5, []
            for self.bend in BENDS if m > 250 else ():                       # younger than five stretches: the smells as they come
                X, e = self.see(S, B, P)[:-1], 0.0
                for q in range(5):
                    R = self.lines(X[part != q], y[part != q], A[:-1][part != q])
                    e += np.square(((X[part == q][:, :-1] - self.mid) / self.wide * R[A[:-1][part == q], :-1]).sum(1) + R[A[:-1][part == q], -1] - y[part == q]).sum() if (part == q).any() else 0
                errs.append(e)
            self.bend = BENDS[int(np.argmin(errs))] if errs else 1
        self.R = self.lines(self.see(S, B, P)[:-1], y, A[:-1])

    def lines(self, X, y, A):
        X = X.copy()
        self.mid, self.wide = X[:, :-1].mean(0), X[:, :-1].std(0) + 1e-6
        X[:, :-1] = (X[:, :-1] - self.mid) / self.wide
        hold, R = np.diag(np.r_[np.full(X.shape[1] - 1, self.hold * len(X)), 1.0]), np.zeros((self.k, X.shape[1]))
        for a in range(self.k):
            x = X[A == a]
            R[a] = np.linalg.solve(x.T @ x + hold, x.T @ y[A == a])
        return R

    def gain(self):
        if self.R is None:
            return 0.0
        x = self.see(self.now[None], (self.last if self.last is not None else np.zeros(len(self.now)))[None], np.array([-1 if self.prev is None else self.prev]))[0]
        x[:-1] = (x[:-1] - self.mid) / self.wide
        return self.R @ x

    def plan(self, z, k, emb, model, value, needs, pull, cfg, rng):
        bonus, g = [pull(a) for a in range(k)], 0.0 if self.way == "watch" else self.gain()
        best = np.array(bonus) + g if self.way == "alone" and self.R is not None else self.scores(z, needs, bonus) + g
        if self.way == "alone" and self.R is not None and self.ag.learning and self.n % 10 == 0:     # only counted: would his imagination take the same move?
            self.same = [self.same[0] + 1, self.same[1] + int(np.argmax(self.scores(z, needs, bonus)) == np.argmax(best))]
        ties = np.flatnonzero(best == best.max())
        return int(ties[0] if len(ties) == 1 else ties[int(rng.integers(len(ties)))]), 0
