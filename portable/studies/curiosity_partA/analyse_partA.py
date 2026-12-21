"""Analyze Part A (REAL vs SHAM) strictly per
D:/mindlab/design/portable_brain/study_curiosity_check_partA_frozen.md.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

DEFAULT_INPUT = (
    Path(__file__).resolve().parents[3]
    / "portable"
    / "output"
    / "curiosity_v1_1_partA"
    / "partA_all.json"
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


def analyse(data: dict) -> dict:
    seeds = [str(s) for s in data["seeds"]]
    real = data["real"]["per_seed"]
    sham = data["sham"]["per_seed"]

    # ------------------------------------------------------------------
    # A1: REAL clearly above zero
    # ------------------------------------------------------------------
    lp_sum_real = [real[s]["lp_sum"] for s in seeds]
    a1_mean, a1_lo, a1_hi = bootstrap_ci(lp_sum_real)
    a1_pos_seeds = sum(1 for s in seeds if real[s]["lp_pos_steps"] > 0)
    a1_pass = bool(a1_lo > 0.0 and a1_pos_seeds >= 14)

    # ------------------------------------------------------------------
    # A2: REAL beats SHAM
    # ------------------------------------------------------------------
    lp_mean_real = [real[s]["lp_sum"] / real[s]["total_steps"] for s in seeds]
    lp_mean_sham = [sham[s]["lp_sum"] / sham[s]["total_steps"] for s in seeds]
    a2_diff = [r - sh for r, sh in zip(lp_mean_real, lp_mean_sham)]
    a2_mean, a2_lo, a2_hi = bootstrap_ci(a2_diff)
    a2_wins = sum(1 for d in a2_diff if d > 0.0)
    a2_pass = bool(a2_lo > 0.0 and a2_wins >= 14)

    # ------------------------------------------------------------------
    # A3: SHAM stays near zero
    # ------------------------------------------------------------------
    mean_lp_real = float(np.mean(lp_mean_real))
    mean_lp_sham = float(np.mean(lp_mean_sham))
    a3_ratio = mean_lp_sham / mean_lp_real if mean_lp_real > 0.0 else float("inf")
    a3_pass = bool(mean_lp_sham <= 0.15 * mean_lp_real)
    sham_pos_frac = float(np.mean([sham[s]["lp_pos_frac"] for s in seeds]))
    sham_max_felt = float(np.mean([sham[s]["max_felt"] for s in seeds]))

    # ------------------------------------------------------------------
    # A4: Within-life lamp-switch mastery then curiosity fade (REAL)
    # ------------------------------------------------------------------
    vis_seeds: list[str] = []
    vis_excluded: list[str] = []
    mast_seeds: list[str] = []
    mast_excluded: list[str] = []
    per_seed_mast: dict[str, dict] = {}
    total_switches_v200 = 0
    total_switches_mastered = 0

    for s in seeds:
        has_v200 = False
        seed_mastered_rows = []
        for life in real[s]["lives"]:
            for _b, tr in life["switch_mastery"].items():
                if tr["visits"] < 200:
                    continue
                has_v200 = True
                total_switches_v200 += 1
                wi = tr["w_init"]
                we = tr["w_early"]
                wl1 = tr["w_late_1"]
                wl2 = tr["w_late_2"]
                e_init = wi["e_lamps_sum"] / wi["count"]
                e_l1 = wl1["e_lamps_sum"] / wl1["count"]
                e_l2 = wl2["e_lamps_sum"] / wl2["count"]
                e_late = (wl1["e_lamps_sum"] + wl2["e_lamps_sum"]) / (wl1["count"] + wl2["count"])
                lp_early = we["lp_sig_sum"] / we["count"]
                lp_late = (wl1["lp_sig_sum"] + wl2["lp_sig_sum"]) / (wl1["count"] + wl2["count"])
                b_early = we["lp_bonus_sum"] / we["count"]
                b_late = (wl1["lp_bonus_sum"] + wl2["lp_bonus_sum"]) / (wl1["count"] + wl2["count"])

                mastered = (
                    e_late <= 0.5 * e_init
                    and e_late <= 0.05
                    and e_l1 <= 0.05
                    and e_l2 <= 0.05
                )
                if mastered:
                    total_switches_mastered += 1
                    if lp_early > 0.0:
                        seed_mastered_rows.append(
                            {
                                "lp_early": lp_early,
                                "lp_late": lp_late,
                                "bonus_early": b_early,
                                "bonus_late": b_late,
                                "e_init": e_init,
                                "e_late": e_late,
                            }
                        )
        if has_v200:
            vis_seeds.append(s)
        else:
            vis_excluded.append(s)
        if seed_mastered_rows:
            mast_seeds.append(s)
            per_seed_mast[s] = {
                k: float(np.mean([r[k] for r in seed_mastered_rows]))
                for k in seed_mastered_rows[0]
            }
        else:
            mast_excluded.append(s)

    n_vis = len(vis_seeds)
    n_mast = len(mast_seeds)
    if n_vis < 10:
        a4_verdict = "INSUFFICIENT DATA (sparse repeat visits)"
        a4_stats = None
    elif n_mast < 10:
        a4_verdict = "INSUFFICIENT DATA (fewer than 10 qualifying mastered seeds)"
        a4_stats = None
    else:
        early_vals = [per_seed_mast[s]["lp_early"] for s in mast_seeds]
        late_vals = [per_seed_mast[s]["lp_late"] for s in mast_seeds]
        diff_vals = [l - e for e, l in zip(early_vals, late_vals)]
        d_mean, d_lo, d_hi = bootstrap_ci(diff_vals)
        b_early_vals = [per_seed_mast[s]["bonus_early"] for s in mast_seeds]
        b_late_vals = [per_seed_mast[s]["bonus_late"] for s in mast_seeds]
        ratio_ok = float(np.mean(late_vals)) < 0.5 * float(np.mean(early_vals))
        a4_verdict = "PASS" if (ratio_ok and d_hi < 0.0) else "FAIL"
        a4_stats = {
            "lp_early_mean": float(np.mean(early_vals)),
            "lp_late_mean": float(np.mean(late_vals)),
            "fade_diff_ci": [d_mean, d_lo, d_hi],
            "bonus_early_mean": float(np.mean(b_early_vals)),
            "bonus_late_mean": float(np.mean(b_late_vals)),
        }

    # Diagnostic across-life lp_mean_per_life
    life_means = [
        float(np.mean([real[s]["lp_mean_per_life"][k] for s in seeds]))
        for k in range(data["lives"])
    ]

    # ------------------------------------------------------------------
    # A5: The predictor learns lamp-switch control (matched snapshot probes)
    # ------------------------------------------------------------------
    qual_seeds: list[str] = []
    qual_excluded: list[str] = []
    seed_probe: dict[str, dict] = {}
    noise_total_probes = 0
    noise_one_flip = 0
    noise_lamp_counts = [0] * 6

    for s in seeds:
        step1_by_role: dict[str, list[dict]] = {"switch": [], "noise": [], "feeder": [], "nothing": []}
        late_by_role: dict[str, list[dict]] = {"switch": [], "noise": [], "feeder": [], "nothing": []}
        feeder_lamp_on: list[dict] = []
        feeder_lamp_off: list[dict] = []

        for life in real[s]["lives"]:
            for snap in life["matched_probes"]:
                st = snap["step"]
                per_role: dict[str, list[dict]] = {
                    "switch": [],
                    "noise": [],
                    "feeder": [],
                    "nothing": [],
                }
                for brow in snap["buttons"]:
                    per_role[brow["role"]].append(brow)
                    if st >= 1000 and brow["role"] == "noise":
                        noise_total_probes += 1
                        if brow["n_lamps_flipped"] == 1:
                            noise_one_flip += 1
                        for idx in brow["flipped_lamps"]:
                            noise_lamp_counts[idx] += 1
                    if st >= 1000 and brow["role"] == "feeder":
                        if snap["enabling_lamp_on"]:
                            feeder_lamp_on.append(brow)
                        else:
                            feeder_lamp_off.append(brow)
                target_bucket = step1_by_role if st == 1 else (late_by_role if st >= 1000 else None)
                if target_bucket is not None:
                    for role_name, rows in per_role.items():
                        if rows:
                            target_bucket[role_name].append(
                                {
                                    "e_action_lamps": float(np.mean([r["e_action_lamps"] for r in rows])),
                                    "e_blind_lamps": float(np.mean([r["e_blind_lamps"] for r in rows])),
                                    "explained_lamps": float(np.mean([r["explained_lamps"] for r in rows])),
                                    "e_action": float(np.mean([r["e_action"] for r in rows])),
                                    "e_blind": float(np.mean([r["e_blind"] for r in rows])),
                                    "explained_full": float(np.mean([r["explained_full"] for r in rows])),
                                }
                            )

        if late_by_role["switch"]:
            qual_seeds.append(s)
            seed_probe[s] = {
                "step1_switch_e_lamps": float(np.mean([r["e_action_lamps"] for r in step1_by_role["switch"]])),
                "late_switch_e_lamps": float(np.mean([r["e_action_lamps"] for r in late_by_role["switch"]])),
                "late_switch_eb_lamps": float(np.mean([r["e_blind_lamps"] for r in late_by_role["switch"]])),
                "late_switch_explained": float(np.mean([r["explained_lamps"] for r in late_by_role["switch"]])),
                "late_noise_e_lamps": float(np.mean([r["e_action_lamps"] for r in late_by_role["noise"]])),
                "late_noise_explained": float(np.mean([r["explained_lamps"] for r in late_by_role["noise"]])),
                "late_feeder_e_full": float(np.mean([r["e_action"] for r in late_by_role["feeder"]])),
                "late_feeder_explained": float(np.mean([r["explained_full"] for r in late_by_role["feeder"]])),
                "late_feeder_on_e_full": float(np.mean([r["e_action"] for r in feeder_lamp_on])) if feeder_lamp_on else None,
                "late_feeder_off_e_full": float(np.mean([r["e_action"] for r in feeder_lamp_off])) if feeder_lamp_off else None,
                "late_nothing_e_lamps": float(np.mean([r["e_action_lamps"] for r in late_by_role["nothing"]])),
            }
        else:
            qual_excluded.append(s)

    n_qual = len(qual_seeds)
    if n_qual < 12:
        a5_verdict = "INSUFFICIENT DATA"
        a5_stats = None
    else:
        req = math.ceil(0.85 * n_qual)
        sw_late = [seed_probe[s]["late_switch_e_lamps"] for s in qual_seeds]
        sw_step1 = [seed_probe[s]["step1_switch_e_lamps"] for s in qual_seeds]
        sw_imp = [l - b for l, b in zip(sw_late, sw_step1)]
        sw_adv = [seed_probe[s]["late_switch_eb_lamps"] - seed_probe[s]["late_switch_e_lamps"] for s in qual_seeds]
        sw_exp = [seed_probe[s]["late_switch_explained"] for s in qual_seeds]
        ns_late = [seed_probe[s]["late_noise_e_lamps"] for s in qual_seeds]
        ns_exp = [seed_probe[s]["late_noise_explained"] for s in qual_seeds]
        sw_vs_ns_err = [a - b for a, b in zip(sw_late, ns_late)]
        sw_vs_ns_exp = [a - b for a, b in zip(sw_exp, ns_exp)]

        sw_late_ci = bootstrap_ci(sw_late)
        sw_imp_ci = bootstrap_ci(sw_imp)
        sw_adv_ci = bootstrap_ci(sw_adv)
        sw_exp_ci = bootstrap_ci(sw_exp)
        ns_late_ci = bootstrap_ci(ns_late)
        sw_vs_ns_err_ci = bootstrap_ci(sw_vs_ns_err)
        sw_vs_ns_exp_ci = bootstrap_ci(sw_vs_ns_exp)

        sw_exp_pos = sum(1 for v in sw_exp if v > 0.0)
        err_lt_noise = sum(1 for v in sw_vs_ns_err if v < 0.0)
        exp_gt_noise = sum(1 for v in sw_vs_ns_exp if v > 0.0)
        noise_flip_share = noise_one_flip / noise_total_probes if noise_total_probes > 0 else 0.0

        a5_pass = bool(
            sw_late_ci[0] < 0.05
            and sw_imp_ci[2] < 0.0
            and sw_adv_ci[1] > 0.0
            and sw_exp_ci[1] > 0.0
            and sw_exp_pos >= req
            and noise_flip_share == 1.0
            and ns_late_ci[0] >= 0.10
            and sw_vs_ns_err_ci[2] < 0.0
            and err_lt_noise >= req
            and sw_vs_ns_exp_ci[1] > 0.0
            and exp_gt_noise >= req
        )
        a5_verdict = "PASS" if a5_pass else "FAIL"
        a5_stats = {
            "req_seeds": req,
            "switch_late_e_lamps_ci": sw_late_ci,
            "switch_step1_e_lamps_mean": float(np.mean(sw_step1)),
            "switch_improve_ci": sw_imp_ci,
            "switch_blind_minus_action_ci": sw_adv_ci,
            "switch_explained_ci": sw_exp_ci,
            "switch_explained_pos_seeds": sw_exp_pos,
            "noise_one_flip_share": noise_flip_share,
            "noise_lamp_counts": noise_lamp_counts,
            "noise_late_e_lamps_ci": ns_late_ci,
            "switch_minus_noise_e_lamps_ci": sw_vs_ns_err_ci,
            "switch_lt_noise_seeds": err_lt_noise,
            "switch_minus_noise_explained_ci": sw_vs_ns_exp_ci,
            "switch_gt_noise_explained_seeds": exp_gt_noise,
            "feeder_e_full_mean": float(np.mean([seed_probe[s]["late_feeder_e_full"] for s in qual_seeds])),
            "feeder_explained_mean": float(np.mean([seed_probe[s]["late_feeder_explained"] for s in qual_seeds])),
            "nothing_e_lamps_mean": float(np.mean([seed_probe[s]["late_nothing_e_lamps"] for s in qual_seeds])),
        }

    # Descriptive natural-visit role breakdown (REAL)
    nat_roles = {}
    for role in ("switch", "feeder", "noise", "nothing"):
        v_tot = sum(life["role_natural_visits"][role]["visits"] for s in seeds for life in real[s]["lives"])
        lp_tot = sum(life["role_natural_visits"][role]["lp_sum"] for s in seeds for life in real[s]["lives"])
        pos_tot = sum(life["role_natural_visits"][role]["lp_pos_steps"] for s in seeds for life in real[s]["lives"])
        lv_tot = sum(life["role_natural_visits"][role]["late_visits"] for s in seeds for life in real[s]["lives"])
        llp_tot = sum(life["role_natural_visits"][role]["late_lp_sum"] for s in seeds for life in real[s]["lives"])
        nat_roles[role] = {
            "visits": v_tot,
            "lp_sum": float(lp_tot),
            "lp_per_visit": float(lp_tot / v_tot) if v_tot > 0 else 0.0,
            "lp_pos_steps": pos_tot,
            "late_visits": lv_tot,
            "late_lp_per_visit": float(llp_tot / lv_tot) if lv_tot > 0 else 0.0,
        }

    # ------------------------------------------------------------------
    # A6: Curiosity reaches decisions in REAL, capped in SHAM
    # ------------------------------------------------------------------
    real_flips_pos = sum(1 for s in seeds if real[s]["decisions_changed"] > 0)
    flip_frac_real = [real[s]["decisions_changed_frac"] for s in seeds]
    flip_frac_sham = [sham[s]["decisions_changed_frac"] for s in seeds]
    a6_diff = [r - sh for r, sh in zip(flip_frac_real, flip_frac_sham)]
    a6_diff_ci = bootstrap_ci(a6_diff)
    mean_ff_real = float(np.mean(flip_frac_real))
    mean_ff_sham = float(np.mean(flip_frac_sham))
    a6_pass = bool(
        real_flips_pos >= 14
        and mean_ff_sham <= 0.05
        and mean_ff_sham <= 0.25 * mean_ff_real
        and a6_diff_ci[1] > 0.0
    )

    return {
        "n_seeds": len(seeds),
        "A1": {"pass": a1_pass, "lp_sum_real_ci": [a1_mean, a1_lo, a1_hi], "pos_seeds": a1_pos_seeds},
        "A2": {
            "pass": a2_pass,
            "lp_mean_real": mean_lp_real,
            "lp_mean_sham": mean_lp_sham,
            "diff_ci": [a2_mean, a2_lo, a2_hi],
            "real_gt_sham_seeds": a2_wins,
        },
        "A3": {
            "pass": a3_pass,
            "lp_mean_sham": mean_lp_sham,
            "sham_over_real": a3_ratio,
            "sham_lp_pos_frac": sham_pos_frac,
            "sham_max_felt": sham_max_felt,
        },
        "A4": {
            "verdict": a4_verdict,
            "N_vis": n_vis,
            "vis_excluded": vis_excluded,
            "N_mast": n_mast,
            "mast_excluded": mast_excluded,
            "switches_v200": total_switches_v200,
            "switches_mastered": total_switches_mastered,
            "stats": a4_stats,
            "diagnostic_lp_mean_by_life": life_means,
        },
        "A5": {
            "verdict": a5_verdict,
            "N_qual": n_qual,
            "qual_excluded": qual_excluded,
            "stats": a5_stats,
            "descriptive_natural_visits": nat_roles,
        },
        "A6": {
            "pass": a6_pass,
            "real_flips_pos_seeds": real_flips_pos,
            "flip_frac_real_mean": mean_ff_real,
            "flip_frac_sham_mean": mean_ff_sham,
            "sham_over_real_flip_ratio": mean_ff_sham / mean_ff_real if mean_ff_real > 0.0 else float("inf"),
            "diff_ci": list(a6_diff_ci),
            "real_max_felt_mean": float(np.mean([real[s]["max_felt"] for s in seeds])),
            "sham_max_felt_mean": sham_max_felt,
        },
    }


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    data = json.loads(path.read_text(encoding="utf-8"))
    out = analyse(data)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
