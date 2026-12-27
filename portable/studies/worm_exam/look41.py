"""Look 41, right after look 40: with "white" (senses that always move together are taken apart) he scores 83 before he leaves and 55 when he comes home. Where does the loss come from? The same 24 old Bobs and worlds.
  python look41.py run 6
  python look41.py show
  stayed   his twin with "white" who never left (for "kept, against his twin", rule 3 of the exam)
  held     "white" stops changing when he leaves home; the rest of him goes on learning. ONLY TO FIND THE REASON: we tell it when he leaves, so it may never go into Bob.
If "held" keeps clearly more than "white", part of the loss is that his senses are read in a new way when he comes home, and not that his brain forgot.
GUESSES (26 Dec, 21:45, before the first of these lives): stayed 86 at home; held: after living elsewhere 65 (white 55), other place 65 (75)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import look36 as L
import look38
import look40
import worm as W
from dial import by_dice

OUT = L.OUT.with_name("worm_look_held")
file = lambda arm, seed: OUT / f"{arm}_{seed}.json"


def one(job):
    arm, seed = job
    life, away, ex = look40.Life(seed, "white"), by_dice(seed)[1], {}
    life.go(W.HOME, 6_000)
    ex["before"] = life.exam(W.HOME)
    life.w.learns = arm == "stayed"
    life.go(W.HOME if arm == "stayed" else W.AWAY, away)
    ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
    file(arm, seed).write_text(json.dumps({"exams": ex}))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        jobs = [(a, s) for s in look40.SEEDS for a in ("stayed", "held") if not file(a, s).exists()]
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives")
    else:
        bal, right, X, E = lambda x: 100 * ((x == 1).mean(1) - (x == 0).mean(1)), lambda x: (x == 1).sum(1), {}, {}
        for a, f in (("now", lambda s: look38.file("worm", s)), ("now, twin", lambda s: look38.file("stayed", s)), ("white", lambda s: look40.file("white", s)), ("white, twin", lambda s: file("stayed", s)), ("white, held", lambda s: file("held", s))):
            D = [json.loads(f(s).read_text())["exams"] for s in look40.SEEDS]
            E[a] = {n: np.array([d[n] for d in D], float)[..., 0] for n in ("before", "after", "other place")}
            X[a] = {n: bal(x) for n, x in E[a].items()}
            print(f"{a:12s}", " | ".join(f"{n} {L.interval(x)}" for n, x in X[a].items()))
        assert np.array_equal(X["white"]["before"], X["white, twin"]["before"]) and np.array_equal(X["white"]["before"], X["white, held"]["before"])  # the same Bob until he leaves
        I = np.random.default_rng(0).integers(24, size=(10_000, 24))
        for a, t in (("now", "now, twin"), ("white", "white, twin"), ("white, held", "white, twin")):
            A, T = X[a]["after"], X[t]["after"]
            print(f"{a:12s} kept, against his twin {100 * A.mean() / T.mean():.0f}% [{', '.join(f'{100 * q:.0f}' for q in np.percentile(A[I].mean(1) / T[I].mean(1), [2.5, 97.5]))}] | alone, 30 of 40 before and after: {((right(E[a]['before']) >= 30) & (right(E[a]['after']) >= 30)).sum()} of 24")
        print("held minus white: after", L.interval(X["white, held"]["after"] - X["white"]["after"]), "| other place", L.interval(X["white, held"]["other place"] - X["white"]["other place"]))
