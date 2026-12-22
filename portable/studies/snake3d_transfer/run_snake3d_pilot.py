"""Run the frozen 16-seed 2D -> 3D Snake transfer pilot (`seeds 500..515`).

Usage:
  python portable/studies/snake3d_transfer/run_snake3d_pilot.py --seeds 500 501 ...
  python portable/studies/snake3d_transfer/run_snake3d_pilot.py --merge
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config
from portable.studies.snake3d_transfer.transfer_setup import make_paired_3d_agents
from portable.worlds.snake import SnakeWorld
from portable.worlds.snake3d import Snake3DWorld

OUT_DIR = Path(r"D:\mindlab\portable\output\snake3d_pilot")
DEFAULT_SEEDS = list(range(500, 516))
PRETRAIN_LIVES = 80
EVAL_LIVES = 40
LIFE_STEPS = 600


def _pretrain_2d(seed: int) -> tuple[Agent, dict]:
    agent = Agent(Config(), np.random.default_rng(seed))
    world = SnakeWorld(size=10, n_apples=2, life=LIFE_STEPS)
    agent.attach(world)
    apples_hist = []
    steps_hist = []
    for k in range(PRETRAIN_LIVES):
        obs = check_obs(world.reset(seed * 100 + k), world)
        steps = 0
        while True:
            a = agent.act(obs)
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            obs = obs2
            if obs2.done:
                break
        apples_hist.append(int(world.apples_eaten))
        steps_hist.append(steps)
    summary = {
        "l1_20_apples": float(np.mean(apples_hist[:20])),
        "l51_80_apples": float(np.mean(apples_hist[50:])),
        "l51_80_steps": float(np.mean(steps_hist[50:])),
    }
    return agent, summary


def _eval_3d_arm(agent: Agent, world: Snake3DWorld, seed: int) -> list[dict]:
    lives = []
    for k in range(EVAL_LIVES):
        obs = check_obs(world.reset(seed * 1000 + k), world)
        steps = 0
        while True:
            a = agent.act(obs)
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
                "apples_eaten": int(world.apples_eaten),
                "first_apple_step": world.first_apple_step,
                "first_other_layer_apple_step": world.first_other_layer_apple_step,
                "initial_apple_reached": world.first_apple_step is not None,
                "layer_changes": int(world.layer_changes),
                "death_reason": world.death_reason,
            }
        )
    return lives


def _validate_board_matching(seed: int) -> int:
    mismatches = 0
    for k in range(EVAL_LIVES):
        wc = Snake3DWorld(board_type="cross_layer", life=LIFE_STEPS)
        ws = Snake3DWorld(board_type="same_layer", life=LIFE_STEPS)
        life_seed = seed * 1000 + k
        wc.reset(life_seed)
        ws.reset(life_seed)
        dmap = Snake3DWorld.shortest_legal_move_map(wc.size, wc.layers, 1, wc.heading)
        dc = sorted(dmap[c] for c in wc.apples)
        ds = sorted(dmap[c] for c in ws.apples)
        if dc != ds or wc.heading != ws.heading:
            mismatches += 1
    return mismatches


def run_seed(seed: int) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    mismatches = _validate_board_matching(seed)
    if mismatches != 0:
        raise AssertionError(f"Board legal-move mismatch on seed {seed}: {mismatches}/{EVAL_LIVES}")

    trained_2d, pretrain_summary = _pretrain_2d(seed)
    payload = {
        "seed": seed,
        "board_mismatches": mismatches,
        "pretrain_2d": pretrain_summary,
    }

    for board_type in ("cross_layer", "same_layer"):
        t_ag, f_ag, wt, wf = make_paired_3d_agents(
            trained_2d,
            body_init_seed=seed * 10 + 1,
            run_seed=seed * 10 + 2,
            board_type=board_type,
            life=LIFE_STEPS,
        )
        payload[board_type] = {
            "trained": _eval_3d_arm(t_ag, wt, seed),
            "fresh": _eval_3d_arm(f_ag, wf, seed),
        }

    out_path = OUT_DIR / f"seed_{seed}.json"
    out_path.write_text(json.dumps(payload), encoding="utf-8")
    print(f"wrote {out_path}", flush=True)
    return out_path


def merge_all(seeds: list[int]) -> Path:
    merged = {
        "seeds": seeds,
        "pretrain_lives": PRETRAIN_LIVES,
        "eval_lives": EVAL_LIVES,
        "life_steps": LIFE_STEPS,
        "per_seed": {},
    }
    total_mismatches = 0
    for s in seeds:
        p = OUT_DIR / f"seed_{s}.json"
        if not p.exists():
            raise FileNotFoundError(f"Missing {p}")
        data = json.loads(p.read_text(encoding="utf-8"))
        total_mismatches += int(data["board_mismatches"])
        merged["per_seed"][str(s)] = data
    if total_mismatches != 0:
        raise AssertionError(f"Total board mismatches = {total_mismatches}")

    out_path = OUT_DIR / "snake3d_pilot_all.json"
    out_path.write_text(json.dumps(merged), encoding="utf-8")
    print(f"merged {out_path} ({len(seeds)} seeds, board_mismatches={total_mismatches})")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="*", default=None)
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()

    if args.seeds:
        for s in args.seeds:
            run_seed(s)
    if args.merge:
        merge_all(DEFAULT_SEEDS)


if __name__ == "__main__":
    main()
