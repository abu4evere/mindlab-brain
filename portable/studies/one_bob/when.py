"""Look 66 (design/portable_brain/one_bob_looks_v1.md), the creator's rule of 27 Dec 2026: "By noticing whether listening still helps him understand what happens next ... he shouldn't forget its previous usefulness. He should learn when it matters, not just whether it matters."
  python when.py sum 24                             the rule without lives, one process
  python when.py run 6 4120 4168 when "when soft"   parts=worm,stay,snake,eyes to choose
  python when.py show 4120 4168
As "told" in one.py (half of the volume plain, half by what told about his hunger), but he keeps several ways of listening for a body. Nobody tells him that a life ended or that the world changed: he notices it.
  - Every way foresees how his hunger changes at the next step. Every 50 steps their misses are counted, a miss against how sure things are with that move; what is long ago fades (half in 500 steps).
  - The way that foresees best is the one he is in; only this one goes on learning.
  - Beside them runs a young one that only knows the last while (half in 700 steps). When it foresees clearly better than every kept way, he is somewhere new: it is kept as a new way (at most 12; the least used one goes).
  - Volume: every way counts as much as it foresees well now.
  when        that
  when soft   half of it goes by the ways as above, half by all he ever lived
What is ours: that own hunger decides, the halves, and these numbers (50, 500, 700, 12, a lead of 5, at most 6 behind)."""
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import one
from one import N
from portable.studies.quiet_wires import brain


class Way:
    def __init__(self, n, na):
        self.k, self.x, self.u, self.xx, self.xu, self.used = np.zeros(na), np.zeros((na, n)), np.zeros(na), np.zeros((na, n, n)), np.zeros((na, n)), 0

    def copy(self):
        w = Way.__new__(Way)
        w.k, w.x, w.u, w.xx, w.xu, w.used = self.k.copy(), self.x.copy(), self.u.copy(), self.xx.copy(), self.xu.copy(), self.used
        return w

    def live(self, X, A, U):
        for x, a, u in zip(X, A, U):
            self.k[a] += 1
            d, e = x - self.x[a], u - self.u[a]
            self.x[a] += d / self.k[a]
            self.u[a] += e / self.k[a]
            self.xx[a] += np.outer(d, x - self.x[a])
            self.xu[a] += d * (u - self.u[a])
        self.used += len(A)

    def fade(self, f):
        for q in (self.k, self.xx, self.xu):
            q *= f

    def slopes(self, W, ridge):
        n = W.shape[0]
        self.b = np.linalg.solve(W.T @ self.xx @ W + ridge * np.eye(n), (self.xu @ W)[..., None])[..., 0]
        return self

    def misses(self, X, A, U, W):
        return (U - self.u[A] - (((X - self.x[A]) @ W) * self.b[A]).sum(1)) ** 2


class When(one.Told):
    def __init__(self, n, n_actions, soft=False, fade=500, young=700, most=12, lead=5.0, cap=6.0, **k):
        super().__init__(n, n_actions, "told", **k)
        self.soft, self.f, self.g, self.most, self.lead, self.cap, self.na = soft, .5 ** (50 / fade), .5 ** (50 / young), most, lead, cap, n_actions
        self.young, self.kept, self.E, self.now, self.block, self.log = Way(n, n_actions), [Way(n, n_actions)], np.zeros(2), 0, [], []
        self.v, self.c = np.zeros(n_actions), np.zeros(n_actions)           # how sure things are with every move

    def take_apart(self):
        e, V = np.linalg.eigh(self.C)
        return V @ np.diag((np.maximum(e, 0) + self.floor) ** -.5)

    def tell(self, x, a, u, change):
        """u: how much better he feels, as in "told"; change: how much his needs themselves changed, which does not depend on how hungry he already is."""
        super().tell(x, a, u)
        self.block.append((np.array(x), a, change))
        if len(self.block) < 50:
            return
        X, A, U = np.array([b[0] for b in self.block]), np.array([b[1] for b in self.block]), np.array([b[2] for b in self.block])
        self.block, W = [], self.take_apart()
        M = np.array([w.slopes(W, self.ridge).misses(X, A, U, W) for w in [self.young, *self.kept]])
        best = M[int(np.argmin(self.E))]
        self.v, self.c = self.f * self.v + np.bincount(A, best, self.na), self.f * self.c + np.bincount(A, minlength=self.na)
        sure = self.v / np.maximum(self.c, 1e-9)
        sure = sure + .01 * self.v.sum() / self.c.sum() + 1e-12
        self.E = self.f * self.E + np.minimum(M / (2 * sure[A]), 4.5).sum(1)  # one step alone never counts for more than three times the usual miss
        self.E = np.minimum(self.E - self.E.min(), self.cap)                 # no way is ever so wrong that it could not come back
        i = int(np.argmin(self.E[1:]))
        if self.E[0] + self.lead < self.E[1 + i]:                            # somewhere new
            if len(self.kept) == self.most:
                j = min((q for q in range(self.most)), key=lambda q: self.kept[q].used)
                del self.kept[j]
                self.E = np.delete(self.E, 1 + j)
            self.kept.append(self.young.copy())
            self.E, i = np.append(self.E, self.E[0]), len(self.kept) - 1
        self.now = i
        self.log.append(i)
        self.young.fade(self.g)
        self.young.live(X, A, U)
        self.kept[i].live(X, A, U)

    def volume(self):
        n, W = len(self.m), self.take_apart()
        share = lambda B: B.T @ B / max(np.square(B).sum(), 1e-300)
        p = np.exp(-self.E)
        R = sum(q * share(w.slopes(W, self.ridge).b) for q, w in zip(p / p.sum(), [self.young, *self.kept]))
        if self.soft:
            R = .5 * R + .5 * share(np.array([np.linalg.solve(W.T @ xx @ W + self.ridge * np.eye(n), W.T @ xu) for xx, xu in zip(self.xx, self.xu)]))
        t = np.trace(R)
        self.R = R = (1 - self.spread) * R / t + self.spread * np.eye(n) / n if t > 1e-9 else np.eye(n) / n
        M = W @ R @ W.T
        M = self.plain * np.eye(n) + (1 - self.plain) * M * np.trace(self.C) / np.trace(M @ self.C)
        e, V = np.linalg.eigh(M)
        return V @ np.diag(np.sqrt(np.maximum(e, 0))) @ V.T


class Bob(one.Bob):
    def __init__(self, seed, soft=False, size=(16, 36), memory=20_000):
        self.how, self.rule, self.soft = "told", {}, soft
        brain.Bob.__init__(self, seed, front="in", parts="soft", size=size, memory=memory)

    def attach(self, body):
        i = brain.Bob.attach(self, body)
        if not isinstance(self.ways[i], When):
            old, new = self.ways[i], When(body.n_senses, body.n_actions, self.soft, seed=self.seed)
            new.old, new.felt, new.T = old, old.felt, old.T                  # the engine reads these two
            self.ways[i] = new
        return i

    def learn(self, before, a, after):
        brain.Bob.learn(self, before, a, after)
        b, n = np.asarray(before.needs, float), np.asarray(after.needs, float)
        self.ways[self._attached_id].tell(np.asarray(before.senses, float), a, float(np.square(b).sum() - np.square(n).sum()), float(b.sum() - n.sum()))


ARMS = {"when": {}, "when soft": dict(soft=True), "when 5k": dict(memory=5_000), "when soft 5k": dict(soft=True, memory=5_000)}
one.ARMS.update({a: {} for a in ARMS})
was = N.born
N.born = lambda arm, seed: Bob(seed, **ARMS[arm]) if arm in ARMS else was(arm, seed)


def lived(w, first, again, move, steps):
    """What he felt, what he did, how much better he felt, how much his need itself changed."""
    o, k, S = w.reset(first), 0, [[], [], [], []]
    while len(S[0]) < steps:
        a = move(o.senses)
        x = w.step(a)
        for q, v in zip(S, (np.array(o.senses, float), a, float(np.square(o.needs).sum() - np.square(x.needs).sum()), float(o.needs.sum() - x.needs.sum()))):
            q.append(v)
        k, o = k + x.done, x
        if x.done:
            if again is None:
                break
            o = w.reset(again + k)
    return [np.array(q) for q in S]


def a_sum(many, first=320):
    """Button World by random moves: land A, land B, land A again. Nobody says where one ends. How much of the told volume lies on the only lamp that tells about food? Then Snake and the nose, as in one.py check."""
    import when_pure as P
    from repair import Fresh
    MAKE = {"told": lambda n, k, s: one.Told(n, k, seed=s), "fade": lambda n, k, s: Fresh(n, k, seed=s), "when": lambda n, k, s: When(n, k, seed=s), "when soft": lambda n, k, s: When(n, k, True, seed=s)}
    out, kept, t0 = {}, [], time.time()
    for s in range(first, first + many):
        lands = []
        for q, land in ((1, 50_000 + s), (2, 60_000 + s), (3, 50_000 + s)):
            w, d = P.ButtonWorld(life=P.LIFE), np.random.default_rng([s, q])
            lands.append((*lived(w, land, None, lambda x: int(d.integers(5)), P.LIFE), int(w.enabling_lamp)))
        for h, f in MAKE.items():
            ear = f(6, 5, s)
            for name, (X, A, U, Ch, lamp) in zip(("A", "B, new", "A again"), lands):
                for i in range(len(X)):
                    ear.feel(X[i])
                    ear.tell(X[i], int(A[i]), U[i], *([Ch[i]] if isinstance(ear, When) else []))
                    if i + 1 in P.AT:
                        T = ear.T @ ear.T                                    # what he really hears: loudness, squared, of every lamp
                        out.setdefault((name, h, i + 1), []).append(100 * T[lamp, lamp] / np.trace(T))
            if h == "when":
                kept.append(len(ear.kept))
    print(f"{many} times, {time.time() - t0:.0f} s; loudness of the lamp that matters, % of all six (17 = like every other; half of the volume is always plain, so about 55 is the most); ways kept after the three lands: {np.bincount(kept).tolist()}")
    print(f"{'':20s}" + "".join(f"{'step ' + str(t):>11s}" for t in P.AT))
    for name in ("A", "B, new", "A again"):
        for h in MAKE:
            print(f"{name:9s}{h:11s}" + "".join(f"{np.mean(out[name, h, t]):11.0f}" for t in P.AT))


def snake_and_nose(s0):
    import relevant_pure as P
    out, kept, changes = {}, [], []
    was_live = P.live

    def live(w, s, move, look):                                             # the same steps once more, only to see how much his need itself changed
        d, k, o, C = np.random.default_rng(s), 0, w.reset(s), []
        for _ in range(P.STEPS):
            x = w.step(move(o.senses, d))
            C.append(float(o.needs[0] - x.needs[0]))
            o = x
            if o.done:
                k += 1
                o = w.reset(1000 * s + k)
        changes.append(C)
        return was_live(w, s, move, look)
    P.live = live
    for s in s0:
        for (S, A, U, Y), C in zip((P.snake(s), P.nose(s)), changes[-2:] if len(changes) > 1 else changes):
            n = S.shape[1]
            for h, ear in (("told", one.Told(n, 3, seed=s)), ("when", When(n, 3, seed=s)), ("when soft", When(n, 3, True, seed=s))):
                for i in range(P.CUT):
                    ear.feel(S[i])
                    ear.tell(S[i], int(A[i]), U[i], *([C[i]] if isinstance(ear, When) else []))
                if h == "when":
                    kept.append(len(ear.kept))
                X = (S - ear.m) @ ear.T
                for d in range(4):
                    Z = np.tanh(X @ np.random.default_rng([s, d]).standard_normal((n, 16)) * np.sqrt(2 / (n + 17)))
                    Z = np.c_[Z + .2 * Z.std() * np.random.default_rng([s, d, 1]).standard_normal(Z.shape), np.ones(len(Z))]
                    for name, y in Y.items():
                        f = np.linalg.solve(Z[:P.CUT].T @ Z[:P.CUT] + 1e-2 * np.eye(17), Z[:P.CUT].T @ y[:P.CUT])
                        out.setdefault((name, h), []).append(100 * (1 - ((y[P.CUT:] - Z[P.CUT:] @ f) ** 2).sum() / ((y[P.CUT:] - y[:P.CUT].mean(0)) ** 2).sum()))
    print("one world that does not change, 4,000 steps; ways kept (Snake, nose, Snake, nose ...):", kept)
    for name in dict.fromkeys(k[0] for k in out):
        print(f"{name:26s}" + "".join(f"{h:>11s} {np.mean(out[name, h]):3.0f}" for h in ("told", "when", "when soft")))


if __name__ == "__main__":
    a = sys.argv[2:]
    parts = next((q[6:].split(",") for q in a if q.startswith("parts=")), list(N.PARTS))
    a = [q for q in a if not q.startswith("parts=")]
    if sys.argv[1] == "sum":
        a_sum(int(a[0]))
        snake_and_nose(range(4400, 4400 + max(1, int(a[0]) // 6)))
    elif sys.argv[1] == "run":
        jobs = [(p, q, s) for s in range(int(a[1]), int(a[2])) for q in a[3:] for p in parts if not N.file(p, q, s).exists()]
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one.one, jobs))
        print("ALL DONE", flush=True)
    else:
        S = range(int(a[0]), int(a[1]))
        N.show(S, ["now", "soft big long", "told"] + (a[2:] or list(ARMS)[:2]))
        N.show(S, ["told"] + (a[2:] or list(ARMS)[:2]))
