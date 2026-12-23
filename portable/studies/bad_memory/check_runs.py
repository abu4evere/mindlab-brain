"""Checks on real runs of throwaway Bobs (seeds 1180-1183, short lives plan), before the freeze. No outcome is printed. python check_runs.py
1. Replaying only the saved moves gives the same lives, crashes and needs (the world code of `saved_look.py`, written before this study).
2. The same Bob with nothing extra read (no looks, no counts) makes the same choices: looking inside does not touch him.
3. The Python brain and the C++ brain make the same choices through all four phases."""
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import run_forget as F
from portable.agent import Agent


def short():
    F.SCHOOL, F.LONG, F.EXAM, F.AFTER = 6, 1200, 4, 2


def kinds(w):
    out = []
    for a in range(3):
        h = (w.heading + (-1, 0, 1)[a]) % 4
        r, c = w.snake[0][0] + F._DIRS[h][0], w.snake[0][1] + F._DIRS[h][1]
        if not (0 <= r < w.size and 0 <= c < w.size):
            out.append(1)
            continue
        out.append(2 if (r, c) in (w.snake if (r, c) in w.apples else w.snake[:-1]) else 0)
    return out


def replay(p, seed):
    f = np.load(p)
    R, info = f["rows"], json.loads(str(f["info"]))
    i = bad = 0
    for x in info["lives"]:
        big = x["apples"] is not None
        w = F.SnakeWorld(size=x["size"], n_apples=2 * x["size"] ** 2 // 100, life=600) if big else F.ButtonWorld()
        o = w.reset(F.board(seed, x["phase"], x["life"]))
        while not o.done:
            r = R[i]
            bad += (int(r[0]), int(r[1])) != (x["phase"], x["life"]) or abs(r[7] - o.needs[0]) > 1e-6 or (big and list(r[4:7]) != kinds(w))
            o, i = w.step(int(r[3])), i + 1
        bad += big and (w.death_reason != x["end"] or w.apples_eaten != x["apples"])
    return bad == 0 and i == len(R)


def one(job):
    arm, seed = job
    short()
    with tempfile.TemporaryDirectory() as d:
        F.run(arm, seed, width=40, out=d)
        p = Path(d) / f"{arm}_{seed}.npz"
        A, same = np.load(p)["rows"], replay(p, seed)
        res = {"replay": same}
        if arm != "random":
            look, mem = F.look, F.FastAgent.memory
            F.look, F.FastAgent.memory = (lambda ag, m: []), (lambda self: (np.zeros(10**6, int),) * 3)
            F.run(arm, seed, width=40, out=d + "/b")
            res["not looked at"] = np.array_equal(A[:, :8], np.load(f"{d}/b/{arm}_{seed}.npz")["rows"][:, :8])
            F.look, F.FastAgent.memory = look, mem
        if arm in ("away", "open") and seed == 1180:
            from portable.agent import plan
            Agent.memory = lambda self: (np.zeros(10**6, int),) * 3
            fast, F.FastAgent = F.FastAgent, Agent
            keep, F.expects = F.expects, lambda ag, z, n: [np.nan] * 6
            q = Agent.act

            def act(self, obs):
                a = q(self, obs)
                self._pending["prev"] = -1 if self._pending["prev_action_in"] is None else self._pending["prev_action_in"]
                self._pending["dneeds"] = self._pending["dneeds_in"]
                return a
            Agent.act = act
            F.run(arm, seed, width=40, out=d + "/c")
            Agent.act, F.FastAgent, F.expects = q, fast, keep
            res["python brain"] = np.array_equal(A[:, :8], np.load(f"{d}/c/{arm}_{seed}.npz")["rows"][:, :8])
    return arm, seed, res


if __name__ == "__main__":
    with ProcessPoolExecutor(7) as ex:
        for r in ex.map(one, [(a, s) for s in range(1180, 1184) for a in F.ARMS]):
            print("ok   " if all(r[2].values()) else "WRONG", *r, flush=True)
