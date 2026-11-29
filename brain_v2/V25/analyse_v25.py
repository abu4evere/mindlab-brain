"""V2-5's frozen analysis (questions.md, final plan), written and committed before any main-run data.
Per seed the mean over its 50 lives; paired by seed; 95% percentile bootstrap over the 16 seeds, 10,000 resamples, a
fresh generator seeded V25_SEED = 20261206 for every interval. The test brain is each run's kept copy (CS), as RMS was.
  Primary: chains per life on CW2's test lands (990001-050), CHILD-GOAL - CHILD-NOGOAL; a gain if the lower end > 0.
  "Learned to use the goal": the primary AND CHILD-GOAL - ABLATE-ALL lower end > 0.
  "Uses the place information": both of those AND CHILD-GOAL - CHILD-SHAM lower end > 0.
  No-loss gates, per arm (the goal-less walker: the kept copy's old parameters): the Bob Profile against RMS (each
    test's main 0-1 score: the first of success, survived, ratio, tracks, else lifespan / 3000), no test's lower end
    below -0.05; home survival (V2-3's home lands 910001-050) against FROZEN (= RMS, V2-3's files), lower end > -0.03.
  Retirement test (V2-2's rule): CHILD-GOAL against V2-2's GUIDE-REFLEX reference on the same lands, chains lower end
    > -0.2 and survival lower end > -0.03, and CHILD-GOAL passes both no-loss gates.
  Secondaries: CHILD-GOAL - ABLATE-PLACE; survival and lifespan on the test lands; the snapshots (1M, 2M, 2.4M, 3M,
    and the end) for chains and goal use; childhood diagnostics from lives_*.jsonl and weights_*.jsonl (lives and steps
    with a goal, share of goal steps moving closer by hunger, reward after goal steps by hunger, goal weight norm and
    gradient size); child beside V2-2's adult GOAL (descriptive, different walkers and step order).
  python analyse_v25.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT, BP = HERE / "output", HERE / "bp_output"
V22_OUT = HERE.parent / "V22" / "output"
V23_OUT, V23_BP = HERE.parent / "V23" / "output", HERE.parent / "V23" / "bp_output"
SEEDS = list(range(1, 17))
V25_SEED = 20261206
CHILD = ("CHILD-GOAL", "CHILD-NOGOAL", "CHILD-SHAM")
TESTS = CHILD + ("ABLATE-ALL", "ABLATE-PLACE")
BP_TESTS = ("L2", "R2", "R5d", "M2", "M2e", "G2", "A2", "A5s")
SNAPS = ("1000k", "2000k", "2400k", "3000k", "end")


def lives(path):
    L = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    seen = {}
    for x in L:
        seen[x["land"]] = x                    # a resumed file keeps the last record of a land
    assert len(seen) == 50, (path, len(seen))
    return list(seen.values())


def per_seed(path_of, key):
    return {s: float(np.mean([float(x[key]) for x in lives(path_of(s))])) for s in SEEDS}


def diff(a, b, seeds=SEEDS):
    return {s: a[s] - b[s] for s in seeds}


def boot(d, seeds=SEEDS):
    x = np.array([d[s] for s in seeds])
    rng = np.random.default_rng(V25_SEED)
    idx = rng.integers(0, len(x), size=(10_000, len(x)))
    m = x[idx].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def bp_score(dirpath, who):
    res = {}
    for t in BP_TESTS:
        vals = {}
        for s in SEEDS:
            d = json.loads((dirpath / f"{t}_{who}_{s}.json").read_text())
            key = next((k for k in ("success", "survived", "ratio", "tracks") if k in d), None)
            vals[s] = float(d[key]) if key else float(d["lifespan"]) / 3000.0
        res[t] = vals
    return res


def test_path(arm, tag=""):
    return lambda s: OUT / f"test_{arm}_{s}{tag}.jsonl"


def fmt(b):
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def childhood(arm):
    """Diagnostics over each run's childhood lives, by fifth of the run (the walker-step count)."""
    rows = []
    for s in SEEDS:
        p = OUT / f"lives_{arm}_{s}.jsonl"
        if not p.exists():
            continue
        L, seen, t = [], set(), 0
        for x in (json.loads(y) for y in p.read_text().splitlines() if y.strip()):
            if x["land"] in seen:
                continue
            seen.add(x["land"])
            t += x["walker_steps"]
            L.append((t, x))
        for lo_, hi_ in ((0, 800_000), (800_000, 1_600_000), (1_600_000, 2_400_000), (2_400_000, 3_200_000),
                         (3_200_000, 10 ** 9)):
            part = [x for tt, x in L if lo_ <= tt < hi_]
            if not part:
                continue
            gs = sum(x["goal_steps_fed"] + x["goal_steps_hungry"] for x in part)
            rows.append({"seed": s, "from": lo_, "lives": len(part),
                         "share_lives_goal": sum(1 for x in part if x["goal_starts"] > 0) / len(part),
                         "goal_step_share": gs / max(1, sum(x["walker_steps"] for x in part)),
                         "chains_per_life": sum(x["chains"] for x in part) / len(part),
                         "toward_hungry": sum(x["toward_hungry"] for x in part) / max(1, sum(x["goal_steps_hungry"] for x in part)),
                         "toward_fed": sum(x["toward_fed"] for x in part) / max(1, sum(x["goal_steps_fed"] for x in part))})
    out = {}
    for lo_ in sorted({r["from"] for r in rows}):
        part = [r for r in rows if r["from"] == lo_]
        out[str(lo_)] = {k: float(np.mean([r[k] for r in part])) for k in
                         ("share_lives_goal", "goal_step_share", "chains_per_life", "toward_hungry", "toward_fed")}
        out[str(lo_)]["seeds"] = len(part)
    wn = {}
    for s in SEEDS:
        p = OUT / f"weights_{arm}_{s}.jsonl"
        if p.exists():
            r = [json.loads(y) for y in p.read_text().splitlines() if y.strip()]
            if r:
                wn[s] = r[-1]
    out["final_goal_weight_norm_mean"] = (float(np.mean([v["goal_weight_norm"] for v in wn.values()
                                                         if v["goal_weight_norm"] is not None])) if wn else None)
    return out


def main():
    import sys
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ch = {a: per_seed(test_path(a), "chains") for a in TESTS}
    sv = {a: per_seed(test_path(a), "survived") for a in TESTS}
    ls = {a: per_seed(test_path(a), "lifespan") for a in TESTS}
    ch["GUIDE-REFLEX"] = per_seed(lambda s: V22_OUT / f"ref_GUIDE-REFLEX_{s}.jsonl", "chains")
    sv["GUIDE-REFLEX"] = per_seed(lambda s: V22_OUT / f"ref_GUIDE-REFLEX_{s}.jsonl", "survived")
    res = {"means": {a: {"chains": float(np.mean(list(ch[a].values()))), "survival": float(np.mean(list(sv[a].values())))}
                     for a in ch}}
    for a in TESTS:
        res["means"][a]["lifespan"] = float(np.mean(list(ls[a].values())))
    P = boot(diff(ch["CHILD-GOAL"], ch["CHILD-NOGOAL"]))
    A = boot(diff(ch["CHILD-GOAL"], ch["ABLATE-ALL"]))
    S = boot(diff(ch["CHILD-GOAL"], ch["CHILD-SHAM"]))
    res["primary"] = dict(P, gain=P["lo"] > 0)
    res["goal_vs_ablate_all"] = A
    res["goal_vs_sham"] = S
    res["goal_vs_ablate_place"] = boot(diff(ch["CHILD-GOAL"], ch["ABLATE-PLACE"]))
    res["learned_to_use_goal"] = P["lo"] > 0 and A["lo"] > 0
    res["uses_place_information"] = res["learned_to_use_goal"] and S["lo"] > 0
    res["survival_vs_nogoal"] = boot(diff(sv["CHILD-GOAL"], sv["CHILD-NOGOAL"]))
    rms = bp_score(V23_BP, "RMS")
    home_frozen = per_seed(lambda s: V23_OUT / f"H_FROZEN_{s}.jsonl", "survived")
    gates = {}
    for a in CHILD:
        bp = bp_score(BP, a)
        tests = {t: boot(diff(bp[t], rms[t])) for t in BP_TESTS}
        worse = [t for t, b in tests.items() if b["lo"] < -0.05]
        home = boot(diff(per_seed(lambda s, a=a: OUT / f"H_{a}_{s}.jsonl", "survived"), home_frozen))
        gates[a] = {"bob_profile": tests, "bp_worse_beyond_margin": worse, "bp_passed": not worse,
                    "bp_mean": float(np.mean([np.mean(list(bp[t].values())) for t in BP_TESTS])),
                    "home": home, "home_passed": home["lo"] > -0.03}
        gates[a]["both_passed"] = gates[a]["bp_passed"] and gates[a]["home_passed"]
    res["no_loss"] = gates
    res["rms_bp_mean"] = float(np.mean([np.mean(list(rms[t].values())) for t in BP_TESTS]))
    rc = boot(diff(ch["CHILD-GOAL"], ch["GUIDE-REFLEX"]))
    rs = boot(diff(sv["CHILD-GOAL"], sv["GUIDE-REFLEX"]))
    res["retirement"] = {"chains": rc, "survival": rs,
                         "passed": rc["lo"] > -0.2 and rs["lo"] > -0.03 and gates["CHILD-GOAL"]["both_passed"]}
    snaps = {}
    for tag in SNAPS:
        ok = all((OUT / f"test_{a}_{s}_{tag}.jsonl").exists() for a in ("CHILD-GOAL", "CHILD-NOGOAL") for s in SEEDS)
        if ok:
            cg = per_seed(test_path("CHILD-GOAL", f"_{tag}"), "chains")
            cn = per_seed(test_path("CHILD-NOGOAL", f"_{tag}"), "chains")
            snaps[tag] = {"goal_minus_nogoal": boot(diff(cg, cn)), "goal_mean": float(np.mean(list(cg.values())))}
    res["snapshots"] = snaps
    res["childhood"] = {a: childhood(a) for a in CHILD}
    tw = {}
    for a in ("CHILD-GOAL", "CHILD-SHAM", "ABLATE-PLACE"):
        L = [x for s in SEEDS for x in lives(test_path(a)(s))]
        tw[a] = {b: (sum(x[f"toward_{b}"] for x in L) / max(1, sum(x[f"goal_steps_{b}"] for x in L))) for b in ("fed", "hungry")}
        tw[a]["share_lives_goal"] = sum(1 for x in L if x["goal_starts"] > 0) / len(L)
    res["test_goal_behaviour"] = tw
    v22p = V22_OUT / "analysis.json"
    if v22p.exists():
        v = json.loads(v22p.read_text())
        res["v22_adult"] = {"GOAL_chains": v["means"].get("GOAL", {}).get("chains"),
                            "FT-NOGOAL_chains": v["means"].get("FT-NOGOAL", {}).get("chains")}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    L = ["# V2-5 analysis (frozen script)", "",
         f"**Primary (chains per life, CHILD-GOAL − CHILD-NOGOAL): {fmt(P)} -> {'GAIN' if P['lo'] > 0 else 'no gain'}**", "",
         f"Learned to use the goal (primary and CHILD-GOAL − ABLATE-ALL): **{res['learned_to_use_goal']}**; "
         f"uses the place information (also − SHAM): **{res['uses_place_information']}**", "",
         "| arm | chains | survival | lifespan |", "|---|---|---|---|"]
    for a in TESTS + ("GUIDE-REFLEX",):
        m = res["means"][a]
        L.append(f"| {a} | {m['chains']:.3f} | {m['survival']:.3f} | {m.get('lifespan', float('nan')):.0f} |")
    L += ["", f"- CHILD-GOAL − ABLATE-ALL: {fmt(A)}", f"- CHILD-GOAL − CHILD-SHAM: {fmt(S)}",
          f"- CHILD-GOAL − ABLATE-PLACE: {fmt(res['goal_vs_ablate_place'])}",
          f"- survival CHILD-GOAL − CHILD-NOGOAL: {fmt(res['survival_vs_nogoal'])}", "", "## No-loss gates (goal-less walker)"]
    for a in CHILD:
        gg = gates[a]
        lows = ", ".join(f"{t} {gg['bob_profile'][t]['lo']:+.3f}" for t in BP_TESTS)
        L.append(f"- **{a}**: Bob Profile passed {gg['bp_passed']} (worse: {gg['bp_worse_beyond_margin']}; lower ends: {lows}; "
                 f"mean {gg['bp_mean']:.3f} vs RMS {res['rms_bp_mean']:.3f}); home − FROZEN {fmt(gg['home'])} passed {gg['home_passed']}")
    L += ["", f"## Retirement test: passed {res['retirement']['passed']} — chains − GUIDE-REFLEX {fmt(rc)}; survival {fmt(rs)}",
          "", "## Snapshots (chains, CHILD-GOAL − CHILD-NOGOAL)"]
    for tag, v in snaps.items():
        L.append(f"- {tag}: {fmt(v['goal_minus_nogoal'])} (CHILD-GOAL mean {v['goal_mean']:.3f})")
    L += ["", "## Goal behaviour on the test lands (share of goal steps moving closer)"]
    for a, v in tw.items():
        L.append(f"- {a}: hungry {v['hungry']:.3f}, fed {v['fed']:.3f}; lives with a goal {v['share_lives_goal']:.3f}")
    L += ["", "## Childhood (by stretch of walker steps; means over seeds)"]
    for a in CHILD:
        L.append(f"- {a}: " + "; ".join(f"from {k}: lives with goal {v['share_lives_goal']:.3f}, chains/life {v['chains_per_life']:.3f}, "
                                        f"toward hungry {v['toward_hungry']:.3f} fed {v['toward_fed']:.3f}"
                                        for k, v in res["childhood"][a].items() if isinstance(v, dict))
                 + f"; final goal weight norm {res['childhood'][a]['final_goal_weight_norm_mean']}")
    if "v22_adult" in res:
        L.append(f"\nV2-2's adult walkers (descriptive): GOAL chains {res['v22_adult']['GOAL_chains']}, "
                 f"FT-NOGOAL {res['v22_adult']['FT-NOGOAL_chains']}")
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
