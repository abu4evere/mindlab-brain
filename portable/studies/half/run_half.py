"""The real test (design/portable_brain/study_who_lives_best_frozen.md): one Bob, one arm. Not one new Bob is born before the plan is locked (the runner looks for the tag).

  python here.py build           builds the engine (once per machine)
  python run_half.py run 6       every arm of every Bob with 6 workers, then the newborns and the Bobs whose hunger lies; what is done is skipped
  python run_half.py again 6     24 Bobs drawn by lot live again; every move and the last weights must be the same
Nothing about the results is printed, only how many lives are done."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

import here as N

K, R = N.K, N.K.R
TAG = "half-test-frozen"
SEEDS = range(4336, 5056)  # 720 new Bobs
CAND = "here"              # the candidate, by the rule of look 32
ARMS = (CAND, "new", "today", "random")
ROUNDS = 4
TRIAL = SEEDS[:48]         # these also as newborns and with a hunger that lies through school
OUT = K.OUT.with_name("half_test")


def random_life(seed, out, rounds):
    """Random moves on the boards of the exam and of the lives at home."""
    p, t0 = R.path(out, "random", seed), time.time()
    if R.done(p):
        return
    w, dice, lives, moves, need = K.W.SnakeWorld(size=10, n_apples=2, life=600), np.random.default_rng([seed, 99]), [], [], []
    for part, n in ((1, R.EXAM), (4, R.HOME * rounds)):
        for k in range(n):
            o, m = w.reset(R.board(seed, R.PHASE[part], k)), 0
            while not o.done:
                a = int(dice.integers(w.n_actions))
                moves.append(a), need.append(o.needs[0])
                o, m = w.step(a), m + 1
            lives.append((part, k, m, R.ENDS.index(w.death_reason), w.apples_eaten))
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".tmp"), "wb") as f:
        np.savez_compressed(f, lives=np.array(lives, np.int32), moves=np.array(moves, np.uint8), need=np.array(need, np.float32), info=json.dumps({"arm": "random", "seed": seed, "rounds": rounds, "seconds": round(time.time() - t0, 1)}))
        f.flush()
        os.fsync(f.fileno())
    os.replace(p.with_suffix(".tmp"), p)


def trial_path(out, what, seed):
    return Path(out) / "trial" / f"{CAND}_{what}_{seed}.json"


def is_done(out, arm, seed):
    return trial_path(out, arm, seed).exists() if arm in ("newborn", "liar") else R.done(R.path(out, arm, seed))


def run(arm, seed, out=OUT, rounds=ROUNDS):
    if arm in ("newborn", "liar"):
        K.W.liar(CAND, arm, seed, out)
    elif arm == "random":
        random_life(seed, out, rounds)
    else:
        N.trips(arm, seed, out, rounds)


def work(jobs, n, out=OUT, rounds=ROUNDS):
    t0, todo = time.time(), [j for j in jobs if not is_done(out, *j)]
    print(time.strftime("%H:%M:%S"), len(jobs) - len(todo), "were done before,", len(todo), "to do", flush=True)
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(run, a, s, out, rounds) for a, s in todo]), 1):
            f.result()
            if i % 48 == 0 or i == len(todo):
                m = (time.time() - t0) / 60
                print(time.strftime("%H:%M:%S"), i, "of", len(todo), f"in {m:.0f} min, about {m / i * (len(todo) - i):.0f} min to go", flush=True)
    print("ALLDONE", flush=True)


def same(a, b):
    with np.load(a) as x, np.load(b) as y:
        i, j = (json.loads(str(f["info"])) for f in (x, y))
        i.pop("seconds"), j.pop("seconds")
        return i == j and all(np.array_equal(x[k], y[k]) for k in ("lives", "moves", "need"))


def lot(seeds=SEEDS, n=24):
    return sorted(int(s) for s in np.random.default_rng(3).choice(np.array(seeds), n, replace=False))


if __name__ == "__main__":
    assert subprocess.run(["git", "tag", "-l", TAG], capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip() == TAG, "the plan is not locked: no new Bob is born"
    what, n = sys.argv[1], int(sys.argv[2])
    if what == "run":
        work([(a, s) for s in SEEDS for a in ARMS] + [(a, s) for s in TRIAL for a in ("newborn", "liar")], n)
    elif what == "again":
        jobs, twice = [(a, s) for s in lot() for a in ARMS], OUT.with_name("half_test_again")
        assert all(R.done(R.path(OUT, *j)) for j in jobs), "first the whole run"
        work(jobs, n, twice)
        print(f"lived again: {len(jobs)} lives of {len(lot())} Bobs, different: {[j for j in jobs if not same(R.path(OUT, *j), R.path(twice, *j))] or 'none'}")
