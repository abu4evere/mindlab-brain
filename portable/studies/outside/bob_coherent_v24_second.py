"""Independent blind second count for v24 (portable/output/outside_v24, seeds 900-931).
  python bob_coherent_v24_second.py [out_dir]
"""
import json
import sys
from pathlib import Path
import numpy as np

WORLDS = ("hidden_two", "hidden_four", "distractor_four", "visual_two")
ARMS = ("bank_v22", "v23_gated", "coherent_only", "surprise_scout_only", "v24_coherent_bank", "oracle")
SEEDS = range(900, 932)


def ci99(diffs):
    rng = np.random.default_rng(2027)
    idx = rng.integers(0, len(diffs), size=(10_000, len(diffs)))
    means = diffs[idx].mean(axis=1)
    lo, hi = float(np.percentile(means, 0.5)), float(np.percentile(means, 99.5))
    tag = "CLEAR" if lo > 0.0 else ("WORSE" if hi < 0.0 else "open")
    return float(diffs.mean()), lo, hi, tag


def main():
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2] / "output" / "outside_v24"
    store = {}
    for w in WORLDS:
        print(f"\n=== SECOND COUNT v24: evalB | {w} ===")
        data = {a: [json.loads((base / "evalB" / w / a / f"{s}.json").read_text()) for s in SEEDS] for a in ARMS}
        store[w] = data
        for a in ARMS:
            rows = data[a]
            print(f"  {a:20s}: wh {np.mean([r['whole'] for r in rows]):6.2f} b20 {np.mean([r['back_20'] for r in rows]):6.2f} n20 {np.mean([r['new_20'] for r in rows]):6.2f} sv {np.mean([r['survival_pct'] for r in rows]):5.1f}% K {np.mean([r['final_k'] for r in rows]):3.1f}")
        for rv in ("bank_v22", "v23_gated", "coherent_only", "surprise_scout_only"):
            cw = ci99(np.array([r["whole"] - o["whole"] for r, o in zip(data["v24_coherent_bank"], data[rv])]))
            cs = ci99(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(data["v24_coherent_bank"], data[rv])]))
            cb = ci99(np.array([r["back_20"] - o["back_20"] for r, o in zip(data["v24_coherent_bank"], data[rv])]))
            print(f"    v24 - {rv:20s}: wh {cw[0]:+.2f}[{cw[1]:+.2f},{cw[2]:+.2f}]{cw[3]} | sv {cs[0]:+.1f}[{cs[1]:+.1f},{cs[2]:+.1f}]{cs[3]} | b20 {cb[0]:+.2f}[{cb[1]:+.2f},{cb[2]:+.2f}]{cb[3]}")

    # Lines 1-3
    l1 = all(
        ci99(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(store[w]["v24_coherent_bank"], store[w]["v23_gated"])]))[3] == "CLEAR"
        and ci99(np.array([r["whole"] - o["whole"] for r, o in zip(store[w]["v24_coherent_bank"], store[w]["v23_gated"])]))[3] == "CLEAR"
        and np.mean([r["survival_pct"] for r in store[w]["v24_coherent_bank"]]) >= np.mean([r["survival_pct"] for r in store[w]["bank_v22"]]) - 2.0
        and ci99(np.array([r["back_20"] - o["back_20"] - 15.0 for r, o in zip(store[w]["v24_coherent_bank"], store[w]["bank_v22"])]))[3] == "CLEAR"
        for w in ("hidden_four", "distractor_four")
    )
    l2 = all(
        ci99(np.array([r["whole"] - o["whole"] for r, o in zip(store[w]["v24_coherent_bank"], store[w][rv])]))[3] == "CLEAR"
        or ci99(np.array([r["survival_pct"] - o["survival_pct"] for r, o in zip(store[w]["v24_coherent_bank"], store[w][rv])]))[3] == "CLEAR"
        for w in ("hidden_four", "distractor_four")
        for rv in ("coherent_only", "surprise_scout_only")
    )
    h2 = store["hidden_two"]
    gap = (np.mean([r["back_20"] for r in h2["v24_coherent_bank"]]) - np.mean([r["back_20"] for r in h2["bank_v22"]])) / max(
        np.mean([r["back_20"] for r in h2["oracle"]]) - np.mean([r["back_20"] for r in h2["bank_v22"]]), 1e-9
    )
    l3 = (
        gap >= 0.70
        and all(
            ci99(np.array([r[m] - o[m] + 5.0 for r, o in zip(store[w]["v24_coherent_bank"], store[w]["v23_gated"])]))[3] == "CLEAR"
            for w in ("hidden_two", "visual_two") for m in ("whole", "back_20")
        )
    )
    print(f"\nHidden_two gap closed={100*gap:.1f}%")
    print(f"Line 1 (Cures 4-World Survival Collapse): {l1}")
    print(f"Line 2 (2x2 Factorial — Both Pieces Matter): {l2}")
    print(f"Line 3 (Preserves v23 2-World & Visual Wins): {l3}")


if __name__ == "__main__":
    main()
