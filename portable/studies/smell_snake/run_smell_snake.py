"""Run the frozen "Bob without eyes" study (study_smell_snake_frozen.md): one arm and one seed per call.

  python portable/studies/smell_snake/run_smell_snake.py --arm smell --seeds 700 701
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from portable.agent import Agent  # noqa: E402
from portable.body import check_obs  # noqa: E402
from portable.config import Config  # noqa: E402
from portable.worlds.smell_snake import SmellSnakeWorld  # noqa: E402

OUT = Path(r"D:\mindlab\portable\output\smell_snake")
LIVES, LIFE = 120, 600
CATS = ("rose", "fell", "same")


def run(arm: str, seed: int, lives: int = LIVES) -> Path:
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{arm}_{seed}.json"
    if path.exists():
        return path
    agent = Agent(Config(), np.random.default_rng(seed))
    world = SmellSnakeWorld(mode=arm, size=10, n_apples=2, life=LIFE)
    agent.attach(world)
    t0, out = time.time(), []
    for k in range(lives):
        obs = check_obs(world.reset(seed * 100 + k), world)
        steps, edge_steps, prev_s, moved = 0, 0, None, False
        turns = {f"{e}_{c}_{m}": 0 for e in ("edge", "open") for c in CATS for m in ("turn", "straight")}
        while True:
            s, edge = float(obs.senses[0]), obs.senses[1] == 1.0
            a = agent.act(obs)
            if prev_s is not None and not moved:
                cat = "rose" if s > prev_s + 1e-12 else ("fell" if s < prev_s - 1e-12 else "same")
                turns[f"{'edge' if edge else 'open'}_{cat}_{'turn' if a in (0, 2) else 'straight'}"] += 1
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            edge_steps += int(edge)
            moved, prev_s, obs = world.source_moved, s, obs2
            if obs2.done:
                break
        out.append({"life": k + 1, "steps": steps, "apples": int(world.apples_eaten), "death": world.death_reason,
                    "length_end": len(world.snake), "edge_steps": edge_steps, "turns": turns})
    path.write_text(json.dumps({"arm": arm, "seed": seed, "lives": out, "seconds": round(time.time() - t0)},
                               separators=(",", ":")), encoding="utf-8")
    print(f"{arm} {seed}: apples/life {np.mean([x['apples'] for x in out]):.2f}, {round(time.time() - t0)} s", flush=True)
    return path


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--arm", required=True, choices=("smell", "sham", "nosmell", "nojoint"))
    ap.add_argument("--seeds", type=int, nargs="+", required=True)
    a = ap.parse_args()
    for s in a.seeds:
        run(a.arm, s)
