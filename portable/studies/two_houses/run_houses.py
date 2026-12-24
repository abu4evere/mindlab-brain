"""Two houses, step 1 (design/portable_brain/study_two_houses_frozen.md): one Bob, one arm.

  python run_houses.py run 6 1    every arm of the first try (seeds 4000-4047, 15,000 steps per house) with 6 workers; runs that are done are skipped
  python run_houses.py run 6 2    the one second try, only for the version that failed rule 1 (seeds 4048-4095, 30,000 steps per house): NEW, 23 Dec 2026
  python run_houses.py again 6 1  8 Bobs drawn by lot live again; every move and the last weights must be the same

BOB: house A -> exam 1 -> house B -> exam 2 -> 10 normal lives in A.  STAYED: A -> exam 1 -> A -> exam 2.  NEWBORN and RANDOM: the exam once.
An exam is taken by a copy (a second Bob who gets his weights, his inner state and his dice), learning off; the Bob who lives on is not touched.
Nothing about the results is printed, only how many runs are done."""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import copy  # noqa: E402
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "forgetting_cure"))
from brain import Bob  # noqa: E402  (also puts the repository on the path)
from portable.body import check_obs  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "two_houses"
TRIES = {1: (range(4000, 4048), 15_000), 2: (range(4048, 4096), 30_000)}
ARMS = [(v, a) for v in ("today", "new") for a in ("bob", "stayed", "newborn")] + [("random", "random")]
WHO = {1: ("today", "new", "random"), 2: ("new", "random")}  # which versions live in which try
ROOMS, HOME = 20, 10
PARTS = ("first house", "exam 1 in A", "exam 1 in B", "second house", "exam 2 in A", "exam 2 in B", "exam 2 in A, old senses", "exam 2 in A, old know-how", "home")
STATE = ("h", "h_slow", "prev_action", "prev_needs", "z", "region")
SENSES, KNOWHOW = ("senses", "in-and-out part"), ("predictor", "need head", "scorer")


def homes(seed):
    """House A and house B of this Bob, each (wall look, good food); the four kinds of home take turns."""
    a = seed % 2, seed // 2 % 2
    return a, (1 - a[0], 1 - a[1])


def room(seed, what, k):
    """The seed of a room: what 0 = first house, 1 = second house, 2 = home, 3 = exam."""
    return (seed * 10 + what) * 1_000_000 + k


def path(out, version, arm, seed):
    return Path(out) / f"{version}_{arm}_{seed}.npz"


def done(p):
    try:
        with np.load(p) as f:
            return len(f["moves"]) == f["lives"][:, 5].sum() and bool(json.loads(str(f["info"])))
    except Exception:
        return False


def run(version, arm, seed, steps, out=OUT, rooms=ROOMS, make=Bob):
    p, t0 = path(out, version, arm, seed), time.time()
    if done(p):
        return
    A, B = homes(seed)
    world, test, dice = TwoHouses(), TwoHouses(), np.random.default_rng([seed, 99])
    lives, moves, need, ate, info = [], [], [], [], {}

    def live(who, w, part, k, house, twin=False):
        """One life; `who` is a Bob, or None for random moves."""
        (w.look, w.good), w.twin = house, twin
        obs, n, bites = check_obs(w.reset(room(seed, 3 if part in (1, 2, 4, 5, 6, 7) else {0: 0, 3: 1, 8: 2}[part], k)), w), 0, []
        while not obs.done:
            a = who.act(obs) if who else int(dice.integers(3))
            moves.append(a), need.append(obs.needs[0])
            nxt = check_obs(w.step(a), w)
            ate.append(w.ate + 1)
            if w.ate >= 0:
                bites.append(w.ate == w.good)
            if who and who.learning:
                who.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        lives.append((part, k, twin, *house, n, obs.needs[0] >= 1 - 1e-9, sum(bites), len(bites) - sum(bites), bites[0] if bites else -1))
        return n

    def weights(ag):
        return {k: {n: a.copy() for n, a in q.items()} for k, q in ag.parts(0).items()}

    def state(ag):
        return {k: copy.deepcopy(getattr(ag, k)) for k in STATE}, copy.deepcopy(ag.rng.bit_generator.state)

    def exam(part, house, w=None, st=None):
        """40 rooms by a copy with the weights w. Every room starts from the same inner state and dice."""
        if w is None:
            c = None
        else:
            c = make(version, seed)
            assert c.attach(test) == 0
            c.learning = False
            for q, mine in c.parts(0).items():
                assert mine.keys() == w[q].keys()
                for n, a in mine.items():
                    a[...] = w[q][n]
        for k in range(rooms):
            for twin in (False, True):
                if c:
                    for q, v in st[0].items():
                        setattr(c, q, copy.deepcopy(v))
                    c.rng.bit_generator.state = copy.deepcopy(st[1])
                live(c, test, part, k, house, twin)

    def stay(ag, part, house):
        n = k = 0
        while n < steps:
            n, k = n + live(ag, world, part, k, house), k + 1
        return n

    if arm == "random":
        exam(1, A), exam(2, B)
    else:
        ag = make(version, seed)
        assert ag.attach(world) == 0
        if arm != "newborn":
            first = stay(ag, 0, A)
        w1, st = weights(ag), state(ag)
        exam(1, A, w1, st), exam(2, B, w1, st)
        if arm != "newborn":
            stay(ag, 3, B if arm == "bob" else A)
            w2, st, kept = weights(ag), state(ag), ag.memory()[2]
            info["first"], info["kept"] = first, np.packbits(kept).tobytes().hex()  # his memory when he comes home: which moments he still has
            exam(4, A, w2, st), exam(5, B, w2, st)
        if arm == "bob":
            exam(6, A, w2 | {q: w1[q] for q in SENSES}, st), exam(7, A, w2 | {q: w1[q] for q in KNOWHOW}, st)
            for k in range(HOME):
                live(ag, world, 8, k, A)
        h = hashlib.sha256()
        for q in weights(ag).values():
            for x in q.values():
                h.update(np.ascontiguousarray(x).tobytes())
        info["weights"] = h.hexdigest()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:  # first whole on the disk, then the name
        np.savez_compressed(f, lives=np.array(lives, np.int32), moves=np.array(moves, np.uint8), need=np.array(need, np.float32), ate=np.array(ate, np.uint8),
                            info=json.dumps({"version": version, "arm": arm, "seed": seed, "steps": steps, "seconds": round(time.time() - t0, 1)} | info))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def work(jobs, n, steps, out=OUT):
    t0, todo = time.time(), [j for j in jobs if not done(path(out, *j))]
    print(time.strftime("%H:%M:%S"), len(jobs) - len(todo), "runs were done before,", len(todo), "to do", flush=True)
    with ProcessPoolExecutor(n, max_tasks_per_child=40) as ex:
        for i, f in enumerate(as_completed([ex.submit(run, *j, steps, out) for j in todo]), 1):
            f.result()
            if i % 48 == 0 or i == len(todo):
                m = (time.time() - t0) / 60
                print(time.strftime("%H:%M:%S"), i, "of", len(todo), f"in {m:.0f} min, about {m / i * (len(todo) - i):.0f} min to go", flush=True)
    print("ALLDONE", flush=True)


def same(a, b):
    with np.load(a) as x, np.load(b) as y:
        i, j = (json.loads(str(f["info"])) for f in (x, y))
        i.pop("seconds"), j.pop("seconds")
        return i == j and all(np.array_equal(x[k], y[k]) for k in ("lives", "moves", "need", "ate"))


if __name__ == "__main__":
    what, n, (seeds, steps) = sys.argv[1], int(sys.argv[2]), TRIES[int(sys.argv[3])]
    arms = [(v, a) for v, a in ARMS if v in WHO[int(sys.argv[3])]]
    if what == "run":
        work([(v, a, s) for s in seeds for v, a in arms], n, steps)
    elif what == "again":
        lot = sorted(int(s) for s in np.random.default_rng(3).choice(np.array(seeds), 8, replace=False))
        jobs, twice = [(v, a, s) for s in lot for v, a in arms], OUT.with_name("two_houses_again")
        assert all(done(path(OUT, *j)) for j in jobs), "first the whole run"
        work(jobs, n, steps, twice)
        print(f"lived again: {len(jobs)} runs of {len(lot)} Bobs, different: {[j for j in jobs if not same(path(OUT, *j), path(twice, *j))] or 'none'}")
