"""Analyze the logged Curiosity v1.1 Part B baseline (`partB_logged_all.json`):
1. Coverage timing across all 80 lives (cutoffs 50, 100, 210, 500, 1000, 1500, 3000)
   plus per-role first-visit timing (switch, feeder, noise, nothing).
2. Opportunity-adjusted feeder use and meal conversion across all 80 lives
   (no survival selection bias), with 16-seed paired bootstrap 95% CIs.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
IN_PATH = ROOT / "portable" / "output" / "curiosity_v1_1_partB_logged" / "partB_logged_all.json"

CUTOFFS = (50, 100, 210, 500, 1000, 1500, 3000)
ROLES = ("switch", "feeder", "noise", "nothing")
N_BOOT = 10_000


def _boot_ci(diffs: np.ndarray, rng: np.random.Generator) -> tuple[float, float, float]:
    n = len(diffs)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    means = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(diffs.mean()), float(lo), float(hi)


def _life_role_first_step(life: dict, role: str) -> int | None:
    steps = [
        fv
        for r, fv in zip(life["roles"], life["first_visit_step_per_button"])
        if r == role and fv is not None
    ]
    return min(steps) if steps else None


def _seed_feeder_stats(lives: list[dict]) -> dict[str, float]:
    steps_total = sum(l["steps"] for l in lives)
    fls = [l["feeder_log"] for l in lives]
    s_avail = sum(f["steps_feeder_available"] for f in fls)
    s_avail_h = sum(f["steps_feeder_available_and_hungry"] for f in fls)
    s_unavail = steps_total - s_avail
    v_tot = sum(f["feeder_visits_total"] for f in fls)
    v_avail = sum(f["feeder_visits_when_available"] for f in fls)
    v_unavail = sum(f["feeder_visits_when_unavailable"] for f in fls)
    v_avail_h = sum(f["feeder_visits_when_available_and_hungry"] for f in fls)
    v_zero_h = sum(f["feeder_available_at_zero_hunger_visits"] for f in fls)
    meals = sum(f["meals_earned"] for f in fls)
    meals_avail = sum(f["meals_earned_when_available"] for f in fls)

    return {
        "steps_total": float(steps_total),
        "steps_avail": float(s_avail),
        "steps_avail_hungry": float(s_avail_h),
        "steps_unavail": float(s_unavail),
        "avail_frac": s_avail / steps_total,
        "avail_hungry_frac": s_avail_h / steps_total,
        "visits_total": float(v_tot),
        "visits_avail": float(v_avail),
        "visits_unavail": float(v_unavail),
        "visits_avail_hungry": float(v_avail_h),
        "visits_zero_hunger": float(v_zero_h),
        "meals": float(meals),
        "meals_avail": float(meals_avail),
        "visits_per_avail_step": v_avail / s_avail if s_avail > 0 else float("nan"),
        "visits_per_avail_hungry_step": v_avail_h / s_avail_h if s_avail_h > 0 else float("nan"),
        "visits_per_unavail_step": v_unavail / s_unavail if s_unavail > 0 else float("nan"),
        "meals_per_avail_step": meals_avail / s_avail if s_avail > 0 else float("nan"),
        "meals_per_avail_hungry_step": meals_avail / s_avail_h if s_avail_h > 0 else float("nan"),
        "conv_when_avail": meals_avail / v_avail if v_avail > 0 else float("nan"),
        "conv_when_avail_hungry": meals_avail / v_avail_h if v_avail_h > 0 else float("nan"),
        "conv_overall": meals / v_tot if v_tot > 0 else float("nan"),
        "zero_hunger_share_of_avail_visits": v_zero_h / v_avail if v_avail > 0 else float("nan"),
    }


def main() -> None:
    data = json.loads(IN_PATH.read_text(encoding="utf-8"))
    seeds = [str(s) for s in data["seeds"]]
    rng = np.random.default_rng(0)

    print("=== 1. COVERAGE TIMING (ALL 80 LIVES IN DENOMINATOR) ===")
    print(f"{'Cutoff':>6} | {'REAL':>12} | {'ZEROED':>12} | {'Diff (REAL-ZEROED) [95% CI]':>32}")
    print("-" * 72)
    for t in CUTOFFS:
        r_rates = []
        z_rates = []
        for s in seeds:
            r_lives = data["real"]["per_seed"][s]["lives"]
            z_lives = data["real_zeroed"]["per_seed"][s]["lives"]
            r_rates.append(
                sum(1 for l in r_lives if l["step_all_buttons_tried"] is not None and l["step_all_buttons_tried"] <= t)
                / len(r_lives)
            )
            z_rates.append(
                sum(1 for l in z_lives if l["step_all_buttons_tried"] is not None and l["step_all_buttons_tried"] <= t)
                / len(z_lives)
            )
        r_arr = np.array(r_rates)
        z_arr = np.array(z_rates)
        m, lo, hi = _boot_ci(r_arr - z_arr, rng)
        r_cnt = int(round(r_arr.mean() * 80))
        z_cnt = int(round(z_arr.mean() * 80))
        print(f"{t:>6} | {r_arr.mean():6.4f} ({r_cnt:2d}/80) | {z_arr.mean():6.4f} ({z_cnt:2d}/80) | {m:+7.4f} [{lo:+7.4f}, {hi:+7.4f}]")

    print("\n=== 1b. CONDITIONAL TIMING AMONG LIVES THAT REACHED 5/5 (DESCRIPTIVE ONLY) ===")
    for arm_label, arm_key in (("REAL", "real"), ("ZEROED", "real_zeroed")):
        vals = [
            l["step_all_buttons_tried"]
            for s in seeds
            for l in data[arm_key]["per_seed"][s]["lives"]
            if l["step_all_buttons_tried"] is not None
        ]
        arr = np.array(vals, dtype=float)
        print(
            f"{arm_label:>6}: n={len(vals)}/80, mean={arr.mean():.2f}, median={np.median(arr):.1f}, "
            f"iqr=[{np.percentile(arr, 25):.1f}, {np.percentile(arr, 75):.1f}], min={arr.min():.0f}, max={arr.max():.0f}"
        )

    print("\n=== 1c. PER-ROLE FIRST VISIT BY CUTOFF (ALL 80 LIVES IN DENOMINATOR) ===")
    for role in ROLES:
        print(f"\nRole: {role}")
        for t in (50, 100, 210, 500, 3000):
            r_rates, z_rates = [], []
            for s in seeds:
                r_lives = data["real"]["per_seed"][s]["lives"]
                z_lives = data["real_zeroed"]["per_seed"][s]["lives"]
                r_rates.append(
                    sum(1 for l in r_lives if (fs := _life_role_first_step(l, role)) is not None and fs <= t)
                    / len(r_lives)
                )
                z_rates.append(
                    sum(1 for l in z_lives if (fs := _life_role_first_step(l, role)) is not None and fs <= t)
                    / len(z_lives)
                )
            r_arr, z_arr = np.array(r_rates), np.array(z_rates)
            m, lo, hi = _boot_ci(r_arr - z_arr, rng)
            print(f"  step<={t:4d}: REAL={r_arr.mean():.4f} ZEROED={z_arr.mean():.4f} diff={m:+.4f} [{lo:+.4f}, {hi:+.4f}]")

    print("\n=== 2. OPPORTUNITY-ADJUSTED FEEDER USE & CONVERSION (ALL 80 LIVES) ===")
    r_seed_stats = [_seed_feeder_stats(data["real"]["per_seed"][s]["lives"]) for s in seeds]
    z_seed_stats = [_seed_feeder_stats(data["real_zeroed"]["per_seed"][s]["lives"]) for s in seeds]

    r_all_lives = [l for s in seeds for l in data["real"]["per_seed"][s]["lives"]]
    z_all_lives = [l for s in seeds for l in data["real_zeroed"]["per_seed"][s]["lives"]]
    r_pooled = _seed_feeder_stats(r_all_lives)
    z_pooled = _seed_feeder_stats(z_all_lives)

    print("Pooled counts (across all 80 lives):")
    for k in (
        "steps_total",
        "steps_avail",
        "steps_avail_hungry",
        "steps_unavail",
        "visits_total",
        "visits_avail",
        "visits_avail_hungry",
        "visits_zero_hunger",
        "visits_unavail",
        "meals",
        "meals_avail",
    ):
        print(f"  {k:<22}: REAL={int(r_pooled[k]):7d} | ZEROED={int(z_pooled[k]):7d}")

    print("\n16-seed paired comparison (mean across seeds, REAL - ZEROED [95% CI]):")
    rate_keys = (
        "avail_frac",
        "avail_hungry_frac",
        "visits_per_avail_step",
        "visits_per_avail_hungry_step",
        "visits_per_unavail_step",
        "meals_per_avail_step",
        "meals_per_avail_hungry_step",
        "conv_when_avail",
        "conv_when_avail_hungry",
        "conv_overall",
        "zero_hunger_share_of_avail_visits",
    )
    for k in rate_keys:
        r_vals = np.array([st[k] for st in r_seed_stats], dtype=float)
        z_vals = np.array([st[k] for st in z_seed_stats], dtype=float)
        valid = np.isfinite(r_vals) & np.isfinite(z_vals)
        n_valid = int(valid.sum())
        if n_valid == len(seeds):
            m, lo, hi = _boot_ci(r_vals - z_vals, rng)
            print(
                f"  {k:<33}: REAL={r_vals.mean():.4f} (pool {r_pooled[k]:.4f}) | "
                f"ZEROED={z_vals.mean():.4f} (pool {z_pooled[k]:.4f}) | "
                f"diff={m:+.4f} [{lo:+.4f}, {hi:+.4f}]"
            )
        else:
            m, lo, hi = _boot_ci(r_vals[valid] - z_vals[valid], rng)
            print(
                f"  {k:<33}: n_valid={n_valid}/16 | REAL={r_vals[valid].mean():.4f} (pool {r_pooled[k]:.4f}) | "
                f"ZEROED={z_vals[valid].mean():.4f} (pool {z_pooled[k]:.4f}) | "
                f"diff={m:+.4f} [{lo:+.4f}, {hi:+.4f}]"
            )


if __name__ == "__main__":
    main()
