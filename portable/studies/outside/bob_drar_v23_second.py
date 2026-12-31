"""Independent blind second count for v23 (portable/output/outside_v23, seeds 860-891).
  python bob_drar_v23_second.py [out_dir]
"""
import json
import sys
from pathlib import Path
import numpy as np

ARMS = ("bank_v22", "gated_no_probe", "random_probe", "count_explore", "info_gain_probe", "drar_probe", "oracle")
SEEDS = range(860, 892)


def ci99(diffs):
    rng = np.random.default_rng(2026)
    idx = rng.integers(0, len(diffs), size=(10_000, len(diffs)))
    means = diffs[idx].mean(axis=1)
    lo, hi = float(np.percentile(means, 0.5)), float(np.percentile(means, 99.5))
    tag = "CLEAR" if lo > 0.0 else ("WORSE" if hi < 0.0 else "open")
    return float(diffs.mean()), lo, hi, tag


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "outside_v23"
    cells = [("evalB", "hidden_two"), ("evalB", "hidden_four"), ("evalB", "distractor_four"), ("evalB", "visual_two"), ("evalA", "hidden_two")]
    store = {}

    for ev, w in cells:
        print(f"\n=== SECOND COUNT v23: {ev} | {w} ===")
        data = {a: [json.loads((base / ev / w / a / f"{s}.json").read_text()) for s in SEEDS] for a in ARMS}
        store[(ev, w)] = data
        for a in ARMS:
            rows = data[a]
            wh = np.mean([r["whole"] for r in rows])
            b20 = np.mean([r["back_20"] for r in rows])
            n20 = np.mean([r["new_20"] for r in rows])
            if ev == "evalB":
                b200 = np.mean([r["back_200s"] for r in rows])
                sv = np.mean([r["survival_pct"] for r in rows])
                emp = np.mean([r["empty_routing_pct"] for r in rows])
                bact = np.mean([r["bank_act_pct"] for r in rows])
                bcn = np.mean([r["beacon_visits"] for r in rows])
                print(f"  {a:15s}: wh {wh:6.2f} b20 {b20:6.2f} b200 {b200:6.2f} n20 {n20:6.2f} sv {sv:5.1f}% emp {emp:4.1f}% ba {bact:4.1f}% bcn {bcn:4.1f}")
            else:
                print(f"  {a:15s}: wh {wh:6.3f} b20 {b20:6.3f} n20 {n20:6.3f}")

        for rival in ("bank_v22", "gated_no_probe", "random_probe", "count_explore", "info_gain_probe"):
            dw = ci99(np.array([r["whole"] - o["whole"] for r, o in zip(data["drar_probe"], data[rival])]))
            db = ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(data["drar_probe"], data[rival])]))
            if ev == "evalB":
                db2 = ci99(np.array([r["back_200s"] - o["back_200s"] for r, o in zip(data["drar_probe"], data[rival])]))
                print(f"    drar - {rival:15s}: wh {dw[0]:+.2f}[{dw[1]:+.2f},{dw[2]:+.2f}]{dw[3]} | b20 {db[0]:+.2f}[{db[1]:+.2f},{db[2]:+.2f}]{db[3]} | b200 {db2[0]:+.2f}[{db2[1]:+.2f},{db2[2]:+.2f}]{db2[3]}")
            else:
                print(f"    drar - {rival:15s}: wh {dw[0]:+.3f}[{dw[1]:+.3f},{dw[2]:+.3f}]{dw[3]} | b20 {db[0]:+.3f}[{db[1]:+.3f},{db[2]:+.3f}]{db[3]}")

    # Pre-registered Lines 1-4
    b_h2 = store[("evalB", "hidden_two")]
    drar_b20 = np.mean([r["back_20"] for r in b_h2["drar_probe"]])
    v22_b20 = np.mean([r["back_20"] for r in b_h2["bank_v22"]])
    ora_b20 = np.mean([r["back_20"] for r in b_h2["oracle"]])
    gap_closed = (drar_b20 - v22_b20) / max(ora_b20 - v22_b20, 1e-9)

    l1_drar = (
        ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(b_h2["drar_probe"], b_h2["bank_v22"])]))[3] == "CLEAR"
        and ci99(np.array([r["back_200s"] - o["back_200s"] for r, o in zip(b_h2["drar_probe"], b_h2["bank_v22"])]))[3] == "CLEAR"
    )
    l1_gate = (
        ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(b_h2["gated_no_probe"], b_h2["bank_v22"])]))[3] == "CLEAR"
        and ci99(np.array([r["back_200s"] - o["back_200s"] for r, o in zip(b_h2["gated_no_probe"], b_h2["bank_v22"])]))[3] == "CLEAR"
    )
    line1 = bool(l1_drar and l1_gate and gap_closed >= 0.50)

    b_h4 = store[("evalB", "hidden_four")]
    l2_rivals = all(
        ci99(np.array([r["back_200s"] - o["back_200s"] for r, o in zip(b_h4["drar_probe"], b_h4[rv])]))[3] == "CLEAR"
        or ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(b_h4["drar_probe"], b_h4[rv])]))[3] == "CLEAR"
        for rv in ("gated_no_probe", "random_probe", "count_explore")
    )
    l2_surv = (np.mean([r["survival_pct"] for r in b_h4["drar_probe"]]) - np.mean([r["survival_pct"] for r in b_h4["gated_no_probe"]])) >= -5.0
    line2 = bool(l2_rivals and l2_surv)

    b_df = store[("evalB", "distractor_four")]
    b_vis = store[("evalB", "visual_two")]
    l3_df = all(
        ci99(np.array([r["back_200s"] - o["back_200s"] for r, o in zip(b_df["drar_probe"], b_df[rv])]))[3] == "CLEAR"
        for rv in ("info_gain_probe", "random_probe", "count_explore")
    )
    l3_bcn = np.mean([r["beacon_visits"] for r in b_df["drar_probe"]]) < np.mean([r["beacon_visits"] for r in b_df["info_gain_probe"]])
    l3_vis = (
        ci99(np.array([r["whole"] - o["whole"] for r, o in zip(b_vis["drar_probe"], b_vis["gated_no_probe"])]))[3] != "WORSE"
        and ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(b_vis["drar_probe"], b_vis["gated_no_probe"])]))[3] != "WORSE"
    )
    line3 = bool(l3_df and l3_bcn and l3_vis)

    a_h2 = store[("evalA", "hidden_two")]
    ora_a = np.mean([r["back_20"] for r in a_h2["oracle"]])
    td_a = np.mean([r["whole"] for r in a_h2["oracle"]]) * 0.0  # placeholder unused
    # Use oracle vs today/v22? Compare drar & gated against bank_v22 and check >= 70% oracle recovery relative to today_bob baseline (-3.028 from v22)
    base_today_a = -3.028
    drar_rec_a = (np.mean([r["back_20"] for r in a_h2["drar_probe"]]) - base_today_a) / max(ora_a - base_today_a, 1e-9)
    gate_rec_a = (np.mean([r["back_20"] for r in a_h2["gated_no_probe"]]) - base_today_a) / max(ora_a - base_today_a, 1e-9)
    l4_nonreg = all(
        ci99(np.array([r[m] - o[m] for r, o in zip(a_h2[arm], a_h2["bank_v22"])]))[3] != "WORSE"
        for arm in ("drar_probe", "gated_no_probe") for m in ("whole", "back_20")
    )
    line4 = bool(l4_nonreg and drar_rec_a >= 0.70 and gate_rec_a >= 0.70)

    print(f"\nHidden_two gap closed={100*gap_closed:.1f}% | EvalA rec(drar={100*drar_rec_a:.1f}%, gate={100*gate_rec_a:.1f}%)")
    print(f"Line 1 (Closes v22 Chasm): {line1}")
    print(f"Line 2 (DRAR > Rivals in hidden_four): {line2}")
    print(f"Line 3 (DRAR > InfoGain under Distractors & Visual Non-Reg): {line3}")
    print(f"Line 4 (No Eval A Regression): {line4}")


if __name__ == "__main__":
    main()
