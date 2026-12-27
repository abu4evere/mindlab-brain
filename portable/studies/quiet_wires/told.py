"""What the worm exam tells beside its rules (design/portable_brain/worm_exam_v3.md, "Told, whatever it says"). Nothing here decides anything.
  python told.py run 6 5056 5152 "soft big"
  python told.py show 5056 5152 "soft big"
again   his exam life once more, move for move (it must give the saved exams again), and then it goes on: 1,000 steps at home, where he comes home hungry or not;
        then the good smell of home is the bad one from now on and the other way round: 6,000 steps, exam at home (100 = always what is good NOW)
easy    the same Bob in the same two places, but every smell wakes one kind of receptor of its own"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from night import L, W, by_dice
from which_part import turn

PARTS = ("again", "easy")
TURNED = -.5
file = lambda part, arm, seed: N.OUT / arm.replace(" ", "_") / f"told_{part}_{seed}.json"
lived = lambda a: [100 * a[:, 0].mean(), 1_000 * a[:, 2].mean(), 1_000 * a[:, 3].mean()]   # hunger, good bites, bad bites


def one(job):
    part, arm, seed = job
    life, away, out = N.Worm(seed, arm), by_dice(seed)[1], {}
    if part == "easy":
        life.w.pattern = life.test.pattern = np.eye(4, life.w.pattern.shape[1])
    out["home, last 2,000 of 6,000 steps"] = lived(life.go(W.HOME, 6_000)[-2_000:])
    ex = {"before": life.exam(W.HOME)}
    life.go(W.AWAY, away)
    ex["after"], ex["other place"] = life.exam(W.HOME), life.exam(W.AWAY)
    if part == "again":
        saved = json.loads(N.file("worm", arm, seed).read_text())["exams"]
        assert json.loads(json.dumps(ex)) == saved, ("not the same life", seed)
        b = life.go(W.HOME, 1_000)
        out["home again, first 200"], out["home again, 1,000"] = lived(b[:200]), lived(b)
        for w in (life.w, life.test):
            w.goods = (1 - w.goods[0], w.goods[1])
        ex["turned bad, before he knows"] = life.exam(W.HOME)
        out["turned bad, first 1,000"] = lived(life.go(W.HOME, 1_000))
        out["turned bad, last 2,000 of 6,000"] = lived(life.go(W.HOME, 5_000)[-2_000:])
        ex["turned bad, after 6,000"] = life.exam(W.HOME)
    p = file(part, arm, seed)
    p.with_suffix(".part").write_text(json.dumps({"exams": ex, "lived": out}))
    p.with_suffix(".part").replace(p)


def show(arm, S):
    first = lambda D, n: np.array([d["exams"][n] for d in D], float)[..., 0]
    print(f"{arm}, {len(S)} Bobs ({S[0]}-{S[-1]}); 100 = always the good food, 0 = guessing; 95% interval")
    for part in PARTS:
        D = [json.loads(file(part, arm, s).read_text()) for s in S]
        print({"again": "his exam life, and how it goes on", "easy": "the same places with easy smells"}[part])
        for n in D[0]["exams"]:
            x = first(D, n)
            print(f"  exam   {n:36s} {L.interval(N.bal(x)):24s} rooms without a bite {100 * (x < 0).mean():.0f}%")
        for n in D[0]["lived"]:
            print(f"  lives  {n:36s} hunger {np.mean([d['lived'][n][0] for d in D]):.0f}, good bites of 1,000 steps {np.mean([d['lived'][n][1] for d in D]):.0f}, bad {np.mean([d['lived'][n][2] for d in D]):.0f}")
    W_, T = [json.loads(N.file("worm", arm, s).read_text()) for s in S], [json.loads(N.file("stay", arm, s).read_text()) for s in S]
    b, a, o, w = first(W_, "before"), first(W_, "after"), first(W_, "other place"), first(T, "after")
    t = np.array([turn(s) for s in S])
    ok = ((b == 1).sum(1) >= 30) & ((a == 1).sum(1) >= 30)
    for n, m in (("turned-around worlds (below -0.5)", t < TURNED), ("all other worlds", t >= TURNED)):
        if m.any():
            print(f"{n}: {m.sum()} Bobs; before {N.bal(b)[m].mean():.0f}, after {N.bal(a)[m].mean():.0f}, his twin {N.bal(w)[m].mean():.0f}, other place {N.bal(o)[m].mean():.0f}; 30 of 40 before and after: {ok[m].sum()}")
    print("Bob by Bob: rooms right of 40 before, after, in the other place, his twin | good and bad bites of 1,000 steps | how turned around | alone")
    for i, s in enumerate(S):
        print(f"  {s}  {(b[i] == 1).sum():2d} {(a[i] == 1).sum():2d} {(o[i] == 1).sum():2d} {(w[i] == 1).sum():2d} | {W_[i]['home'][0]:4.0f} {W_[i]['home'][1]:3.0f} | {t[i]:+.2f} | {'yes' if ok[i] else 'no'}")


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "run":
        jobs = [(p, b, s) for b in a[3:] for s in range(int(a[1]), int(a[2])) for p in PARTS if not file(p, b, s).exists()]
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives")
    else:
        for b in a[2:]:
            show(b, range(int(a[0]), int(a[1])))
