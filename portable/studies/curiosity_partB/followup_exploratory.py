"""EXPLORATORY read-only follow-up on saved Part B data (`partB_all.json`):
1. Coverage timing (what is observable vs what saved logs cannot answer).
2. Feeder use, meal conversion, and 5-role allocation (paired 16-seed diffs).

No new runs, no brain changes, no edits to frozen results.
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


def main() -> None:
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_INPUT
    data = json.loads(path.read_text(encoding="utf-8"))
    seeds = [str(s) for s in data["seeds"]]
    real = data["real"]["per_seed"]
    zeroed = data["real_zeroed"]["per_seed"]

    print("=== EXPLORATORY FOLLOW-UP ON SAVED PART B DATA ===")
    print("REAL life keys:       ", sorted(real[seeds[0]]["lives"][0].keys()))
    print("REAL-ZEROED life keys:", sorted(zeroed[seeds[0]]["lives"][0].keys()))

    # 1. Coverage timing & life-length breakdown
    print("\n=== 1. COVERAGE TIMING & LIFE-LENGTH BOUNDS (all 80 lives in denominator) ===")
    for arm_name, arm in [("REAL", real), ("ZEROED", zeroed)]:
        lives = [l for s in seeds for l in arm[s]["lives"]]
        short = [l for l in lives if l["steps"] < 3000]
        full = [l for l in lives if l["steps"] == 3000]
        print(
            f"  {arm_name:6s}: full(3000)={len(full):2d}/80 cov5={sum(l['buttons_tried']==5 for l in full):2d}/{len(full):2d} | "
            f"short(<3000)={len(short):2d}/80 cov5={sum(l['buttons_tried']==5 for l in short):2d}/{len(short):2d}"
        )

    for cutoff in (500, 1000, 1500):
        r_miss_by_c = [
            float(np.mean([1.0 if (l["steps"] <= cutoff and l["buttons_tried"] < 5) else 0.0 for l in real[s]["lives"]]))
            for s in seeds
        ]
        z_miss_by_c = [
            float(np.mean([1.0 if (l["steps"] <= cutoff and l["buttons_tried"] < 5) else 0.0 for l in zeroed[s]["lives"]]))
            for s in seeds
        ]
        r_cov_dead_by_c = [
            float(np.mean([1.0 if (l["steps"] <= cutoff and l["buttons_tried"] == 5) else 0.0 for l in real[s]["lives"]]))
            for s in seeds
        ]
        z_cov_dead_by_c = [
            float(np.mean([1.0 if (l["steps"] <= cutoff and l["buttons_tried"] == 5) else 0.0 for l in zeroed[s]["lives"]]))
            for s in seeds
        ]
        diff_miss = [r - z for r, z in zip(r_miss_by_c, z_miss_by_c)]
        m, lo, hi = bootstrap_ci(diff_miss)
        print(
            f"  cutoff <= {cutoff:4d}: "
            f"died<5 REAL={np.mean(r_miss_by_c):.4f} ({int(round(np.mean(r_miss_by_c)*80))}/80) vs "
            f"ZEROED={np.mean(z_miss_by_c):.4f} ({int(round(np.mean(z_miss_by_c)*80))}/80) | "
            f"diff={m:+.4f} [{lo:+.4f}, {hi:+.4f}] | "
            f"died==5 LB REAL={np.mean(r_cov_dead_by_c):.4f} vs ZEROED={np.mean(z_cov_dead_by_c):.4f}"
        )

    # 2. Feeder use, conversion & 5-role allocation
    print("\n=== 2. FEEDER USE, MEAL CONVERSION & 5-ROLE ALLOCATION (paired 16 seeds) ===")
    f_vis_r, f_vis_z = [], []
    sw_vis_r, sw_vis_z = [], []
    m_vis_r, m_vis_z = [], []
    f_step_r, f_step_z = [], []
    sw_step_r, sw_step_z = [], []
    m_step_r, m_step_z = [], []
    m_per_f_r, m_per_f_z = [], []

    sb_meals_r, sb_meals_z = [], []
    sb_fvis_r, sb_fvis_z = [], []
    sb_swvis_r, sb_swvis_z = [], []
    sb_mpf_r, sb_mpf_z = [], []
    sb_felt_r, sb_felt_z = [], []
    sb_seeds = []
    sb_excluded = []
    n_sb_lives = 0

    for s in seeds:
        rlives, zlives = real[s]["lives"], zeroed[s]["lives"]
        rfv = zfv = rsw = zsw = rm = zm = rs = zs = 0
        s_rm, s_zm, s_rf, s_zf, s_rsw, s_zsw, s_rfl, s_zfl = [], [], [], [], [], [], [], []
        for k in range(5):
            rl, zl = rlives[k], zlives[k]
            roles, lamp_of, en_lamp = rl["roles"], rl["lamp_of"], rl["enabling_lamp"]
            f_idx = roles.index("feeder")
            en_sw_idx = next(i for i, r in enumerate(roles) if r == "switch" and lamp_of[i] == en_lamp)
            rfv_k = rl["visits_per_button"][f_idx]
            zfv_k = zl["visits_per_button"][f_idx]
            rsw_k = rl["visits_per_button"][en_sw_idx]
            zsw_k = zl["visits_per_button"][en_sw_idx]
            rfv += rfv_k; zfv += zfv_k
            rsw += rsw_k; zsw += zsw_k
            rm += rl["meals"]; zm += zl["meals"]
            rs += rl["steps"]; zs += zl["steps"]
            if rl["survived"] and zl["survived"]:
                n_sb_lives += 1
                s_rm.append(rl["meals"]); s_zm.append(zl["meals"])
                s_rf.append(rfv_k); s_zf.append(zfv_k)
                s_rsw.append(rsw_k); s_zsw.append(zsw_k)
                s_rfl.append(rl["felt_mean"]); s_zfl.append(zl["felt_mean"])

        f_vis_r.append(rfv / 5.0); f_vis_z.append(zfv / 5.0)
        sw_vis_r.append(rsw / 5.0); sw_vis_z.append(zsw / 5.0)
        m_vis_r.append(rm / 5.0); m_vis_z.append(zm / 5.0)
        f_step_r.append(rfv / rs); f_step_z.append(zfv / zs)
        sw_step_r.append(rsw / rs); sw_step_z.append(zsw / zs)
        m_step_r.append(rm / rs); m_step_z.append(zm / zs)
        m_per_f_r.append(rm / rfv); m_per_f_z.append(zm / zfv)

        if s_rm:
            sb_seeds.append(s)
            sb_meals_r.append(float(np.mean(s_rm))); sb_meals_z.append(float(np.mean(s_zm)))
            sb_fvis_r.append(float(np.mean(s_rf))); sb_fvis_z.append(float(np.mean(s_zf)))
            sb_swvis_r.append(float(np.mean(s_rsw))); sb_swvis_z.append(float(np.mean(s_zsw)))
            sb_mpf_r.append(float(sum(s_rm) / sum(s_rf))); sb_mpf_z.append(float(sum(s_zm) / sum(s_zf)))
            sb_felt_r.append(float(np.mean(s_rfl))); sb_felt_z.append(float(np.mean(s_zfl)))
        else:
            sb_excluded.append(s)

    def show(label: str, r_vals: list[float], z_vals: list[float]) -> None:
        m, lo, hi = bootstrap_ci([a - b for a, b in zip(r_vals, z_vals)])
        print(f"  {label:32s}: REAL={np.mean(r_vals):8.4f} ZEROED={np.mean(z_vals):8.4f} | diff={m:+8.4f} [{lo:+8.4f}, {hi:+8.4f}]")

    show("feeder_visits / life", f_vis_r, f_vis_z)
    show("enabling_switch_visits / life", sw_vis_r, sw_vis_z)
    show("meals / life", m_vis_r, m_vis_z)
    show("feeder_visits / step", f_step_r, f_step_z)
    show("enabling_switch_visits / step", sw_step_r, sw_step_z)
    show("meals / step", m_step_r, m_step_z)
    show("meals / feeder_visit", m_per_f_r, m_per_f_z)

    print(f"\n  Matched both-survived 3,000-step lives: {n_sb_lives}/80 lives across {len(sb_seeds)}/16 seeds (excluded: {sb_excluded})")
    show("  both-surv meals / life", sb_meals_r, sb_meals_z)
    show("  both-surv feeder_visits / life", sb_fvis_r, sb_fvis_z)
    show("  both-surv en_sw_visits / life", sb_swvis_r, sb_swvis_z)
    show("  both-surv meals / feeder_visit", sb_mpf_r, sb_mpf_z)
    show("  both-surv felt_mean", sb_felt_r, sb_felt_z)

    print("\n=== 3. FULL 5-ROLE VISIT SHARE (visits / total_steps, 16 seeds) ===")
    for role_label, role_fn in [
        ("feeder", lambda roles, lamp_of, en: [roles.index("feeder")]),
        ("enabling_switch", lambda roles, lamp_of, en: [next(i for i, r in enumerate(roles) if r == "switch" and lamp_of[i] == en)]),
        ("other_switch", lambda roles, lamp_of, en: [i for i, r in enumerate(roles) if r == "switch" and i != next(j for j, rj in enumerate(roles) if rj == "switch" and lamp_of[j] == en)]),
        ("noise", lambda roles, lamp_of, en: [roles.index("noise")]),
        ("nothing", lambda roles, lamp_of, en: [roles.index("nothing")]),
    ]:
        sr, sz = [], []
        for s in seeds:
            rv = zv = rs = zs = 0
            for k in range(5):
                rl, zl = real[s]["lives"][k], zeroed[s]["lives"][k]
                idxs = role_fn(rl["roles"], rl["lamp_of"], rl["enabling_lamp"])
                rv += sum(rl["visits_per_button"][i] for i in idxs)
                zv += sum(zl["visits_per_button"][i] for i in idxs)
                rs += rl["steps"]; zs += zl["steps"]
            sr.append(rv / rs); sz.append(zv / zs)
        show(f"share_{role_label}", sr, sz)


if __name__ == "__main__":
    main()
