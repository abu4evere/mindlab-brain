"""V2-11's frozen analysis (questions.md, V211-frozen), written and committed before any study data.
  Crafter:
    - Reachable score (8 achievements) and 22-score at 50k / 150k / 250k for FREE, CAPACITY-CTRL, SEP-HEAD, plus BEST 0k.
    - Two-level bootstrap (seeds, then lives; 2,000, seed 0) for arm - BEST 0k, arm - FREE, SEP-HEAD - CAPACITY-CTRL.
    - Learning bar: SEP-HEAD - BEST 0k lower 95% CI > 0.
    - Collapse prevention bar: SEP-HEAD - FREE lower 95% CI > 0 AND SEP-HEAD - BEST 0k lower 95% CI >= -0.50.
    - Decomposed Crafter reporting: sleep share, survival steps, cells visited, and resource/achievement rates
      (collect_drink, collect_wood, defeat_cow, defeat_zombie, wake_up).
  Home (Mind Lab at 250k):
    - BARE fresh-land survival (home), A5s, R2, and 8-test Bob Profile for BEST, FREE, CAPACITY-CTRL, SEP-HEAD, FROZEN-SHARED.
    - Paired seed bootstrap (10,000, seed 0): SEP-HEAD - BEST (sanity check), SEP-HEAD - FREE (keep bar),
      SEP-HEAD - FROZEN-SHARED (head-routing control), SEP-HEAD - CAPACITY-CTRL.
  python analyse_v211.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "exam_crafter"))
import analyse_cx3 as A  # noqa: E402

OUT, HOME = HERE / "output", HERE / "home"
A.HOME = HOME
CRAFTER_ARMS = ("FREE", "CAPACITY-CTRL", "SEP-HEAD")
HOME_WHOS = ("BEST", "FREE", "CAPACITY-CTRL", "SEP-HEAD", "FROZEN-SHARED")
SEEDS = range(1, 9)
CKS = (50, 150, 250)
DECOMP_ACH = ("collect_drink", "collect_wood", "defeat_cow", "defeat_zombie", "wake_up")


def evals(arm, ck):
    out = {}
    for s in SEEDS:
        p = OUT / (f"eval_BEST_{s}_0.jsonl" if arm == "BEST" else f"eval_{arm}_{s}_{ck}.jsonl")
        if p.exists():
            out[s] = A.recs(p)
    return out


def battery(who):
    out = {}
    for s in SEEDS:
        p = HOME / f"RMW_{who}_{s}.json"
        if p.exists():
            t = json.loads(p.read_text())["tests"]
            out[s] = {"home": float(np.mean([x["survived"] for x in t["BARE"]["body"]])),
                      "A5s": float(np.mean([x["survived"] for x in t["BARE"]["planner"]])),
                      "R2": float(np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]]))}
    return out


def paired(a, b, key):
    common = sorted(set(a) & set(b))
    return A.seed_boot({s: a[s][key] - b[s][key] for s in common}) if common else None


def behaviour(rs):
    out = {"sleep": float(np.mean([r["actions"]["sleep"] / r["steps"] for r in rs])),
           "survival_steps": float(np.mean([r["steps"] for r in rs])),
           "cells": float(np.mean([r["cells"] for r in rs]))}
    for k in DECOMP_ACH:
        out[k] = float(100.0 * np.mean([k in r["achievements"] for r in rs]))
    return out


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"home": {}, "home_contrasts": {}, "crafter": {}, "crafter_verdict": {},
           "behaviour": {}, "logs": {}, "bob_profile": {}}

    # Home battery
    bat = {w: battery(w) for w in HOME_WHOS}
    for w, d in bat.items():
        if d:
            res["home"][w] = {k: float(np.mean([v[k] for v in d.values()])) for k in ("home", "A5s", "R2")}
            res["home"][w]["n"] = len(d)
    for a, b in (("SEP-HEAD", "BEST"), ("SEP-HEAD", "FREE"), ("SEP-HEAD", "FROZEN-SHARED"),
                 ("SEP-HEAD", "CAPACITY-CTRL"), ("FROZEN-SHARED", "BEST"), ("CAPACITY-CTRL", "BEST"), ("FREE", "BEST")):
        if bat[a] and bat[b]:
            res["home_contrasts"][f"{a} - {b}"] = {k: paired(bat[a], bat[b], k) for k in ("home", "A5s", "R2")}

    # Crafter evals
    E = {"BEST": {0: evals("BEST", 0)}}
    for a in CRAFTER_ARMS:
        E[a] = {ck: evals(a, ck) for ck in CKS}
    best0 = E["BEST"][0]
    if best0:
        rs0 = [r for v in best0.values() for r in v]
        res["crafter"]["BEST_0k"] = {"reachable": A.score(rs0, A.REACH), "crafter22": A.score(rs0, A.ACH)}
        res["behaviour"]["BEST_0k"] = behaviour(rs0)

    for a in CRAFTER_ARMS:
        for ck in CKS:
            e = E[a][ck]
            if not e:
                continue
            rs = [r for v in e.values() for r in v]
            row = {"reachable": A.score(rs, A.REACH), "crafter22": A.score(rs, A.ACH), "seeds": len(e)}
            if best0:
                row["-BEST"] = {"reachable": A.diff_paired(e, best0, A.REACH),
                                "crafter22": A.diff_paired(e, best0, A.ACH)}
            if a != "FREE" and E["FREE"][ck]:
                row["-FREE"] = {"reachable": A.diff_paired(e, E["FREE"][ck], A.REACH),
                                "crafter22": A.diff_paired(e, E["FREE"][ck], A.ACH)}
            if a == "SEP-HEAD" and E["CAPACITY-CTRL"][ck]:
                row["-CAPACITY-CTRL"] = {"reachable": A.diff_paired(e, E["CAPACITY-CTRL"][ck], A.REACH),
                                         "crafter22": A.diff_paired(e, E["CAPACITY-CTRL"][ck], A.ACH)}
            res["crafter"][f"{a}_{ck}k"] = row
            res["behaviour"][f"{a}_{ck}k"] = behaviour(rs)

    if "SEP-HEAD_250k" in res["crafter"]:
        s250 = res["crafter"]["SEP-HEAD_250k"]
        db = s250.get("-BEST", {}).get("reachable")
        df = s250.get("-FREE", {}).get("reachable")
        res["crafter_verdict"] = {
            "learned_new_skill": bool(db and db["lo"] > 0),
            "collapse_prevented": bool(df and df["lo"] > 0 and db and db["lo"] >= -0.50),
        }

    # Training logs
    for a in CRAFTER_ARMS:
        for s in SEEDS:
            p = OUT / f"{a}_{s}_log.json"
            if p.exists():
                lg = json.loads(p.read_text())
                res["logs"].setdefault(a, {})[s] = {
                    "drift_250k": next((x["drift"] for x in lg["log"] if x["ckpt"] == 250_000), None),
                    "lives": lg["lives"],
                    "updates": lg["updates"],
                    "node": lg["machine"]["node"],
                }

    # Bob Profile
    bp = {}
    for who in HOME_WHOS:
        for t in A.BP_TESTS:
            vals = {}
            for s in SEEDS:
                try:
                    vals[s] = A.bp_score(who, (t, s))
                except FileNotFoundError:
                    pass
            if vals:
                bp.setdefault(who, {})[t] = vals
    means = {w: {t: float(np.mean(list(v.values()))) for t, v in d.items()} for w, d in bp.items()}
    for w in means:
        means[w]["overall"] = float(np.mean([means[w][t] for t in A.BP_TESTS if t in means[w]]))
    res["bob_profile"]["means"] = means
    for a in HOME_WHOS[1:]:
        if a in bp and "BEST" in bp:
            res["bob_profile"][f"{a}-BEST"] = {
                t: A.seed_boot({s: bp[a][t][s] - bp["BEST"][t][s] for s in bp[a][t] if s in bp["BEST"].get(t, {})})
                for t in A.BP_TESTS if t in bp[a]
            }

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1, default=str))

    def sb(d):
        return "n/a" if not d else f"{d['mean']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] (n {d['n']})"

    def f(d):
        return f"{d['diff']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] ({d['a']:.3f} vs {d['b']:.3f})"

    L = ["# V2-11 analysis (frozen script)", ""]
    if res["crafter_verdict"]:
        cv = res["crafter_verdict"]
        L += [f"**CRAFTER VERDICT: learned_new_skill={cv['learned_new_skill']}, "
              f"collapse_prevented={cv['collapse_prevented']}**", ""]
    L += ["## Mind Lab at 250k (means over seeds)", "| brain | home | A5s | R2 | n |", "|---|---|---|---|---|"]
    for w, v in res["home"].items():
        L.append(f"| {w} | {v['home']:.3f} | {v['A5s']:.3f} | {v['R2']:.3f} | {v['n']} |")
    L += [""] + [f"- {k}: " + "; ".join(f"{m} {sb(x)}" for m, x in v.items()) for k, v in res["home_contrasts"].items()]
    L += ["", "## Crafter (frozen checkpoint evals, 200 lives each)"]
    if "BEST_0k" in res["crafter"]:
        L.append(f"- BEST (0k): reachable {res['crafter']['BEST_0k']['reachable']:.2f}%, 22 {res['crafter']['BEST_0k']['crafter22']:.2f}%")
    for k, v in res["crafter"].items():
        if k == "BEST_0k":
            continue
        s = f"- {k}: reachable {v['reachable']:.2f}%, 22 {v['crafter22']:.2f}%"
        if "-BEST" in v:
            s += f"; - BEST {f(v['-BEST']['reachable'])}"
        if "-FREE" in v:
            s += f"; - FREE {f(v['-FREE']['reachable'])}"
        if "-CAPACITY-CTRL" in v:
            s += f"; - CAPACITY-CTRL {f(v['-CAPACITY-CTRL']['reachable'])}"
        L.append(s)
    L += ["", "## Decomposed Crafter Behaviour (sleep, survival steps, cells, achievements %)"]
    for k, b in res["behaviour"].items():
        ach_s = ", ".join(f"{a} {b[a]:.1f}%" for a in DECOMP_ACH)
        L.append(f"- {k}: sleep {b['sleep']:.3f}, steps {b['survival_steps']:.1f}, cells {b['cells']:.1f}; {ach_s}")
    (OUT / "analysis.md").write_text("\n".join(L) + "\n")
    print("wrote", OUT / "analysis.md", flush=True)


if __name__ == "__main__":
    main()
