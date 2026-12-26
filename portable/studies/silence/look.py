"""A small look, not a study. The creator, 15 Nov 2026: a person alone in a room for a month, food provided, will find something to do. "how our agent would react to silence
is it gonna react with silence to silence". So: spare Bobs (2000-2015) live 5 lives of Button World, then the same room goes silent for 9,000 steps (three times the longest life):
no lamp ever answers, he is fed and never hungry, every button does nothing, and nobody tells him. What does he press?
  today  Bob as he is (an action he has not tried for long pulls again)     off  the same Bob without that pull (before 23 Dec 2026)     random  random presses
Counted per 1,000 steps: how often he changes the button, how much of the time goes to his favourite, how many of the 5 he still touches.
python look.py 2 ; python look.py 0 only prints"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import dataclasses  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.body import Obs, check_obs  # noqa: E402
from portable.config import before_here as Config  # noqa: E402
from portable.fast.engine import FastAgent  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402

OUT, SEEDS, ARMS, LONG = Path("D:/mindlab/portable/output/silence_look.json"), range(2000, 2016), ("today", "off", "random"), 9000


def one(job):
    arm, seed = job
    world, dice = ButtonWorld(), np.random.default_rng([seed, 99])
    ag = FastAgent(dataclasses.replace(Config(), **({"lp_wake": "off"} if arm == "off" else {})), np.random.default_rng(seed))
    ag.attach(world)
    act = (lambda obs: int(dice.integers(5))) if arm == "random" else ag.act
    for k in range(5):
        obs = check_obs(world.reset(seed * 1000 + k), world)
        while not obs.done:
            a = act(obs)
            nxt = check_obs(world.step(a), world)
            if arm != "random":
                ag.learn(obs, a, nxt)
            obs = nxt
    still, presses = Obs(senses=np.zeros(world.n_senses), needs=np.zeros(1), done=False), []
    for _ in range(LONG):
        a = act(still)
        if arm != "random":
            ag.learn(still, a, still)
        presses.append(int(a))
    return arm, seed, presses


if __name__ == "__main__":
    if int(sys.argv[1]):
        with ProcessPoolExecutor(int(sys.argv[1]), max_tasks_per_child=1) as ex:
            R = {a: {} for a in ARMS}
            for a, s, p in ex.map(one, [(a, s) for s in SEEDS for a in ARMS]):
                R[a][s] = p
        OUT.write_text(json.dumps(R))
    R = json.loads(OUT.read_text())
    for a in ARMS:
        P = np.array(list(R[a].values())).reshape(len(R[a]), -1, 1000)
        n = np.stack([(P == b).sum(-1) for b in range(5)], -1)
        runs = [max(len(x) for x in "".join("1" if u == v else "0" for u, v in zip(p, p[1:])).split("0")) + 1 for p in R[a].values()]
        print(f"{a:6s} changes of button per 1,000 steps {[round(float(x)) for x in np.median((P[..., 1:] != P[..., :-1]).sum(-1), 0)]} | favourite's share % {[round(float(x)) for x in np.median(n.max(-1), 0) / 10]}"
              f" | buttons still touched {[round(float(x), 1) for x in (n > 0).sum(-1).mean(0)]} | longest time on one button, median Bob {int(np.median(runs))}, most {max(runs)}")
