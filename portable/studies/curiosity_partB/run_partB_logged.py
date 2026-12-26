"""Run the unchanged Curiosity v1.1 Part B baseline (REAL vs REAL-ZEROED)
with `record_behavior_logs=True` and verify 160/160 lives are bit-for-bit
identical to the frozen Part B baseline (`partB_all.json`).

Usage:
    python portable/studies/curiosity_partB/run_partB_logged.py --seeds 100 101 ...
    python portable/studies/curiosity_partB/run_partB_logged.py --merge
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from portable.agent import Agent
from portable.checks import _run_curiosity_arm, check_curiosity_zeroed
from portable.config import before_here as Config
from portable.worlds.buttons import ButtonWorld

OUT_DIR = ROOT / "portable" / "output" / "curiosity_v1_1_partB_logged"
FROZEN_PART_B = ROOT / "portable" / "output" / "curiosity_v1_1_partB" / "partB_all.json"
DEFAULT_SEEDS = list(range(100, 116))
LIVES = 5

COMPARE_LIFE_KEYS = (
    "steps",
    "survived",
    "felt_mean",
    "meals",
    "model_err",
    "lp_sum",
    "lp_mean",
    "lp_pos_steps",
    "lp_pos_frac",
    "lp_quarters",
    "decisions_changed",
    "decisions_changed_frac",
    "visits_per_button",
    "buttons_tried",
    "distinct_signal_keys",
    "max_felt",
)


def _assert_equal(label: str, a, b) -> None:
    if isinstance(a, float) and isinstance(b, float):
        if math.isnan(a) and math.isnan(b):
            return
        if a != b:
            raise AssertionError(f"MISMATCH at {label}: frozen={a!r} vs logged={b!r}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            raise AssertionError(f"MISMATCH at {label}: len {len(a)} != {len(b)}")
        for i, (xa, xb) in enumerate(zip(a, b)):
            _assert_equal(f"{label}[{i}]", xa, xb)
    elif a != b:
        raise AssertionError(f"MISMATCH at {label}: frozen={a!r} vs logged={b!r}")


def run_seed(seed: int) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    agent_real = Agent(Config(), np.random.default_rng(seed))
    body_real = ButtonWorld()
    real_res = _run_curiosity_arm(
        agent_real,
        body_real,
        seed,
        lives=LIVES,
        max_steps=None,
        record_probes=False,
        record_behavior_logs=True,
    )
    zeroed_res = check_curiosity_zeroed(
        [seed], lives=LIVES, max_steps=None, record_behavior_logs=True
    )["real_zeroed"]["per_seed"][str(seed)]

    out_path = OUT_DIR / f"seed_{seed}.json"
    payload = {
        "seed": seed,
        "lives": LIVES,
        "max_steps": None,
        "real": real_res,
        "real_zeroed": zeroed_res,
    }
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return out_path


def merge_and_verify(seeds: list[int]) -> Path:
    frozen = json.loads(FROZEN_PART_B.read_text(encoding="utf-8"))
    per_seed_real: dict[str, dict] = {}
    per_seed_zeroed: dict[str, dict] = {}
    checked_lives = 0

    for s in seeds:
        s_str = str(s)
        seed_path = OUT_DIR / f"seed_{s}.json"
        if not seed_path.exists():
            raise FileNotFoundError(f"Missing seed file: {seed_path}")
        data = json.loads(seed_path.read_text(encoding="utf-8"))
        per_seed_real[s_str] = data["real"]
        per_seed_zeroed[s_str] = data["real_zeroed"]

        for arm_name, logged_arm in (("real", data["real"]), ("real_zeroed", data["real_zeroed"])):
            frozen_arm = frozen[arm_name]["per_seed"][s_str]
            if len(logged_arm["lives"]) != len(frozen_arm["lives"]) or len(logged_arm["lives"]) != LIVES:
                raise AssertionError(f"Life count mismatch for {arm_name} seed={s}")
            for k, (fl, ll) in enumerate(zip(frozen_arm["lives"], logged_arm["lives"])):
                for key in COMPARE_LIFE_KEYS:
                    _assert_equal(f"{arm_name} seed={s} life={k} {key}", fl[key], ll[key])
                checked_lives += 1

    merged = {
        "seeds": seeds,
        "lives": LIVES,
        "max_steps": None,
        "real": {"per_seed": per_seed_real},
        "real_zeroed": {"per_seed": per_seed_zeroed},
    }
    out_path = OUT_DIR / "partB_logged_all.json"
    out_path.write_text(json.dumps(merged, indent=2), encoding="utf-8")
    print(f"BIT_EXACT_MATCH: {checked_lives}/{len(seeds) * 2 * LIVES} lives")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds", type=int, nargs="*", default=None)
    parser.add_argument("--merge", action="store_true")
    args = parser.parse_args()

    if args.seeds:
        for s in args.seeds:
            p = run_seed(s)
            print(f"wrote {p}")
    if args.merge:
        p = merge_and_verify(DEFAULT_SEEDS)
        print(f"merged {p}")


if __name__ == "__main__":
    main()
