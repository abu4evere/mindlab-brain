"""How strong is the pull toward an untried action in Snake with eyes? (read-only rerun of saved runs, 40 lives; the wall part of
"straight" next to a wall is 8.2 +- 1, look_inside/findings.md). python snake_pull.py 200 201 ..."""
import json, sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, "D:/mindlab-smell")
from portable.agent import Agent
from portable.body import check_obs
from portable.config import before_here as Config
from portable.worlds.snake import SnakeWorld
OUT = Path("D:/mindlab/portable/output/curiosity_wake"); SAVED = Path("D:/mindlab/portable/output/candidate_b_val/snake")
for seed in map(int, sys.argv[1:]):
    t0, agent, w = time.time(), Agent(Config(), np.random.default_rng(seed)), SnakeWorld(size=10, n_apples=2, life=600)
    agent.attach(w); lp = agent._bundles[0].lp; got, felt_max, pairs, steps = [], [], [], 0
    for k in range(40):
        obs, n = check_obs(w.reset(seed * 100 + k), w), 0
        while True:
            a = agent.act(obs); obs2 = check_obs(w.step(a), w); agent.learn(obs, a, obs2); obs, n = obs2, n + 1
            if obs2.done: break
        steps += n; got.append([n, int(w.apples_eaten), w.death_reason]); felt_max.append(round(lp.max_felt, 3)); pairs.append(len(lp._visits))
    old = [[x["steps"], x["apples"], x["reason"]] for x in json.loads((SAVED / f"candidate_seed_{seed}.json").read_text("utf-8"))["lives"]]
    (OUT / f"snake_pull_{seed}.json").write_text(json.dumps({"seed": seed, "match": got == old[:40], "max_felt": felt_max, "pairs": pairs, "steps": steps}))
    print(seed, "match", got == old[:40], "strongest felt after life 1, 5, 10, 20, 40:", [felt_max[i] for i in (0, 4, 9, 19, 39)], "pairs tried", pairs[-1], "of 24, steps", steps, round(time.time() - t0), "s", flush=True)
