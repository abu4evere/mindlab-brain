"""A copy who weighs the new part by himself (design/portable_brain/roundtable_weigh_2026-12-29.md). Bob himself is not changed, and adds.py and everywhere.py are not touched.
choice = imagination + trust x what the move adds. Nobody sets the trust. Every 50 steps he looks back on his last 1,000 steps in this body: at each of them both voices had said how much better than the other moves the move he took is
(the new part with lines laid before that moment). One straight line: added = c + i x imagination + g x new part. trust = how sure he is that g is above zero, 0 to 1 (g over its error, through the normal curve).
Before he has 100 such steps in a body he cannot tell: one half.
  python weigh.py check
  python weigh.py run workers 990000 990024        Snake and Button World, practice Bobs (never counted)
  python weigh.py land 77                          60 newborns on a check land, 12 at a time
  python weigh.py show"""
import json
import sys
import time
from math import erf, sqrt

import numpy as np

import everywhere as W
import worlds

BACK, LEAST = 1_000, 100
OUT = worlds.OUT.parent / "picture_weigh"


def sure(V, y):
    """How sure is he that the second voice's words are worth more than nothing, beside the first one's?"""
    X = np.c_[np.ones(len(V)), V]
    C = np.linalg.pinv(X.T @ X)
    w = C @ X.T @ y
    r = y - X @ w
    e = sqrt(float(r @ r) / max(1, len(y) - 3) * max(0.0, C[2, 2]))
    return .5 if e < 1e-12 else .5 * (1 + erf(w[2] / e / sqrt(2)))


class Weighs(W.Everywhere):
    """weight (everywhere.py) is his own now. `path`: every trust he had, only written down."""
    def __init__(self, ag, way="with", taken="usual", hold=1e-4):
        super().__init__(ag, way, taken, hold)
        self.trust, self.V, self.path, self.said = None, None, {}, (np.nan, np.nan)

    def attach(self, body):
        if self.at is not None:
            self.bodies[self.at] = self.bodies.get(self.at) or {}
        was, own = self.at, (self.trust, self.V)
        i = super().attach(body)
        if i != was:
            self.mine = getattr(self, "mine", {})
            self.mine[was] = own
            self.trust, self.V = self.mine.get(i, (None, None))
            self.weight = .5 if self.trust is None else self.trust
        return i

    def plan(self, z, k, emb, model, value, needs, pull, cfg, rng):
        bonus = np.array([pull(a) for a in range(k)], float)
        g = W.A.Adds.gain(self) if self.prev is None or 0 <= self.prev < k else self.raw()
        q = self.scores(z, needs, [0.0] * k)
        best = self.scores(z, needs, bonus) + self.weight * g
        ties = np.flatnonzero(best == best.max())
        a = int(ties[0] if len(ties) == 1 else ties[int(rng.integers(len(ties)))])
        self.said = (np.nan, np.nan) if self.R is None else (q[a] - q.mean(), g[a] - g.mean())
        return a, 0

    def raw(self):
        self.prev = None                                                    # a move that this body does not have
        return W.A.Adds.gain(self)

    def learn(self, before, a, after):
        R = W.A.ROOM
        if self.V is None:
            self.V = np.full((2 * R, 2), np.nan)
        i = self.n
        if i == 2 * R:                                                      # the older half is let go, as in everywhere.py
            self.V[:R] = self.V[R:].copy()
            i = R
        self.V[i] = self.said
        super().learn(before, a, after)

    def lines(self, X, y, A):
        self.came = y
        return super().lines(X, y, A)

    def lay(self):
        lo = max(0, self.n - W.A.ROOM)
        super().lay()
        E, F = self.E[lo:self.n], self.F[lo:self.n]
        use = E == 1
        use[np.flatnonzero((E[:-1] == 0) & ~F[1:])] = True                   # the same moments the lines were laid through
        V, y = self.V[lo:self.n][use][-BACK:], self.came[-BACK:]
        ok = np.isfinite(V).all(1)
        if ok.sum() >= LEAST:
            self.trust = self.weight = sure(V[ok], y[ok])
        self.path.setdefault(str(self.at), []).append(round(self.weight, 3))


def born(b, seed, held=None):
    """held: a trust that is held fast (for the checks)."""
    W.A.engine()
    ag = W.A.build.born(b, seed)
    Weighs(ag)
    ag.adds.weight = .5
    if held is not None:
        ag.adds.__class__ = type("Held", (Weighs,), {"weight": property(lambda s: held, lambda s, x: None)})
        ag.adds.__dict__.pop("weight", None)
    return ag


def one(i, held=None):
    was = worlds.born
    try:
        worlds.born = lambda arm, seed: born(worlds.FIRST_PARENT, seed, held)
        got = []
        keep = worlds.born
        worlds.born = lambda arm, seed: got.append(keep(arm, seed)) or got[-1]
        r = worlds.one("both", i, 0)
    finally:
        worlds.born = was
    r["path"] = got[0].adds.path
    return r


def job(i):
    r = one(i)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{i}.json").write_text(json.dumps(r))
    return i, worlds.apples(r["exam"]), float(np.mean(r["buttons"])), r["seconds"], [round(float(np.mean(p[-20:])), 2) for p in r["path"].values()]


def land(s):
    sys.path.insert(0, str(W.A.HERE.parent / "growing"))
    import trust
    paths, t0 = [], time.time()

    def b(_, seed, sham):
        ag = born(trust.FIRST_PARENT, seed)
        paths.append(ag.adds.path)
        return ag
    trust.born = b
    w, _, _, lives = trust.dose(1.0, s)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"land_{s}.json").write_text(json.dumps(dict(lives=lives, path=[list(p.values())[0] if p else [] for p in paths[:12]])))
    print(s, f"12 newborns: children {sum(x['children'] for x in lives)}, steps {np.mean([x['lived'] for x in lives]):.0f}, {time.time() - t0:.0f} s", flush=True)


def show():
    P = {int(p.stem): json.loads(p.read_text()) for p in OUT.glob("99*.json")}
    get = lambda arm: {i: json.loads(worlds.file(arm, i).read_text()) for i in P if worlds.file(arm, i).exists()}
    A = {"own": get("own"), "always half": get("both x.5"), "one to one": get("both"), "weighs himself": P}
    S = sorted(set.intersection(*(set(a) for a in A.values())))
    pick = np.random.default_rng(0).integers(len(S), size=(10_000, len(S)))
    for line, f in (("Snake, apples a life", lambda r: worlds.apples(r["exam"])), ("Snake again, after Button World", lambda r: worlds.apples(r["exam again"])), ("Button World, hunger (less is better)", lambda r: float(np.mean(r["buttons"])))):
        X = {a: np.array([f(R[i]) for i in S]) for a, R in A.items()}
        say = lambda d: f"{d.mean():+.2f} [{np.percentile(d[pick].mean(1), .5):+.2f}, {np.percentile(d[pick].mean(1), 99.5):+.2f}]"
        print(f"{line}, {len(S)} practice Bobs: " + ", ".join(f"{a} {x.mean():.2f}" for a, x in X.items()) + "; weighs - " + ", - ".join(f"{a} {say(X['weighs himself'] - X[a])}" for a in ("own", "always half", "one to one")))
    for k, who in (("0", "Snake"), ("1", "Button World")):
        Q = [np.array_split(np.array(P[i]["path"][k]), 5) for i in S if k in P[i]["path"]]
        print(f"his trust, {who}, by fifths of the stay: {np.round(np.mean([[q.mean() for q in x] for x in Q], 0), 2).tolist()}")
    L = [json.loads(p.read_text()) for p in sorted(OUT.glob("land*.json"))]
    if L:
        x = [q for l in L for q in l["lives"]]
        print(f"check lands: {len(x)} newborns, children per 100 {100 * np.mean([q['children'] for q in x]):.0f}, steps lived {np.mean([q['lived'] for q in x]):.0f}; his trust by fifths of life "
              f"{np.round(np.mean([[q.mean() for q in np.array_split(np.array(p), 5)] for l in L for p in l['path'] if len(p) >= 5], 0), 2).tolist()}")


def check():
    """Held at 1 he must live the life of both, held at a half that of both x.5: then only the trust itself is new."""
    held, arm = float(sys.argv[2]), {"1": "both", "0.5": "both x.5"}[sys.argv[2]]
    r, o = one(990_000, held), json.loads(worlds.file(arm, 990_000).read_text())
    print(f"held at {held:g} he lives the life of {arm}:", all(r[q] == o[q] for q in ("school", "exam", "buttons", "exam again")), {k: round(float(np.mean(p)), 2) for k, p in r["path"].items()}, f"{r['seconds']:.0f} s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs = [i for i in range(int(a[2]), int(a[3])) if not (OUT / f"{i}.json").exists()]
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for f in as_completed([ex.submit(job, i) for i in jobs]):
                print(*f.result(), flush=True)
        show()
    else:
        dict(check=check, land=lambda: land(int(a[1])), show=show)[a[0]]()
