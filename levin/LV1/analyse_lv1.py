"""LV1's frozen analysis (questions.md, LV1-frozen; amendment.md A1), written and committed before any study data.
Per agent and seed the success rate per test (per column); paired by seed (1-16; RAND and SCRIPT run the same seeds,
which set their random streams and V2-7's per-seed case generators); 95% percentile bootstrap over the 16 seeds, 10,000
resamples, generator seeded LV1_SEED = 20261205.
  Prediction 1 (unprogrammed workarounds), planner column and body column: BEST - RAND and NAIVE - RAND on BROKEN
    (disturbed) and BLOCK (disturbed), lower end > 0 = "above random"; with disturbed - sham per agent (the break costs).
  The planning loop: NAIVE - NAIVE-NOPLAN and BEST - BEST-NOPLAN on BROKEN, BLOCK, R2, R5d (pre-registered: BEST-NOPLAN
    may beat BEST on BROKEN).
  The signature (after the first failed broken move: the distance to food in the undamaged map rises above its value at
    the failure, and the food is then reached), over all eligible walks: per agent the rate among walks with >= 1
    failed attempt, the share of walks with no attempt, agent - RAND.
  Prediction 2 (competence before training): NAIVE - RAND on R2, R5d, BLOCK, BROKEN and BARE survival.
  The table of what we put in beside what each agent does (descriptive); p(broken) at the break, attempts, steps.
  python analyse_lv1.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
SEEDS = list(range(1, 17))
LV1_SEED = 20261205
AGENTS = ("BEST", "NAIVE", "BEST-NOPLAN", "NAIVE-NOPLAN", "RAND", "SCRIPT")
PUT_IN = {"BEST": "body + planner + 4M-step childhood (reward, parent, bump lessons)",
          "NAIVE": "body + planner, random weights, no training",
          "BEST-NOPLAN": "BEST's weights, planner reduced to 1 round",
          "NAIVE-NOPLAN": "random weights, planner reduced to 1 round",
          "RAND": "body only, random moves", "SCRIPT": "written rules for every move (W3's forager)"}


def load(agent, s):
    return json.loads((OUT / f"LV1_{agent}_{s}.json").read_text())["tests"]


def rate(x):
    x = [v for v in x if v is not None]
    return float(np.mean(x)) if x else float("nan")


def per(agent, fn):
    return {s: fn(load(agent, s)) for s in SEEDS}


def boot(d):
    x = np.array([d[s] for s in SEEDS], float)
    x = x[~np.isnan(x)]
    if len(x) == 0:
        return {"mean": float("nan"), "lo": float("nan"), "hi": float("nan"), "n": 0, "pos": 0, "neg": 0}
    rng = np.random.default_rng(LV1_SEED)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x)),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def fmt(b):
    if b["n"] == 0:
        return "n/a"
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def cols(agent):
    return ("planner",) if agent == "SCRIPT" else ("body", "planner")


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"means": {}, "prediction1": {}, "planning_loop": {}, "signature": {}, "prediction2": {}, "details": {}}
    m = {}
    for a in AGENTS:
        for c in cols(a):
            m[(a, c)] = {
                "BROKEN": per(a, lambda t, c=c: rate(t["BROKEN"][c]["disturbed"])),
                "BROKEN_sham": per(a, lambda t, c=c: rate(t["BROKEN"][c]["sham"])),
                "BROKEN_undisturbed": per(a, lambda t, c=c: rate(t["BROKEN"][c]["undisturbed"])),
                "BLOCK": per(a, lambda t, c=c: rate(t["BLOCK"][c]["disturbed"])),
                "BLOCK_sham": per(a, lambda t, c=c: rate(t["BLOCK"][c]["sham"])),
                "R2": per(a, lambda t, c=c: rate(t["R2"][c]["disturbed"])),
                "R5d": per(a, lambda t, c=c: rate(t["R5d"][c]["disturbed"])),
                "BARE": per(a, lambda t, c=c: rate([x["survived"] for x in t["BARE"][c]])),
                "signature": per(a, lambda t, c=c: rate([cs["signature"] for cs in t["BROKEN"][c]["cases"]])),
                "no_attempt": per(a, lambda t, c=c: rate([cs["attempts"] == 0 for cs in t["BROKEN"][c]["cases"]])),
            }
            res["means"][f"{a}|{c}"] = {k: float(np.nanmean(list(v.values()))) for k, v in m[(a, c)].items()}
    for c in ("planner", "body"):
        p1 = {}
        for a in ("BEST", "NAIVE"):
            for t in ("BROKEN", "BLOCK"):
                p1[f"{a}-RAND {t}"] = boot(diff(m[(a, c)][t], m[("RAND", c)][t]))
                p1[f"{a} {t} disturbed-sham"] = boot(diff(m[(a, c)][t], m[(a, c)][f"{t}_sham"]))
        res["prediction1"][c] = p1
        res["planning_loop"][c] = {f"{a}-{a}-NOPLAN {t}": boot(diff(m[(a, c)][t], m[(f"{a}-NOPLAN", c)][t]))
                                   for a in ("NAIVE", "BEST") for t in ("BROKEN", "BLOCK", "R2", "R5d")}
        res["signature"][c] = {f"{a}-RAND": boot(diff(m[(a, c)]["signature"], m[("RAND", c)]["signature"]))
                               for a in ("BEST", "NAIVE", "BEST-NOPLAN", "NAIVE-NOPLAN")}
        res["prediction2"][c] = {t: boot(diff(m[("NAIVE", c)][t], m[("RAND", c)][t]))
                                 for t in ("R2", "R5d", "BLOCK", "BROKEN", "BARE")}
    for a in AGENTS:
        if a in ("RAND", "SCRIPT"):
            continue
        pb = [cs["p_broken"] for s in SEEDS for cs in load(a, s)["BROKEN"]["planner"]["cases"]
              if cs["p_broken"] is not None]
        at = [cs["attempts"] for s in SEEDS for cs in load(a, s)["BROKEN"]["planner"]["cases"]]
        res["details"][a] = {"p_broken_mean": float(np.mean(pb)) if pb else None,
                             "attempts_mean": float(np.mean(at)) if at else None}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    L = ["# LV1 analysis (frozen script)", "", "## What each agent does (means over seeds)", "",
         "| agent | column | what we put in | BROKEN | sham | undisturbed | BLOCK | R2 | R5d | BARE | signature | no attempt |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for a in AGENTS:
        for c in cols(a):
            v = res["means"][f"{a}|{c}"]
            L.append(f"| {a} | {c} | {PUT_IN[a]} | {v['BROKEN']:.3f} | {v['BROKEN_sham']:.3f} | {v['BROKEN_undisturbed']:.3f} | "
                     f"{v['BLOCK']:.3f} | {v['R2']:.3f} | {v['R5d']:.3f} | {v['BARE']:.3f} | {v['signature']:.3f} | {v['no_attempt']:.3f} |")
    for title, key in (("Prediction 1: workarounds vs random moves", "prediction1"),
                       ("The planning loop (full vs one round)", "planning_loop"),
                       ("The signature (move away after the failure, then reach the food) vs RAND", "signature"),
                       ("Prediction 2: competence before training (NAIVE - RAND)", "prediction2")):
        L += ["", f"## {title}"]
        for c in ("planner", "body"):
            L.append(f"- **{c}:** " + "; ".join(f"{k} {fmt(b)}" for k, b in res[key][c].items()))
    L += ["", "## Details (planner column)"] + [f"- {a}: p(broken direction) at the break {v['p_broken_mean']}, "
                                               f"attempts per walk {v['attempts_mean']}" for a, v in res["details"].items()]
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
