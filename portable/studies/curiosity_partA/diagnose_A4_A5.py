"""Read-only diagnosis of Part A's A4 and A5 results from the saved
`partA_all.json` output (no code changes, no threshold changes, no new runs).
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
    / "curiosity_v1_1_partA"
    / "partA_all.json"
)


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    data = json.loads(path.read_text(encoding="utf-8"))
    seeds = [str(s) for s in data["seeds"]]
    real = data["real"]["per_seed"]

    step_bins = [
        (1, 1),
        (100, 400),
        (500, 900),
        (1000, 1400),
        (1500, 1900),
        (2000, 2400),
        (2500, 2900),
    ]

    rows_124 = []
    m48_a4 = []
    m18_a4 = []
    m48_bins = {b: [] for b in step_bins}
    m18_bins = {b: [] for b in step_bins}
    m48_en_on, m48_en_off = [], []
    all_en_on, all_en_off = [], []
    sw_buckets = {
        "enabling_switch": [],
        "other_switch": [],
        "V>=200": [],
        "50<=V<200": [],
        "V<50": [],
        "mastered_A4": [],
    }

    for s in seeds:
        for li, life in enumerate(real[s]["lives"]):
            en_lamp = life["enabling_lamp"]
            lamp_of = life["lamp_of"]
            roles = life["roles"]

            for b, r in enumerate(roles):
                if r != "switch":
                    continue
                is_en = lamp_of[b] == en_lamp
                v_tot = life["visits_per_button"][b]
                a5_late = [
                    snap["buttons"][b]
                    for snap in life["matched_probes"]
                    if snap["step"] >= 1000
                ]
                if a5_late:
                    rec = (
                        float(np.mean([x["e_action_lamps"] for x in a5_late])),
                        float(np.mean([x["e_blind_lamps"] for x in a5_late])),
                        float(np.mean([x["explained_lamps"] for x in a5_late])),
                        v_tot,
                    )
                    sw_buckets["enabling_switch" if is_en else "other_switch"].append(rec)
                    if v_tot >= 200:
                        sw_buckets["V>=200"].append(rec)
                    elif v_tot >= 50:
                        sw_buckets["50<=V<200"].append(rec)
                    else:
                        sw_buckets["V<50"].append(rec)

                if is_en:
                    for snap in life["matched_probes"]:
                        if snap["step"] >= 1000:
                            (all_en_on if snap["enabling_lamp_on"] else all_en_off).append(
                                snap["buttons"][b]["e_action_lamps"]
                            )

                tr = life["switch_mastery"][str(b)]
                if tr["visits"] < 200:
                    continue
                wi, we, wl1, wl2 = (
                    tr["w_init"],
                    tr["w_early"],
                    tr["w_late_1"],
                    tr["w_late_2"],
                )
                ei = wi["e_lamps_sum"] / wi["count"]
                ee = we["e_lamps_sum"] / we["count"]
                el1 = wl1["e_lamps_sum"] / wl1["count"]
                el2 = wl2["e_lamps_sum"] / wl2["count"]
                el = (wl1["e_lamps_sum"] + wl2["e_lamps_sum"]) / 40
                lpi = wi["lp_sig_sum"] / wi["count"]
                lpe = we["lp_sig_sum"] / we["count"]
                lpl1 = wl1["lp_sig_sum"] / wl1["count"]
                lpl2 = wl2["lp_sig_sum"] / wl2["count"]
                lpl = (wl1["lp_sig_sum"] + wl2["lp_sig_sum"]) / 40
                mastered = el <= 0.5 * ei and el <= 0.05 and el1 <= 0.05 and el2 <= 0.05

                eb_early_p = [
                    snap["buttons"][b]["e_blind_lamps"]
                    for snap in life["matched_probes"]
                    if 100 <= snap["step"] <= 900
                ]
                eb_late_p = [
                    snap["buttons"][b]["e_blind_lamps"]
                    for snap in life["matched_probes"]
                    if snap["step"] >= 1000
                ]
                rows_124.append(
                    {
                        "seed": s,
                        "life": li,
                        "b": b,
                        "is_enabling": is_en,
                        "visits": tr["visits"],
                        "ei": ei,
                        "ee": ee,
                        "el1": el1,
                        "el2": el2,
                        "el": el,
                        "de_early_late": ee - el,
                        "lpi": lpi,
                        "lpe": lpe,
                        "lpl1": lpl1,
                        "lpl2": lpl2,
                        "lpl": lpl,
                        "dlp": lpl - lpe,
                        "mastered": mastered,
                        "eb_early": float(np.mean(eb_early_p)) if eb_early_p else np.nan,
                        "eb_late": float(np.mean(eb_late_p)) if eb_late_p else np.nan,
                        "a5_ea": rec[0] if a5_late else np.nan,
                        "a5_eb": rec[1] if a5_late else np.nan,
                        "a5_exp": rec[2] if a5_late else np.nan,
                    }
                )

                if mastered:
                    sw_buckets["mastered_A4"].append(rec)
                    m48_a4.append(el)
                    if lpe > 0:
                        m18_a4.append(el)
                    for snap in life["matched_probes"]:
                        brow = snap["buttons"][b]
                        for lo, hi in step_bins:
                            if lo <= snap["step"] <= hi:
                                m48_bins[(lo, hi)].append(
                                    (brow["e_action_lamps"], brow["e_blind_lamps"])
                                )
                                if lpe > 0:
                                    m18_bins[(lo, hi)].append(
                                        (brow["e_action_lamps"], brow["e_blind_lamps"])
                                    )
                        if snap["step"] >= 1000 and is_en:
                            (m48_en_on if snap["enabling_lamp_on"] else m48_en_off).append(
                                brow["e_action_lamps"]
                            )

    print("=== 1. A4 WINDOW TRAJECTORIES (V >= 200 switches) ===")
    m18_rows = [r for r in rows_124 if r["mastered"] and r["lpe"] > 0]
    m48_rows = [r for r in rows_124 if r["mastered"]]
    nonm_rows = [r for r in rows_124 if not r["mastered"]]
    for name, grp in [
        ("Mastered (lp_early>0)", m18_rows),
        ("Mastered (ALL)", m48_rows),
        ("V>=200 NOT mastered", nonm_rows),
    ]:
        print(
            f"  {name} (n={len(grp)}, enabling={sum(r['is_enabling'] for r in grp)}, "
            f"mean_visits={np.mean([r['visits'] for r in grp]):.1f}):"
        )
        print(
            f"    e_lamps: init={np.mean([r['ei'] for r in grp]):.4f} -> "
            f"early={np.mean([r['ee'] for r in grp]):.4f} -> "
            f"late1={np.mean([r['el1'] for r in grp]):.4f} -> "
            f"late2={np.mean([r['el2'] for r in grp]):.4f}"
        )
        print(
            f"    lp_sig:  init={np.mean([r['lpi'] for r in grp]):.4f} -> "
            f"early={np.mean([r['lpe'] for r in grp]):.4f} -> "
            f"late1={np.mean([r['lpl1'] for r in grp]):.4f} -> "
            f"late2={np.mean([r['lpl2'] for r in grp]):.4f}"
        )
        print(
            f"    A5 late: e_action_lamps={np.nanmean([r['a5_ea'] for r in grp]):.4f}, "
            f"e_blind_lamps={np.nanmean([r['a5_eb'] for r in grp]):.4f}, "
            f"explained={np.nanmean([r['a5_exp'] for r in grp]):.4f}"
        )

    print("\n=== 2. A4 DRIVERS ACROSS ALL 124 V>=200 SWITCHES ===")
    de_el = np.array([r["de_early_late"] for r in rows_124])
    lpl = np.array([r["lpl"] for r in rows_124])
    dlp = np.array([r["dlp"] for r in rows_124])
    el_arr = np.array([r["el"] for r in rows_124])
    eb_diff = np.array([r["eb_late"] - r["eb_early"] for r in rows_124])
    valid = np.isfinite(eb_diff)
    print(f"  corr(e_early - e_late, lp_late)       = {np.corrcoef(de_el, lpl)[0, 1]:+.4f}")
    print(f"  corr(e_early - e_late, lp_late-early) = {np.corrcoef(de_el, dlp)[0, 1]:+.4f}")
    print(f"  corr(e_late, lp_late)                 = {np.corrcoef(el_arr, lpl)[0, 1]:+.4f}")
    print(f"  corr(eb_late - eb_early, lp_late)     = {np.corrcoef(eb_diff[valid], lpl[valid])[0, 1]:+.4f}")
    print(f"  corr(eb_late - eb_early, dlp)         = {np.corrcoef(eb_diff[valid], dlp[valid])[0, 1]:+.4f}")

    big_drop = [r for r in rows_124 if r["de_early_late"] >= 0.03]
    small_drop = [r for r in rows_124 if r["de_early_late"] < 0.03]
    print(
        f"  Big drop (ee-el >= 0.03, n={len(big_drop)}): "
        f"ee={np.mean([r['ee'] for r in big_drop]):.4f}->el={np.mean([r['el'] for r in big_drop]):.4f} | "
        f"lpe={np.mean([r['lpe'] for r in big_drop]):.4f}->lpl={np.mean([r['lpl'] for r in big_drop]):.4f}"
    )
    print(
        f"  Small/no drop (< 0.03,  n={len(small_drop)}): "
        f"ee={np.mean([r['ee'] for r in small_drop]):.4f}->el={np.mean([r['el'] for r in small_drop]):.4f} | "
        f"lpe={np.mean([r['lpe'] for r in small_drop]):.4f}->lpl={np.mean([r['lpl'] for r in small_drop]):.4f}"
    )

    for label, cond in [
        ("Life 0 (first life)", lambda r: r["life"] == 0),
        ("Lives 1-4 (reshuffled)", lambda r: r["life"] > 0),
    ]:
        sub = [r for r in rows_124 if cond(r)]
        subm = [r for r in sub if r["mastered"] and r["lpe"] > 0]
        print(
            f"  {label}: all (n={len(sub)}) lpi={np.mean([r['lpi'] for r in sub]):.4f} "
            f"lpe={np.mean([r['lpe'] for r in sub]):.4f} lpl={np.mean([r['lpl'] for r in sub]):.4f} | "
            f"M+lpe>0 (n={len(subm)}) lpi={np.mean([r['lpi'] for r in subm]):.4f} "
            f"lpe={np.mean([r['lpe'] for r in subm]):.4f} lpl={np.mean([r['lpl'] for r in subm]):.4f}"
        )

    print("\n=== 3. A4 vs A5 ON SAME MASTERED SWITCHES ===")
    print(f"  Mastered48 A4 e_late(161-200) = {np.mean(m48_a4):.4f} | Mastered18 = {np.mean(m18_a4):.4f}")
    for lo, hi in step_bins:
        v48 = m48_bins[(lo, hi)]
        v18 = m18_bins[(lo, hi)]
        print(
            f"  step {lo:4d}-{hi:4d}: M48 e_act={np.mean([x[0] for x in v48]):.4f} "
            f"e_bld={np.mean([x[1] for x in v48]):.4f} | "
            f"M18 e_act={np.mean([x[0] for x in v18]):.4f} e_bld={np.mean([x[1] for x in v18]):.4f}"
        )

    print("\n=== 4. GENERALIZATION CHECK: ENABLING SWITCH LAMP OFF vs ON (step >= 1000) ===")
    print(
        f"  ALL enabling:        lamp_OFF n={len(all_en_off)} e_act={np.mean(all_en_off):.4f} | "
        f"lamp_ON n={len(all_en_on)} e_act={np.mean(all_en_on):.4f}"
    )
    print(
        f"  Mastered48 enabling: lamp_OFF n={len(m48_en_off)} e_act={np.mean(m48_en_off):.4f} | "
        f"lamp_ON n={len(m48_en_on)} e_act={np.mean(m48_en_on):.4f}"
    )

    print("\n=== 5. A5 LATE SWITCHES BY TYPE & VISIT COUNT ===")
    for k, vals in sw_buckets.items():
        if not vals:
            continue
        print(
            f"  {k:16s} (n={len(vals):3d}, mean_V={np.mean([x[3] for x in vals]):6.1f}): "
            f"e_act={np.mean([x[0] for x in vals]):.4f}, "
            f"e_bld={np.mean([x[1] for x in vals]):.4f}, "
            f"expl={np.mean([x[2] for x in vals]):.4f}"
        )

    qs = [
        life["lp_quarters"]
        for s in seeds
        for life in real[s]["lives"]
        if life["steps"] >= 1000 and len(life["lp_quarters"]) == 4
    ]
    qs = np.array(qs)
    print(
        f"\n=== 6. LIFE-LEVEL LP QUARTERS (steps>=1000, n={len(qs)}) ===\n"
        f"  Q1={qs[:, 0].mean():.4f} Q2={qs[:, 1].mean():.4f} "
        f"Q3={qs[:, 2].mean():.4f} Q4={qs[:, 3].mean():.4f}"
    )


if __name__ == "__main__":
    main()
