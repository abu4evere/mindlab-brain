"""Independent blind second count for v27 (portable/output/outside_v27, seeds 980-1011).
  python bob_shared_v27_second.py [out_dir]
"""
import json
import sys
from pathlib import Path
import numpy as np

WORLDS = ("hidden_two", "hidden_four", "distractor_four", "visual_two")
ARMS = ("bank_v22", "v25_full", "full_v27_gated", "shared_fac_v27", "shared_own_v27", "oracle")
SEEDS = range(980, 1012)


def ci99(diffs):
    rng = np.random.default_rng(2028)
    idx = rng.integers(0, len(diffs), size=(10_000, len(diffs)))
    means = diffs[idx].mean(axis=1)
    lo, hi = float(np.percentile(means, 0.5)), float(np.percentile(means, 99.5))
    tag = "CLEAR" if lo > 0.0 else ("WORSE" if hi < 0.0 else "open")
    return float(diffs.mean()), lo, hi, tag


def lb95(diffs):
    rng = np.random.default_rng(20261231)
    idx = rng.integers(0, len(diffs), size=(10_000, len(diffs)))
    means = diffs[idx].mean(axis=1)
    return float(diffs.mean()), float(np.percentile(means, 5.0))


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "outside_v27"
    store = {}
    for w in WORLDS:
        print(f"\n=== SECOND COUNT v27: evalB | {w} ===")
        data = {a: [json.loads((base / "evalB" / w / a / f"{s}.json").read_text()) for s in SEEDS] for a in ARMS}
        store[w] = data
        for a in ARMS:
            rows = data[a]
            print(
                f"  {a:18s}: wh {np.mean([r['whole'] for r in rows]):6.2f} b20 {np.mean([r['back_20'] for r in rows]):6.2f} "
                f"n20 {np.mean([r['new_20'] for r in rows]):6.2f} sv {np.mean([r['survival_pct'] for r in rows]):5.1f}% "
                f"K {np.mean([r['final_k'] for r in rows]):3.1f} ctx% {np.mean([r['ctx_pct'] for r in rows]):6.2f} "
                f"totP {np.mean([r['peak_total_params'] for r in rows]):7.0f} sec {np.mean([r['sec'] for r in rows]):5.1f}"
            )
        for sw in ("shared_fac_v27", "shared_own_v27"):
            mb, lbb = lb95(np.array([r["back_20"] - o["back_20"] for r, o in zip(data[sw], data["full_v27_gated"])]))
            ms, lbs = lb95(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data[sw], data["full_v27_gated"])]))
            print(f"    {sw:16s} - full_v27_gated: b20 {mb:+.2f} lb95={lbb:+.2f} {'NI_PASS' if lbb >= -5.0 else 'NI_FAIL'} | sv {ms:+.1f} lb95={lbs:+.1f} {'NI_PASS' if lbs >= -3.0 else 'NI_FAIL'}")
            cw = ci99(np.array([r["whole"] - o["whole"] for r, o in zip(data[sw], data["bank_v22"])]))
            cb = ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(data[sw], data["bank_v22"])]))
            cs = ci99(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data[sw], data["bank_v22"])]))
            print(f"    {sw:16s} - bank_v22      : wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]}")
        for rv in ("v25_full", "bank_v22"):
            cw = ci99(np.array([r["whole"] - o["whole"] for r, o in zip(data["full_v27_gated"], data[rv])]))
            cb = ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(data["full_v27_gated"], data[rv])]))
            cs = ci99(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data["full_v27_gated"], data[rv])]))
            print(f"    full_v27_gated   - {rv:14s}: wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]}")

    h2, h4 = store["hidden_two"], store["hidden_four"]
    gap = (np.mean([r["back_20"] for r in h2["full_v27_gated"]]) - np.mean([r["back_20"] for r in h2["bank_v22"]])) / max(
        np.mean([r["back_20"] for r in h2["oracle"]]) - np.mean([r["back_20"] for r in h2["bank_v22"]]), 1e-9
    )

    l1 = (
        gap >= 0.75
        and ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(h2["full_v27_gated"], h2["v25_full"])]))[3] == "CLEAR"
        and all(ci99(np.array([r[m] - o[m] for r, o in zip(h4["full_v27_gated"], h4["v25_full"])]))[3] != "WORSE" for m in ("whole", "survival_pct"))
        and all(ci99(np.array([r[m] - o[m] for r, o in zip(h4["full_v27_gated"], h4["bank_v22"])]))[3] == "CLEAR" for m in ("whole", "back_20", "survival_pct"))
    )
    l2 = all(
        lb95(np.array([r["back_20"] - o["back_20"] for r, o in zip(store[w]["shared_own_v27"], store[w]["full_v27_gated"])]))[1] >= -5.0
        and lb95(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(store[w]["shared_own_v27"], store[w]["full_v27_gated"])]))[1] >= -3.0
        and all(ci99(np.array([r[m] - o[m] for r, o in zip(store[w]["shared_own_v27"], store[w]["bank_v22"])]))[3] == "CLEAR" for m in ("whole", "back_20", "survival_pct"))
        for w in ("hidden_two", "hidden_four", "visual_two")
    )
    l3 = all(
        lb95(np.array([r["back_20"] - o["back_20"] for r, o in zip(store[w]["shared_fac_v27"], store[w]["full_v27_gated"])]))[1] >= -5.0
        and lb95(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(store[w]["shared_fac_v27"], store[w]["full_v27_gated"])]))[1] >= -3.0
        for w in ("hidden_two", "hidden_four")
    )

    print(f"\nHidden_two gap closed={100*gap:.1f}%")
    print(f"Line 1 (Gated Handover Fixes 2-World & Preserves 4-World): {l1}")
    print(f"Line 2 (shared_own_v27 NI across hidden_two/hidden_four/visual_two): {l2}")
    print(f"Line 3 (shared_fac_v27 <15% NI across hidden_two/hidden_four): {l3}")


if __name__ == "__main__":
    main()
