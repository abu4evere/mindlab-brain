"""V2-26 analysis (frozen before data; questions.md, amendment A1).

  python analyse_v226.py window   -> output/pilot/window.json (from the pilot files)
  python analyse_v226.py          -> analysis.json, findings_numbers.md

Per seed: the mean over all relocations of all 50 test lives of "meals_after" (meals at the moved patch after the
demonstrator left). Paired by seed (1-16); percentile bootstrap (10,000, default_rng(0)); one-sided p = share of
resampled means <= 0. PRIMARY: COPY - ALONE and COPY - NAIVE, Holm over the two at one-sided 0.05 (smaller p <= 0.025,
larger <= 0.05): "Bob gains lasting knowledge from another Bob" only if both pass.
Secondaries: COPY - SEE, COPY - EXPOSED, COPY - COPY-CH6OFF (meals after); first discovery (median steps, share found);
meals during the window; old-land survival COPY - ALONE (no loss beyond -0.03: lower end of a 95% interval > -0.03).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
O = HERE / "output"
SEEDS = range(1, 17)
ARMS = ("ALONE", "SEE", "COPY", "NAIVE", "EXPOSED", "COPY-CH6OFF")


def window():
    found, unfound = [], 0
    for p in sorted((O / "pilot").glob("pilot_*.json")):
        for f in json.loads(p.read_text())["found"]:
            if f is None:
                unfound += 1
            else:
                found.append(f)
    M = float(np.median(found))
    Wd = max(60, int(np.floor(0.5 * M)))
    res = {"M": M, "W": Wd, "n_found": len(found), "n_unfound": unfound, "share_unfound": unfound / (len(found) + unfound)}
    (O / "pilot" / "window.json").write_text(json.dumps(res, indent=1))
    print(res)


def per_seed(arm, key):
    out = []
    for s in SEEDS:
        d = json.loads((O / "test" / f"{arm}_{s}.json").read_text())
        ev = [e for lv in d["lives"] for e in lv["events"]]
        if key == "found_share":
            out.append(float(np.mean([e["found"] is not None for e in ev])) if ev else np.nan)
        elif key == "found_median":
            f = [e["found"] for e in ev if e["found"] is not None]
            out.append(float(np.median(f)) if f else np.nan)
        elif key == "old":
            out.append(d["old_survival"])
        else:
            out.append(float(np.mean([e[key] for e in ev])) if ev else np.nan)
    return np.array(out)


def boot(x):
    x = np.asarray(x, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "lo_one": float(np.percentile(m, 5)),
            "p": float((m <= 0).mean()), "plus": int((x > 0).sum()), "minus": int((x < 0).sum()), "n": len(x)}


def fmt(b):
    return (f"{b['mean']:+.3f} [95% {b['lo']:+.3f}, {b['hi']:+.3f}; one-sided lower {b['lo_one']:+.3f}] "
            f"({b['plus']}+/{b['minus']}- of {b['n']}; p {b['p']:.4f})")


def main():
    after = {a: per_seed(a, "meals_after") for a in ARMS}
    a1, a2 = boot(after["COPY"] - after["ALONE"]), boot(after["COPY"] - after["NAIVE"])
    ps = sorted([a1["p"], a2["p"]])
    passes = ps[0] <= 0.025 and ps[1] <= 0.05
    res = {"verdict": "BOB GAINS LASTING KNOWLEDGE FROM ANOTHER BOB" if passes else "NOT SHOWN",
           "primary": {"COPY - ALONE": a1, "COPY - NAIVE": a2},
           "secondary": {"COPY - SEE": boot(after["COPY"] - after["SEE"]),
                         "COPY - EXPOSED": boot(after["COPY"] - after["EXPOSED"]),
                         "COPY - COPY-CH6OFF": boot(after["COPY"] - after["COPY-CH6OFF"]),
                         "old-land survival COPY - ALONE": boot(per_seed("COPY", "old") - per_seed("ALONE", "old"))},
           "means": {a: {"meals_after": float(np.nanmean(after[a])),
                         "meals_present": float(np.nanmean(per_seed(a, "meals_present"))),
                         "found_share": float(np.nanmean(per_seed(a, "found_share"))),
                         "found_median": float(np.nanmean(per_seed(a, "found_median"))),
                         "old_survival": float(np.nanmean(per_seed(a, "old")))} for a in ARMS},
           "W": json.loads((O / "pilot" / "window.json").read_text())}
    old = res["secondary"]["old-land survival COPY - ALONE"]
    res["no_loss_old"] = old["lo"] > -0.03
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-26 analysis (frozen script)", "", f"Window W = {res['W']['W']} (pilot M = {res['W']['M']}).", "",
         f"**VERDICT: {res['verdict']}**", "", f"- COPY - ALONE (meals after the knower left): {fmt(a1)}",
         f"- COPY - NAIVE: {fmt(a2)}", "", "## Secondaries"]
    L += [f"- {k}: {fmt(v)}" for k, v in res["secondary"].items()]
    L += [f"- no loss on old lands (lower end > -0.03): {res['no_loss_old']}", "", "## Means per arm", "",
          "| arm | meals after | meals during window | found share | found median | old-land survival |",
          "|---|---|---|---|---|---|"]
    L += [f"| {a} | {m['meals_after']:.3f} | {m['meals_present']:.3f} | {m['found_share']:.3f} | "
          f"{m['found_median']:.1f} | {m['old_survival']:.3f} |" for a, m in res["means"].items()]
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    window() if len(sys.argv) > 1 and sys.argv[1] == "window" else main()
