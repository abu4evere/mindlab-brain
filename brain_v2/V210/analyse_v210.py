"""V2-10's frozen analysis (questions.md, V210-frozen), written and committed before any study data.
  Primary (keeping): home survival at 250k (V2-7's BARE body column) REPLAY-IS - FREE, paired by seed, bootstrap over the
    8 seeds (10,000, seed 0): a keep if the lower end > 0 AND the lower end of REPLAY-IS - BEST >= -0.10.
  Content: REPLAY-IS - CRAFTER-REPLAY, home survival, lower end > 0.
  Key secondary: Crafter reachable score (CX3's 8 achievements) at 50k / 150k / 250k, each arm - FREE and - BEST (BEST's
    own eval = the 0k brain of every arm), two-level bootstrap (seeds, then lives; 2,000, seed 0); the 22-score too.
  Secondaries: CRITIC-REPLAY - FREE and - REPLAY-IS; A5s, R2; the Bob Profile; drift; sleep share (a life's sleep
    actions / its steps, mean over lives) and cells visited per checkpoint; replay diagnostics; KL on the bank.
  Priority rule: FREE - REPLAY-IS sleep share at 250k, seed bootstrap; REPLAY-IS lowered sleep if the lower end > 0;
    otherwise V2-11 (value) comes next.
  python analyse_v210.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "exam_crafter"))
import analyse_cx3 as A  # noqa: E402  (scores, bootstraps, the Bob Profile reader: CX3's frozen functions)

OUT, HOME = HERE / "output", HERE / "home"
A.HOME = HOME
ARMS = ("FREE", "REPLAY-IS", "CRAFTER-REPLAY", "CRITIC-REPLAY")
SEEDS = range(1, 9)
CKS = (50, 150, 250)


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
    return {"sleep": float(np.mean([r["actions"]["sleep"] / r["steps"] for r in rs])),
            "cells": float(np.mean([r["cells"] for r in rs])),
            "drink": float(np.mean(["collect_drink" in r["achievements"] for r in rs]))}


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"home": {}, "primary": {}, "content": {}, "crafter": {}, "behaviour": {}, "retention": {}, "logs": {},
           "kl": {}, "bob_profile": {}, "priority": {}}
    bat = {w: battery(w) for w in ("BEST",) + ARMS}
    for w, d in bat.items():
        if d:
            res["home"][w] = {k: float(np.mean([v[k] for v in d.values()])) for k in ("home", "A5s", "R2")}
            res["home"][w]["n"] = len(d)
    if bat["REPLAY-IS"] and bat["FREE"] and bat["BEST"]:
        vf = paired(bat["REPLAY-IS"], bat["FREE"], "home")
        vb = paired(bat["REPLAY-IS"], bat["BEST"], "home")
        res["primary"] = {"REPLAY-IS - FREE": vf, "REPLAY-IS - BEST": vb,
                          "keep": vf["lo"] > 0 and vb["lo"] >= -0.10}
    if bat["REPLAY-IS"] and bat["CRAFTER-REPLAY"]:
        v = paired(bat["REPLAY-IS"], bat["CRAFTER-REPLAY"], "home")
        res["content"] = {"REPLAY-IS - CRAFTER-REPLAY": v, "memories_matter": v["lo"] > 0}
    for a, b in (("CRITIC-REPLAY", "FREE"), ("CRITIC-REPLAY", "REPLAY-IS"), ("CRAFTER-REPLAY", "FREE")):
        if bat[a] and bat[b]:
            res["retention"][f"{a} - {b}"] = {k: paired(bat[a], bat[b], k) for k in ("home", "A5s", "R2")}
    for a in ARMS:
        if bat[a] and bat["BEST"]:
            res["retention"][f"{a} - BEST"] = {k: paired(bat[a], bat["BEST"], k) for k in ("home", "A5s", "R2")}
    E = {"BEST": {0: evals("BEST", 0)}}
    for a in ARMS:
        E[a] = {ck: evals(a, ck) for ck in CKS}
    best0 = E["BEST"][0]
    if best0:
        res["crafter"]["BEST_0k"] = {"reachable": A.score([r for v in best0.values() for r in v], A.REACH),
                                     "crafter22": A.score([r for v in best0.values() for r in v], A.ACH)}
        res["behaviour"]["BEST_0k"] = behaviour([r for v in best0.values() for r in v])
    for a in ARMS:
        for ck in CKS:
            e = E[a][ck]
            if not e:
                continue
            rs = [r for v in e.values() for r in v]
            row = {"reachable": A.score(rs, A.REACH), "crafter22": A.score(rs, A.ACH), "seeds": len(e)}
            if best0:
                row["-BEST"] = {"reachable": A.diff_paired(e, best0, A.REACH), "crafter22": A.diff_paired(e, best0, A.ACH)}
            if a != "FREE" and E["FREE"][ck]:
                row["-FREE"] = {"reachable": A.diff_paired(e, E["FREE"][ck], A.REACH),
                                "crafter22": A.diff_paired(e, E["FREE"][ck], A.ACH)}
            res["crafter"][f"{a}_{ck}k"] = row
            res["behaviour"][f"{a}_{ck}k"] = behaviour(rs)
    if E["REPLAY-IS"][250] and E["FREE"][250]:
        sl = {s: {"x": behaviour(E["FREE"][250][s])["sleep"] - behaviour(E["REPLAY-IS"][250][s])["sleep"]}
              for s in set(E["FREE"][250]) & set(E["REPLAY-IS"][250])}
        v = paired(sl, {s: {"x": 0.0} for s in sl}, "x")
        res["priority"] = {"FREE - REPLAY-IS sleep share": v, "replay_lowered_sleep": v["lo"] > 0,
                           "next": "V2-10's line" if v["lo"] > 0 else "V2-11 (value) next"}
    for a in ARMS:
        for s in SEEDS:
            p = OUT / f"{a}_{s}_log.json"
            if p.exists():
                lg = json.loads(p.read_text())
                res["logs"].setdefault(a, {})[s] = {"drift_250k": next((x["drift"] for x in lg["log"] if x["ckpt"] == 250_000), None),
                                                    "replay": lg["replay"], "lives": lg["lives"], "node": lg["machine"]["node"]}
            p = OUT / f"kl_{a}_{s}.json"
            if p.exists():
                res["kl"].setdefault(a, {})[s] = json.loads(p.read_text())
    bp = {}
    for who, ss in (("BEST", SEEDS),) + tuple((a, SEEDS) for a in ARMS):
        for t in A.BP_TESTS:
            vals = {}
            for s in ss:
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
    for a in ARMS:
        if a in bp and "BEST" in bp:
            res["bob_profile"][f"{a}-BEST"] = {t: A.seed_boot({s: bp[a][t][s] - bp["BEST"][t][s] for s in bp[a][t]
                                                               if s in bp["BEST"].get(t, {})})
                                               for t in A.BP_TESTS if t in bp[a]}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1, default=str))

    def sb(d):
        return "n/a" if not d else f"{d['mean']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] (n {d['n']})"

    def f(d):
        return f"{d['diff']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] ({d['a']:.3f} vs {d['b']:.3f})"
    L = ["# V2-10 analysis (frozen script)", ""]
    if res["primary"]:
        p = res["primary"]
        L += [f"**PRIMARY: home survival REPLAY-IS − FREE {sb(p['REPLAY-IS - FREE'])}; REPLAY-IS − BEST "
              f"{sb(p['REPLAY-IS - BEST'])} -> {'KEEP' if p['keep'] else 'no keep'}**", ""]
    if res["content"]:
        c = res["content"]
        L += [f"- Content, REPLAY-IS − CRAFTER-REPLAY: {sb(c['REPLAY-IS - CRAFTER-REPLAY'])} -> memories matter "
              f"{c['memories_matter']}"]
    if res["priority"]:
        L += [f"- Priority rule, FREE − REPLAY-IS sleep share at 250k: {sb(res['priority']['FREE - REPLAY-IS sleep share'])}"
              f" -> {res['priority']['next']}"]
    L += ["", "## Mind Lab at 250k (means over seeds)", "| brain | home | A5s | R2 | n |", "|---|---|---|---|---|"]
    for w, v in res["home"].items():
        L.append(f"| {w} | {v['home']:.3f} | {v['A5s']:.3f} | {v['R2']:.3f} | {v['n']} |")
    L += [""] + [f"- {k}: " + "; ".join(f"{m} {sb(x)}" for m, x in v.items()) for k, v in res["retention"].items()]
    L += ["", "## Crafter (frozen checkpoint evals, 200 lives each)"]
    if "BEST_0k" in res["crafter"]:
        L.append(f"- BEST (0k): reachable {res['crafter']['BEST_0k']['reachable']:.2f}%, 22 {res['crafter']['BEST_0k']['crafter22']:.2f}%")
    for k, v in res["crafter"].items():
        if k == "BEST_0k":
            continue
        s = f"- {k}: reachable {v['reachable']:.2f}%, 22 {v['crafter22']:.2f}%"
        if "-BEST" in v:
            s += f"; − BEST {f(v['-BEST']['reachable'])}"
        if "-FREE" in v:
            s += f"; − FREE {f(v['-FREE']['reachable'])}"
        L.append(s)
    L += ["", "## Behaviour in the evals (sleep share, cells visited, share of lives that drank)"]
    for k, v in res["behaviour"].items():
        L.append(f"- {k}: sleep {v['sleep']:.3f}, cells {v['cells']:.1f}, drink {v['drink']:.3f}")
    L += ["", "## Learning logs (drift at 250k; replay diagnostics)"]
    for a, d in res["logs"].items():
        dr = [x["drift_250k"] for x in d.values() if x["drift_250k"] is not None]
        rp = [x["replay"] for x in d.values()]
        def m(k):
            vals = [r[k] for r in rp if r.get(k) is not None]
            return f"{np.mean(vals):.3f}" if vals else "n/a"
        L.append(f"- {a}: drift {np.mean(dr):.3f} (n {len(dr)}); rho {m('rho')}, clipped {m('clip')}, ESS {m('ess')}, "
                 f"cos {m('cos')}")
    for a, d in res["kl"].items():
        L.append(f"- KL(BEST‖{a}) on the bank: " + ", ".join(f"{ck} {np.mean([x[ck] for x in d.values()]):.3f}"
                                                         for ck in ("50k", "150k", "250k")))
    if means:
        L += ["", "## The Bob Profile (means)", "| brain | " + " | ".join(A.BP_TESTS) + " | overall |",
              "|---|" + "---|" * (len(A.BP_TESTS) + 1)]
        for w, d in means.items():
            L.append(f"| {w} | " + " | ".join(f"{d.get(t, float('nan')):.3f}" for t in A.BP_TESTS) + f" | {d['overall']:.3f} |")
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
