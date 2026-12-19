"""V2-33 analysis (questions.md, V233-frozen; amendment A1; committed before any study data).
    python analyse_v233.py [DIR]      -> analysis.json, findings_numbers.md

Per brain (16 seeds): survival = share of its 50 lives survived. Bootstrap over brains (10,000 resamples of the 16,
default_rng(0)); the 95% interval = the 2.5th and 97.5th percentiles (amendment A3: the plan's "95% bootstrap
interval", so its lower bound is the 2.5th percentile; the first version used the 5th, fixed before any analysis ran).
PRIMARY: EYE's fresh-land survival (kept copy): adopted if the interval's lower bound >= 0.80; adopted-weaker if
the mean >= 0.50; otherwise not yet.
Beside it (paired by seed): EYE - OLD, EYE - EYENEAR, EYECLEAR - EYE, EYE - EYE_BLIND (and OLD - OLD_BLIND).
Secondaries: test-land survival; meals per 1,000 steps (pooled per brain); the map (mean cells seen, right, ghost food
per sample); first step on the shelter; the final brain beside the kept copy.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
T = HERE / "output" / "test"
SEEDS = range(1, 17)
B = 10_000


def brain(name, seed, part="fresh"):
    d = json.loads((T / f"{name}_{seed}.json").read_text())
    lv = d[part]
    steps = sum(x["t"] for x in lv)
    fs = [x["first_shelter"] for x in lv if x["first_shelter"] >= 0]
    return {"survival": float(np.mean([x["survived"] for x in lv])),
            "meals": 1000.0 * sum(x["meals"] for x in lv) / steps,
            "map_seen": float(np.mean([x["map_seen"] for x in lv])),
            "map_right": float(np.mean([x["map_right"] for x in lv])),
            "map_ghost": float(np.mean([x["map_ghost_food"] for x in lv])),
            "first_shelter": float(np.median(fs)) if fs else float("nan"),
            "life": float(np.mean([x["t"] for x in lv]))}


def boot(x):
    x = np.asarray(x, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (B, len(x)))].mean(1)
    return {"mean": float(x.mean()), "lo95_one": float(np.percentile(m, 5)), "hi95_one": float(np.percentile(m, 95)),
            "ci95": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))], "n": len(x)}


def col(name, key, part="fresh"):
    return np.array([brain(name, s, part)[key] for s in SEEDS])


def main():
    names = ("EYE_CS", "EYENEAR_CS", "EYECLEAR_CS", "OLD_CS", "EYE_BLIND_CS", "OLD_BLIND_CS", "EYE_final",
             "EYENEAR_final", "EYECLEAR_final")
    res = {"primary": boot(col("EYE_CS", "survival"))}
    p = res["primary"]
    res["verdict"] = ("ADOPTED" if p["ci95"][0] >= 0.80 else ("ADOPTED-WEAKER" if p["mean"] >= 0.50 else "NOT YET"))
    res["contrasts"] = {
        "EYE - OLD": boot(col("EYE_CS", "survival") - col("OLD_CS", "survival")),
        "EYE - EYENEAR": boot(col("EYE_CS", "survival") - col("EYENEAR_CS", "survival")),
        "EYECLEAR - EYE": boot(col("EYECLEAR_CS", "survival") - col("EYE_CS", "survival")),
        "EYE - EYE_BLIND": boot(col("EYE_CS", "survival") - col("EYE_BLIND_CS", "survival")),
        "OLD - OLD_BLIND": boot(col("OLD_CS", "survival") - col("OLD_BLIND_CS", "survival")),
        "EYE kept - EYE final": boot(col("EYE_CS", "survival") - col("EYE_final", "survival")),
    }
    res["means"] = {}
    for n in names:
        for part in ("fresh", "test"):
            res["means"][f"{n} {part}"] = {k: float(np.nanmean(col(n, k, part))) for k in
                                           ("survival", "meals", "map_seen", "map_right", "map_ghost", "first_shelter",
                                            "life")}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-33 analysis (frozen script)", "",
         f"**Primary: EYE's fresh-land survival {p['mean']:.3f} (95% interval [{p['ci95'][0]:.3f}, "
         f"{p['ci95'][1]:.3f}]) -> {res['verdict']}**", ""]
    for k, v in res["contrasts"].items():
        L.append(f"- {k}: {v['mean']:+.3f} [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]")
    L += ["", "| brain, lands | survival | meals /1,000 | cells seen | cells right | ghost food | first shelter | life |",
          "|---|---|---|---|---|---|---|---|"]
    for k, m in res["means"].items():
        L.append(f"| {k} | {m['survival']:.3f} | {m['meals']:.1f} | {m['map_seen']:.1f} | {m['map_right']:.1f} | "
                 f"{m['map_ghost']:.2f} | {m['first_shelter']:.0f} | {m['life']:.0f} |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
