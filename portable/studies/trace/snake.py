"""Why did the lesson that reaches back cost him Snake? (design/portable_brain/reach_snake_v1.md) PRACTICE BOBS ONLY (65,000,400 to 65,000,423), a look, never counted. Bob himself is not changed.
Each Bob number lives the life of worlds.py (40 lives of Snake, an exam, 6,000 steps of Button World, the exam again) as four copies:
  copy   as he was (b = 0)      uncut  b = .9      cut    b = .9, cut where he did not do what he now thinks best (Watkins)      half   b = .5, uncut
SAME MOMENTS, OTHER LESSONS: right after school the lines are drawn five times from the very same kept moments, and each time the exam is asked: 0, .9, .9 cut, .9 `moved` (ChatGPT's control: as many cuts, as close to one another, but moved to another place of his life), .5.
  python snake.py check        python snake.py run workers        python snake.py show        python snake.py second"""
import copy
import json
import sys
import time

import reach as T                                                           # first: it sets one thread and the paths
import numpy as np

K, O, V = T.K, T.O, T.O.V
OUT, BOBS = K.HERE.parents[1] / "output" / "reach_snake", range(65_000_400, 65_000_424)
LIVES = {"copy": (0.0, ""), "uncut": (.9, ""), "cut": (.9, "cut"), "half": (.5, "")}
ASK = {"0": (0.0, ""), ".9": (.9, ""), ".9 cut": (.9, "cut"), ".9 moved": (.9, "moved"), ".5": (.5, "")}
KEPT = ("R", "mid", "wide", "known", "k", "back")
file = lambda who, i: OUT / who / f"{i}.json"


def cut_at(X, a, g, nxt, live, goes, k, hold, back, moved=None):
    """back.py's cut lesson; with `moved` (a share of the way round) the same cuts lie elsewhere in his life. Also: how many of 100 steps are cut."""
    m, d = X.shape
    F, road = np.zeros((m, k * d)), np.flatnonzero(goes[:-1])
    for q in range(k):
        F[a == q, q * d:q * d + d] = X[a == q]
    FF, was = F.T @ F + np.eye(k * d) * hold * m, None
    w = np.linalg.solve(FF, F.T @ g).reshape(k, d)
    for _ in range(K.ROUNDS):
        best = np.argmax((nxt * live[:, None]) @ w.T, 1)
        off = np.argmax(X[1:] @ w.T, 1)[road] != a[1:][road]                # there he did not do what he now thinks best
        if moved is not None:
            off = np.roll(off, int(moved * len(road)))
        on = goes.copy()
        on[road[off]] = False
        if was is not None and (was[0] == best).all() and (was[1] == on).all():
            break
        was, Z = (best, on), F.copy()
        for t in np.flatnonzero(on[:-1]):
            Z[t + 1] += K.FAR * back * Z[t]
        to, M = nxt * (live * np.where(on, 1 - back, 1.0))[:, None], FF.copy()
        for r in np.unique(best):
            j = best == r
            M[:, r * d:r * d + d] -= K.FAR * Z[j].T @ to[j]
        w = np.linalg.solve(M, Z.T @ g).reshape(k, d)
    return w, 100 * float(off.mean())


class Lesson(T.Reach):
    b, how, moved, held_times, laid, cuts = 0.0, "", None, 0, 0, 0.0

    def solve(self, X, a, g, nxt, live, at):
        goes, hold = (live > 0) & (np.r_[at[1:], -1] == at + 1), O.HOLD
        while True:
            w, cuts = cut_at(X, a, g, nxt, live, goes, self.k, hold, self.b, self.moved if self.how == "moved" else None) if self.how else (K.worths(X, a, g, nxt, live, goes, self.k, hold, self.b), 0.0)
            if hold > 10 or np.abs(X @ w.T).max() <= np.abs(g).max() / (1 - O.FAR) + 1e-9:
                self.laid, self.held_times, self.cuts, self.hold = self.laid + 1, self.held_times + (hold > O.HOLD), self.cuts + cuts, hold
                return w
            hold *= 10


def born(who, seed):
    ag = T.born(0.0, seed)
    ag.adds.__class__ = Lesson
    ag.adds.b, ag.adds.how = LIVES[who]
    return ag


def life(who, i, asked=True):
    """worlds.py's own life; only that, right after the first exam, the other lessons are asked too, and nothing of it stays."""
    from build import FIRST_PARENT  # noqa: F401  (worlds.py has set the paths)
    import look44
    kept, other, held = V.born, {}, {}
    exam, turn = look44.Bob.exam, np.random.default_rng([i, 81]).uniform(.2, .8)

    def both(self, seed, rooms):
        ad, start = self.ad, {q: copy.copy(getattr(self.ad, q, None)) for q in ("last", "held", "now", "prev")}
        out = exam(self, seed, rooms)
        if asked and not other:
            held["school"] = [ad.held_times, ad.laid, ad.cuts / max(1, ad.laid)]
            mine = {q: ad.__dict__[q] for q in KEPT + ("b", "how", "moved", "held_times", "laid", "cuts", "hold") if q in ad.__dict__}
            for name, (ad.b, ad.how) in ASK.items():
                ad.moved = turn
                ad.lay()
                held[name] = ad.hold
                ad.__dict__.update(copy.copy(start))
                other[name] = np.array(exam(self, seed, rooms), float).tolist()
                for q in KEPT + ("b", "how", "moved", "held_times", "laid", "cuts", "hold"):
                    ad.__dict__.pop(q, None)
                ad.__dict__.update(mine)
        return out
    V.born, look44.Bob.exam = lambda arm, seed: born(arm, seed), both
    try:
        r = V.one(who, i, 0)
    finally:
        V.born, look44.Bob.exam = kept, exam
    return dict(r, other=other, held=held)


def job(j):
    r, p = life(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def check():
    rng = np.random.default_rng(1)
    X, mv, g, live = np.c_[rng.standard_normal((900, 7)), np.ones(900)], rng.integers(4, size=899), rng.standard_normal(899), (rng.random(899) > .05).astype(float)
    goes = live > 0
    goes[-1] = False
    a = (X[:-1], mv, g, X[1:], live, goes, 4)
    print("the cut lesson is that of back.py:", np.allclose(cut_at(*a, 1e-3, .9)[0], K.cut_(*a, 1e-3, .9), rtol=1e-9), "| moved, another:", not np.allclose(cut_at(*a, 1e-3, .9, .4)[0], K.cut_(*a, 1e-3, .9)), "| moved all the way round, the same:", np.allclose(cut_at(*a, 1e-3, .9, 1.0)[0], K.cut_(*a, 1e-3, .9), rtol=1e-9))
    q = ("school", "exam", "buttons", "exam again")
    for who, name in (("copy", None), ("uncut", .9), ("cut", .9)):
        x = life(who, 31_000_003)
        was, V.born = V.born, lambda arm, seed: T.born(name, seed, who == "cut")
        y, V.born = V.one("x", 31_000_003, 0), was
        print(who, "| the very life without the questions, by the old code:", all(x[k] == y[k] for k in q), f"| {x['seconds']:.0f} s, without {y['seconds']:.0f} s; exam {V.apples(x['exam']):.1f};", {k: round(V.apples(v), 1) for k, v in x["other"].items()}, x["held"], flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check()
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs, t = [(w, i) for i in BOBS for w in LIVES if not file(w, i).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 8 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("SNAKE DONE", flush=True)
    else:
        import look_snake
        getattr(look_snake, a[0])()
