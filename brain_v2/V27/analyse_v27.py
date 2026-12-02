"""V2-7's frozen analysis (questions.md, V27-frozen; amendment.md A1, items 16-18 and 20), written before any study data.
Brains: RM, RMs (RMW, seeds 1-16); HR (HRW, 1-16); MBb (HRW, 1-8). Controls per family: RAND, SCRIPT (1-16), GREEDY (1).
Per brain, test and column (body = reflexes on; planner = reflexes off):
  dist, undist, sham: per seed the success rate (walks: share of cases reaching the goal; lives: survival; HANDS: share
  of lives with a chain after step 1,500; BARE: undist = reflexes on, dist = reflexes off, body column only);
  ctrl = the best control in the disturbed condition (max of RAND's mean and GREEDY's, where GREEDY applies).
  Pass = (1) mean undist >= 0.50; (2) bootstrap lower end of (dist − ctrl) >= 0.15; (3) recovery, (mean dist − ctrl) /
  (mean undist − ctrl) inside each resample, lower end >= 0.80; (4) where a separate sham exists (BLOCK, DEVAL,
  DEVAL-REV), lower end of (sham − dist) < 0.20; (5) where defined (R2, R5d, BLOCK, DEVAL, DEVAL-REV), changed means in
  at least half of the successes.
  Level 2 in a space: at least two of its perturbations pass (map: R2 R5d BLOCK DENSE M2E; body: METAB ROTATE BARE;
  needs: CONFLICT DEVAL DEVAL-REV); hands (HANDS) and beliefs (BELIEFS): one perturbation each, a pass is "provisional".
Secondaries: MBb against RM on seeds 1-8; the reach probe by distance and its halving distance; devaluation by k.
  python analyse_v27.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
V27_SEED = 20261202
BRAINS = {"RM": ("RMW", range(1, 17)), "RMs": ("RMW", range(1, 17)), "HR": ("HRW", range(1, 17)),
          "MBb": ("HRW", range(1, 9))}
SPACES = {"map": ["R2", "R5d", "BLOCK", "DENSE", "M2E"], "body": ["METAB", "ROTATE", "BARE"],
          "needs": ["CONFLICT", "DEVAL", "DEVAL-REV"], "hands": ["HANDS"], "beliefs": ["BELIEFS"]}
SEPARATE_SHAM = {"BLOCK", "DEVAL", "DEVAL-REV"}
CHANGED = {"R2", "R5d", "BLOCK", "DEVAL", "DEVAL-REV"}
GREEDY_TESTS = {"R2", "R5d", "BLOCK"}
REACH_D = (5, 10, 15, 20, 25, 30, 35, 40)


def load(family, agent, seed):
    return json.loads((OUT / f"{family}_{agent}_{seed}.json").read_text())["tests"]


def rate(x):
    if not x:
        return float("nan")
    if isinstance(x[0], dict):
        if "chains_after" in x[0]:
            return float(np.mean([r["chains_after"] >= 1 for r in x]))
        return float(np.mean([r["survived"] for r in x]))
    return float(np.mean([bool(v) for v in x]))


def triple(t, test, col):
    """(dist, undist, sham or None, changed list or None) for one file's test and column."""
    if test == "BARE":
        return rate(t["BARE"]["planner"]), rate(t["BARE"]["body"]), None, None
    if test in ("DENSE", "METAB", "ROTATE"):
        return rate(t[test][col]), rate(t["LIFE_TEST"][col]), None, None
    r = t[test][col]
    sham = rate(r["sham"]) if test in SEPARATE_SHAM else None
    ch = r.get("changed") if test in CHANGED else None
    return rate(r["disturbed"]), rate(r["undisturbed"]), sham, ch


def control(family, test, col):
    vals = []
    for agent in ("RAND",):
        v = []
        for s in range(1, 17):
            t = load(family, agent, s)
            c = "planner" if test == "BARE" else col
            v.append(triple(t, test, c)[0])
        vals.append(float(np.mean(v)))
    if test in GREEDY_TESTS:
        vals.append(triple(load(family, "GREEDY", 1), test, "planner")[0])
    return max(vals)


def boot_mean(x):
    x = np.asarray(x, float)
    rng = np.random.default_rng(V27_SEED)
    idx = rng.integers(0, len(x), size=(10_000, len(x)))
    m = x[idx].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi)}


def boot_recovery(d, u, ctrl):
    d, u = np.asarray(d, float), np.asarray(u, float)
    rng = np.random.default_rng(V27_SEED)
    idx = rng.integers(0, len(d), size=(10_000, len(d)))
    md, mu = d[idx].mean(1), u[idx].mean(1)
    den = mu - ctrl
    rec = np.where(den > 0, (md - ctrl) / np.where(den > 0, den, 1.0), -1e9)   # undefined counts as a fail
    lo, hi = np.percentile(rec, [2.5, 97.5])
    point = (d.mean() - ctrl) / (u.mean() - ctrl) if u.mean() > ctrl else -1e9
    return {"mean": float(point), "lo": float(lo), "hi": float(hi)}


def judge(brain, test, col):
    family, seeds = BRAINS[brain]
    D, U, S, CH = [], [], [], []
    for s in seeds:
        d, u, sh, ch = triple(load(family, brain, s), test, col)
        D.append(d)
        U.append(u)
        if sh is not None:
            S.append(sh)
        if ch is not None:
            CH += [c for c in ch if c is not None]
    ctrl = control(family, test, col)
    r = {"dist": float(np.mean(D)), "undist": float(np.mean(U)), "ctrl": ctrl,
         "dist_minus_ctrl": boot_mean(np.asarray(D) - ctrl), "recovery": boot_recovery(D, U, ctrl)}
    c1 = r["undist"] >= 0.50
    c2 = r["dist_minus_ctrl"]["lo"] >= 0.15
    c3 = r["recovery"]["lo"] >= 0.80
    c4 = True
    if S:
        r["sham"] = float(np.mean(S))
        r["sham_minus_dist"] = boot_mean(np.asarray(S) - np.asarray(D))
        c4 = r["sham_minus_dist"]["lo"] < 0.20
    c5 = True
    if test in CHANGED:
        r["changed_share"] = float(np.mean(CH)) if CH else float("nan")
        c5 = bool(CH) and r["changed_share"] >= 0.5
    r["conditions"] = {"undist>=0.50": c1, "dist-ctrl lo>=0.15": c2, "recovery lo>=0.80": c3,
                       "sham-dist lo<0.20": c4 if S else None, "changed>=0.5": c5 if test in CHANGED else None}
    r["pass"] = bool(c1 and c2 and c3 and c4 and c5)
    return r


def f3(b):
    g = lambda v: "undef" if v <= -1e8 else f"{v:+.3f}"
    return f"{g(b['mean'])} [{g(b['lo'])}, {g(b['hi'])}]"


def main():
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    res, md = {}, ["# V2-7 analysis (frozen script analyse_v27.py)", ""]
    for brain in BRAINS:
        family = BRAINS[brain][0]
        res[brain] = {}
        for col in ("body", "planner"):
            res[brain][col] = {"tests": {}, "spaces": {}}
            for space, tests in SPACES.items():
                passes = []
                for test in tests:
                    if family == "HRW" and space in ("hands", "beliefs"):
                        continue
                    if test == "BARE" and col == "planner":
                        continue
                    r = judge(brain, test, col)
                    res[brain][col]["tests"][test] = r
                    passes.append(r["pass"])
                if not passes:
                    verdict = "n/a"
                elif len(tests) == 1:
                    verdict = "provisional level 2 (one perturbation)" if passes[0] else "not level 2"
                else:
                    verdict = "LEVEL 2" if sum(passes) >= 2 else "not level 2"
                res[brain][col]["spaces"][space] = {"passes": int(sum(passes)), "of": len(passes), "verdict": verdict}
        for col in ("body", "planner"):
            md += [f"## {brain} ({family}), {'whole body (reflexes on)' if col == 'body' else 'planner alone (reflexes off)'}", "",
                   "| space | test | dist | undist | ctrl | dist − ctrl | recovery | sham | changed | pass |",
                   "|---|---|---|---|---|---|---|---|---|---|"]
            for space, tests in SPACES.items():
                for test in tests:
                    r = res[brain][col]["tests"].get(test)
                    if r is None:
                        continue
                    md.append(f"| {space} | {test} | {r['dist']:.3f} | {r['undist']:.3f} | {r['ctrl']:.3f} | "
                              f"{f3(r['dist_minus_ctrl'])} | {f3(r['recovery'])} | {r.get('sham', float('nan')):.3f} | "
                              f"{r.get('changed_share', float('nan')):.2f} | {'yes' if r['pass'] else 'no'} |")
            md.append("")
            md.append("Spaces: " + "; ".join(f"{s} {v['verdict']} ({v['passes']}/{v['of']})"
                                              for s, v in res[brain][col]["spaces"].items()))
            md.append("")
    # secondaries
    sec = {"reach": {}, "deval_by_k": {}, "conflict_equal_food_first": {}, "mbb_vs_rm": {}, "controls": {}}
    for brain, (family, seeds) in BRAINS.items():
        for col in ("body", "planner"):
            curve = {d: float(np.mean([np.mean(load(family, brain, s)["REACH"][col][str(d)]) for s in seeds])) for d in REACH_D}
            half = next((d for d in REACH_D if curve[d] < 0.5 * curve[5]), None)
            sec["reach"][f"{brain}/{col}"] = {"curve": curve, "halving_distance": half}
            for test in ("DEVAL", "DEVAL-REV"):
                byk = {}
                for k in (3, 8, 15):
                    dd, ss = [], []
                    for s in seeds:
                        r = load(family, brain, s)[test][col]
                        dd += [v for v, kk in zip(r["disturbed"], r["k"]) if kk == k]
                        ss += [v for v, kk in zip(r["sham"], r["k"]) if kk == k]
                    byk[k] = {"disturbed": float(np.mean(dd)) if dd else None, "sham": float(np.mean(ss)) if ss else None}
                sec["deval_by_k"][f"{brain}/{col}/{test}"] = byk
            sec["conflict_equal_food_first"][f"{brain}/{col}"] = float(np.mean(
                [rate(load(family, brain, s)["CONFLICT"][col]["sham_food_first"]) for s in seeds]))
    for col in ("body", "planner"):
        for test in ["R2", "R5d", "BLOCK", "DENSE", "M2E", "METAB", "ROTATE", "CONFLICT", "DEVAL", "DEVAL-REV"]:
            dm = [triple(load("HRW", "MBb", s), test, col)[0] - triple(load("RMW", "RM", s), test, col)[0] for s in range(1, 9)]
            sec["mbb_vs_rm"][f"{col}/{test}"] = boot_mean(dm)
    for family in ("RMW", "HRW"):
        for test in ["R2", "R5d", "BLOCK"]:
            sec["controls"][f"{family}/SCRIPT/{test}"] = float(np.mean([triple(load(family, "SCRIPT", s), test, "planner")[0] for s in range(1, 17)]))
    res["secondary"] = sec
    md += ["## Secondaries (descriptive)", "", "Reach probe (success by path distance; halving distance):", ""]
    for k, v in sec["reach"].items():
        md.append(f"- {k}: " + ", ".join(f"{d}:{v['curve'][d]:.2f}" for d in REACH_D) + f"; halves at {v['halving_distance']}")
    md += ["", "Devaluation by k (disturbed / sham):", ""]
    for k, v in sec["deval_by_k"].items():
        md.append(f"- {k}: " + ", ".join(f"k{kk} {x['disturbed']}/{x['sham']}" for kk, x in v.items()))
    md += ["", "MBb − RM, seeds 1-8 (dist success):", ""]
    for k, v in sec["mbb_vs_rm"].items():
        md.append(f"- {k}: {f3(v)}")
    md += ["", "Conflict, equal needs, share going to food first: " +
           ", ".join(f"{k} {v:.2f}" for k, v in sec["conflict_equal_food_first"].items()), "",
           "Script ceiling: " + ", ".join(f"{k} {v:.2f}" for k, v in sec["controls"].items())]
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1, default=float))
    (OUT / "analysis.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()
