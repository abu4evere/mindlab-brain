"""Which part of Bob forgot after a long time in Button World? A look for the draft of part 2, not a study: new seeds 1400-1447, no test Bob.
His senses part (the shared GRU) learns only from what he lives now; the moments he relives never teach it (core.cpp: only learn_window does).
So: put parts from the day he left school back into his head, one group at a time, and give him the same exam (learning off).

  twin   the exam right after school          away   after 15,000 steps of Button World
  held   as away, but his senses part was not allowed to change while he was away
  gru    away, with the school's senses part put back     rest   away, with everything of school put back except the senses part
  all    away, with everything put back: must equal twin exactly (check)
python which_part.py 7 > which_part_out.txt"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import copy  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

from run_forget import EXAM, LONG, SCHOOL, ButtonWorld, Config, FastAgent, SnakeWorld, board, check_obs, fates  # noqa: E402

SEEDS, STATE = range(1400, 1448), ("h", "h_slow", "prev_action", "prev_needs", "z", "region")


def parts(ag, sid):
    b = ag._bundles[sid]
    return {"gru": ag.encoder.gru.params, "model": ag.model.params, "value": ag.value.net.params, "head": b.head.params, "body": b.adapter.params}


def save(ag, sid):
    return {k: {n: a.copy() for n, a in p.items()} for k, p in parts(ag, sid).items()}


def put(ag, sid, kept, names):
    for k in names:
        for n, a in parts(ag, sid)[k].items():
            a[...] = kept[k][n]


def one(seed):
    snake, buttons, out = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld(), {}

    def state(ag):
        return {k: copy.deepcopy(getattr(ag, k)) for k in STATE}, copy.deepcopy(ag.rng.bit_generator.state)

    def back(ag, st):
        for k, v in st[0].items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(st[1])

    def live(ag, phase, k, w, hold=None):
        obs, n = check_obs(w.reset(board(seed, phase, k)), w), 0
        while not obs.done:
            a = ag.act(obs)
            if hold is not None:
                put(ag, 0, hold, ["gru"])
            nxt = check_obs(w.step(a), w)
            ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        return n, obs.needs[0] < 1 - 1e-9

    def exam(ag, st):
        back(ag, st)
        ag.learning, r = False, np.zeros(6)  # wall chances, wall crashes, body chances, body crashes, apples, steps
        for k in range(EXAM):
            obs = check_obs(snake.reset(board(seed, 2, k)), snake)
            while not obs.done:
                a, f = ag.act(obs), fates(snake)
                if k >= 2:
                    safe = 0 in f
                    r += [safe and 1 in f, safe and f[a] == 1, safe and 2 in f, safe and f[a] == 2, 0, 1]
                obs = check_obs(snake.step(a), snake)
            if k >= 2:
                r[4] += snake.apples_eaten
        ag.learning = True
        return r.tolist()

    for arm in ("away", "held"):
        ag = FastAgent(Config(), np.random.default_rng(seed))
        sid = ag.attach(snake)
        assert sid == 0
        for k in range(SCHOOL):
            live(ag, 0, k, snake)
        st, kept = state(ag), save(ag, sid)
        if arm == "away":
            out["twin"] = exam(ag, st)
            back(ag, st)
        ag.attach(buttons)
        n = k = ok = 0
        while n < LONG:
            m, alive = live(ag, 1, k, buttons, kept if arm == "held" else None)
            n, k, ok = n + m, k + 1, ok + alive
        out[arm + "_life"] = [k, int(ok)]
        ag.attach(snake)
        now = save(ag, sid)
        out[arm + "_moved"] = {p: float(np.sqrt(sum(((now[p][n] - kept[p][n]) ** 2).sum() for n in now[p])) / np.sqrt(sum((kept[p][n] ** 2).sum() for n in now[p]))) for p in now}
        out[arm] = exam(ag, st)
        if arm == "away":
            for name, back_in in (("gru", ["gru"]), ("rest", ["model", "value", "head", "body"]), ("all", list(now))):
                put(ag, sid, now, list(now))
                put(ag, sid, kept, back_in)
                out[name] = exam(ag, st)
    return seed, out


def show(R):
    arms, D = ("twin", "away", "held", "gru", "rest", "all"), np.random.default_rng(0).integers(0, len(R), (10_000, len(R)))
    X = {a: np.array([r[a] for r in R]) for a in arms}
    risk = {a: 1000 * X[a][D, 1].sum(1) / X[a][D, 0].sum(1) for a in arms}
    print(f"{len(R)} Bobs. all = twin exactly: {all(r['all'] == r['twin'] for r in R)}")
    for a in arms:
        s = X[a].sum(0)
        t = f"  {a:5s} wall {1000 * s[1] / s[0]:6.1f} per 1,000 | own body {1000 * s[3] / s[2]:6.1f} | apples {s[4] / len(R) / (EXAM - 2):5.2f}"
        for ref in ("twin", "away"):
            if a != ref:
                q = np.percentile(risk[a] - risk[ref], [2.5, 97.5])
                t += f" | wall minus {ref} {1000 * s[1] / s[0] - 1000 * X[ref][:, 1].sum() / X[ref][:, 0].sum():+6.1f} [{q[0]:+.1f}, {q[1]:+.1f}]"
        print(t)
    for a in ("away", "held"):
        L = np.array([r[a + "_life"] for r in R])
        print(f"  Button World, {a}: survived {100 * L[:, 1].sum() / L[:, 0].sum():.1f}% of {L[:, 0].sum()} lives | parts moved (share of their size): "
              + ", ".join(f"{p} {np.mean([r[a + '_moved'][p] for r in R]):.2f}" for p in R[0][a + "_moved"]))


if __name__ == "__main__":
    res = {}
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for f in as_completed([ex.submit(one, s) for s in SEEDS]):
            s, o = f.result()
            res[s] = o
            json.dump(res, open("D:/mindlab/portable/output/which_part.json", "w"))
    show([res[s] for s in sorted(res)])
