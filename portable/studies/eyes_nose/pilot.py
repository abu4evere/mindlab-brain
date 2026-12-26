"""A first look at eyes + nose on spare Bobs (1800 up), before the draft: which body makes the question worth asking? Not a test; nothing is decided by it alone.
Bob is today's Bob (portable/config.py), untouched. Snake as always: 10 x 10, 2 apples, 600 steps, 120 lives, learning on. Read: lives 41-120.
  far   his eyes reach the wall, as always       fog   his eyes reach 2 cells       dark   no eyes at all
  +one  one smell number at the head     +two  two, left and right (a forked tongue)     +ghost  the same nose, but it smells ghosts, not food
  random  random moves on the same boards
A nose is used if the body with it eats more than the same body with the ghost nose. The two senses work together if both beats eyes alone and nose alone.
The hidden apple: on every step where one safe move brings him nearer to the nearest apple and another does not, does he take a nearer one? Counted apart for steps where his
eyes see an apple and steps where they see none, against the share a blind pick among the safe moves would give. A nose that is used shows up in the steps without a seen apple.
python pilot.py 6 32 ; python pilot.py 0 32 only prints"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.body import Obs, check_obs  # noqa: E402,F401
from portable.config import before_here as Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402
from portable.worlds.eyes_nose_snake import EyesNoseSnake  # noqa: E402
from portable.worlds.snake import _DIRS  # noqa: E402

OUT, SEEDS, LIVES, FROM = Path("D:/mindlab/portable/output/eyes_nose_pilot"), range(1800, 1848), 120, 40
ARMS = {"far": (None, "none", 0), "far+one": (None, "one", 0), "far+one ghost": (None, "one", 1), "far+two": (None, "two", 0), "far+two ghost": (None, "two", 1),
        "fog": (2, "none", 0), "fog+one": (2, "one", 0), "fog+one ghost": (2, "one", 1), "fog+two": (2, "two", 0), "fog+two ghost": (2, "two", 1),
        "dark+two": (0, "two", 0), "random": (None, "none", 0)}


def nearer(w):
    """Which of the three moves are safe, and which of those bring the head nearer to the nearest apple (steps on the grid). Never shown to him."""
    r, c = w.snake[0]
    far = lambda y, x: min(abs(y - i) + abs(x - j) for i, j in w.apples)  # noqa: E731
    out = []
    for a in range(3):
        d = _DIRS[(w.heading + a - 1) % 4]
        y, x = r + d[0], c + d[1]
        safe = 0 <= y < w.size and 0 <= x < w.size and (y, x) not in w.snake[:-1]
        out.append((safe, safe and far(y, x) < far(r, c)))
    return out


def one(job):
    arm, seed = job
    sight, nose, ghost = ARMS[arm]
    world, t0, out = EyesNoseSnake(sight, nose, bool(ghost), size=10, n_apples=2, life=600), time.time(), []
    ag, dice = FastAgent(Config(), np.random.default_rng(seed)), np.random.default_rng([seed, 99])
    ag.attach(world)
    for k in range(LIVES):
        obs, n, t = check_obs(world.reset(seed * 1000 + k), world), 0, np.zeros((2, 3))  # rows: no apple seen, apple seen; steps, nearer, nearer by a blind pick
        while not obs.done:
            a = int(dice.integers(3)) if arm == "random" else ag.act(obs)
            if k >= FROM and world.apples:
                m = nearer(world)
                safe, good = sum(x for x, _ in m), sum(y for _, y in m)
                if 0 < good < safe:
                    t[int(any(h[2] == "apple" and (sight is None or h[3] <= sight) for h in world.last_ray_hits))] += 1, m[a][1], good / safe
            nxt = check_obs(world.step(a), world)
            if arm != "random":
                ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        out.append([n, world.apples_eaten, world.death_reason, t.tolist()])
    tmp = OUT / f"{arm}_{seed}.tmp"
    with open(tmp, "w") as f:
        json.dump(dict(arm=arm, seed=seed, lives=out, seconds=round(time.time() - t0)), f)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, OUT / f"{arm}_{seed}.json")
    return arm, seed


def show(n):
    R = {a: {s: json.load(open(p))["lives"] for s in SEEDS[:n] if (p := OUT / f"{a}_{s}.json").exists()} for a in ARMS}
    S = sorted(set.intersection(*(set(x) for x in R.values())))
    if not S:
        return print("no Bob has finished every body yet", {a: len(x) for a, x in R.items()})
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    ap = {a: np.array([np.mean([x[1] for x in R[a][s][FROM:]]) for s in S]) for a in ARMS}
    ci = lambda v: "%+.2f [%+.2f, %+.2f]" % (v.mean(), *np.percentile(v[D].mean(1), [2.5, 97.5]))  # noqa: E731
    print(f"{len(S)} Bobs, lives {FROM + 1}-{LIVES}; 95% intervals over Bobs")
    for a in ARMS:
        L = [x for s in S for x in R[a][s][FROM:]]
        d = [x[2] for x in L]
        print(f"  {a:14s} apples {ap[a].mean():5.2f} | first 20 lives {np.mean([x[1] for s in S for x in R[a][s][:20]]):5.2f}, last 20 {np.mean([x[1] for s in S for x in R[a][s][-20:]]):5.2f} | steps {np.mean([x[0] for x in L]):5.0f} | "
              + ", ".join(f"{k} {100 * d.count(k) / len(d):.0f}%" for k in ("wall", "self", "starved", "survived")))
    T = {a: np.array([np.sum([x[3] for x in R[a][s][FROM:]], 0) for s in S]) for a in ARMS}  # Bob x (unseen, seen) x (steps, nearer, blind pick)
    pull = {a: 100 * (t[..., 1] - t[..., 2]) / np.maximum(t[..., 0], 1) for a, t in T.items()}
    print("  the hidden apple: nearer moves above a blind pick among the safe ones, in points")
    for a, t in T.items():
        print(f"  {a:14s} no apple seen ({100 * t[:, 0, 0].sum() / t[..., 0].sum():3.0f}% of steps): {ci(pull[a][:, 0])}" + ("" if ARMS[a][0] == 0 else f" | apple seen: {ci(pull[a][:, 1])}"))
    for a, z in (("far+one", "far+one ghost"), ("far+two", "far+two ghost"), ("fog+one", "fog+one ghost"), ("fog+two", "fog+two ghost")):
        print(f"  {a:9s} minus {z:14s} no apple seen {ci(pull[a][:, 0] - pull[z][:, 0])}")
    for a, z in (("far+one", "far+one ghost"), ("far+two", "far+two ghost"), ("fog+one", "fog+one ghost"), ("fog+two", "fog+two ghost"), ("far+one", "far"), ("far+two", "far"), ("fog+one", "fog"), ("fog+two", "fog"),
                 ("fog+two", "fog+one"), ("fog+two", "dark+two"), ("fog", "far"), ("dark+two", "random")):
        v = ap[a] - ap[z]
        print(f"  {a:9s} minus {z:14s} {ci(v)}  ({(v > 0).sum()} Bobs up, {(v < 0).sum()} down)")


if __name__ == "__main__":
    n = int(sys.argv[2])
    if int(sys.argv[1]):
        OUT.mkdir(exist_ok=True)
        with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, (a, s)) for s in SEEDS[:n] for a in ARMS if not (OUT / f"{a}_{s}.json").exists()]):
                f.result()
    show(n)
