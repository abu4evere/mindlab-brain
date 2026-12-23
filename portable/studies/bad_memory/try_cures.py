"""Third look, for choosing a cure to draft: same new Bobs (1400-1447) and same exam as which_part.py. School is untouched; only the long time in
Button World differs. A pilot on spare Bobs, not a test: the cure that looks best here must be tested again on Bobs never used before.
  old      the part that predicts draws all its relived moments from the whole memory (today: half from the last 500 steps)
  more     he relives 64 moments a step instead of 16
  senses   his senses part relives too: after every 16 new steps, 16 steps in a row of school (today it learns only from what he lives now)
  both     old + senses          all3   old + more + senses
  even     the part that predicts draws half its relived moments evenly from the whole memory, instead of by surprise and pain (half stays: the last 500)
  even1    all of them evenly from the whole memory             evenS, even1S   the same two, with senses
  The even draws need one line in a copy of the engine (output/pilot_core), so the real engine is untouched. Build it once with
  python -c "import try_cures; try_cures.pilot_engine()"
old, senses and both were stopped after 15-16 Bobs.
python try_cures.py 7 old senses both   (then the slower ones: python try_cures.py 7 more all3); python try_cures.py 0 only prints"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import copy  # noqa: E402
import ctypes
import dataclasses
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

import which_part as w
from run_forget import EXAM, LONG, SCHOOL, ButtonWorld, Config, FastAgent, SnakeWorld, board, check_obs, fates
from portable.fast import build, engine
from portable.fast.engine import _p

OUT = "D:/mindlab/portable/output/try_cures.json"
ARMS = {"old": (1.0, 16, 0), "senses": (0.5, 16, 1), "both": (1.0, 16, 1), "more": (0.5, 64, 0), "all3": (1.0, 64, 1),
        "even": (0.5, 16, 0, 2), "even1": (1.0, 16, 0, 2), "evenS": (0.5, 16, 1, 2), "even1S": (1.0, 16, 1, 2)}
PILOT = Path("D:/mindlab/portable/output/pilot_core")


def pilot_engine():
    """A copy of the engine with one more way to draw: old[i] == 2 takes a moment evenly from the whole memory."""
    PILOT.mkdir(exist_ok=True)
    src = (Path(engine.__file__).parent / "core.cpp").read_text(encoding="utf-8")
    line = "        if (cum.empty()) { cum.resize(W);"
    assert src.count(line) == 1
    (PILOT / "core.cpp").write_text(src.replace(line, "        if (old[i] == 2) { pick[i] = c->whole(std::min(W - 1, (size_t)(u[io++] * W))); continue; }\n" + line), encoding="utf-8")
    build.HERE = PILOT
    build.build(PILOT / "libpbrain.dll")


class Even:
    """The engine, but every draw by priority becomes an even draw while `on`."""
    def __init__(self, L):
        self.L, self.on = L, False

    def __getattr__(self, name):
        return getattr(self.L, name)

    def pb_learn3(self, c, k, old, u, rec, uni):
        if self.on:
            np.ctypeslib.as_array((ctypes.c_uint8 * k).from_address(old))[:] *= 2
        self.L.pb_learn3(c, k, old, u, rec, uni)


def one(job):
    arm, seed = job
    share, batch, sense, even = (*ARMS[arm], 1)[:4]
    if even == 2:
        engine.LIB, engine._lib = PILOT / "libpbrain.dll", None
    snake, buttons, t0 = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld(), time.time()
    ag, tape, pickr = FastAgent(Config(), np.random.default_rng(seed)), [], np.random.default_rng([seed, 55])
    ag._L = Even(ag._L)
    sid, acts = ag.attach(snake), 0

    def relive():
        i = int(pickr.integers(len(tape) - 15))
        h, hs, x, y = tape[i][3], ag.h_slow.copy(), np.zeros(ag.cfg.d_z), np.zeros(ag.cfg.d_z)
        for j in range(16):
            s, prev, d, _ = tape[i + j]
            loss = ag._L.pb_act(ag._c, ag._cbody[sid], 1, prev, _p(s), _p(d), _p(h), _p(hs), _p(x), _p(y))
            h = x.copy()
        assert loss >= 0, "the relived window was not learned as one piece"

    def live(phase, k, world):
        nonlocal acts
        obs, n = check_obs(world.reset(board(seed, phase, k)), world), 0
        while not obs.done:
            a = ag.act(obs)
            q = ag._pending
            if phase == 0:
                tape.append((np.array(obs.senses, np.float64), q["prev"], q["dneeds"].copy(), q["h_prev"].copy()))
            nxt = check_obs(world.step(a), world)
            ag.learn(obs, a, nxt)
            if phase == 1:
                acts += 1
                if sense and acts % 16 == 0:
                    relive()
            obs, n = nxt, n + 1
        return n, obs.needs[0] < 1 - 1e-9

    for k in range(SCHOOL):
        live(0, k, snake)
    st, rng = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
    ag.attach(buttons)
    ag.cfg = dataclasses.replace(ag.cfg, replay_old_share=share, replay_batch=batch)
    ag._L.on = even == 2
    n = k = ok = 0
    while n < LONG:
        m, alive = live(1, k, buttons)
        n, k, ok = n + m, k + 1, ok + alive
    ag.attach(snake)
    for q, v in st.items():
        setattr(ag, q, v)
    ag.rng.bit_generator.state = rng
    ag.learning, r = False, np.zeros(6)
    for i in range(EXAM):
        obs = check_obs(snake.reset(board(seed, 2, i)), snake)
        while not obs.done:
            a = ag.act(obs)
            if i >= 2:
                f = fates(snake)
                safe = 0 in f
                r += [safe and 1 in f, safe and f[a] == 1, safe and 2 in f, safe and f[a] == 2, 0, 1]
            obs = check_obs(snake.step(a), snake)
        if i >= 2:
            r[4] += snake.apples_eaten
    return arm, seed, r.tolist(), [k, int(ok)], time.time() - t0


def show(res):
    first = json.load(open("D:/mindlab/portable/output/which_part.json"))
    for arm in ARMS:
        S = sorted(int(s) for s in res.get(arm, {}))
        if not S:
            continue
        D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
        x, L = np.array([res[arm][str(s)][0] for s in S]), np.array([res[arm][str(s)][1] for s in S])
        s = x.sum(0)
        t = f"{arm:7s} {len(S)} Bobs | wall {1000 * s[1] / s[0]:5.1f} | body {1000 * s[3] / s[2]:5.1f} | apples {s[4] / len(S) / (EXAM - 2):4.2f} | Button World survived {100 * L[:, 1].sum() / L[:, 0].sum():.1f}%"
        for ref in ("away", "twin"):
            y = np.array([first[str(q)][ref] for q in S])
            q = np.percentile(1000 * x[D, 1].sum(1) / x[D, 0].sum(1) - 1000 * y[D, 1].sum(1) / y[D, 0].sum(1), [2.5, 97.5])
            u = np.percentile((x[D, 4] - y[D, 4]).mean(1) / (EXAM - 2), [2.5, 97.5])
            t += f"\n        minus {ref}: wall {1000 * s[1] / s[0] - 1000 * y[:, 1].sum() / y[:, 0].sum():+6.1f} [{q[0]:+.1f}, {q[1]:+.1f}] | apples {(x[:, 4] - y[:, 4]).mean() / (EXAM - 2):+.2f} [{u[0]:+.2f}, {u[1]:+.2f}]"
        print(t + f" | {np.mean([res[arm][str(q)][2] for q in S]):.0f} s a Bob")


if __name__ == "__main__":
    res = {a: {} for a in ARMS} | (json.load(open(OUT)) if os.path.exists(OUT) else {})
    todo = [(a, s) for s in w.SEEDS for a in sys.argv[2:] if str(s) not in res[a]]
    if todo:
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            for f in as_completed([ex.submit(one, x) for x in todo]):
                arm, s, r, life, sec = f.result()
                res[arm][str(s)] = [r, life, sec]
                json.dump(res, open(OUT, "w"))
    show(res)
