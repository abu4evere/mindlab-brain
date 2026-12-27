"""Look 49, only to find the reason: when he comes home from the other place, is home gone, or is it only not worked in again? He lies still and relives (his own memories, his own way of picking them; no new step is lived), then sits the exam again.
  python why.py run 6 4400 4424 "quiet dream"
  python why.py show 4400 4424 "quiet dream"
as he is, after 3,000 steps' worth of reliving, after 12,000. Then two brains that relive ONLY moments of home (we pick them: a crutch, only to see how much his wires could hold)."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from night import L, W, by_dice

file = lambda arm, seed: N.OUT / arm.replace(" ", "_") / f"why_{seed}.json"


def sleep(ag, steps):
    L_, k = ag._L, ag.cfg.replay_batch
    p = N.brain.engine._p
    recent, whole = map(int, ag._sizes)
    for _ in range(steps):
        old = ag.rng.random(k) < ag.cfg.replay_old_share
        m = int(old.sum())
        u = ag.rng.random(m) if m else np.zeros(1)
        rec = ag.rng.integers(0, recent, size=k - m) if m < k else np.zeros(1, np.int64)
        uni = ag.rng.integers(0, whole, size=k)
        L_.pb_learn3(ag._c, k, p(old), p(u), p(rec), p(uni))


def one(job):
    arm, seed = job
    life, away, out = N.Worm(seed, arm), by_dice(seed)[1], {}
    life.go(W.HOME, 6_000)
    out["before"] = life.exam(W.HOME)
    life.go(W.AWAY, away)
    out["as he is"], out["other, as he is"] = life.exam(W.HOME), life.exam(W.AWAY)
    sleep(life.ag, 3_000)
    out["relived 3,000"], out["other, relived 3,000"] = life.exam(W.HOME), life.exam(W.AWAY)
    sleep(life.ag, 9_000)
    out["relived 12,000"], out["other, relived 12,000"] = life.exam(W.HOME), life.exam(W.AWAY)
    file(arm, seed).write_text(json.dumps(out))


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "run":
        jobs = [(arm, s) for arm in a[3:] for s in range(int(a[1]), int(a[2])) if not file(arm, s).exists()]
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs))
    else:
        for arm in a[2:]:
            D = [json.loads(file(arm, s).read_text()) for s in range(int(a[0]), int(a[1]))]
            print(arm, "|", " | ".join(f"{n} {L.interval(N.bal(np.array([d[n] for d in D], float)[..., 0]))}" for n in D[0]))
