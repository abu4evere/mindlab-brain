"""One Bob, one arm of "Does Bob forget danger?" (design/portable_brain/study_forget_danger_frozen.md). Nothing about Bob changes.

  python run_forget.py test 7        all arms of seeds 1200-1295 with 7 workers (needs the pilot's width.json)
  python run_forget.py pilot 7       school and the wide board only, seeds 1190-1197, widths 40, 60, 80; never an exam

Phases: 0 school, 1 the long time, 2 the exam (learning and curiosity off), 3 normal lives. One row per step: phase, life, step,
action, what each of the three moves would do (0 nothing bad, 1 wall, 2 own body, -1 Button World), need before the step; then, in the
exam and at every crash: the change of need he expected from each move, and his plan's score of each move without curiosity.
Finished runs are skipped. No outcome is printed."""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import hashlib  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.agent import _ModelView  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.config import before_here as Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import _DIRS, SnakeWorld  # noqa: E402

OUT = Path("D:/mindlab/portable/output/forget_danger")
SEEDS, PILOT = range(1200, 1296), range(1190, 1198)
ARMS = ("twin", "home", "away", "open", "newborn", "random")
SCHOOL, LONG, EXAM, AFTER, WIDTHS = 40, 15_000, 22, 10, (40, 60, 80)
CODE = {"safe": 0, "wall": 1, "self": 2}


def board(seed, phase, k):
    """The world seed of life k. School as in every Snake run before; the rest never overlaps with it."""
    return seed * 100 + k if phase == 0 else phase * 100_000_000 + seed * 1000 + k


def fates(w):
    out = []
    for a in range(3):
        h = (w.heading + (-1, 0, 1)[a]) % 4
        r, c = w.snake[0][0] + _DIRS[h][0], w.snake[0][1] + _DIRS[h][1]
        body = w.snake if (r, c) in w.apples else w.snake[:-1]
        out.append(1 if not (0 <= r < w.size and 0 <= c < w.size) else 2 if (r, c) in body else 0)
    return out


def expects(ag, z, needs):
    """What he expects now of each Snake move: the change of need, and his plan's score without curiosity."""
    b = ag._bundles[ag._attached_id]
    mv, needs = _ModelView(ag.model, b.head), np.array(needs, np.float64)
    return [float(mv.predict(z, b.adapter.act_emb[a])[1][0]) for a in range(3)] + [float(x) for x in ag.scores(z, needs, np.zeros(3))]


def code_of(ag, steps):
    """His code after living these steps (senses, action before, change of need before), starting from an empty code."""
    ad, h = ag._bundles[ag._attached_id].adapter, np.zeros(ag.cfg.d_z)
    for s, prev, d in steps:
        h = ag.encoder.peek(ad, s, None if prev < 0 else prev, d, h)
    return h


def walk(col, wall=True, far=7):
    """look_inside's made-up walk: straight up a column to the wall (or the first view repeated: the wall stays far)."""
    w = SnakeWorld(size=10, n_apples=2, life=600)
    w.reset(0)
    w.heading, w.apples, w._hunger = 0, [], 0.3
    w.snake = [(far - 1 + i, col) for i in range(3)]
    obs = [w._obs()] + [w.step(1) for _ in range(far - 1)]
    assert not obs[-1].done and fates(w)[1] == 1
    return [((o if wall else obs[0]).senses, -1 if i == 0 else 1, np.zeros(1) if i == 0 else o.needs - obs[i - 1].needs) for i, o in enumerate(obs)], obs[-1].needs


def look(ag, moments):
    """Read-only. Per made-up walk (kind 0 wall, 1 wall far) and per real moment of his school (2 before a wall crash, 3 before a
    body crash, 4 beside a wall and nothing happened): kind, move, true change of need, how good the place feels, what he expects."""
    out = []
    for kind in (0, 1):
        for col in range(2, 8):
            steps, needs = walk(col, kind == 0)
            z = code_of(ag, steps)
            out.append([kind, 1, 1 - needs[0], ag.value.v(z)] + expects(ag, z, needs))
    for kind, a, jump, steps, needs in moments:
        z = code_of(ag, steps)
        out.append([kind, a, jump, ag.value.v(z)] + expects(ag, z, needs))
    return out


def pick(stream, seed):
    """Up to 20 of each kind, the latest crashes (a safe move was left), and 20 drawn quiet moments beside a wall."""
    ok = [i for i, s in enumerate(stream) if i >= 16 and 0 in s[5]]
    wall = [i for i in ok if s_fate(stream[i]) == 1][-20:]
    own = [i for i in ok if s_fate(stream[i]) == 2][-20:]
    calm = [i for i in ok if s_fate(stream[i]) == 0 and 1 in stream[i][5]]
    calm = sorted(int(x) for x in np.random.default_rng([seed, 7]).permutation(calm)[:20])
    return [(kind, stream[i][3], 1 - stream[i][4][0] if kind < 4 else stream[i][6], [s[:3] for s in stream[i - 16:i + 1]], stream[i][4])
            for kind, I in ((2, wall), (3, own), (4, calm)) for i in I]


def s_fate(s):
    return s[5][s[3]]


def run(arm, seed, width=None, out=OUT, pilot=False):
    p = Path(out) / (f"open{width}_{seed}.npz" if pilot else f"{arm}_{seed}.npz")
    if p.exists():
        return
    t0, snake, buttons = time.time(), SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld()
    ag, dice = None if arm == "random" else FastAgent(Config(), np.random.default_rng(seed)), np.random.default_rng([seed, 99])
    assert ag is None or (ag.cfg.lp_wake, ag.cfg.lp_stale_t) == ("stale", 300)
    rows, lives, stream, looks, memory = [], [], [], [], []

    def live(phase, k, w):
        obs, n, big = check_obs(w.reset(board(seed, phase, k)), w), 0, w is snake
        while True:
            a = ag.act(obs) if ag else int(dice.integers(w.n_actions))
            f = fates(w) if big else (-1, -1, -1)
            nxt = check_obs(w.step(a), w)
            told = ag is not None and big and (phase == 2 or f[a] > 0)
            rows.append([phase, k, n, a, *f, obs.needs[0]] + (expects(ag, ag.z, obs.needs) if told else [np.nan] * 6))
            if phase == 0 and ag:
                q = ag._pending
                stream.append((obs.senses, q["prev"], q["dneeds"].copy(), a, obs.needs, f, float(nxt.needs[0] - obs.needs[0])))
            if ag and ag.learning:
                ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
            if obs.done:
                break
        end = w.death_reason if big else "starved" if obs.needs[0] >= 1 - 1e-9 else "survived"
        lives.append({"phase": phase, "life": k, "steps": n, "end": end, "apples": w.apples_eaten if big else None, "size": w.size if big else None})
        return n

    def count():
        m, v, kept = ag.memory()
        c = np.array([i for i, s in enumerate(stream) if s_fate(s) > 0], int)
        memory.append([len(m), len(c), int(kept[c].sum()), int(m[c].sum()), int(v[c].sum())])

    if ag:
        ag.attach(snake)
    if arm not in ("newborn", "random"):
        for k in range(SCHOOL):
            live(0, k, snake)
        moments = pick(stream, seed)
        looks.append(look(ag, moments)), count()
    if arm in ("home", "away", "open"):
        w = buttons if arm == "away" else snake
        if arm == "away":
            ag.attach(buttons)
        if arm == "open":
            snake.size, snake.n_apples = width, 2 * width * width // 100
        k = steps = 0
        while steps < LONG:
            steps, k = steps + live(1, k, w), k + 1
            count()
        snake.size, snake.n_apples = 10, 2
        ag.attach(snake)
        looks.append(look(ag, moments))
    if not pilot:
        if ag:
            ag.learning = False
        for k in range(EXAM):
            live(2, k, snake)
        if ag:
            ag.learning = True
        for k in range(AFTER):
            live(3, k, snake)
    R = np.array(rows, np.float32)
    school = R[R[:, 0] == 0]
    info = {"arm": arm, "seed": seed, "width": width if arm == "open" else None, "lives": lives, "seconds": round(time.time() - t0),
            "school": hashlib.sha256(np.nan_to_num(school, nan=-9).tobytes()).hexdigest() if len(school) else None}
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p, rows=R, looks=np.array(looks, np.float32), memory=np.array(memory, np.int64), info=json.dumps(info))


def job(x):
    run(*x[:2], **x[2])
    return x[:2]


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2])
    if what == "pilot":
        jobs = [("open", s, dict(width=w, out=str(OUT / "pilot"), pilot=True)) for w in reversed(WIDTHS) for s in PILOT]
    else:
        width = json.loads((OUT / "pilot" / "width.json").read_text())["width"]
        jobs = [(arm, s, dict(width=width)) for s in SEEDS for arm in ("open", "home", "away", "twin", "newborn", "random") if arm != "open" or width]
    t0 = time.time()
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0 or i == len(jobs):
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"{(time.time() - t0) / 60:.1f} min", flush=True)
    print("ALLDONE", flush=True)
