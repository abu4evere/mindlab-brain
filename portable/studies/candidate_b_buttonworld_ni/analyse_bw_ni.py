"""Frozen analysis script for Candidate B ButtonWorld Non-Inferiority Check
(seeds 300..459, 5 lives/seed = 800 lives/arm).

Primary rule (frozen before data):
  - Paired survival diff per seed: d_s = mean(survived_cand[s]) - mean(survived_base[s])
  - 10,000-draw percentile bootstrap (`np.random.default_rng(0)`)
  - PASS if one-sided 95% lower bound (5th percentile) >= -0.05
  - HARM BEYOND TOLERANCE if one-sided 95% upper bound (95th percentile) < -0.05
  - INCONCLUSIVE otherwise
  - Two-sided 95% CI [2.5%, 97.5%] reported for context only.
"""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

IN_PATH = Path(r"D:\mindlab\portable\output\candidate_b_bw_ni\bw_ni_all.json")
EXPECTED_SEEDS = list(range(300, 460))
MARGIN = -0.05
N_BOOT = 10_000


def _boot(diffs: np.ndarray, rng: np.random.Generator) -> dict[str, float]:
    n = len(diffs)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    means = diffs[idx].mean(axis=1)
    p2_5, p5, p95, p97_5 = np.percentile(means, [2.5, 5.0, 95.0, 97.5])
    return {
        "mean": float(diffs.mean()),
        "sd": float(diffs.std(ddof=1)),
        "se": float(diffs.std(ddof=1) / math.sqrt(n)),
        "lb_1s_95": float(p5),
        "ub_1s_95": float(p95),
        "ci_2s_lo": float(p2_5),
        "ci_2s_hi": float(p97_5),
    }


def main() -> None:
    data = json.loads(IN_PATH.read_text(encoding="utf-8"))
    if data["seeds"] != EXPECTED_SEEDS:
        raise AssertionError(f"Expected seeds 300..459, got {data['seeds'][:5]}..{data['seeds'][-5:]}")
    seeds = [str(s) for s in EXPECTED_SEEDS]
    rng = np.random.default_rng(0)

    base = data["baseline"]
    cand = data["candidate"]

    b_surv = np.array([np.mean([l["survived"] for l in base[s]["lives"]]) for s in seeds], dtype=float)
    c_surv = np.array([np.mean([l["survived"] for l in cand[s]["lives"]]) for s in seeds], dtype=float)
    d_surv = c_surv - b_surv
    st = _boot(d_surv, rng)

    if st["lb_1s_95"] >= MARGIN:
        verdict = "PASS (within -5 pp tolerance)"
    elif st["ub_1s_95"] < MARGIN:
        verdict = "HARM BEYOND TOLERANCE (< -5 pp)"
    else:
        verdict = "INCONCLUSIVE"

    print("=== PRIMARY OUTCOME: BUTTONWORLD SURVIVAL (160 seeds 300..459 x 5 lives = 800 lives/arm) ===")
    print(f"  Baseline survival : {b_surv.mean():.4f} ({int(round(b_surv.mean()*800))}/800)")
    print(f"  Candidate survival: {c_surv.mean():.4f} ({int(round(c_surv.mean()*800))}/800)")
    print(f"  Paired diff (CAND - BASE): {st['mean']:+.4f} (paired SD={st['sd']:.4f}, SE={st['se']:.4f})")
    print(f"  One-sided 95% lower bound : {st['lb_1s_95']:+.4f}  (margin = {MARGIN:+.4f})")
    print(f"  One-sided 95% upper bound : {st['ub_1s_95']:+.4f}")
    print(f"  Two-sided 95% CI (context): [{st['ci_2s_lo']:+.4f}, {st['ci_2s_hi']:+.4f}]")
    print(f"  VERDICT: {verdict}")

    print("\n=== SECONDARY CONTEXT METRICS (DESCRIPTIVE ONLY) ===")
    for key, label in (
        ("full_cov", "Full button coverage"),
        ("felt_mean", "Mean felt badness"),
        ("meals", "Mean meals"),
        ("v_mean", "Value mean"),
    ):
        b_arr = np.array([np.mean([l[key] for l in base[s]["lives"]]) for s in seeds], dtype=float)
        c_arr = np.array([np.mean([l[key] for l in cand[s]["lives"]]) for s in seeds], dtype=float)
        res = _boot(c_arr - b_arr, rng)
        print(
            f"  {label:<20}: BASE={b_arr.mean():.4f} | CAND={c_arr.mean():.4f} | "
            f"diff={res['mean']:+.4f} (2-sided 95% CI [{res['ci_2s_lo']:+.4f}, {res['ci_2s_hi']:+.4f}])"
        )

    b_vmin_seed = np.array([min(l["v_min"] for l in base[s]["lives"]) for s in seeds], dtype=float)
    c_vmin_seed = np.array([min(l["v_min"] for l in cand[s]["lives"]) for s in seeds], dtype=float)
    res_vmin = _boot(c_vmin_seed - b_vmin_seed, rng)
    print(
        f"  {'Value min (seed)':<20}: BASE={b_vmin_seed.mean():+.4f} (overall {b_vmin_seed.min():+.2f}) | "
        f"CAND={c_vmin_seed.mean():+.4f} (overall {c_vmin_seed.min():+.2f}) | "
        f"diff={res_vmin['mean']:+.4f} (2-sided 95% CI [{res_vmin['ci_2s_lo']:+.4f}, {res_vmin['ci_2s_hi']:+.4f}])"
    )


if __name__ == "__main__":
    main()
