"""Run the frozen 3D Snake transfer main study (`seeds 600..647`, three arms).

Protocol: design/portable_brain/study_snake3d_transfer_main_frozen.md (`snake3d-transfer-main-frozen`).
Arms per seed: 2D-Snake-trained, ButtonWorld-trained (pretrained for as many steps as that seed's 2D Snake
pretraining), and fresh; only the 6,777 shared weights are carried; 3D bodies, RNGs and boards matched.

Usage:
  python portable/studies/snake3d_transfer/run_snake3d_main.py --seeds 600 601 ...
  python portable/studies/snake3d_transfer/run_snake3d_main.py --merge
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config
from portable.studies.snake3d_transfer.transfer_setup import make_paired_3d_agents
from portable.worlds.buttons import ButtonWorld
from portable.worlds.snake import SnakeWorld
from portable.worlds.snake3d import Snake3DWorld

OUT_DIR = Path(r"D:\mindlab\portable\output\snake3d_main")
DEFAULT_SEEDS = list(range(600, 648))
PRETRAIN_LIVES = 80
EVAL_LIVES = 120
LIFE_STEPS = 600
VERT = (3, 4)


def _pretrain_2d(seed: int) -> tuple[Agent, dict]:
    agent = Agent(Config(), np.random.default_rng(seed))
    world = SnakeWorld(size=10, n_apples=2, life=LIFE_STEPS)
    agent.attach(world)
    apples_hist, steps_hist = [], []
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
    summary = {"l1_20_apples": float(np.mean(apples_hist[:20])), "l51_80_apples": float(np.mean(apples_hist[50:])),
               "l51_80_steps": float(np.mean(steps_hist[50:])), "total_steps": int(sum(steps_hist))}
    return agent, summary


def _pretrain_buttons(seed: int, n_steps: int) -> tuple[Agent, dict]:
    """The same initial shared core (same seed), trained in ButtonWorld for exactly n_steps steps."""
    agent = Agent(Config(), np.random.default_rng(seed))
    world = ButtonWorld()
    agent.attach(world)
    done_steps, lives, k = 0, 0, 0
    while done_steps < n_steps:
        obs = check_obs(world.reset(seed * 100 + 50_000 + k), world)
        lives += 1
        k += 1
        while done_steps < n_steps:
            a = agent.act(obs)
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            done_steps += 1
            obs = obs2
            if obs2.done:
                break
    return agent, {"total_steps": done_steps, "lives_started": lives}


def _eval_3d_arm(agent: Agent, world: Snake3DWorld, seed: int) -> list[dict]:
    lives = []
    for k in range(EVAL_LIVES):
        obs = check_obs(world.reset(seed * 1000 + k), world)
        steps, opp, prev, last_two = 0, 0, None, (None, None)
        while True:
            a = agent.act(obs)
            obs2 = check_obs(world.step(a), world)
            agent.learn(obs, a, obs2)
            steps += 1
            if prev in VERT and not obs.done:
                opp += 1                       # a vertical move followed by another move
            last_two = (prev, a)
            prev = a
            obs = obs2
            if obs2.done:
                break
        reversal = (world.death_reason == "self" and last_two[0] in VERT and last_two[1] in VERT
                    and last_two[0] != last_two[1])
        lives.append({
            "life": k + 1, "steps": steps, "apples_eaten": int(world.apples_eaten),
            "first_apple_step": world.first_apple_step,
            "first_other_layer_apple_step": world.first_other_layer_apple_step,
            "initial_apple_reached": world.first_apple_step is not None,
            "layer_changes": int(world.layer_changes), "death_reason": world.death_reason,
            "vertical_opportunities": opp, "neck_reversal": bool(reversal),
        })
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
        if sorted(dmap[c] for c in wc.apples) != sorted(dmap[c] for c in ws.apples) or wc.heading != ws.heading:
            mismatches += 1
    return mismatches


def run_seed(seed: int) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"seed_{seed}.json"
    if out_path.exists():
        return out_path
    t0 = time.time()
    mismatches = _validate_board_matching(seed)
    if mismatches != 0:
        raise AssertionError(f"Board legal-move mismatch on seed {seed}: {mismatches}/{EVAL_LIVES}")
    snake_ag, pre_snake = _pretrain_2d(seed)
    button_ag, pre_button = _pretrain_buttons(seed, pre_snake["total_steps"])
    payload = {"seed": seed, "board_mismatches": mismatches, "pretrain_2d": pre_snake, "pretrain_buttons": pre_button}
    for board_type in ("cross_layer", "same_layer"):
        t_snake, fresh, w_snake, w_fresh = make_paired_3d_agents(
            snake_ag, body_init_seed=seed * 10 + 1, run_seed=seed * 10 + 2, board_type=board_type, life=LIFE_STEPS)
        t_button, _, w_button, _ = make_paired_3d_agents(
            button_ag, body_init_seed=seed * 10 + 1, run_seed=seed * 10 + 2, board_type=board_type, life=LIFE_STEPS)
        payload[board_type] = {"snake": _eval_3d_arm(t_snake, w_snake, seed),
                               "buttons": _eval_3d_arm(t_button, w_button, seed),
                               "fresh": _eval_3d_arm(fresh, w_fresh, seed)}
    payload["seconds"] = round(time.time() - t0)
    out_path.write_text(json.dumps(payload), encoding="utf-8")
    print(f"wrote {out_path} ({payload['seconds']} s)", flush=True)
    return out_path


def merge_all(seeds: list[int]) -> Path:
    merged = {"seeds": seeds, "pretrain_lives": PRETRAIN_LIVES, "eval_lives": EVAL_LIVES, "life_steps": LIFE_STEPS,
              "per_seed": {}}
    total = 0
    for s in seeds:
        data = json.loads((OUT_DIR / f"seed_{s}.json").read_text(encoding="utf-8"))
        total += int(data["board_mismatches"])
        merged["per_seed"][str(s)] = data
    if total != 0:
        raise AssertionError(f"Total board mismatches = {total}")
    out_path = OUT_DIR / "snake3d_main_all.json"
    out_path.write_text(json.dumps(merged), encoding="utf-8")
    print(f"merged {out_path} ({len(seeds)} seeds)")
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
