"""The old exact way of learning, given to him in six forms, in the three worlds (design/portable_brain/own_eyes_v1.md). PRACTICE BOBS ONLY (990,000 and up; check lands 77 to 81), never counted. Bob himself is not changed.
What a move is worth: the relief he felt + .9 x the worth of the best move of the moment after; one straight line for each move, solved at once every 50 steps over all his kept moments (least squares, best move after best move). Nothing of his scorer, nothing of his imagination, no fruit, wall or button named.
  what the lines get     raw   the senses of now and of a moment ago, each against how strong it usually was, and the move between
                         eyes  only his own inner state, seen with his present wires
                         both  the two side by side
  who decides            alone the lines (and his curiosity, as always)        with  the lines laid upon what his imagination says, one to one
  python own_eyes.py check        python own_eyes.py run workers [arms]        python own_eyes.py show
Beside them: own (the first parent), random; and "eyes alone mixed": each moment gets the relief of another moment of his life."""
import json
import os
import sys
import time

import numpy as np

import worlds as V
from concurrent.futures import ProcessPoolExecutor, as_completed

W, A = V.W, V.W.A
FAR, HOLD, ROUNDS, OUT = .9, 1e-3, 6, V.OUT.parent / "own_eyes"
SIX = tuple(f"{see} {who}" for see in ("raw", "eyes", "both") for who in ("alone", "with"))
MORE = tuple(f"{a} again" for a in SIX) + ("eyes alone mixed", "both alone mixed")
ARMS, BOBS, LANDS = ("own", "random", *SIX), range(990_000, 990_024), range(77, 82)
MARGIN = 0                                                                  # see the plan: the rule needs none


def worths(X, a, g, nxt, live, k):
    """X moments, a moves, g relief, nxt the moments after, live 0 where life ended there. The same numbers as with one great table of moves x senses, only faster."""
    d, own = X.shape[1], [np.flatnonzero(a == q) for q in range(k)]
    FF, b = np.eye(k * d) * HOLD * len(X), np.zeros(k * d)
    for q, i in enumerate(own):
        FF[q * d:q * d + d, q * d:q * d + d] += X[i].T @ X[i]
        b[q * d:q * d + d] = X[i].T @ g[i]
    w, best = np.linalg.solve(FF, b).reshape(k, d), None
    nxt = nxt * live[:, None]
    for _ in range(ROUNDS):
        new = np.argmax(nxt @ w.T, 1)
        if best is not None and (new == best).all():
            break
        best, M = new, FF.copy()
        for q, i in enumerate(own):
            for r in np.unique(best[i]):
                j = i[best[i] == r]
                M[q * d:q * d + d, r * d:r * d + d] -= FAR * X[j].T @ nxt[j]
        w = np.linalg.solve(M, b).reshape(k, d)
    return w


class Exact(W.Everywhere):
    what, dice, z, again = "eyes", None, None, False

    def attach(self, body):
        """again: back in a body he had before, he goes through his own moments there once more, with the eyes he has now (added 30 December, 05:00, after the grid)."""
        was, i = self.at, super().attach(body)
        if self.again and i != was and self.n:
            self.lay()
        return i

    def lay(self):
        ag, lo = self.ag, max(0, self.n - A.ROOM)
        self.k, m = ag._bundles[ag._attached_id].n_actions, self.n - lo
        E, F, cut = self.E[lo:self.n], self.F[lo:self.n], lambda x: x[lo:self.n]
        self.known, X = np.sort(cut(self.S), 0), []
        if self.what != "raw":
            X.append(self.worth(lo)[0])
        if self.what != "eyes":
            X.append(self.see(cut(self.S), cut(self.B), cut(self.P))[:, :-1])
        X = np.hstack(X)
        self.mid, self.wide = X.mean(0), X.std(0) + 1e-6
        X = np.c_[(X - self.mid) / self.wide, np.ones(m)]
        on = np.zeros(m, bool)
        on[:-1] = (E[:-1] == 0) & ~F[1:]                                    # the life went on, in this body
        i = np.flatnonzero(on | (E == 1))                                   # and the moments at which it ended
        if len(i) < 2:
            return
        g = cut(self.G)[i]
        if self.dice is not None:
            g = self.dice.permutation(g)
        self.R = worths(X[i], cut(self.A)[i], g, X[np.minimum(i + 1, m - 1)], on[i].astype(float), self.k)

    def plan(self, z, *a):
        self.z = np.array(z, float).ravel()
        return super().plan(z, *a)

    def gain(self):
        if self.prev is not None and not 0 <= self.prev < self.ag._bundles[self.ag._attached_id].n_actions:
            self.prev = None
        if self.R is None:
            return 0.0
        x = [] if self.what == "raw" else [self.z]
        if self.what != "eyes":
            x.append(self.see(self.now[None], (self.last if self.last is not None else np.zeros(len(self.now)))[None], np.array([-1 if self.prev is None else self.prev]))[0][:-1])
        return self.R @ np.r_[(np.concatenate(x) - self.mid) / self.wide, 1.0]


def copy_(arm, ag, seed):
    see, who, *more = arm.split()
    p = Exact(ag, who, "usual", 0.0)
    p.what, p.dice, p.again = see, np.random.default_rng([seed, 75]) if "mixed" in more else None, "again" in more
    ag.attach = p.attach
    return ag


def worlds(arm, i):
    was = V.born
    if arm in ("own", "random"):
        return V.one(arm, i, 0)
    V.born = lambda name, seed: copy_(arm, W.born(V.FIRST_PARENT, seed, "own"), seed)
    try:
        return V.one(arm, i, 0)
    finally:
        V.born = was


def land(arm, s):
    """He lives by it in the growing land; the exam of nose.py every 48 steps."""
    A.engine()
    new = str(A.HERE.parent / "new_acl")
    if new not in sys.path:
        sys.path.insert(0, new)
    import nose as N
    if not hasattr(N, "plain"):
        N.plain, N.own = N.exam, N.B.born

    def exam(ag, l, b):
        p = getattr(ag, "adds", None)
        was = p and {q: getattr(p, q, None) for q in ("last", "now", "prev", "held", "z")}
        r = N.plain(ag, l, b)
        if p:
            p.__dict__.update(was)
        return r
    N.exam = exam
    N.B.born = N.own if arm in ("own", "random") else lambda parent, seed: copy_(arm, N.own(parent, seed), seed)
    r, _, sec = N.live("law", s)
    e = r["exams"]
    score = lambda lo, hi: [float(100 / 16 * (q[:, 2] - q[:, 3]).mean()) if len(q) else None for n in range(12) for q in [e[(e[:, 0] == n) & (e[:, 1] >= lo) & (e[:, 1] <= hi)]]]
    eaten = [[int(((r["book"][:, 0] == n) & (r["book"][:, 8] == kind)).sum()) for kind in (1, 0)] for n in range(12)]
    return dict(names=sorted(int(x) for x in r["lives"][:, 0]), early=score(480, 1_007), late=score(1_008, 2_016), eaten=eaten, lived=[[int(x), int(y)] for x, y in r["lives"]], seconds=sec)


file = lambda arm, i: OUT / arm.replace(" ", "_") / f"{i}.json"


def job(arm, i):
    r, p = (land if i < 1_000 else worlds)(arm, i), file(arm, i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return arm, i, r["seconds"]


def show():
    R = {(a, i): json.loads(file(a, i).read_text()) for a in ARMS + MORE for i in (*BOBS, *LANDS) if file(a, i).exists()}
    full = [a for a in ARMS if all((a, i) in R for i in BOBS)]
    S = [i for i in BOBS if all((a, i) in R for a in ARMS if (a, BOBS[0]) in R)]
    lands = [s for s in LANDS if all((a, s) in R for a in ("own", *SIX))]
    dice = np.mean([np.mean(R["random", i]["buttons"]) for i in S]) if ("random", S[0]) in R else 0.0
    print(f"{len(S)} practice Bobs, {len(lands)} check lands; complete: {full}")
    f = {"Snake": lambda a: np.array([V.apples(R[a, i]["exam"]) for i in S]), "Snake again": lambda a: np.array([V.apples(R[a, i]["exam again"]) for i in S]),
         "Buttons (hunger)": lambda a: np.array([np.mean(R[a, i]["buttons"]) for i in S])}
    of = lambda a, q: np.array([np.nanmean([np.nan if x is None else x for x in R[a, s][q]]) for s in lands])
    good = lambda a: np.array([np.mean([x[0] for x in R[a, s]["eaten"]]) for s in lands])
    alive = lambda a: np.array([np.mean([x[1] >= 2_016 for x in R[a, s]["lived"]]) * 100 for s in lands])
    print(f"{'':18s}" + "".join(f"{x:>16s}" for x in (*f, "land: score", "land: good fruit", "land: alive %")) + "   gain over own in Snake, Buttons, land, in sizes of own's spread; the least")
    base = None
    for a in ARMS + MORE:
        if not all((a, i) in R for i in S):
            continue
        x = [g(a) for g in f.values()]
        l = [of(a, "late"), good(a), alive(a)] if all((a, s) in R for s in lands) and lands and a != "random" else None
        if a == "own":
            base = x, l
        line = f"{a:18s}" + "".join(f"{v.mean():16.2f}" for v in x) + ("".join(f"{v.mean():16.1f}" for v in l) if l else "")
        if a in SIX and l and base[1]:
            up = [(x[0] - base[0][0]).mean() / base[0][0].std(), (base[0][2] - np.maximum(x[2], dice)).mean() / base[0][2].std(), (l[0] - base[1][0]).mean() / base[1][0].std()]
            line += "   " + ", ".join(f"{u:+.2f}" for u in up) + f"; {min(up):+.2f}"
        print(line)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        rng = np.random.default_rng(1)
        X, n = np.c_[rng.standard_normal((900, 7)), np.ones(900)], 4
        mv, g, live = rng.integers(n, size=899), rng.standard_normal(899), (rng.random(899) > .05).astype(float)
        d, at = 8, np.arange(8)

        def put(x, move):
            F_ = np.zeros((len(x), n * d))
            F_[np.arange(len(x))[:, None], move[:, None] * d + at] = x
            return F_
        F_, hold = put(X[:-1], mv), np.eye(n * d) * HOLD * 899
        w, best = np.linalg.solve(F_.T @ F_ + hold, F_.T @ g).reshape(n, d), None
        nx = X[1:] * live[:, None]
        for _ in range(ROUNDS):
            new = np.argmax(nx @ w.T, 1)
            if best is not None and (new == best).all():
                break
            best = new
            w = np.linalg.solve(F_.T @ F_ - FAR * F_.T @ put(nx, best) + hold, F_.T @ g).reshape(n, d)
        print("the fast table gives the same worths:", np.allclose(w, worths(X[:-1], mv, g, X[1:], live, n), rtol=1e-9, atol=1e-12))
        old = json.loads(open(os.environ["TEMP"] + "/own_eyes/eyes_alone_990000.json").read())
        r = worlds("eyes alone", 990_000)
        print("the life of the first try:", V.apples(r["exam"]), V.apples(old["exam"]), np.mean(r["buttons"]).round(3), np.mean(old["buttons"]).round(3), f"{r['seconds']:.0f} s", flush=True)
        for q in SIX:
            t = time.time()
            r = worlds(q, 990_006)
            print(q, V.apples(r["exam"]), np.mean(r["buttons"]).round(1), f"{time.time() - t:.0f} s", flush=True)
    elif a[0] == "run":
        arms = a[2].split(",") if len(a) > 2 else ARMS
        jobs, t = [(w, i) for i in (*LANDS, *BOBS) for w in arms if not (w.endswith("again") and i < 1_000) and not file(w, i).exists() and not (w == "random" and i < 1_000)], time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=6) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                w, k, s = q.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {k}: {s:.0f} s; {n} of {len(jobs)}, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("OWN EYES DONE", flush=True)
    else:
        show()
