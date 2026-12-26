"""Frozen ButtonWorld non-inferiority runner:
Candidate B (`6f071145` at D:\\mindlab-candidate) vs. Baseline (`65b051e3` at D:\\mindlab)
on 160 fresh paired seeds `300..459` (5 lives per seed = 800 lives/arm).

Each arm executes in an isolated Python subprocess with `PYTHONPATH` pinned to
its exact worktree. No peeking, no early stopping, no extra seeds.

Usage:
  python portable/studies/candidate_b_buttonworld_ni/run_bw_ni.py --start 300 --end 379
  python portable/studies/candidate_b_buttonworld_ni/run_bw_ni.py --start 380 --end 459
  python portable/studies/candidate_b_buttonworld_ni/run_bw_ni.py --merge
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

SEEDS = list(range(300, 460))
LIVES = 5
OUT_DIR = Path(r"D:\mindlab\portable\output\candidate_b_bw_ni")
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
    for k in range(LIVES):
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


def _worker_one_seed(arm: str, seed: int) -> None:
    if seed not in SEEDS:
        raise ValueError(f"Seed {seed} outside frozen range 300..459")
    repo = REPOS[arm]
    if str(repo) not in sys.path:
        sys.path.insert(0, str(repo))
    res = run_buttons_seed(seed)
    out_file = OUT_DIR / f"{arm}_seed_{seed}.json"
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(json.dumps(res), encoding="utf-8")
    print(f"done {arm}_seed_{seed}.json", flush=True)


def run_range(start: int, end: int) -> None:
    if start < 300 or end > 459 or start > end:
        raise ValueError(f"Invalid seed range {start}..{end}; must lie within 300..459")
    script = Path(__file__).resolve()
    for s in range(start, end + 1):
        for arm in ("baseline", "candidate"):
            out_file = OUT_DIR / f"{arm}_seed_{s}.json"
            if out_file.exists():
                continue
            repo = REPOS[arm]
            env = os.environ.copy()
            env["PYTHONPATH"] = str(repo)
            subprocess.run(
                [sys.executable, str(script), "--worker", arm, str(s)],
                cwd=str(repo),
                env=env,
                check=True,
            )


def merge_all() -> Path:
    merged = {"seeds": SEEDS, "lives_per_seed": LIVES, "baseline": {}, "candidate": {}}
    for arm in ("baseline", "candidate"):
        for s in SEEDS:
            p = OUT_DIR / f"{arm}_seed_{s}.json"
            if not p.exists():
                raise FileNotFoundError(f"Missing frozen seed file: {p}")
            data = json.loads(p.read_text(encoding="utf-8"))
            if len(data["lives"]) != LIVES:
                raise AssertionError(f"Expected {LIVES} lives for {arm} seed {s}")
            merged[arm][str(s)] = data
    out_path = OUT_DIR / "bw_ni_all.json"
    out_path.write_text(json.dumps(merged), encoding="utf-8")
    print(f"merged {out_path} ({len(SEEDS)} seeds x {LIVES} lives x 2 arms = {len(SEEDS) * LIVES * 2} lives)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=None)
    parser.add_argument("--end", type=int, default=None)
    parser.add_argument("--merge", action="store_true")
    parser.add_argument("--worker", nargs=2, metavar=("ARM", "SEED"))
    args = parser.parse_args()

    if args.worker:
        _worker_one_seed(args.worker[0], int(args.worker[1]))
        return
    if args.start is not None and args.end is not None:
        run_range(args.start, args.end)
    if args.merge:
        merge_all()


if __name__ == "__main__":
    main()
