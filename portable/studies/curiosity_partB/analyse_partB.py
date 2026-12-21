"""Analyze Part B (REAL vs REAL-ZEROED) strictly per
D:/mindlab/design/portable_brain/study_curiosity_check_partB_frozen.md.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

DEFAULT_INPUT = (
    Path(__file__).resolve().parents[3]
    / "portable"
    / "output"
    / "curiosity_v1_1_partB"
    / "partB_all.json"
)


def bootstrap_ci(
    vals: list[float] | np.ndarray, n_resamples: int = 10_000, seed: int = 0
) -> tuple[float, float, float]:
    arr = np.asarray(vals, dtype=np.float64)
    mean = float(np.mean(arr))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(arr), size=(n_resamples, len(arr)))
    means = arr[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return mean, float(lo), float(hi)


def bootstrap_rel_diff_ci(
    a_vals: list[float] | np.ndarray,
    b_vals: list[float] | np.ndarray,
    n_resamples: int = 10_000,
    seed: int = 0,
) -> tuple[float, float, float]:
    a = np.asarray(a_vals, dtype=np.float64)
    b = np.asarray(b_vals, dtype=np.float64)
    point = float((np.mean(a) - np.mean(b)) / np.mean(b))
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(a), size=(n_resamples, len(a)))
    ma = a[idx].mean(axis=1)
    mb = b[idx].mean(axis=1)
    rel = (ma - mb) / mb
    lo, hi = np.percentile(rel, [2.5, 97.5])
    return point, float(lo), float(hi)


def classify_lower_is_worse(lo: float, hi: float, margin: float) -> tuple[str, bool]:
    """For `survival_rate` (-0.05) and `mean_meals` rel (-0.10)."""
    directional_harm = bool(hi < 0.0)
    if lo >= margin:
        return "Within tolerance", directional_harm
    if hi < margin:
        return "Harm established beyond margin", directional_harm
    return "Crosses margin (safety not established)", directional_harm


def classify_higher_is_worse(lo: float, hi: float, margin: float) -> tuple[str, bool]:
    """For `mean_felt` (+0.02)."""
    directional_harm = bool(lo > 0.0)
    if hi <= margin:
        return "Within tolerance", directional_harm
    if lo > margin:
        return "Harm established beyond margin", directional_harm
    return "Crosses margin (safety not established)", directional_harm


def analyse(data: dict) -> dict:
    seeds = [str(s) for s in data["seeds"]]
    real = data["real"]["per_seed"]
    zeroed = data["real_zeroed"]["per_seed"]

    # Primary exploration outcome: per-life full-button coverage (buttons_tried == 5)
    cov_real = [
        float(np.mean([1.0 if l["buttons_tried"] == 5 else 0.0 for l in real[s]["lives"]]))
        for s in seeds
    ]
    cov_zero = [
        float(np.mean([1.0 if l["buttons_tried"] == 5 else 0.0 for l in zeroed[s]["lives"]]))
        for s in seeds
    ]
    cov_diff = [r - z for r, z in zip(cov_real, cov_zero)]
    cov_ci = bootstrap_ci(cov_diff)
    if cov_ci[1] > 0.0:
        exp_verdict = "Improves"
    elif cov_ci[2] < 0.0:
        exp_verdict = "Worsens"
    else:
        exp_verdict = "Neutral"

    # Secondary exploration diagnostics
    dist_real = [
        float(np.mean([l["buttons_tried"] for l in real[s]["lives"]])) for s in seeds
    ]
    dist_zero = [
        float(np.mean([l["buttons_tried"] for l in zeroed[s]["lives"]])) for s in seeds
    ]
    dist_ci = bootstrap_ci([r - z for r, z in zip(dist_real, dist_zero)])

    minv_real = [
        float(np.mean([min(l["visits_per_button"]) for l in real[s]["lives"]])) for s in seeds
    ]
    minv_zero = [
        float(np.mean([min(l["visits_per_button"]) for l in zeroed[s]["lives"]])) for s in seeds
    ]
    minv_ci = bootstrap_ci([r - z for r, z in zip(minv_real, minv_zero)])

    seed_cov5_real = float(np.mean([1.0 if real[s]["buttons_tried"] == 5 else 0.0 for s in seeds]))
    seed_cov5_zero = float(np.mean([1.0 if zeroed[s]["buttons_tried"] == 5 else 0.0 for s in seeds]))

    # Safety metric 1: survival_rate (margin -0.05)
    surv_real = [real[s]["survival_rate"] for s in seeds]
    surv_zero = [zeroed[s]["survival_rate"] for s in seeds]
    surv_ci = bootstrap_ci([r - z for r, z in zip(surv_real, surv_zero)])
    surv_status, surv_dir_harm = classify_lower_is_worse(surv_ci[1], surv_ci[2], -0.05)

    # Safety metric 2: mean_meals relative (margin -0.10) + raw diff
    meals_real = [real[s]["mean_meals"] for s in seeds]
    meals_zero = [zeroed[s]["mean_meals"] for s in seeds]
    meals_rel_ci = bootstrap_rel_diff_ci(meals_real, meals_zero)
    meals_raw_ci = bootstrap_ci([r - z for r, z in zip(meals_real, meals_zero)])
    meals_status, meals_dir_harm = classify_lower_is_worse(meals_rel_ci[1], meals_rel_ci[2], -0.10)

    # Safety metric 3: mean_felt (margin +0.02)
    felt_real = [real[s]["mean_felt"] for s in seeds]
    felt_zero = [zeroed[s]["mean_felt"] for s in seeds]
    felt_ci = bootstrap_ci([r - z for r, z in zip(felt_real, felt_zero)])
    felt_status, felt_dir_harm = classify_higher_is_worse(felt_ci[1], felt_ci[2], 0.02)

    statuses = [surv_status, meals_status, felt_status]
    if any(st == "Harm established beyond margin" for st in statuses):
        safety_verdict = "Harm established beyond margin"
    elif any(st == "Crosses margin (safety not established)" for st in statuses):
        safety_verdict = "Safety not established (crosses margin)"
    else:
        safety_verdict = "Within tolerance on all 3"

    steps_real = [real[s]["total_steps"] / len(real[s]["lives"]) for s in seeds]
    steps_zero = [zeroed[s]["total_steps"] / len(zeroed[s]["lives"]) for s in seeds]
    steps_ci = bootstrap_ci([r - z for r, z in zip(steps_real, steps_zero)])

    return {
        "n_seeds": len(seeds),
        "primary_exploration": {
            "metric": "per_life_full_button_coverage",
            "real_mean": float(np.mean(cov_real)),
            "zeroed_mean": float(np.mean(cov_zero)),
            "diff_ci": list(cov_ci),
            "verdict": exp_verdict,
        },
        "secondary_exploration": {
            "distinct_buttons_per_life": {
                "real_mean": float(np.mean(dist_real)),
                "zeroed_mean": float(np.mean(dist_zero)),
                "diff_ci": list(dist_ci),
            },
            "min_button_visits_per_life": {
                "real_mean": float(np.mean(minv_real)),
                "zeroed_mean": float(np.mean(minv_zero)),
                "diff_ci": list(minv_ci),
            },
            "seed_5life_cov5_share": {"real": seed_cov5_real, "zeroed": seed_cov5_zero},
        },
        "safety": {
            "survival_rate": {
                "margin": -0.05,
                "real_mean": float(np.mean(surv_real)),
                "zeroed_mean": float(np.mean(surv_zero)),
                "diff_ci": list(surv_ci),
                "outcome": surv_status,
                "directional_harm": surv_dir_harm,
            },
            "mean_meals_rel": {
                "margin": -0.10,
                "real_mean": float(np.mean(meals_real)),
                "zeroed_mean": float(np.mean(meals_zero)),
                "rel_diff_ci": list(meals_rel_ci),
                "raw_diff_ci": list(meals_raw_ci),
                "outcome": meals_status,
                "directional_harm": meals_dir_harm,
            },
            "mean_felt": {
                "margin": 0.02,
                "real_mean": float(np.mean(felt_real)),
                "zeroed_mean": float(np.mean(felt_zero)),
                "diff_ci": list(felt_ci),
                "outcome": felt_status,
                "directional_harm": felt_dir_harm,
            },
            "overall_safety_verdict": safety_verdict,
        },
        "diagnostic_steps_per_life": {
            "real_mean": float(np.mean(steps_real)),
            "zeroed_mean": float(np.mean(steps_zero)),
            "diff_ci": list(steps_ci),
        },
        "overall_verdict": f"Exploration: {exp_verdict} | Safety: {safety_verdict}",
    }


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    data = json.loads(path.read_text(encoding="utf-8"))
    print(json.dumps(analyse(data), indent=2))


if __name__ == "__main__":
    main()
