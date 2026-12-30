"""The copy of adds.py made fit for lives that end and for more than one body (design/portable_brain/worlds_v1.md). The way of learning is the same; in the growing land he lives exactly the life of adds.py (same.py land).
New is only what those lands never asked for:
  a life that ends by death     the moment after is worth nothing any more (his own imagination and his scorer reckon with death in the same way)
  a life that is broken off     (the world's clock ran out) its last moment is left out: nobody knows what would have come
  another body                  it gets moments and lines of its own, as every body of his has its own know-how; at home again he goes on where he was"""
import numpy as np

import adds as A

KEEP = ("S", "B", "D", "H", "P", "A", "G", "E", "F", "n", "R", "mid", "wide", "known", "last", "k")


def born(b, seed, way="own", taken="usual", hold=1e-4):
    A.engine()
    ag = A.build.born(b, seed)
    if way != "own":
        Everywhere(ag, way, taken, hold)
    return ag


class Everywhere(A.Adds):
    def __init__(self, ag, way, taken, hold):
        super().__init__(ag, way, taken, hold)
        self.bodies, self.at, self.attach_, self.fresh, self.held, self.weight = {}, None, ag.attach, True, None, 1.0
        ag.attach = self.attach

    def attach(self, body):
        i = self.attach_(body)
        if i != self.at:
            if self.at is not None:
                self.bodies[self.at] = {q: getattr(self, q, None) for q in KEEP}
            for q, x in (self.bodies.get(i) or dict.fromkeys(KEEP) | {"n": 0}).items():
                setattr(self, q, x)
            self.at, self.fresh, self.last = i, True, None
        return i

    def act(self, o):
        self.held = self.last
        return super().act(o)

    def learn(self, before, a, after):
        ag, i, p, R = self.ag, self.n, self.ag._pending, A.ROOM
        s, n, n2 = np.array(before.senses, float), np.array(before.needs, float), np.array(after.needs, float)
        if i == 0:
            self.S, self.B, self.D, self.H = (np.zeros((2 * R, len(x))) for x in (s, s, n, ag.h))
            self.P, self.A, self.G, self.E, self.F = np.zeros(2 * R, np.int64), np.zeros(2 * R, np.int64), np.zeros(2 * R), np.zeros(2 * R, np.int64), np.zeros(2 * R, bool)
        if i == 2 * R:                                                      # the older half is let go
            for x in (self.S, self.B, self.D, self.H, self.P, self.A, self.G, self.E, self.F):
                x[:R] = x[R:].copy()
            i = self.n = R
        self.S[i], self.B[i], self.D[i], self.H[i], self.P[i], self.A[i], self.G[i] = s, 0 if self.held is None else self.held, p["dneeds"], p["h_prev"], p["prev"], a, ag.cfg.reward_scale * float(np.square(n).sum() - np.square(n2).sum())
        self.E[i], self.F[i], self.fresh = (1 if float(n2.max()) >= 1 - 1e-9 else 2) if after.done else 0, self.fresh, False
        self.n += 1
        self.learn_(before, a, after)
        if self.n % A.EVERY == 0:
            self.lay()

    def worth(self, lo):
        """How good he expects each of his kept moments to be, seen once more with his present eyes; every stretch in this body starts from the inner state he had."""
        ag, m = self.ag, self.n - lo
        S, D, P = (np.ascontiguousarray(x[lo:self.n]) for x in (self.S, self.D, self.P))
        Z, v, q = np.zeros((m, self.H.shape[1])), np.zeros(m), lambda x: x.ctypes.data
        cuts = [0] + [int(j) for j in np.flatnonzero(self.F[lo:self.n]) if j] + [m]
        for a, b in zip(cuts, cuts[1:]):
            h, z, w = self.H[lo + a].copy(), np.zeros((b - a, Z.shape[1])), np.zeros(b - a)
            s, d, p = S[a:b].copy(), D[a:b].copy(), P[a:b].copy()
            ag._L.pb_through(ag._c, ag._cbody[ag._attached_id], b - a, q(s), q(d), q(p), q(h), q(z), q(w))
            Z[a:b], v[a:b] = z, w
        return Z, v

    def lay(self):
        ag, lo = self.ag, max(0, self.n - A.ROOM)
        self.k, m = ag._bundles[ag._attached_id].n_actions, self.n - lo
        v, E, F = self.worth(lo)[1], self.E[lo:self.n], self.F[lo:self.n]
        self.known = np.sort(self.S[lo:self.n], 0)
        y, use = self.G[lo:self.n] - v, E == 1
        on = np.flatnonzero((E[:-1] == 0) & ~F[1:])                          # the life went on, in this body
        y[on], use[on] = self.G[lo:self.n][on] + ag.cfg.gamma * v[on + 1] - v[on], True
        X, y = self.see(self.S[lo:self.n], self.B[lo:self.n], self.P[lo:self.n])[use], y[use]
        if self.mixed is not None:                                          # the control: the gain of another moment of his life
            y = y[self.mixed.permutation(len(y))]
        self.R = self.lines(X, y, self.A[lo:self.n][use])

    def gain(self):
        if self.prev is not None and not 0 <= self.prev < self.ag._bundles[self.ag._attached_id].n_actions:
            self.prev = None                                                # a move that this body does not have
        return self.weight * super().gain()
