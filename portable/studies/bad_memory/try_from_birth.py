"""Fourth look: the two changes that looked best in try_cures.py, now as they would really be: on from birth, and with no hint about which world is
which. A pilot on spare Bobs (1400 up), not a test. Each Bob takes the exam twice: after school, and after 15,000 steps of Button World.
  even    half of the relived moments of the part that predicts are drawn evenly from his whole memory, instead of by surprise and pain
  evenS   even, and after every 16 new steps his senses part relives 16 steps in a row, drawn evenly from his whole life so far
python try_from_birth.py 7 32 ; python try_from_birth.py 0 32 only prints"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import copy  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

import try_cures as t  # noqa: E402
import which_part as w  # noqa: E402
from run_forget import EXAM, LONG, SCHOOL, ButtonWorld, Config, FastAgent, SnakeWorld, board, check_obs, fates  # noqa: E402
from portable.fast import engine  # noqa: E402
from portable.fast.engine import _p  # noqa: E402

OUT = "D:/mindlab/portable/output/try_from_birth.json"


def one(job):
    arm, seed = job
    engine.LIB, engine._lib = t.PILOT / "libpbrain.dll", None
    snake, buttons = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld()
    ag, pickr = FastAgent(Config(), np.random.default_rng(seed)), np.random.default_rng([seed, 55])
    ag._L = t.Even(ag._L)
    ag._L.on, sense = True, arm == "evenS"
    body = {snake: ag.attach(snake), buttons: None}
    tape, starts, since = [], [], 0  # his whole life; where 16 steps in one body begin; steps since his senses part last learned

    def relive():
        i = starts[int(pickr.integers(len(starts)))]
        h, hs, x, y = tape[i][3], ag.h_slow.copy(), np.zeros(ag.cfg.d_z), np.zeros(ag.cfg.d_z)
        for j in range(16):
            s, prev, d, _, b = tape[i + j]
            loss = ag._L.pb_act(ag._c, ag._cbody[b], 1, prev, _p(s), _p(d), _p(h), _p(hs), _p(x), _p(y))
            h = x.copy()
        assert loss >= 0

    def live(phase, k, world):
        nonlocal since
        obs, n, crash, ate = check_obs(world.reset(board(seed, phase, k)), world), 0, 0, 0
        while not obs.done:
            a = ag.act(obs)
            q = ag._pending
            tape.append((np.array(obs.senses, np.float64), q["prev"], q["dneeds"].copy(), q["h_prev"].copy(), body[world]))
            if len(tape) >= 16 and tape[-16][4] == body[world]:
                starts.append(len(tape) - 16)
            nxt = check_obs(world.step(a), world)
            ag.learn(obs, a, nxt)
            since += 1
            if since == 16:
                since = 0
                if sense and starts:
                    relive()
            obs, n = nxt, n + 1
        return n, obs.needs[0] < 1 - 1e-9

    def exam():
        keep = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])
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
        ag.learning = True
        for k, v in keep[0].items():
            setattr(ag, k, v)
        ag.rng.bit_generator.state = keep[1]
        return r.tolist()

    for k in range(SCHOOL):
        live(0, k, snake)
    st = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
    twin = exam()
    body[buttons], since = ag.attach(buttons), 0
    n = k = ok = 0
    while n < LONG:
        m, alive = live(1, k, buttons)
        n, k, ok = n + m, k + 1, ok + alive
    ag.attach(snake)
    return arm, seed, {"twin": twin, "away": exam(), "life": [k, int(ok)]}


if __name__ == "__main__":
    res = json.load(open(OUT)) if os.path.exists(OUT) else {"even": {}, "evenS": {}}
    todo = [(a, s) for s in list(w.SEEDS)[:int(sys.argv[2])] for a in res if str(s) not in res[a]]
    if int(sys.argv[1]):
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            for f in as_completed([ex.submit(one, x) for x in todo]):
                a, s, o = f.result()
                res[a][str(s)] = o
                json.dump(res, open(OUT, "w"))
    first = json.load(open("D:/mindlab/portable/output/which_part.json"))
    S = sorted(set(res["even"]) & set(res["evenS"]))
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X = {("today", e): np.array([first[s][e] for s in S]) for e in ("twin", "away")} | {(a, e): np.array([res[a][s][e] for s in S]) for a in res for e in ("twin", "away")}
    L = {"today": np.array([first[s]["away_life"] for s in S])} | {a: np.array([res[a][s]["life"] for s in S]) for a in res}
    risk = lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1)  # noqa: E731

    def diff(p, q):
        a = np.percentile(risk(X[p][D]) - risk(X[q][D]), [2.5, 97.5])
        b = np.percentile((X[p][D, 4] - X[q][D, 4]).mean(1) / (EXAM - 2), [2.5, 97.5])
        return f"wall {risk(X[p]) - risk(X[q]):+6.1f} [{a[0]:+.1f}, {a[1]:+.1f}], apples {(X[p][:, 4] - X[q][:, 4]).mean() / (EXAM - 2):+.2f} [{b[0]:+.2f}, {b[1]:+.2f}]"

    print(f"{len(S)} Bobs")
    for a in ("today", "even", "evenS"):
        for e in ("twin", "away"):
            s = X[a, e].sum(0)
            print(f"  {a:5s} {'after school      ' if e == 'twin' else 'after Button World'} wall {1000 * s[1] / s[0]:6.1f} | own body {1000 * s[3] / s[2]:6.1f} | apples {s[4] / len(S) / (EXAM - 2):5.2f}"
                  + (f" | Button World survived {100 * L[a][:, 1].sum() / L[a][:, 0].sum():.1f}%" if e == "away" else ""))
        print(f"        lost while away: {diff((a, 'away'), (a, 'twin'))}")
        if a != "today":
            print(f"        minus today, after school: {diff((a, 'twin'), ('today', 'twin'))}\n        minus today, after Button World: {diff((a, 'away'), ('today', 'away'))}")
