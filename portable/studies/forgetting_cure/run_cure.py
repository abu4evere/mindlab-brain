"""One Bob, one arm of "the cure for forgetting" (design/portable_brain/study_forgetting_cure_frozen.md).

  python brain.py             builds the engine (once per machine)
  python run_cure.py run 6    every arm of seeds 3000-3959 with 6 workers. Runs that are done are skipped, so it can be stopped and started again.
  python run_cure.py again 6  24 Bobs drawn by lot live again; every move and the last weights must be the same

School (40 lives of Snake) -> exam -> Button World (whole lives, at least 15,000 steps) -> the same exam -> 10 normal lives at home.
Saved per run: one row per life (part, life, steps, how it ended, apples), every move, the need before it, what each of the three Snake moves would do.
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

from brain import Bob  # noqa: E402  (also puts the repository on the path)
from portable.body import check_obs  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import _DIRS, SnakeWorld  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "forgetting_cure"
SEEDS = range(3000, 3960)
ARMS = {"today": "today", "new": "new", "big": "big", "small": "small", "own": "own", "newborn_new": "new", "newborn_big": "big", "random": None}  # arm -> kind of brain
SCHOOL, LONG, EXAM, HOME = 40, 15_000, 22, 10
PARTS = ("school", "exam after school", "Button World", "exam after Button World", "home")
PHASE = (0, 2, 1, 2, 3)  # which boards each part uses; both exams have the same
ENDS = ("survived", "starved", "wall", "self", "full")
STATE = ("h", "h_slow", "prev_action", "prev_needs", "z", "region")


def board(seed, phase, k):
    """The world seed of life k, as in run_forget.py."""
    return seed * 100 + k if phase == 0 else phase * 100_000_000 + seed * 1000 + k


def fates(w):
    """What each of the three Snake moves would do now: 0 nothing bad, 1 wall, 2 own body."""
    out = []
    for a in range(3):
        h = (w.heading + (-1, 0, 1)[a]) % 4
        r, c = w.snake[0][0] + _DIRS[h][0], w.snake[0][1] + _DIRS[h][1]
        body = w.snake if (r, c) in w.apples else w.snake[:-1]
        out.append(1 if not (0 <= r < w.size and 0 <= c < w.size) else 2 if (r, c) in body else 0)
    return out


def path(out, arm, seed):
    return Path(out) / f"{arm}_{seed}.npz"


def done(p):
    """A run is done when its file opens and is whole."""
    try:
        with np.load(p) as f:
            return len(f["moves"]) == f["lives"][:, 2].sum() and bool(json.loads(str(f["info"])))
    except Exception:
        return False


def run(arm, seed, out=OUT, make=Bob):
    p, t0 = path(out, arm, seed), time.time()
    if done(p):
        return
    snake, buttons, kind = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld(), ARMS[arm]
    ag, dice = make(kind, seed) if kind else None, np.random.default_rng([seed, 99])
    lives, moves, need, fate, extra = [], [], [], [], {}

    def live(part, k):
        w = buttons if part == 2 else snake
        obs, n = check_obs(w.reset(board(seed, PHASE[part], k)), w), 0
        while not obs.done:
            a = ag.act(obs) if ag else int(dice.integers(w.n_actions))
            moves.append(a), need.append(obs.needs[0]), fate.append((9, 9, 9) if part == 2 else fates(w))
            nxt = check_obs(w.step(a), w)
            if ag and ag.learning:
                ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        end = ("starved" if obs.needs[0] >= 1 - 1e-9 else "survived") if part == 2 else w.death_reason
        lives.append((part, k, n, ENDS.index(end), 0 if part == 2 else w.apples_eaten))
        return n

    def exam(part, st):
        """Learning and curiosity off, from the inner state and the dice of the day he left school; afterwards he gets his own back."""
        if ag:
            own = {k: copy.deepcopy(getattr(ag, k)) for k in STATE}, copy.deepcopy(ag.rng.bit_generator.state)
            put(st)
            ag.learning = False
        for k in range(EXAM):
            live(part, k)
        if ag:
            ag.learning = True
            put(own)

    def put(st):
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])

    def weights():
        return {k: {n: a.copy() for n, a in q.items()} for k, q in ag.parts(sid).items()}

    old, st = not arm.startswith("newborn"), None
    if old:
        if ag:
            sid = ag.attach(snake)
            for k in range(SCHOOL):
                live(0, k)
            st, before = ({k: copy.deepcopy(getattr(ag, k)) for k in STATE}, copy.deepcopy(ag.rng.bit_generator.state)), weights()
            school = len(moves)
        exam(1, st)
    if ag:
        ag.attach(buttons)
    n = k = 0
    while n < LONG:
        n, k = n + live(2, k), k + 1
    if old:
        if ag:
            ag.attach(snake)
            now = weights()
            extra["moved"] = {q: float(np.sqrt(sum(((now[q][x] - before[q][x]) ** 2).sum() for x in now[q]) / sum((before[q][x] ** 2).sum() for x in now[q]))) for q in now}
            kept = ag.memory()[2]
            extra["moments"] = [int(kept.sum()), int(kept[:school].sum())]  # in his memory after the trip: all, from school
        exam(3, st)
        for k in range(HOME):
            live(4, k)
    if ag:
        h = hashlib.sha256()
        for i in ag.mine:
            for q in ag.parts(i).values():
                for x in q.values():
                    h.update(np.ascontiguousarray(x).tobytes())
        extra["weights"] = h.hexdigest()
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:  # first whole on the disk, then the name: a crash of the PC never leaves half a run under the right name
        np.savez_compressed(f, lives=np.array(lives, np.int32), moves=np.array(moves, np.uint8), need=np.array(need, np.float32), fate=np.array(fate, np.uint8),
                            info=json.dumps({"arm": arm, "seed": seed, "seconds": round(time.time() - t0, 1)} | extra))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def quiet():
    """The PC stays usable while Bobs live: they give way to other programs."""
    if sys.platform == "win32":
        import ctypes
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def work(jobs, n, out=OUT):
    t0, todo = time.time(), [j for j in jobs if not done(path(out, *j))]
    print(time.strftime("%H:%M:%S"), len(jobs) - len(todo), "runs were done before,", len(todo), "to do", flush=True)
    with ProcessPoolExecutor(n, max_tasks_per_child=40, initializer=quiet) as ex:
        for i, f in enumerate(as_completed([ex.submit(run, a, s, out) for a, s in todo]), 1):
            f.result()
            if i % 80 == 0 or i == len(todo):
                m = (time.time() - t0) / 60
                print(time.strftime("%H:%M:%S"), i, "of", len(todo), f"in {m:.0f} min, about {m / i * (len(todo) - i):.0f} min to go", flush=True)
    print("ALLDONE", flush=True)


def lot():
    """The 24 Bobs who live again."""
    return sorted(int(s) for s in np.random.default_rng(3).choice(np.array(SEEDS), 24, replace=False))


def same(a, b):
    """Two files of the same run: equal in every life, move, need, fate and in the last weights."""
    with np.load(a) as x, np.load(b) as y:
        i, j = (json.loads(str(f["info"])) for f in (x, y))
        i.pop("seconds"), j.pop("seconds")
        return i == j and all(np.array_equal(x[k], y[k]) for k in ("lives", "moves", "need", "fate"))


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2])
    if what == "run":
        work([(a, s) for s in SEEDS for a in ARMS], n)
    elif what == "again":
        jobs, twice = [(a, s) for s in lot() for a in ARMS], OUT.with_name("forgetting_cure_again")
        assert all(done(path(OUT, *j)) for j in jobs), "first the whole run"
        work(jobs, n, twice)
        bad = [j for j in jobs if not same(path(OUT, *j), path(twice, *j))]
        print(f"lived again: {len(jobs)} runs of {len(lot())} Bobs, different: {bad or 'none'}")
