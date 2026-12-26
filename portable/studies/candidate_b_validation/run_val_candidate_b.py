"""Validate Candidate B (`candidate/death-value-v1-2` at D:\\mindlab-candidate)
against frozen Baseline (`master` at D:\\mindlab) on 16 fresh paired seeds (200..215)
in both ButtonWorld (5 lives/seed) and SnakeWorld (80 lives/seed).

Each arm executes in its own Python subprocess with `PYTHONPATH` pinned to its
respective worktree so both arms run their literal checked-out code.

Usage:
  python portable/studies/candidate_b_validation/run_val_candidate_b.py --world buttons
  python portable/studies/candidate_b_validation/run_val_candidate_b.py --world snake
  python portable/studies/candidate_b_validation/run_val_candidate_b.py --merge
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

SEEDS = list(range(200, 216))
OUT_DIR = Path(r"D:\mindlab\portable\output\candidate_b_val")
REPOS = {
    "baseline": Path(r"D:\mindlab"),
    "candidate": Path(r"D:\mindlab-candidate"),
}


def run_buttons_seed(seed: int) -> dict:
    from portable.agent import Agent
    from portable.body import check_obs, felt
    from portable.config import before_here as Config
    from portable.worlds.buttons import ButtonWorld

    agent = Agent(Config(), np.random.default_rng(seed))
    world = ButtonWorld()
    agent.attach(world)

    lives = []
    for k in range(5):
        obs = check_obs(world.reset((seed * 1000) + k), world)
        steps = 0
        felt_sum = 0.0
        meals = 0
        v_vals = []
        visits = [0] * world.n_actions
        final_needs = np.asarray(obs.needs, dtype=np.float64)
        while True:
            a = agent.act(obs)
            v_vals.append(agent.value.v(agent._pending["z"]))
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            visits[a] += 1
            nb = np.asarray(obs.needs, dtype=np.float64)
            na = np.asarray(obs2.needs, dtype=np.float64)
            felt_sum += felt(na)
            if np.any(na < nb - 1e-12):
                meals += 1
            final_needs = na
            obs = obs2
            if obs2.done:
                break
        survived = bool(steps > 0 and float(np.max(final_needs)) < 1.0 - 1e-9)
        lives.append(
            {
                "life": k + 1,
                "steps": steps,
                "survived": survived,
                "felt_mean": float(felt_sum / steps),
                "meals": meals,
                "full_cov": all(v > 0 for v in visits),
                "v_mean": float(np.mean(v_vals)),
                "v_min": float(np.min(v_vals)),
            }
        )
    return {"seed": seed, "lives": lives}


def run_snake_seed(seed: int) -> dict:
    from portable.agent import Agent
    from portable.body import check_obs
    from portable.config import before_here as Config
    from portable.worlds.snake import SnakeWorld

    agent = Agent(Config(), np.random.default_rng(seed))
    world = SnakeWorld(size=10, n_apples=2, life=600)
    agent.attach(world)

    lives = []
    for k in range(80):
        obs = check_obs(world.reset(seed * 100 + k), world)
        steps = 0
        v_vals = []
        while True:
            a = agent.act(obs)
            v_vals.append(agent.value.v(agent._pending["z"]))
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            obs = obs2
            if obs2.done:
                break
        lives.append(
            {
                "life": k + 1,
                "steps": steps,
                "apples": int(world.apples_eaten),
                "reason": world.death_reason,
                "v_mean": float(np.mean(v_vals)),
                "v_min": float(np.min(v_vals)),
            }
        )
    return {"seed": seed, "lives": lives}


def _worker_one_seed(world: str, arm: str, seed: int) -> None:
    repo = REPOS[arm]
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    res = run_buttons_seed(seed) if world == "buttons" else run_snake_seed(seed)
    out_file = OUT_DIR / world / f"{arm}_seed_{seed}.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(res), encoding="utf-8")
    print(f"wrote {world}/{arm}_seed_{seed}.json", flush=True)


def run_world(world: str) -> None:
    script = Path(__file__).resolve()
    for arm in ("baseline", "candidate"):
        repo = REPOS[arm]
        env = os.environ.copy()
        env["PYTHONPATH"] = str(repo)
        for s in SEEDS:
            out_file = OUT_DIR / world / f"{arm}_seed_{s}.json"
            if out_file.exists():
                continue
            subprocess.run(
                [sys.executable, str(script), "--worker", world, arm, str(s)],
                cwd=str(repo),
                env=env,
                check=True,
            )


def merge_all() -> Path:
    merged = {"seeds": SEEDS, "buttons": {}, "snake": {}}
    for world in ("buttons", "snake"):
        for arm in ("baseline", "candidate"):
            per_seed = {}
            for s in SEEDS:
                p = OUT_DIR / world / f"{arm}_seed_{s}.json"
                if not p.exists():
                    raise FileNotFoundError(f"Missing {p}")
                per_seed[str(s)] = json.loads(p.read_text(encoding="utf-8"))
            merged[world][arm] = per_seed
    out_path = OUT_DIR / "candidate_b_val_all.json"
    out_path.write_text(json.dumps(merged), encoding="utf-8")
    print(f"merged {out_path}")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--world", choices=("buttons", "snake"), default=None)
    parser.add_argument("--merge", action="store_true")
    parser.add_argument("--worker", nargs=3, metavar=("WORLD", "ARM", "SEED"))
    args = parser.parse_args()

    if args.worker:
        _worker_one_seed(args.worker[0], args.worker[1], int(args.worker[2]))
        return
    if args.world:
        run_world(args.world)
    if args.merge:
        merge_all()


if __name__ == "__main__":
    main()
