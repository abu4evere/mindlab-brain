"""V2-34 analysis (questions.md, V234-frozen; amendment.md; committed before any study data).
    python analyse_v234.py [DIR]      -> analysis.json, findings_numbers.md

Per brain (16 seeds): survival = share of its 50 lives survived. Bootstrap over brains: 10,000 resamples of the 16 (in
seed order 1..16), numpy.random.default_rng(0) for each quantity; 95% interval = the 2.5th and 97.5th percentiles.
PRIMARY: CLEAN's fresh-land survival (kept copy, lands 920001-050), counted only if CLEAN - RANDOM and
CLEAN - CLEAN_SHUF (paired by seed) both have lower bounds above 0:
  VIABLE if the lower bound >= 0.80; WEAKER BUT USED if the mean >= 0.50; otherwise NOT VIABLE (also if a learning
  check fails).
Beside it (paired by seed, fresh lands): CLEAN - EYE (the price, the eye held fixed), CLEAN - OLD, the parent's part
(NOREFLEX - CLEAN), the reflexes' part (NOPARENT - CLEAN), their interaction (BOTH - NOPARENT - NOREFLEX + CLEAN),
EYE vs BOTH (BOTH - EYE: the colour memory and the nursery together), the memory alone (BOTH_HARD - EYE), the nursery's
part (BOTH - BOTH_HARD), CLEAN - CLEAN_HARD, the reflex-off probes (EYE, BOTH, NOPARENT each minus their reflexes-on
test), the final brain vs the kept copy.
Secondaries (means over brains): test-land survival, life length, meals per 1,000 steps, deaths by starvation, first
step on the shelter, map cells seen, first meal.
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
NAMES = ("CLEAN_CS", "RANDOM", "CLEAN_SHUF_CS", "EYE_CS", "OLD_CS", "BOTH_CS", "NOPARENT_CS", "NOREFLEX_CS",
         "CLEAN-HARD_CS", "BOTH-HARD_CS", "EYE_NOREFLEX_CS", "BOTH_NOREFLEX_CS", "NOPARENT_NOREFLEX_CS", "CLEAN_final",
         "BOTH_final", "NOPARENT_final", "NOREFLEX_final", "CLEAN-HARD_final", "BOTH-HARD_final")


def lives(name, seed, part):
    return json.loads((T / f"{name}_{seed}.json").read_text())[part]


def per_brain(name, part="fresh"):
    rows = []
    for s in SEEDS:
        lv = lives(name, s, part)
        steps = sum(x["t"] for x in lv)
        fs = [x["first_shelter"] for x in lv if x["first_shelter"] >= 0]
        fm = [x["first_meal"] for x in lv if x.get("first_meal", -1) >= 0]
        rows.append({"survival": float(np.mean([x["survived"] for x in lv])),
                     "life": float(np.mean([x["t"] for x in lv])),
                     "meals": 1000.0 * sum(x["meals"] for x in lv) / steps,
                     "starved": float(np.mean([x["death_starve"] for x in lv])),
                     "never_shelter": float(np.mean([x["first_shelter"] < 0 for x in lv])),
                     "first_shelter": float(np.median(fs)) if fs else float("nan"),
                     "first_meal": float(np.median(fm)) if fm else float("nan"),
                     "map_seen": float(np.mean([x["map_seen"] for x in lv]))})
    return rows


def surv(name, part="fresh"):
    return np.array([r["survival"] for r in per_brain(name, part)])


def boot(x):
    x = np.asarray(x, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (B, len(x)))].mean(1)
    return {"mean": float(x.mean()), "ci95": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))], "n": len(x)}


def main():
    S = {n: surv(n) for n in NAMES}
    res = {"primary": boot(S["CLEAN_CS"]),
           "checks": {"CLEAN - RANDOM": boot(S["CLEAN_CS"] - S["RANDOM"]),
                      "CLEAN - CLEAN_SHUF": boot(S["CLEAN_CS"] - S["CLEAN_SHUF_CS"])}}
    p = res["primary"]
    learned = all(v["ci95"][0] > 0 for v in res["checks"].values())
    if not learned:
        res["verdict"] = "NOT VIABLE (a learning check fails)"
    elif p["ci95"][0] >= 0.80:
        res["verdict"] = "VIABLE"
    elif p["mean"] >= 0.50:
        res["verdict"] = "WEAKER BUT USED"
    else:
        res["verdict"] = "NOT VIABLE"
    c = S
    res["contrasts"] = {
        "CLEAN - EYE (the price, eye fixed)": boot(c["CLEAN_CS"] - c["EYE_CS"]),
        "CLEAN - OLD": boot(c["CLEAN_CS"] - c["OLD_CS"]),
        "parent's part (NOREFLEX - CLEAN)": boot(c["NOREFLEX_CS"] - c["CLEAN_CS"]),
        "reflexes' part (NOPARENT - CLEAN)": boot(c["NOPARENT_CS"] - c["CLEAN_CS"]),
        "interaction (BOTH - NOPARENT - NOREFLEX + CLEAN)": boot(c["BOTH_CS"] - c["NOPARENT_CS"] - c["NOREFLEX_CS"]
                                                                 + c["CLEAN_CS"]),
        "BOTH - EYE (colour memory + nursery)": boot(c["BOTH_CS"] - c["EYE_CS"]),
        "BOTH_HARD - EYE (colour memory alone)": boot(c["BOTH-HARD_CS"] - c["EYE_CS"]),
        "BOTH - BOTH_HARD (the nursery, with parent and reflexes)": boot(c["BOTH_CS"] - c["BOTH-HARD_CS"]),
        "CLEAN - CLEAN_HARD (the nursery, clean)": boot(c["CLEAN_CS"] - c["CLEAN-HARD_CS"]),
        "EYE reflexes off - on": boot(c["EYE_NOREFLEX_CS"] - c["EYE_CS"]),
        "BOTH reflexes off - on": boot(c["BOTH_NOREFLEX_CS"] - c["BOTH_CS"]),
        "NOPARENT reflexes off - on": boot(c["NOPARENT_NOREFLEX_CS"] - c["NOPARENT_CS"]),
        "CLEAN kept - final": boot(c["CLEAN_CS"] - c["CLEAN_final"]),
    }
    res["means"] = {}
    for n in NAMES:
        for part in ("fresh", "test"):
            rows = per_brain(n, part)
            res["means"][f"{n} {part}"] = {k: float(np.nanmean([r[k] for r in rows])) for k in rows[0]}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-34 analysis (frozen script)", "",
         f"**Primary: CLEAN's fresh-land survival {p['mean']:.3f} (95% interval [{p['ci95'][0]:.3f}, "
         f"{p['ci95'][1]:.3f}]) -> {res['verdict']}**", "", "Learning checks (must be above 0):"]
    for k, v in res["checks"].items():
        L.append(f"- {k}: {v['mean']:+.3f} [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]")
    L += ["", "Contrasts (paired by seed, fresh lands):"]
    for k, v in res["contrasts"].items():
        L.append(f"- {k}: {v['mean']:+.3f} [{v['ci95'][0]:+.3f}, {v['ci95'][1]:+.3f}]")
    L += ["", "| brain, lands | survival | life | meals /1,000 | starved | never shelter | first shelter | first meal | "
              "cells seen |", "|---|---|---|---|---|---|---|---|---|"]
    for k, m in res["means"].items():
        L.append(f"| {k} | {m['survival']:.3f} | {m['life']:.0f} | {m['meals']:.1f} | {m['starved']:.3f} | "
                 f"{m['never_shelter']:.3f} | {m['first_shelter']:.0f} | {m['first_meal']:.0f} | {m['map_seen']:.1f} |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
