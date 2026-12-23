"""Second look: with his senses part held still while he was away, which of the other parts forgot? Same new Bobs (1400-1447), same exam as which_part.py.
  held    his senses part did not change while he was away
  value   held, with the school's scorer put back          model   held, with the school's predictor put back (shared part and Snake's own part)
  both    held, with both put back: must equal twin exactly (check)
python which_part2.py 7 > which_part2_out.txt"""
import copy
import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed

import numpy as np

import which_part as w
from run_forget import EXAM, LONG, SCHOOL, ButtonWorld, Config, FastAgent, SnakeWorld, board, check_obs, fates

OUT = "D:/mindlab/portable/output/which_part2.json"


def one(seed):
    snake, buttons, out = SnakeWorld(size=10, n_apples=2, life=600), ButtonWorld(), {}
    ag = FastAgent(Config(), np.random.default_rng(seed))
    sid = ag.attach(snake)

    def live(phase, k, world, hold=None):
        obs, n = check_obs(world.reset(board(seed, phase, k)), world), 0
        while not obs.done:
            a = ag.act(obs)
            if hold is not None:
                for name, p in ag.encoder.gru.params.items():
                    p[...] = hold[name]
            nxt = check_obs(world.step(a), world)
            ag.learn(obs, a, nxt)
            obs, n = nxt, n + 1
        return n

    def exam():
        for k, v in st.items():
            setattr(ag, k, copy.deepcopy(v))
        ag.rng.bit_generator.state = copy.deepcopy(rng)
        ag.learning, r = False, np.zeros(6)
        for k in range(EXAM):
            obs = check_obs(snake.reset(board(seed, 2, k)), snake)
            while not obs.done:
                a = ag.act(obs)
                if k >= 2:
                    f = fates(snake)
                    safe = 0 in f
                    r += [safe and 1 in f, safe and f[a] == 1, safe and 2 in f, safe and f[a] == 2, 0, 1]
                obs = check_obs(snake.step(a), snake)
            if k >= 2:
                r[4] += snake.apples_eaten
        ag.learning = True
        return r.tolist()

    for k in range(SCHOOL):
        live(0, k, snake)
    st, rng, kept = {k: copy.deepcopy(getattr(ag, k)) for k in w.STATE}, copy.deepcopy(ag.rng.bit_generator.state), w.save(ag, sid)
    ag.attach(buttons)
    n = k = 0
    while n < LONG:
        n, k = n + live(1, k, buttons, kept["gru"]), k + 1
    ag.attach(snake)
    now = w.save(ag, sid)
    for name, back_in in (("held", []), ("value", ["value"]), ("model", ["model", "head"]), ("both", ["value", "model", "head"])):
        w.put(ag, sid, now, list(now))
        w.put(ag, sid, kept, back_in)
        out[name] = exam()
    return seed, out


if __name__ == "__main__":
    res = {}
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        for f in as_completed([ex.submit(one, s) for s in w.SEEDS]):
            s, o = f.result()
            res[s] = o
            json.dump(res, open(OUT, "w"))
    first = json.load(open("D:/mindlab/portable/output/which_part.json"))
    S = sorted(res)
    print("held the same as in the first look:", all(res[s]["held"] == first[str(s)]["held"] for s in S), "| both = twin exactly:", all(res[s]["both"] == first[str(s)]["twin"] for s in S))
    D, X = np.random.default_rng(0).integers(0, len(S), (10_000, len(S))), {a: np.array([res[s][a] for s in S]) for a in ("held", "value", "model", "both")}
    for a, x in X.items():
        s = x.sum(0)
        t = f"  {a:5s} wall {1000 * s[1] / s[0]:6.1f} per 1,000 | own body {1000 * s[3] / s[2]:6.1f} | apples {s[4] / len(S) / (EXAM - 2):5.2f}"
        for ref in ("both", "held"):
            if a != ref:
                y = X[ref]
                q = np.percentile(1000 * x[D, 1].sum(1) / x[D, 0].sum(1) - 1000 * y[D, 1].sum(1) / y[D, 0].sum(1), [2.5, 97.5])
                u = np.percentile((x[D, 4] - y[D, 4]).mean(1) / (EXAM - 2), [2.5, 97.5])
                t += f" | minus {'twin' if ref == 'both' else ref}: wall {1000 * s[1] / s[0] - 1000 * y[:, 1].sum() / y[:, 0].sum():+6.1f} [{q[0]:+.1f}, {q[1]:+.1f}], apples {(x[:, 4] - y[:, 4]).mean() / (EXAM - 2):+.2f} [{u[0]:+.2f}, {u[1]:+.2f}]"
        print(t)
