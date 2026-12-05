"""CX3's frozen analysis (CX3/questions.md final plan), written and committed before any study data.
Scores: Crafter's own (the geometric mean of the 22 achievement rates, as CX1/CX2: exp(mean(log(1 + rate%))) - 1) and
the REACHABLE score (the same over the 8 achievements fixed in the plan). Two-level bootstrap: resample the 8 brain
copies (for ADAPT, the 8 seeds) with replacement, then the lives within each chosen copy; 2,000 resamples, seed 0.
  Primary: BEST - MBB, reachable score (arms resampled independently): a gain if the lower end > 0.
  Decomposition: NOBUMP - MBB (the raising world), BEST - NOBUMP (the filter); BEST - RANDOM-5P; the 22-score for all.
  ADAPT: the frozen checkpoint evaluations (200 lives each, the same seeds): 250k - 0 on the reachable score, paired by
    seed (the same resampled seeds for both); the curve 0 / 50k / 150k / 250k.
  Retention (Mind Lab, ADAPT's final brain vs BEST, seeds 1-8, paired, 10,000 resamples, seed 0): home (BARE body)
    lower end > -0.03; A5s (BARE planner) and R2 (planner, disturbed) lower ends > -0.05; with each seed's drift.
  The Bob Profile: per test the main 0-1 score (the first of success, survived, ratio, tracks, else lifespan / 3000),
    means per brain; BEST - MBB per test (independent bootstrap over seeds); ADAPT - BEST paired (seeds 1-8).
  python analyse_cx3.py  -> CX3/output/analysis.json, CX3/output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT, HOME = HERE / "CX3" / "output", HERE / "CX3" / "home"
ACH = ['collect_coal', 'collect_diamond', 'collect_drink', 'collect_iron', 'collect_sapling', 'collect_stone',
       'collect_wood', 'defeat_skeleton', 'defeat_zombie', 'eat_cow', 'eat_plant', 'make_iron_pickaxe',
       'make_iron_sword', 'make_stone_pickaxe', 'make_stone_sword', 'make_wood_pickaxe', 'make_wood_sword',
       'place_furnace', 'place_plant', 'place_stone', 'place_table', 'wake_up']
REACH = ['collect_drink', 'eat_cow', 'eat_plant', 'collect_wood', 'collect_sapling', 'place_plant', 'wake_up',
         'defeat_zombie']
FROZEN = ("MBB", "NOBUMP", "BEST", "RANDOM-5P")
B, SEED = 2000, 0
BP_TESTS = ("L2", "R2", "R5d", "M2", "M2e", "G2", "A2", "A5s")


def recs(path):
    seen = {}
    for x in (json.loads(y) for y in open(path) if y.strip()):
        seen[x["seed"]] = x
    return list(seen.values())


def score(rs, names):
    if not rs:
        return float("nan")
    g = np.array([[a in r["achievements"] for a in names] for r in rs], float)
    rates = 100.0 * g.mean(0)
    return float(np.exp(np.mean(np.log(1.0 + rates))) - 1.0)


def groups(rs, key):
    out = {}
    for r in rs:
        out.setdefault(r[key], []).append(r)
    return out


def boot_two_level(gr, names, rng):
    keys = sorted(gr)
    ks = rng.choice(keys, size=len(keys), replace=True)
    pool = []
    for k in ks:
        g = gr[k]
        pool += [g[i] for i in rng.integers(0, len(g), size=len(g))]
    return score(pool, names)


def interval(v):
    v = np.asarray(v)
    lo, hi = np.percentile(v, [2.5, 97.5])
    return float(lo), float(hi)


def diff_independent(ga, gb, names):
    rng = np.random.default_rng(SEED)
    d = [boot_two_level(ga, names, rng) - boot_two_level(gb, names, rng) for _ in range(B)]
    pa = score([r for g in ga.values() for r in g], names)
    pb = score([r for g in gb.values() for r in g], names)
    lo, hi = interval(d)
    return {"a": pa, "b": pb, "diff": pa - pb, "lo": lo, "hi": hi}


def diff_paired(ga, gb, names):
    """ga, gb keyed by the same seeds: resample seeds once, then lives within each arm's group."""
    rng = np.random.default_rng(SEED)
    keys = sorted(set(ga) & set(gb))
    d = []
    for _ in range(B):
        ks = rng.choice(keys, size=len(keys), replace=True)
        pa, pb = [], []
        for k in ks:
            pa += [ga[k][i] for i in rng.integers(0, len(ga[k]), size=len(ga[k]))]
            pb += [gb[k][i] for i in rng.integers(0, len(gb[k]), size=len(gb[k]))]
        d.append(score(pa, names) - score(pb, names))
    a = score([r for k in keys for r in ga[k]], names)
    b = score([r for k in keys for r in gb[k]], names)
    lo, hi = interval(d)
    return {"a": a, "b": b, "diff": a - b, "lo": lo, "hi": hi}


def seed_boot(dct):
    x = np.array(list(dct.values()), float)
    rng = np.random.default_rng(SEED)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x))}


def bp_score(who, s):
    d = json.loads((HOME / "bp" / f"{s[0]}_{who}_{s[1]}.json").read_text())
    key = next((k for k in ("success", "survived", "ratio", "tracks") if k in d), None)
    return float(d[key]) if key else float(d["lifespan"]) / 3000.0


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"frozen": {}, "compare": {}, "adapt": {}, "retention": {}, "bob_profile": {}}
    G = {a: groups(recs(OUT / f"{a}.jsonl"), "copy") for a in FROZEN}
    for a in FROZEN:
        rs = [r for g in G[a].values() for r in g]
        res["frozen"][a] = {"lives": len(rs), "steps": int(sum(r["steps"] for r in rs)),
                            "reachable": score(rs, REACH), "crafter22": score(rs, ACH),
                            "length": float(np.mean([r["steps"] for r in rs])),
                            "rates": {n: round(100.0 * float(np.mean([n in r["achievements"] for r in rs])), 2) for n in REACH}}
    for a, b, label in (("BEST", "MBB", "PRIMARY"), ("NOBUMP", "MBB", "the raising world"),
                        ("BEST", "NOBUMP", "the filter"), ("BEST", "RANDOM-5P", "vs random moves"),
                        ("MBB", "RANDOM-5P", "last time's brain vs random")):
        res["compare"][f"{a}-{b}"] = {"label": label, "reachable": diff_independent(G[a], G[b], REACH),
                                      "crafter22": diff_independent(G[a], G[b], ACH)}
    res["compare"]["BEST-MBB"]["gain"] = res["compare"]["BEST-MBB"]["reachable"]["lo"] > 0
    E = {}
    for ck in (0, 50, 150, 250):
        E[ck] = {s: recs(OUT / f"eval_{s}_{ck}.jsonl") for s in range(1, 9) if (OUT / f"eval_{s}_{ck}.jsonl").exists()}
    if E[0] and E[250]:
        res["adapt"]["curve"] = {ck: {"reachable": score([r for v in E[ck].values() for r in v], REACH),
                                      "crafter22": score([r for v in E[ck].values() for r in v], ACH)} for ck in E if E[ck]}
        res["adapt"]["250-0"] = {"reachable": diff_paired(E[250], E[0], REACH), "crafter22": diff_paired(E[250], E[0], ACH)}
    drift = {}
    for s in range(1, 9):
        p = OUT / f"adapt_{s}_log.json"
        if p.exists():
            lg = json.loads(p.read_text())["log"]
            drift[s] = next((x["drift"] for x in lg if x["ckpt"] == 250_000), None)
    res["retention"]["drift_250k"] = drift
    bat = {}
    for who in ("ADAPT", "BEST"):
        for s in range(1, 9):
            p = HOME / f"RMW_{who}_{s}.json"
            if p.exists():
                t = json.loads(p.read_text())["tests"]
                bat.setdefault(who, {})[s] = {
                    "home": float(np.mean([x["survived"] for x in t["BARE"]["body"]])),
                    "A5s": float(np.mean([x["survived"] for x in t["BARE"]["planner"]])),
                    "R2": float(np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]]))}
    if "ADAPT" in bat and "BEST" in bat:
        for k, margin in (("home", -0.03), ("A5s", -0.05), ("R2", -0.05)):
            b_ = seed_boot({s: bat["ADAPT"][s][k] - bat["BEST"][s][k] for s in bat["ADAPT"]})
            res["retention"][k] = dict(b_, passed=b_["lo"] > margin, margin=margin)
        res["retention"]["kept"] = all(res["retention"][k]["passed"] for k in ("home", "A5s", "R2"))
    seeds = {"BEST": range(1, 17), "MBB": range(1, 9), "NOBUMP": range(1, 9), "ADAPT": range(1, 9)}
    bp = {}
    for who, ss in seeds.items():
        for t in BP_TESTS:
            vals = {}
            for s in ss:
                try:
                    vals[s] = bp_score(who, (t, s))
                except FileNotFoundError:
                    pass
            if vals:
                bp.setdefault(who, {})[t] = vals
    res["bob_profile"]["means"] = {w: {t: float(np.mean(list(v.values()))) for t, v in d.items()} for w, d in bp.items()}
    for w in res["bob_profile"]["means"]:
        res["bob_profile"]["means"][w]["overall"] = float(np.mean([res["bob_profile"]["means"][w][t] for t in BP_TESTS
                                                                   if t in res["bob_profile"]["means"][w]]))
    if "ADAPT" in bp and "BEST" in bp:
        res["bob_profile"]["ADAPT-BEST"] = {t: seed_boot({s: bp["ADAPT"][t][s] - bp["BEST"][t][s] for s in bp["ADAPT"][t]})
                                            for t in BP_TESTS if t in bp["ADAPT"]}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    def f(d):
        return f"{d['diff']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}] ({d['a']:.3f} vs {d['b']:.3f})"
    L = ["# CX3 analysis (frozen script)", "",
         f"**PRIMARY, BEST − MBB on the reachable score: {f(res['compare']['BEST-MBB']['reachable'])} -> "
         f"{'GAIN' if res['compare']['BEST-MBB']['gain'] else 'no gain'}**", "",
         "| arm | lives | reachable score | Crafter score (22) | life length | drink | eat cow | wood | wake up | zombie |",
         "|---|---|---|---|---|---|---|---|---|---|"]
    for a in FROZEN:
        v = res["frozen"][a]
        r = v["rates"]
        L.append(f"| {a} | {v['lives']} | {v['reachable']:.2f}% | {v['crafter22']:.2f}% | {v['length']:.0f} | "
                 f"{r['collect_drink']} | {r['eat_cow']} | {r['collect_wood']} | {r['wake_up']} | {r['defeat_zombie']} |")
    L += ["", "## Comparisons (two-level bootstrap)"]
    for k, v in res["compare"].items():
        L.append(f"- {k} ({v['label']}): reachable {f(v['reachable'])}; Crafter 22 {f(v['crafter22'])}")
    if res["adapt"]:
        L += ["", "## ADAPT (frozen checkpoints, the same 200 lives per brain)",
              "- curve (reachable / 22): " + "; ".join(f"{ck}k {v['reachable']:.2f}% / {v['crafter22']:.2f}%" for ck, v in res["adapt"]["curve"].items()),
              f"- 250k − 0, reachable: {f(res['adapt']['250-0']['reachable'])}; Crafter 22: {f(res['adapt']['250-0']['crafter22'])}"]
    if "kept" in res["retention"]:
        L += ["", f"## Retention in Mind Lab (ADAPT − BEST, seeds 1-8): kept {res['retention']['kept']}"]
        for k in ("home", "A5s", "R2"):
            v = res["retention"][k]
            L.append(f"- {k}: {v['mean']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}] (margin {v['margin']}) passed {v['passed']}")
        L.append(f"- weight drift at 250k: {res['retention']['drift_250k']}")
    if res["bob_profile"]["means"]:
        L += ["", "## The Bob Profile (means)", "| brain | " + " | ".join(BP_TESTS) + " | overall |",
              "|---|" + "---|" * (len(BP_TESTS) + 1)]
        for w, d in res["bob_profile"]["means"].items():
            L.append(f"| {w} | " + " | ".join(f"{d.get(t, float('nan')):.3f}" for t in BP_TESTS) + f" | {d['overall']:.3f} |")
        if "ADAPT-BEST" in res["bob_profile"]:
            L.append("- ADAPT − BEST per test: " + "; ".join(f"{t} {v['mean']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}]"
                                                        for t, v in res["bob_profile"]["ADAPT-BEST"].items()))
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
