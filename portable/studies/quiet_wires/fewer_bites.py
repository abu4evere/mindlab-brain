"""Look 59: a Bob who acts with the slow copy scores better in every exam at home, and yet eats fewer good foods in his life. Why? Only watching: his 6,000 steps at home once more, move for move.
  python fewer_bites.py run 6 4120 4264 "soft big" "soft big steady"
  python fewer_bites.py show 4120 4264 "soft big" "soft big steady"
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import night as N
from night import L, W

BINS = (0, .05, .15, .3, .5, 1.01)
file = lambda arm, seed: N.OUT / arm.replace(" ", "_") / f"bites_{seed}.npz"


def one(job):
    arm, seed = job
    life, rows = N.Worm(seed, arm), []
    w, ag, k = life.w, life.ag, 0
    w.place = W.HOME
    while len(rows) < 6_000:
        o, k = w.reset(seed * 10 * 1_000_000 + k), k + 1
        while not o.done and len(rows) < 6_000:
            h, a = w.hunger, ag.act(o)
            x = w.step(a)
            ag.learn(o, a, x)
            rows.append((h, x.done and w.hunger >= 1 - 1e-9, w.ate == w.good, w.ate == 1 - w.good, a, w.stopped, k))
            o = x
    r = np.array(rows, np.float32)
    saved = json.loads(N.file("worm", arm, seed).read_text())["home"]
    assert abs(1_000 * r[-2_000:, 2].mean() - saved[0]) < 1e-3, ("not the same life", seed)
    np.savez_compressed(file(arm, seed), r=r)


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "run":
        jobs = [(b, s) for s in range(int(a[1]), int(a[2])) for b in a[3:] if not file(b, s).exists()]
        with ProcessPoolExecutor(int(a[0])) as ex:
            list(ex.map(one, jobs))
        print("ALL DONE", len(jobs), "lives, all of them the saved lives")
    else:
        S, first = range(int(a[0]), int(a[1])), None
        for b in a[2:]:
            R = np.stack([np.load(file(b, s))["r"] for s in S])[:, -2_000:]
            h, eats = R[..., 0], R[..., 2]
            X = {"hunger, mean (0 to 100)": 100 * h.mean(1), "starved, of 1,000 steps": 1_000 * R[..., 1].mean(1), "good bites": 1_000 * eats.mean(1), "bad bites": 1_000 * R[..., 3].mean(1),
                 "good bites that filled nothing (hunger below 5)": 1_000 * (eats * (h < .05)).mean(1), "good bites when hungry (15 or more)": 1_000 * (eats * (h >= .15)).mean(1),
                 "steps forward, %": 100 * (R[..., 4] == 1).mean(1), "stopped by a wall, %": 100 * R[..., 5].mean(1)}
            first = first or X
            print(f"{b}, {len(S)} old Bobs, the last 2,000 of 6,000 steps at home; in brackets: minus {a[2]}")
            for n, x in X.items():
                print(f"  {n:50s}{x.mean():7.1f}  ({L.interval(x - first[n])})")
            print("  how hungry he is: share of his time, good bites of 1,000 such steps  " + "; ".join(f"{100 * lo:.0f}-{100 * min(hi, 1):.0f}: {100 * ((h >= lo) & (h < hi)).mean():.0f}%, {1_000 * eats[(h >= lo) & (h < hi)].mean():.0f}" for lo, hi in zip(BINS, BINS[1:])))
