"""Blind second count for v22 (design/memory_outside_v22.md). Independent of bob_bank_v22.py.
  python bob_bank_v22_second.py <output_root>
"""
import json
import sys
from pathlib import Path
import numpy as np

SEEDS = list(range(820, 852))
ARMS = ("today_bob", "recent_bob", "scouts_only", "no_trigger_bank", "random_trigger", "bank_v22", "oracle")
BOOT = np.random.default_rng(20261231)


def ci99(d):
    idx = BOOT.integers(0, len(d), (10_000, len(d)))
    s = d[idx].mean(1)
    lo, hi = np.percentile(s, [0.5, 99.5])
    return float(d.mean()), float(lo), float(hi)


def trig_diag(triggers, ends):
    """Trigger precision & recall: hits within [flip, flip + 250] steps."""
    flips = ends[:-1]
    hits = 0
    for f in flips:
        if any(f <= tr <= f + 250 for tr in triggers):
            hits += 1
    good_tr = 0
    for tr in triggers:
        if any(f <= tr <= f + 250 for f in flips):
            good_tr += 1
    prec = good_tr / max(len(triggers), 1)
    rec = hits / max(len(flips), 1)
    return prec, rec


def run_second(root):
    root = Path(root)
    store = {}
    for ev, ws in (("evalA", ("hidden_two", "hidden_four")), ("evalB", ("hidden_two", "hidden_four", "visual_two"))):
        for w in ws:
            print(f"\n=== SECOND COUNT v22: {ev} | {w} ===")
            data = {}
            for arm in ARMS:
                J = [json.loads((root / ev / w / arm / f"{s}.json").read_text()) for s in SEEDS]
                data[arm] = J
                wh = np.mean([j["whole"] for j in J])
                b2 = np.mean([j["back_20"] for j in J])
                n2 = np.mean([j["new_20"] for j in J])
                tr = np.mean([len(j["triggers"]) for j in J])
                pr = np.mean([len(j["promotions"]) for j in J])
                extra = f"surv {np.mean([j['survival_pct'] for j in J]):5.1f} len {np.mean([j['mean_life'] for j in J]):5.1f}" if ev == "evalB" else ""
                print(f"  {arm:15s}: whole {wh:7.3f}  back20 {b2:7.3f}  new20 {n2:7.3f}  trig {tr:4.1f}  prom {pr:4.1f}  {extra}")
            store[(ev, w)] = data
            for rv in ("today_bob", "recent_bob", "scouts_only", "no_trigger_bank", "random_trigger", "oracle"):
                parts = []
                for k in ("whole", "back_20", "new_20"):
                    d = np.array([j[k] for j in data["bank_v22"]]) - np.array([j[k] for j in data[rv]])
                    m, lo, hi = ci99(d)
                    st = "CLEAR" if lo > 0 else "WORSE" if hi < 0 else "open"
                    parts.append(f"{k} {m:+.3f}[{lo:+.3f},{hi:+.3f}]{st}")
                print(f"    bank_v22 - {rv:15s}: " + " | ".join(parts))

            precs, recs = zip(*(trig_diag(j["triggers"], j["ends"]) for j in data["bank_v22"]))
            b_mean = np.mean([j["back_20"] for j in data["bank_v22"]])
            t_mean = np.mean([j["back_20"] for j in data["today_bob"]])
            o_mean = np.mean([j["back_20"] for j in data["oracle"]])
            rec_pct = 100.0 * (b_mean - t_mean) / max(o_mean - t_mean, 1e-9)
            print(f"    Trigger precision={np.mean(precs):.2f} recall={np.mean(recs):.2f} | Oracle back20 recovery={rec_pct:.1f}%")

    def gt(ev, w, rv, k):
        d = np.array([j[k] for j in store[(ev, w)]["bank_v22"]]) - np.array([j[k] for j in store[(ev, w)][rv]])
        return ci99(d)[1] > 0

    def not_worse(ev, w, rv, k):
        d = np.array([j[k] for j in store[(ev, w)]["bank_v22"]]) - np.array([j[k] for j in store[(ev, w)][rv]])
        return ci99(d)[2] >= 0

    line1 = all(gt("evalA", w, rv, k) for w in ("hidden_two", "hidden_four") for rv in ("today_bob", "recent_bob", "scouts_only") for k in ("back_20", "whole"))
    surv_ok = all(
        np.mean([j["survival_pct"] for j in store[("evalB", w)]["bank_v22"]]) >= np.mean([j["survival_pct"] for j in store[("evalB", w)][rv]]) - 5.0
        for w in ("hidden_two", "hidden_four") for rv in ("today_bob", "recent_bob")
    )
    line2 = surv_ok and all(gt("evalB", w, rv, k) for w in ("hidden_two", "hidden_four") for rv in ("today_bob", "recent_bob", "scouts_only") for k in ("back_20", "whole"))
    line3 = (gt("evalA", "hidden_four", "random_trigger", "new_20") or gt("evalA", "hidden_four", "random_trigger", "whole")) and not_worse("evalB", "visual_two", "no_trigger_bank", "whole")
    print(f"\nLine 1 (Eval A Identical-Experience): {line1}")
    print(f"Line 2 (Eval B Autonomous Bob): {line2}")
    print(f"Line 3 (Trigger > Random-Trigger & Visual Non-Regression): {line3}")


if __name__ == "__main__":
    run_second(sys.argv[1])
