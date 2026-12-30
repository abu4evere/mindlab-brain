"""Does his life hold more than he takes from it? (design/portable_brain/same_life_v1.md)
The lives and the exam of nose.py. Beside ordinary Bob ("law", already lived there) four kinds:
  looks_on   the same life step for step: he lives as ordinary Bob; the added part (picture/adds.py) only looks on and speaks only in the exam, together with his imagination
  by_itself  the same life again: straight lines that see only smells, moves and felt relief, nothing of what he expects; they find by themselves what a move is worth in the long run (least squares over all his moments, best move after best move, .9 a step). They look on, and decide alone in the exam
  mixed      by_itself, but each moment gets the relief of another moment of his life, by dice
  lives_by   he lives by the added part and his imagination together ("both" of picture_v1.md); no longer the same life
  python same_life.py check land steps        python same_life.py run workers 900 948        python same_life.py show 900 948"""
import sys
import time

import nose as N
import numpy as np
from concurrent.futures import ProcessPoolExecutor, as_completed

sys.path.insert(0, str(N.B.OUT.parents[1] / "studies" / "picture"))
import adds as A  # noqa: E402

ARMS, OUT = ("looks_on", "by_itself", "mixed", "lives_by"), N.OUT.parent / "bob_same_life"
own, plain, FAR, HOLD, ROUNDS = N.B.born, N.exam, .9, 1e-3, 6
file = lambda arm, s: (N.OUT if arm == "law" else OUT) / arm / f"{s}.npz"


class Lines(A.Adds):
    """What a move is worth: the relief it brought + .9 x the worth of the best move of the moment after, one straight line for each move, solved at once over all his moments."""
    dice = None

    def lay(self):
        lo = max(0, self.n - A.ROOM)
        self.k, m = self.ag._bundles[self.ag._attached_id].n_actions, self.n - lo
        S, P, a = self.S[lo:self.n], self.P[lo:self.n], self.A[lo:self.n]
        B = np.vstack([self.S[lo - 1] if lo else np.zeros(S.shape[1]), S[:-1]])
        self.known = np.sort(S, 0)
        X = self.see(S, B, P)
        self.mid, self.wide = X[:, :-1].mean(0), X[:, :-1].std(0) + 1e-6
        X[:, :-1] = (X[:, :-1] - self.mid) / self.wide
        g, k, d = self.G[lo:self.n - 1].copy(), self.k, X.shape[1]
        if self.dice is not None:
            g = g[self.dice.permutation(len(g))]

        def put(x, move):
            F = np.zeros((len(x), k * d))
            F[np.arange(len(x))[:, None], move[:, None] * d + np.arange(d)] = x
            return F
        F, best = put(X[:-1], a[:-1]), a[1:]
        FF, b, hold = F.T @ F, F.T @ g, np.eye(k * d) * HOLD * (m - 1)
        for _ in range(ROUNDS):
            w = np.linalg.solve(FF - FAR * F.T @ put(X[1:], best) + hold, b).reshape(k, d)
            new = np.argmax(X[1:] @ w.T, 1)
            if (new == best).all():
                break
            best = new
        self.R = w


def kind(arm):
    def born(parent, seed):
        ag = own(parent, seed)
        if arm in ("looks_on", "lives_by"):
            A.Adds(ag, "watch" if arm == "looks_on" else "with", "usual", 1e-4)
        elif arm != "law":
            p = Lines(ag, "watch", "usual", 0.0)
            p.dice = np.random.default_rng([seed, 5]) if arm == "mixed" else None
        return ag

    def exam(ag, land, b):
        p = getattr(ag, "adds", None)
        if p is None:
            return plain(ag, land, b)
        was = p.last, p.now, getattr(p, "prev", None), p.way
        p.way = "with" if arm in ("looks_on", "lives_by") else "alone"
        r = plain(ag, land, b)
        p.last, p.now, p.prev, p.way = was
        return r
    return born, exam


def one(arm, s, steps=N.LIVE, keep=True):
    A.engine()
    N.B.born, N.exam = kind(arm)
    r, alive, sec = N.live("law", s, steps)
    if keep:
        f = file(arm, s)
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f.with_suffix(".part.npz"), **r)
        f.with_suffix(".part.npz").replace(f)
    return arm, s, r, alive, sec


def show(seeds):
    D = {}
    for arm in ("law", *ARMS):
        for s in seeds:
            if file(arm, s).exists():
                with np.load(file(arm, s)) as z:
                    D[arm, s] = {k: z[k] for k in z.files}
    L = [s for s in seeds if all((a, s) in D for a in ("law", *ARMS))]
    pick = np.random.default_rng(0).integers(len(L), size=(10_000, len(L)))

    def say(v):
        v = np.array(v, float)
        with np.errstate(all="ignore"):
            b = np.nanmean(v[pick], 1)
        return f"{np.nanmean(v):+6.1f} [{np.nanquantile(b, .005):+.1f}, {np.nanquantile(b, .995):+.1f}]"

    def score(arm, lo, hi, what=None):
        """One mean for each Bob, then for the land. what: 0 only the good first, 1 only the bad first, None good minus bad; of 100."""
        out = []
        for s in L:
            e = D[arm, s]["exams"]
            e = e[(e[:, 1] >= lo) & (e[:, 1] <= hi)]
            v = e[:, 2] - e[:, 3] if what is None else e[:, 2 + what]
            out.append(100 / 16 * np.mean([v[e[:, 0] == n].mean() for n in np.unique(e[:, 0])]) if len(e) else np.nan)
        return np.array(out)
    print(f"{len(L)} lands that all five have")
    print("the same life step for step as ordinary Bob:", {a: all(np.array_equal(D["law", s]["book"], D[a, s]["book"]) for s in L) for a in ARMS})
    early, late = (480, 1_007), (1_008, 2_016)
    for a in ("law", *ARMS):
        print(f"  {a:10s} score at 480 to 1,007: {say(score(a, *early))}   at 1,008 to 2,016: {say(score(a, *late))}")
    yes = lambda v: float(say(v).split("[")[1].split(",")[0]) > 0
    d = {(a, b, w): score(a, *w) - score(b, *w) for w in (early, late) for a, b in (("looks_on", "law"), ("by_itself", "law"), ("by_itself", "mixed"), ("lives_by", "law"), ("by_itself", "looks_on"))}
    print("\nLINE 1 'His life held more than he took from it': by itself minus ordinary Bob", *(say(d["by_itself", "law", w]) for w in (early, late)), "| minus mixed", *(say(d["by_itself", "mixed", w]) for w in (early, late)), "  ", "YES" if all(yes(d["by_itself", b, w]) for b in ("law", "mixed") for w in (early, late)) else "not clear")
    print("LINE 2 'The added part takes more from the same life': looks on minus ordinary Bob", *(say(d["looks_on", "law", w]) for w in (early, late)), "  ", "YES" if all(yes(d["looks_on", "law", w]) for w in (early, late)) else "not clear")
    print("LINE 3 'Who lives by it learns faster too': lives by it minus ordinary Bob", *(say(d["lives_by", "law", w]) for w in (early, late)), "  ", "YES" if all(yes(d["lives_by", "law", w]) for w in (early, late)) else "not clear")
    print("  told: by itself minus looks on", *(say(d["by_itself", "looks_on", w]) for w in (early, late)))
    print("\nBY AGE, of 100: good first / bad first")
    for lo, hi in N_AGES:
        print(f"  {lo:5d} to {hi:5d}  " + "   ".join(f"{a} {np.nanmean(score(a, lo, hi, 0)):4.1f} /{np.nanmean(score(a, lo, hi, 1)):4.1f}" for a in ("law", *ARMS)))
    print("\nBY GOOD MEALS SO FAR, score")
    T = {}
    for a in ("law", *ARMS):
        for i, s in enumerate(L):
            e, m = D[a, s]["exams"], D[a, s]["book"]
            for n in np.unique(e[:, 0]):
                good = np.sort(m[(m[:, 0] == n) & (m[:, 8] == 1)][:, 1])
                for r in e[e[:, 0] == n]:
                    c = np.searchsorted(good, r[1], "right")
                    T.setdefault((a, next(j for j, (lo, hi) in enumerate(MEALS) if lo <= c <= hi)), [[] for _ in L])[i].append((r[2] - r[3]) / 16 * 100)
    for j, (lo, hi) in enumerate(MEALS):
        print(f"  {lo:2d} to {hi:3d}  " + "   ".join(f"{a} {say([np.mean(x) if x else np.nan for x in T.get((a, j), [[] for _ in L])])}" for a in ("law", *ARMS)))
    print("\nhis life: " + "   ".join(f"{a}: good fruits {np.mean([(D[a, s]['book'][:, 8] == 1).sum() / len(D[a, s]['lives']) for s in L]):.1f} a first one, bad {np.mean([(D[a, s]['book'][:, 8] == 0).sum() / len(D[a, s]['lives']) for s in L]):.1f}, alive at 2,016 {sum((D[a, s]['lives'][:, 1] >= 2016).sum() for s in L)} of {sum(len(D[a, s]['lives']) for s in L)}" for a in ("law", "lives_by")))


N_AGES = ((0, 0), (48, 96), (144, 192), (240, 288), (336, 432), (480, 672), (720, 912), (960, 1152), (1200, 1392), (1440, 1632), (1680, 1872), (1920, 2016))
MEALS = ((0, 0), (1, 1), (2, 2), (3, 4), (5, 7), (8, 11), (12, 16), (17, 999))

if __name__ == "__main__":
    if sys.argv[1] == "check":
        s, steps = int(sys.argv[2]), int(sys.argv[3])
        o = one("law", s, steps, False)[2]
        for arm in ARMS:
            a, b = one(arm, s, steps, False), one(arm, s, steps, False)
            print(arm, "twice the same:", all(np.array_equal(a[2][k], b[2][k]) for k in a[2]), "| the life of ordinary Bob:", np.array_equal(o["book"], a[2]["book"]), "| exams:", a[2]["exams"][:, 2:4].sum(0), round(a[4]), "s", flush=True)
    elif sys.argv[1] == "show":
        show(range(int(sys.argv[2]), int(sys.argv[3])))
    else:
        jobs = [(a, s) for s in range(int(sys.argv[3]), int(sys.argv[4])) for a in ARMS if not file(a, s).exists()]
        t0, done = time.time(), 0
        with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=8) as ex:
            for f in as_completed([ex.submit(one, *j) for j in jobs]):
                arm, s, _, alive, sec = f.result()
                done += 1
                print(f"{time.strftime('%H:%M:%S')} {arm} {s}: {alive} alive, {sec:.0f} s; {done} of {len(jobs)}, about {(time.time() - t0) / done * (len(jobs) - done) / 60:.0f} min to go", flush=True)
        print("SAME LIFE DONE", flush=True)
