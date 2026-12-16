"""SHAPE-1 analysis (questions.md, SHAPE1-frozen; committed before any brain is grown).

Per brain and world: survival = the mean over its 50 test lives of "survived" (lands 920001-050); ORACLE and RANDOM
the same from the scripts' test lives. Brain share = (brain - RANDOM) / (ORACLE - RANDOM), not clipped. A world is
meaningful if the pilot's ORACLE - RANDOM survival is at least 0.15 (output/pilot/choice.json).
PRIMARY 1 (lives in 2-4 dimensions; A2): for each t in 2D, 3D, 4D, the 16 native graph-Bob (G) brains' mean brain
share; percentile bootstrap over brains (10,000, default_rng(0)); one-sided p = the share of resampled means <= 0.5;
the test's p is the largest of the three (all three must hold).
PRIMARY 2 (lives untrained in another dimension; A2): for each target t in 2D-4D, the 32 G brains grown in the other
two of 2D-4D, tested in t: mean brain share; bootstrap resampling 16 brains within each source world; p as above; the
test's p is the largest of the three targets. 5D is reported, not tested (A2).
Holm over the two: the smaller p <= 0.025, then the larger <= 0.05. A primary whose world is not meaningful is "not
testable" (never YES).
Secondaries: the 6 x 6 table (mean brain share and raw survival, sources x targets); transferred minus native share
per target (bootstrap both groups); NO-PLAN minus G in 2D and 5D (seeds 1-8, paired); reflex shares (steps and meals
decided by the reflexes) per arm and world.
  python analyse_shape1.py   -> analysis.json, findings_numbers.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
KINDS = ("1D", "2D", "3D", "4D", "5D", "IRR")
PRIM = ("2D", "3D", "4D")                     # amendment A2: 5D failed the meaningful-world rule
SEEDS = {"2D": 16, "3D": 16, "4D": 16, "5D": 16, "1D": 8, "IRR": 8}
B = 10_000


def surv(lv):
    return float(np.mean([x["survived"] for x in lv]))


def load_brain(arm, kind, seed):
    return json.loads((OUT / "test" / f"{arm}_{kind}_{seed}.json").read_text())


def boot_mean(x, rng_seed=0):
    x = np.asarray(x, float)
    rng = np.random.default_rng(rng_seed)
    m = x[rng.integers(0, len(x), (B, len(x)))].mean(1)
    return m


def summary(m, point, line=0.5):
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(point), "lo": float(lo), "hi": float(hi), "p": float((m <= line).mean())}


def main():
    choice = json.loads((OUT / "pilot" / "choice.json").read_text())
    scripts = {k: json.loads((OUT / "test" / f"scripts_{k}.json").read_text()) for k in KINDS}
    orc = {k: surv(scripts[k]["lives"]["oracle"]) for k in KINDS}
    rnd = {k: surv(scripts[k]["lives"]["random"]) for k in KINDS}
    gap = {k: orc[k] - rnd[k] for k in KINDS}

    def share(s, t):
        return (s - rnd[t]) / gap[t] if gap[t] != 0 else float("nan")

    G = {k: [load_brain("G", k, s) for s in range(1, SEEDS[k] + 1)] for k in KINDS}
    raw = {k: {t: np.array([surv(b["lives"][t]) for b in G[k]]) for t in KINDS} for k in KINDS}
    sh = {k: {t: np.array([share(x, t) for x in raw[k][t]]) for t in KINDS} for k in KINDS}

    # primary 1
    p1 = {}
    for t in PRIM:
        p1[t] = summary(boot_mean(sh[t][t]), sh[t][t].mean())
        p1[t]["meaningful"] = bool(choice[t]["meaningful"])
    # primary 2
    p2 = {}
    for t in PRIM:
        srcs = [s for s in PRIM if s != t]
        rng = np.random.default_rng(0)
        draws = np.zeros(B)
        for s in srcs:
            x = sh[s][t]
            draws += x[rng.integers(0, len(x), (B, len(x)))].sum(1)
        n = sum(len(sh[s][t]) for s in srcs)
        point = np.concatenate([sh[s][t] for s in srcs]).mean()
        p2[t] = summary(draws / n, point)
        p2[t]["meaningful"] = bool(choice[t]["meaningful"])
    ok_gap = all(np.isfinite(gap[t]) and gap[t] > 0 for t in PRIM)      # A3: no gap -> undefined share, never YES
    testable = {1: ok_gap and all(p1[t]["meaningful"] for t in PRIM), 2: ok_gap and all(p2[t]["meaningful"] for t in PRIM)}
    pmax = {1: max(p1[t]["p"] for t in PRIM), 2: max(p2[t]["p"] for t in PRIM)}
    order = sorted((1, 2), key=lambda i: pmax[i])
    holm = {order[0]: pmax[order[0]] <= 0.025, order[1]: pmax[order[0]] <= 0.025 and pmax[order[1]] <= 0.05}
    verdict = {i: ("not testable" if not testable[i] else ("YES" if holm[i] else "NO")) for i in (1, 2)}

    # secondaries
    table = {k: {t: {"share": float(sh[k][t].mean()), "survival": float(raw[k][t].mean())} for t in KINDS}
             for k in KINDS}
    nonin = {}
    for t in PRIM:
        nat = sh[t][t]
        tra = np.concatenate([sh[s][t] for s in PRIM if s != t])
        rng = np.random.default_rng(0)
        d = tra[rng.integers(0, len(tra), (B, len(tra)))].mean(1) - nat[rng.integers(0, len(nat), (B, len(nat)))].mean(1)
        lo, hi = np.percentile(d, [2.5, 97.5])
        nonin[t] = {"mean": float(tra.mean() - nat.mean()), "lo": float(lo), "hi": float(hi)}
    noplan = {}
    for t in ("2D", "5D"):
        npb = [load_brain("NP", t, s) for s in range(1, 9)]
        npsh = np.array([share(surv(b["lives"][t]), t) for b in npb])
        gsh = sh[t][t][:8]
        d = npsh - gsh
        lo, hi = np.percentile(boot_mean(d), [2.5, 97.5])
        noplan[t] = {"mean": float(d.mean()), "lo": float(lo), "hi": float(hi), "np_share": float(npsh.mean()),
                     "g_share_seeds_1_8": float(gsh.mean()), "np_survival": float(np.mean([surv(b["lives"][t]) for b in npb]))}

    def reflex_share(blist, t):
        st = sum(x["reflex_steps"] for b in blist for x in b["lives"][t])
        tt = sum(x["t"] for b in blist for x in b["lives"][t])
        rm = sum(x["reflex_meals"] for b in blist for x in b["lives"][t])
        mm = sum(x["meals"] for b in blist for x in b["lives"][t])
        return {"steps": st / max(1, tt), "meals": rm / max(1, mm)}
    reflex = {f"G_{k}": reflex_share(G[k], k) for k in KINDS}
    for t in ("2D", "5D"):
        reflex[f"NP_{t}"] = reflex_share([load_brain("NP", t, s) for s in range(1, 9)], t)
    for k in KINDS:
        for mode in ("oracle", "random"):
            lv = scripts[k]["lives"][mode]
            reflex[f"{mode}_{k}"] = {"steps": sum(x["reflex_steps"] for x in lv) / max(1, sum(x["t"] for x in lv)),
                                     "meals": sum(x["reflex_meals"] for x in lv) / max(1, sum(x["meals"] for x in lv))}

    # amendment A3 (before any data): the secondaries the plan names that the first script left out
    def body(blist, t):
        lv = [x for b in blist for x in b["lives"][t]]
        return {"meanE": float(np.mean([x["meanE"] for x in lv])),
                "meals_per_1000": 1000 * sum(x["meals"] for x in lv) / max(1, sum(x["t"] for x in lv))}
    measures = {k: {t: body(G[k], t) for t in KINDS} for k in KINDS}
    for k in KINDS:
        for mode in ("oracle", "random"):
            measures[f"{mode}_{k}"] = body([{"lives": {k: scripts[k]["lives"][mode]}}], k)
    reflex_all = {k: {t: reflex_share(G[k], t) for t in KINDS} for k in KINDS}
    nonin_strat = {}
    for t in PRIM:
        nat, srcs = sh[t][t], [s for s in PRIM if s != t]
        rng = np.random.default_rng(0)
        tra = np.zeros(B)
        for s in srcs:
            x = sh[s][t]
            tra += x[rng.integers(0, len(x), (B, len(x)))].sum(1)
        tra /= sum(len(sh[s][t]) for s in srcs)
        d = tra - nat[rng.integers(0, len(nat), (B, len(nat)))].mean(1)
        lo, hi = np.percentile(d, [2.5, 97.5])
        nonin_strat[t] = {"mean": float(np.concatenate([sh[s][t] for s in srcs]).mean() - nat.mean()),
                          "lo": float(lo), "hi": float(hi)}
    for t in ("2D", "5D"):
        noplan[t]["g_survival_seeds_1_8"] = float(raw[t][t][:8].mean())
        noplan[t]["survival_diff"] = noplan[t]["np_survival"] - noplan[t]["g_survival_seeds_1_8"]
    filters = {}
    for k in KINDS:
        P = np.array([np.load(OUT / "brains" / f"G_{k}_{s}.npz")["cs"] for s in range(1, SEEDS[k] + 1)])
        filters[k] = {"mean": P.mean(0).tolist(), "sd": P.std(0, ddof=1).tolist()}
    nan_worlds = [t for t in KINDS if not np.isfinite(gap[t]) or gap[t] <= 0]

    res = {"verdict": {"primary_1": verdict[1], "primary_2": verdict[2]}, "holm": {str(k): v for k, v in holm.items()},
           "p_max": {str(k): v for k, v in pmax.items()}, "primary_1": p1, "primary_2": p2,
           "oracle": orc, "random": rnd, "gap": gap, "table": table, "transferred_minus_native": nonin,
           "noplan_minus_g": noplan, "reflex": reflex,
           "A3": {"measures": measures, "reflex_all": reflex_all, "transferred_minus_native_stratified": nonin_strat,
                  "filters_cs": filters, "filter_layout": "graphcore.KEYS order", "worlds_with_no_gap": nan_worlds}}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# SHAPE-1 analysis (frozen script)", "",
         f"**Primary 1, lives in 2-4 dimensions: {verdict[1]}**; **Primary 2, lives untrained in another dimension: "
         f"{verdict[2]}** (Holm on p_max: {pmax[1]:.4f}, {pmax[2]:.4f})", "",
         "| world | ORACLE | RANDOM | P1 native share [95%] | P2 transferred share [95%] |", "|---|---|---|---|---|"]
    for t in PRIM:
        a, b = p1[t], p2[t]
        L.append(f"| {t} | {orc[t]:.3f} | {rnd[t]:.3f} | {a['mean']:.3f} [{a['lo']:.3f}, {a['hi']:.3f}] | "
                 f"{b['mean']:.3f} [{b['lo']:.3f}, {b['hi']:.3f}] |")
    L += ["", "## 6 x 6: mean brain share (raw survival), rows grown in, columns tested in", "",
          "| grown \\ tested | " + " | ".join(KINDS) + " |", "|---" * (len(KINDS) + 1) + "|"]
    for k in KINDS:
        L.append(f"| {k} | " + " | ".join(f"{table[k][t]['share']:.2f} ({table[k][t]['survival']:.2f})" for t in KINDS)
                 + " |")
    L += ["", "## Secondaries"]
    L += [f"- transferred - native share, {t}: {v['mean']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}]" for t, v in nonin.items()]
    L += [f"- NO-PLAN - G share, {t} (seeds 1-8): {v['mean']:+.3f} [{v['lo']:+.3f}, {v['hi']:+.3f}]" for t, v in noplan.items()]
    L += [f"- reflex share {k}: steps {v['steps']:.3f}, meals {v['meals']:.3f}" for k, v in reflex.items()]
    L += [f"- ORACLE - RANDOM on the test lands, {k}: {gap[k]:+.3f}" for k in KINDS]
    L += ["", "## Amendment A3 secondaries (added before any data)", ""]
    L += [f"- transferred - native share, {t}, bootstrap within each source world: {v['mean']:+.3f} "
          f"[{v['lo']:+.3f}, {v['hi']:+.3f}]" for t, v in nonin_strat.items()]
    L += [f"- NO-PLAN - G raw survival, {t} (seeds 1-8): {v['survival_diff']:+.3f} (NO-PLAN {v['np_survival']:.3f}, "
          f"G {v['g_survival_seeds_1_8']:.3f})" for t, v in noplan.items()]
    L += ["", "| grown \\ tested | " + " | ".join(KINDS) + " |", "|---" * (len(KINDS) + 1) + "|"]
    for k in KINDS:
        L.append(f"| {k} | " + " | ".join(f"E {measures[k][t]['meanE']:.0f}, meals {measures[k][t]['meals_per_1000']:.1f}"
                                         f", reflex steps {reflex_all[k][t]['steps']:.2f}" for t in KINDS) + " |")
    L += [f"- ORACLE {k}: E {measures['oracle_' + k]['meanE']:.0f}, meals per 1,000 "
          f"{measures['oracle_' + k]['meals_per_1000']:.1f}; RANDOM {k}: E {measures['random_' + k]['meanE']:.0f}, "
          f"meals per 1,000 {measures['random_' + k]['meals_per_1000']:.1f}" for k in KINDS]
    if nan_worlds:
        L.append(f"- worlds with no ORACLE - RANDOM gap on the test lands (brain share undefined): {nan_worlds}")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
