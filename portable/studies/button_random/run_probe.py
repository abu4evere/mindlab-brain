"""Run one diagnosis probe (plan.md): python portable/studies/button_random/run_probe.py --arm calm --seeds 400 401
Bob's code is untouched; each probe changes one thing from outside. Skips finished runs."""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from portable import checks  # noqa: E402
from portable.agent import Agent  # noqa: E402
from portable.body import check_obs, felt  # noqa: E402
from portable.config import before_here as Config  # noqa: E402
from portable.worlds.buttons import ButtonWorld  # noqa: E402

OUT = Path(r"D:\mindlab\portable\output\button_random")


def run(arm, seed, lives=5, cap=None):
    path = OUT / f"{arm}_{seed}.json"
    if path.exists() and cap is None:
        return
    agent, body, t0 = Agent(Config(), np.random.default_rng(seed)), ButtonWorld(), time.time()
    agent.attach(body)
    if arm == "calm":
        for p in agent._bundles[agent._attached_id].head.params.values():
            p[...] = 0.0
    tries = np.random.default_rng([seed, 77])          # its own stream, so Bob's is not touched
    out = []
    for k in range(lives):
        obs = check_obs(body.reset(checks._life_seed(seed, 0 if arm == "same" else k)), body)
        acts, meals, felt_sum, forced = [], [], 0.0, 0
        while True:
            a = agent.act(obs)
            if arm == "try" and tries.random() < 0.1:
                a = int(tries.integers(body.n_actions))
                agent.prev_action = a                  # Bob knows what his body did
                forced += 1
            obs2 = check_obs(body.step(a), body)
            agent.learn(obs, a, obs2)
            acts.append(a)
            if obs2.needs[0] < obs.needs[0] - 1e-12:
                meals.append(len(acts))
            felt_sum += felt(obs2.needs)
            obs = obs2
            if obs2.done or (cap and len(acts) >= cap):
                break
        out.append({"steps": len(acts), "survived": bool(obs.done and obs.needs[0] < 1 - 1e-9), "meals": len(meals),
                    "first_meal": meals[0] if meals else None, "felt_mean": felt_sum / len(acts), "forced": forced,
                    "roles": list(body.roles), "acts": "".join(map(str, acts))})
    if cap is None:
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"arm": arm, "seed": seed, "lives": out, "seconds": round(time.time() - t0)}),
                        encoding="utf-8")
    print(arm, seed, [(x["steps"], x["survived"], x["meals"]) for x in out], round(time.time() - t0), "s", flush=True)
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=("base", "calm", "try", "same"))
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    ap.add_argument("--cap", type=int)
    a = ap.parse_args()
    for s in a.seeds:
        run(a.arm, s, cap=a.cap)
