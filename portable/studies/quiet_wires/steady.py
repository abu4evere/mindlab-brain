"""Look 57, part 1: is it the wobble of his last lessons that costs him a few rooms? The check's Bobs live the same lives again (they must give the saved exams again). Beside them runs a slow copy of what he knows: the average of his wires over about his last t steps. Only for an exam the copy is put in. Nothing of this is in Bob yet.
  python steady.py run 6 4120 4264 "soft big"
  python steady.py show 4120 4264 "soft big"
know t    the average of his know-how (predictor, need head, scorer) only
all t     the average of everything: how the senses are taken apart, senses part, know-how"""
import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from night import L, W, by_dice
from which_part import wires

WAYS = {"as he is": None, "know 300": ("know", 300), "know 1000": ("know", 1_000), "know 3000": ("know", 3_000), "all 300": ("all", 300), "all 1000": ("all", 1_000), "all 3000": ("all", 3_000)}
EVERY = 10
file = lambda arm, seed: N.OUT / arm.replace(" ", "_") / f"steady_{seed}.json"


class Slow:
    def __init__(self, ag):
        w = {**wires(ag), "eye": [ag.ways[0].felt, ag.ways[0].T]}
        self.now = {"know": w["know"], "all": w["know"] + w["senses"] + w["eye"]}
        self.mean, self.n, self.learn = {t: [x.copy() for x in self.now["all"]] for t in (300, 1_000, 3_000)}, 0, ag.learn
        ag.learn = self.step

    def step(self, *a):
        self.learn(*a)
        self.n += 1
        if self.n % EVERY == 0:
            for t, m in self.mean.items():
                f = max(1 - math.exp(-EVERY / t), EVERY / self.n)           # early on: the plain average of all he has lived
                for x, y in zip(m, self.now["all"]):
                    x += f * (y - x)

    def exams(self, life, place):
        own, out = [x.copy() for x in self.now["all"]], {}
        for name, way in WAYS.items():
            if way:
                for x, y in zip(self.now[way[0]], self.mean[way[1]]):       # "know" is the first part of "all"
                    x[...] = y
            out[name] = [q[0] for q in life.exam(place)]
            for x, y in zip(self.now["all"], own):
                x[...] = y
        return out


def one(job):
    arm, seed = job
    life, out = N.Worm(seed, arm), {}
    slow = Slow(life.ag)
    life.go(W.HOME, 6_000)
    out["before"] = slow.exams(life, W.HOME)
    life.go(W.AWAY, by_dice(seed)[1])
    out["after"], out["other place"] = slow.exams(life, W.HOME), slow.exams(life, W.AWAY)
    saved = json.loads(N.file("worm", arm, seed).read_text())["exams"]
    assert all(out[n]["as he is"] == [x[0] for x in saved[n]] for n in out), ("not the same life", seed)
    p = file(arm, seed)
    p.with_suffix(".part").write_text(json.dumps(out))
    p.with_suffix(".part").replace(p)


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "run":
        jobs = [(b, s) for b in a[3:] for s in range(int(a[1]), int(a[2])) if not file(b, s).exists()]
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives, all of them the saved lives, exam by exam")
    else:
        for b in a[2:]:
            S = range(int(a[0]), int(a[1]))
            D = [json.loads(file(b, s).read_text()) for s in S]
            X = {(n, k): np.array([d[k][n] for d in D]) for n in WAYS for k in D[0]}
            ok = {n: 100.0 * (((X[n, "before"] == 1).sum(1) >= 30) & ((X[n, "after"] == 1).sum(1) >= 30)) for n in WAYS}
            print(f"{b}, {len(S)} old Bobs; in brackets: minus as he is, 95% interval")
            for n in WAYS:
                print(f"{n:10s}" + "".join(f" | {k} {N.bal(X[n, k]).mean():.1f} ({L.interval(N.bal(X[n, k]) - N.bal(X['as he is', k]))})" for k in D[0]) + f" | alone {ok[n].mean():.1f} ({L.interval(ok[n] - ok['as he is'])})")
