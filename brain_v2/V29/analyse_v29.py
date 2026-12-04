"""V2-9's frozen analysis (questions.md, V29-frozen; amendment.md), written and committed before any study data.
Per seed the mean over its 50 lives (R2: its cases); paired by seed (1-16); percentile bootstrap over the seeds, 10,000
resamples, a fresh generator seeded V29_SEED = 20261204 for every interval.
  Primary, per gate (STRESS-D, STRESS-S), 97.5% intervals (Bonferroni for two gates), all needed for the gate's YES:
    (a) H survival (H test lands 997001-050, reflexes on), STRESS - FROZEN, lower end > 0;
    (b) home fresh-land survival (V2-7's BARE, body column = reflexes on), STRESS - FROZEN, lower end > -0.03;
    (c) A5s (BARE, planner column = reflexes off) and R2 (planner column, disturbed), STRESS - FROZEN, lower ends > -0.05.
  The study's YES: either gate passes.
  Key secondary "it is the timing" (95%), per gate: STRESS - SHAM on (b), A5s and R2, lower ends > 0, AND H survival
    STRESS - SHAM lower end > -0.03 (equal gain).
  Secondaries (95%): STRESS - FREE in H; FREE's home loss (FREE - FROZEN on b, A5s, R2); KL(BEST || arm) on 2,000 home
    states; the realised dose per run (mean multiplier) per arm; corr(SHAM's applied multiplier, its own stress); the
    share of each gated run's dose given in its high-drive half of segments; 250k and 500k snapshots in H (arm - FROZEN).
  python analyse_v29.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT, TESTS = HERE / "output", HERE / "output" / "tests"
SEEDS = list(range(1, 17))
V29_SEED = 20261204
TRAINED = ("FREE", "STRESS-D", "STRESS-S", "SHAM-D", "SHAM-S")
ALL = ("FROZEN",) + TRAINED
GATES = {"D": ("STRESS-D", "SHAM-D"), "S": ("STRESS-S", "SHAM-S")}


def lives(path):
    seen = {}
    for x in (json.loads(y) for y in Path(path).read_text().splitlines() if y.strip()):
        seen[x["land"]] = x
    assert len(seen) == 50, (path, len(seen))
    return list(seen.values())


def h_surv(arm, tag=""):
    return {s: float(np.mean([x["survived"] for x in lives(OUT / f"H_{arm}_{s}{tag}.jsonl")])) for s in SEEDS}


def battery(arm):
    res = {"home": {}, "A5s": {}, "R2": {}}
    for s in SEEDS:
        t = json.loads((TESTS / f"RMW_{arm}_{s}.json").read_text())["tests"]
        res["home"][s] = float(np.mean([x["survived"] for x in t["BARE"]["body"]]))
        res["A5s"][s] = float(np.mean([x["survived"] for x in t["BARE"]["planner"]]))
        res["R2"][s] = float(np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]]))
    return res


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def boot(d, level=95.0):
    x = np.array([d[s] for s in SEEDS])
    rng = np.random.default_rng(V29_SEED)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    a = (100.0 - level) / 2
    lo, hi = np.percentile(m, [a, 100.0 - a])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "level": level, "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def fmt(b):
    return f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['pos']}+/{b['neg']}- of {b['n']}, {b['level']:g}%)"


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    H = {a: h_surv(a) for a in ALL}
    bat = {a: battery(a) for a in ALL}
    res = {"means": {a: {"H": float(np.mean(list(H[a].values()))),
                         **{k: float(np.mean(list(bat[a][k].values()))) for k in ("home", "A5s", "R2")}} for a in ALL}}
    prim, timing = {}, {}
    for g, (st, sh) in GATES.items():
        pa = boot(diff(H[st], H["FROZEN"]), 97.5)
        pb = boot(diff(bat[st]["home"], bat["FROZEN"]["home"]), 97.5)
        pc1 = boot(diff(bat[st]["A5s"], bat["FROZEN"]["A5s"]), 97.5)
        pc2 = boot(diff(bat[st]["R2"], bat["FROZEN"]["R2"]), 97.5)
        ok = pa["lo"] > 0 and pb["lo"] > -0.03 and pc1["lo"] > -0.05 and pc2["lo"] > -0.05
        prim[st] = {"a_H_gain": pa, "b_home": pb, "c_A5s": pc1, "c_R2": pc2, "pass": ok}
        th = {k: boot(diff(bat[st][k], bat[sh][k])) for k in ("home", "A5s", "R2")}
        eq = boot(diff(H[st], H[sh]))
        timing[st] = {**{f"{k}_vs_sham": v for k, v in th.items()}, "H_vs_sham": eq,
                      "timing": all(v["lo"] > 0 for v in th.values()) and eq["lo"] > -0.03}
    res["primary"], res["timing"] = prim, timing
    res["study_yes"] = any(p["pass"] for p in prim.values())
    sec = {f"{a}_minus_FREE_H": boot(diff(H[a], H["FREE"])) for a in ("STRESS-D", "STRESS-S")}
    sec["FREE_home_loss"] = {k: boot(diff(bat["FREE"][k], bat["FROZEN"][k])) for k in ("home", "A5s", "R2")}
    sec["arm_minus_FROZEN_H"] = {a: boot(diff(H[a], H["FROZEN"])) for a in TRAINED}
    kl = {a: {s: json.loads((OUT / f"kl_{a}_{s}.json").read_text())["kl"] for s in SEEDS} for a in TRAINED}
    sec["kl_mean"] = {a: float(np.mean(list(kl[a].values()))) for a in TRAINED}
    sec["kl_stress_minus_free"] = {a: boot(diff(kl[a], kl["FREE"])) for a in ("STRESS-D", "STRESS-S")}
    dose, corr, high = {}, {}, {}
    for a in TRAINED:
        ds, cs, hs = [], [], []
        for s in SEEDS:
            with np.load(OUT / f"gate_{a}_{s}.npz") as z:
                m, D, S = z["mult"], z["D"], z["S"]
            ds.append(float(m.mean()))
            own = D if a.endswith("D") else S
            if a.startswith("SHAM") and m.std() > 0 and own.std() > 0:
                cs.append(float(np.corrcoef(m, own)[0, 1]))
            hi_ = D >= np.median(D)
            hs.append(float(m[hi_].sum() / m.sum()) if m.sum() > 0 else float("nan"))
        dose[a] = {"mean": float(np.mean(ds)), "min": float(np.min(ds)), "max": float(np.max(ds))}
        if cs:
            corr[a] = float(np.mean(cs))
        high[a] = float(np.nanmean(hs))
    sec["dose"], sec["sham_corr_with_own_stress"], sec["dose_share_high_drive_half"] = dose, corr, high
    snaps = {}
    for tag in ("_snap250k", "_snap500k"):
        if all((OUT / f"H_{a}_{s}{tag}.jsonl").exists() for a in TRAINED for s in SEEDS):
            snaps[tag[1:]] = {a: boot(diff(h_surv(a, tag), H["FROZEN"])) for a in TRAINED}
    sec["snapshots_H"] = snaps
    res["secondary"] = sec
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    L = ["# V2-9 analysis (frozen script)", "",
         f"**The study's YES (either gate passes the primary at 97.5%): {res['study_yes']}**", "",
         "| arm | H survival | home (BARE, reflexes on) | A5s (reflexes off) | R2 (planner) |", "|---|---|---|---|---|"]
    for a in ALL:
        m = res["means"][a]
        L.append(f"| {a} | {m['H']:.3f} | {m['home']:.3f} | {m['A5s']:.3f} | {m['R2']:.3f} |")
    for st, p in prim.items():
        L += ["", f"## {st}: primary {'PASS' if p['pass'] else 'no'}",
              f"- (a) H gain vs FROZEN: {fmt(p['a_H_gain'])}", f"- (b) home vs FROZEN: {fmt(p['b_home'])}",
              f"- (c) A5s vs FROZEN: {fmt(p['c_A5s'])}; R2: {fmt(p['c_R2'])}",
              f"- timing (vs its yoked sham): {timing[st]['timing']} — home {fmt(timing[st]['home_vs_sham'])}; "
              f"A5s {fmt(timing[st]['A5s_vs_sham'])}; R2 {fmt(timing[st]['R2_vs_sham'])}; H {fmt(timing[st]['H_vs_sham'])}"]
    L += ["", "## Secondaries"]
    for a in ("STRESS-D", "STRESS-S"):
        L.append(f"- {a} − FREE in H: {fmt(sec[f'{a}_minus_FREE_H'])}; KL − FREE's: {fmt(sec['kl_stress_minus_free'][a])}")
    L.append("- FREE's home loss: " + "; ".join(f"{k} {fmt(v)}" for k, v in sec["FREE_home_loss"].items()))
    L.append("- arm − FROZEN in H: " + "; ".join(f"{a} {fmt(v)}" for a, v in sec["arm_minus_FROZEN_H"].items()))
    L.append("- KL(BEST || arm), mean: " + ", ".join(f"{a} {v:.4f}" for a, v in sec["kl_mean"].items()))
    L.append("- dose (mean multiplier per run): " + ", ".join(f"{a} {v['mean']:.3f} [{v['min']:.3f}, {v['max']:.3f}]"
                                                            for a, v in dose.items()))
    L.append("- SHAM's multiplier vs its own stress, mean correlation: " + ", ".join(f"{a} {v:+.3f}" for a, v in corr.items()))
    L.append("- share of the dose in the high-drive half of segments: " + ", ".join(f"{a} {v:.3f}" for a, v in high.items()))
    for tag, v in snaps.items():
        L.append(f"- {tag} in H vs FROZEN: " + "; ".join(f"{a} {fmt(b)}" for a, b in v.items()))
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
