"""V2-8's frozen analysis (questions.md, V28-frozen; amendment.md A1), written before any study data.
  Primary A: R2 success, planner column (reflexes off), BEST − RM, seeds 1-16 paired: a gain if the lower end > 0.
  Primary B: fresh-land survival (V2-7's BARE, body column, undisturbed), BEST − RM: no loss if the lower end > −0.03.
  "Best parts" = A and B. Ablation: BEST − NOBUMP (seeds 1-8) on both. The Levin profile with analyse_v27's rules.
  Secondaries: the Bob Profile equivalents, survival with and without the surprise rule, the mid-life colour swap,
  the filter gap, BEST against MBb (descriptive).
  python analyse_v28.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
V27 = HERE.parent / "V27"
TESTS = HERE / "output" / "tests"
OUT = HERE / "output"
V28_SEED = 20261203
NEW = {"BEST": range(1, 17), "BESTs": range(1, 17), "NOBUMP": range(1, 9)}

spec = importlib.util.spec_from_file_location("a27", V27 / "analyse_v27.py")
a27 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(a27)
_load27 = a27.load


def load(family, agent, seed):
    if agent in NEW:
        return json.loads((TESTS / f"{family}_{agent}_{seed}.json").read_text())["tests"]
    return _load27(family, agent, seed)


a27.load = load
for k, s in NEW.items():
    a27.BRAINS[k] = ("RMW", s)


def boot(d):
    x = np.asarray(d, float)
    rng = np.random.default_rng(V28_SEED)
    idx = rng.integers(0, len(x), size=(10_000, len(x)))
    m = x[idx].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def r2_planner(agent, s):
    return a27.rate(load("RMW", agent, s)["R2"]["planner"]["disturbed"])


def fresh_surv(agent, s):
    return a27.rate(load("RMW", agent, s)["BARE"]["body"])


def per(agent, fn, seeds):
    return {s: fn(agent, s) for s in seeds}


def diff(a, b, seeds):
    return [a[s] - b[s] for s in seeds]


def fmt(b):
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    S16, S8 = range(1, 17), range(1, 9)
    res, md = {}, ["# V2-8 analysis (frozen script analyse_v28.py)", ""]
    r2 = {a: per(a, r2_planner, NEW.get(a, S16)) for a in ("BEST", "BESTs", "NOBUMP", "RM", "RMs")}
    fs = {a: per(a, fresh_surv, NEW.get(a, S16)) for a in ("BEST", "BESTs", "NOBUMP", "RM", "RMs")}
    A = boot(diff(r2["BEST"], r2["RM"], S16))
    Bn = boot(diff(fs["BEST"], fs["RM"], S16))
    res["primary_A_R2_planner_BEST_minus_RM"] = A
    res["primary_B_fresh_survival_BEST_minus_RM"] = Bn
    res["A_pass"], res["B_pass"] = A["lo"] > 0, Bn["lo"] > -0.03
    res["best_parts"] = res["A_pass"] and res["B_pass"]
    res["ablation_R2"] = boot(diff(r2["BEST"], r2["NOBUMP"], S8))
    res["ablation_fresh"] = boot(diff(fs["BEST"], fs["NOBUMP"], S8))
    res["means"] = {a: {"R2_planner": float(np.mean(list(r2[a].values()))),
                        "fresh_survival": float(np.mean(list(fs[a].values())))} for a in r2}
    res["surprise_fresh_BESTs_minus_BEST"] = boot(diff(fs["BESTs"], fs["BEST"], S16))
    md += ["| arm | R2 (planner alone) | fresh-land survival |", "|---|---|---|"]
    for a, v in res["means"].items():
        md.append(f"| {a} | {v['R2_planner']:.3f} | {v['fresh_survival']:.3f} |")
    md += ["", f"- **Primary A** (detours kept) BEST − RM, R2 planner: {fmt(A)} -> {'PASS' if res['A_pass'] else 'no'}",
           f"- **Primary B** (meanings kept) BEST − RM, fresh-land survival: {fmt(Bn)} -> "
           f"{'PASS (no loss)' if res['B_pass'] else 'no (loss beyond 0.03)'}",
           f"- **Best parts (both): {'YES' if res['best_parts'] else 'NO'}**",
           f"- Ablation BEST − NOBUMP (seeds 1-8): R2 {fmt(res['ablation_R2'])}; fresh {fmt(res['ablation_fresh'])}",
           f"- Surprise rule, fresh survival BESTs − BEST: {fmt(res['surprise_fresh_BESTs_minus_BEST'])}", ""]
    # the Levin profile (analyse_v27's rules)
    prof = {}
    for brain in ("BEST", "BESTs", "NOBUMP"):
        prof[brain] = {}
        for col in ("body", "planner"):
            rows, spaces = {}, {}
            for space, tests in a27.SPACES.items():
                passes = []
                for t in tests:
                    if t == "BARE" and col == "planner":
                        continue
                    r = a27.judge(brain, t, col)
                    rows[t] = r
                    passes.append(r["pass"])
                verdict = ("provisional level 2 (one perturbation)" if passes[0] else "not level 2") if len(tests) == 1 \
                    else ("LEVEL 2" if sum(passes) >= 2 else "not level 2")
                spaces[space] = {"passes": int(sum(passes)), "of": len(passes), "verdict": verdict}
            prof[brain][col] = {"tests": rows, "spaces": spaces}
            md.append(f"Levin profile {brain} ({col}): " + "; ".join(f"{k} {v['verdict']} ({v['passes']}/{v['of']})"
                                                                     for k, v in spaces.items()))
    res["levin"] = prof
    # Bob Profile equivalents, beliefs, filter
    eq = {}
    for a in ("BEST", "BESTs", "NOBUMP", "RM", "RMs"):
        seeds = NEW.get(a, S16)
        t = [load("RMW", a, s) for s in seeds]
        eq[a] = {
            "R2": float(np.mean([a27.rate(x["R2"]["planner"]["disturbed"]) for x in t])),
            "R5d": float(np.mean([a27.rate(x["R5d"]["planner"]["disturbed"]) for x in t])),
            "M2": float(np.mean([a27.rate(x["M2E"]["planner"]["undisturbed"]) for x in t])),
            "M2E": float(np.mean([a27.rate(x["M2E"]["planner"]["disturbed"]) for x in t])),
            "G2_dense_body": float(np.mean([a27.rate(x["DENSE"]["body"]) for x in t])),
            "A5s_bare": float(np.mean([a27.rate(x["BARE"]["planner"]) for x in t])),
            "L2_lifespan_body": float(np.mean([np.mean([l["lifespan"] for l in x["LIFE_TEST"]["body"]]) for x in t])),
            "A2_conflict_planner": float(np.mean([a27.rate(x["CONFLICT"]["planner"]["disturbed"]) for x in t])),
            "swap_body": float(np.mean([a27.rate(x["BELIEFS"]["body"]["disturbed"]) for x in t])),
            "stable_body": float(np.mean([a27.rate(x["BELIEFS"]["body"]["undisturbed"]) for x in t])),
        }
    res["profile_equivalents"] = eq
    md += ["", "| arm | " + " | ".join(eq["RM"].keys()) + " |", "|---|" + "---|" * len(eq["RM"])]
    for a, v in eq.items():
        md.append(f"| {a} | " + " | ".join(f"{x:.3f}" if x < 10 else f"{x:.0f}" for x in v.values()) + " |")
    filt = {}
    for arm, seeds in (("BEST", S16), ("NOBUMP", S8)):
        g = [json.loads((TESTS / f"FILTER_{arm}_{s}.json").read_text()) for s in seeds]
        filt[arm] = {k: float(np.mean([x[k] for x in g])) for k in ("walls", "open", "gap")}
    res["filter"] = filt
    md += ["", "Filter (can I enter here?): " + "; ".join(f"{a} open {v['open']:.3f}, walls {v['walls']:.3f}, gap {v['gap']:.3f}"
                                                         for a, v in filt.items()) + " (W3p's MBb gap: 0.970)"]
    mb = {}
    for t, f in (("R2_planner", lambda x: a27.rate(x["R2"]["planner"]["disturbed"])),
                 ("BLOCK_planner", lambda x: a27.rate(x["BLOCK"]["planner"]["disturbed"])),
                 ("DENSE_planner", lambda x: a27.rate(x["DENSE"]["planner"]))):
        mb[t] = boot([f(load("RMW", "BEST", s)) - f(a27.load("HRW", "MBb", s)) for s in S8])
    res["best_vs_mbb_descriptive"] = mb
    md += ["", "BEST − MBb (seeds 1-8, descriptive, different worlds): " + "; ".join(f"{k} {fmt(v)}" for k, v in mb.items())]
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
