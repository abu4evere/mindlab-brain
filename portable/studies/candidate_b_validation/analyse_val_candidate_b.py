"""Analyze 16 fresh paired seeds (200..215) comparing Candidate B vs. Baseline
in ButtonWorld (5 lives/seed) and SnakeWorld (80 lives/seed).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

IN_PATH = Path(r"D:\mindlab\portable\output\candidate_b_val\candidate_b_val_all.json")
N_BOOT = 10_000


def _boot_ci(diffs: np.ndarray, rng: np.random.Generator) -> tuple[float, float, float]:
    n = len(diffs)
    idx = rng.integers(0, n, size=(N_BOOT, n))
    means = diffs[idx].mean(axis=1)
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(diffs.mean()), float(lo), float(hi)


def main() -> None:
    data = json.loads(IN_PATH.read_text(encoding="utf-8"))
    seeds = [str(s) for s in data["seeds"]]
    rng = np.random.default_rng(0)

    print("=== 1. BUTTONWORLD VALIDATION (16 fresh seeds 200..215 x 5 lives = 80 lives/arm) ===")
    b_base = data["buttons"]["baseline"]
    b_cand = data["buttons"]["candidate"]
    btn_metrics = (
        ("full_cov", "Full coverage"),
        ("survived", "Survival rate"),
        ("felt_mean", "Mean felt badness"),
        ("meals", "Mean meals"),
        ("v_mean", "Value mean"),
        ("v_min", "Value min"),
    )
    for key, label in btn_metrics:
        if key == "v_min":
            base_s = np.array([min(l[key] for l in b_base[s]["lives"]) for s in seeds], dtype=float)
            cand_s = np.array([min(l[key] for l in b_cand[s]["lives"]) for s in seeds], dtype=float)
            b_disp = f"{base_s.min():+.2f} (seed mean {base_s.mean():+.2f})"
            c_disp = f"{cand_s.min():+.2f} (seed mean {cand_s.mean():+.2f})"
        else:
            base_s = np.array([np.mean([l[key] for l in b_base[s]["lives"]]) for s in seeds], dtype=float)
            cand_s = np.array([np.mean([l[key] for l in b_cand[s]["lives"]]) for s in seeds], dtype=float)
            b_disp = f"{base_s.mean():.4f}"
            c_disp = f"{cand_s.mean():.4f}"
        m, lo, hi = _boot_ci(cand_s - base_s, rng)
        print(f"  {label:<18}: BASE={b_disp} | CAND_B={c_disp} | diff={m:+.4f} [{lo:+.4f}, {hi:+.4f}]")

    print("\n=== 2. SNAKEWORLD VALIDATION (16 fresh seeds 200..215 x 80 lives = 1,280 lives/arm) ===")
    s_base = data["snake"]["baseline"]
    s_cand = data["snake"]["candidate"]
    blocks = (("L1-20", 1, 20), ("L21-50", 21, 50), ("L51-80", 51, 80))

    for bname, lo_l, hi_l in blocks:
        print(f"\nBlock {bname}:")
        for metric_name, fn in (
            ("Mean steps", lambda ls: np.mean([l["steps"] for l in ls])),
            ("Mean apples", lambda ls: np.mean([l["apples"] for l in ls])),
            ("Early wall (<15st)", lambda ls: np.mean([1.0 if (l["reason"] == "wall" and l["steps"] < 15) else 0.0 for l in ls])),
            ("Wall death rate", lambda ls: np.mean([1.0 if l["reason"] == "wall" else 0.0 for l in ls])),
            ("Self death rate", lambda ls: np.mean([1.0 if l["reason"] == "self" else 0.0 for l in ls])),
            ("Starved rate", lambda ls: np.mean([1.0 if l["reason"] == "starved" else 0.0 for l in ls])),
            ("Value mean", lambda ls: np.mean([l["v_mean"] for l in ls])),
        ):
            base_s = np.array(
                [fn([l for l in s_base[s]["lives"] if lo_l <= l["life"] <= hi_l]) for s in seeds],
                dtype=float,
            )
            cand_s = np.array(
                [fn([l for l in s_cand[s]["lives"] if lo_l <= l["life"] <= hi_l]) for s in seeds],
                dtype=float,
            )
            m, ci_lo, ci_hi = _boot_ci(cand_s - base_s, rng)
            print(
                f"  {metric_name:<20}: BASE={base_s.mean():7.3f} | CAND_B={cand_s.mean():7.3f} | "
                f"diff={m:+7.3f} [{ci_lo:+7.3f}, {ci_hi:+7.3f}]"
            )

        base_vmin = min(l["v_min"] for s in seeds for l in s_base[s]["lives"] if lo_l <= l["life"] <= hi_l)
        cand_vmin = min(l["v_min"] for s in seeds for l in s_cand[s]["lives"] if lo_l <= l["life"] <= hi_l)
        base_amax = max(l["apples"] for s in seeds for l in s_base[s]["lives"] if lo_l <= l["life"] <= hi_l)
        cand_amax = max(l["apples"] for s in seeds for l in s_cand[s]["lives"] if lo_l <= l["life"] <= hi_l)
        print(f"  {'v_min (overall)':<20}: BASE={base_vmin:+7.2f} | CAND_B={cand_vmin:+7.2f} | max_apples: BASE={base_amax} vs CAND_B={cand_amax}")

    # Rank Candidate B seeds by L51-80 mean apples to pick exact median (typical) seed
    ranked = []
    for s in seeds:
        l51 = [l for l in s_cand[s]["lives"] if 51 <= l["life"] <= 80]
        ranked.append((float(np.mean([l["apples"] for l in l51])), float(np.mean([l["steps"] for l in l51])), int(s)))
    ranked.sort()
    print("\n=== 3. CANDIDATE B PER-SEED L51-80 RANKING (for Typical Run selection) ===")
    for rank, (ma, ms, s_int) in enumerate(ranked, 1):
        print(f"  #{rank:2d} seed={s_int}: mean_apples={ma:5.2f}, mean_steps={ms:6.1f}")
    med_idx = len(ranked) // 2
    print(f"Median (typical) seed: seed={ranked[med_idx][2]} (L51-80 mean_apples={ranked[med_idx][0]:.2f}, mean_steps={ranked[med_idx][1]:.1f})")


if __name__ == "__main__":
    main()
