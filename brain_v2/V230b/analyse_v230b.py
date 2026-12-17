"""V2-30b analysis (questions.md, V230b-frozen; committed before any brain data).  python analyse_v230b.py [DIR]

Arms (S = delay 14, L = 42): HAZ (V2-29b's brains re-tested on this build, output/test), BLAME (V2-30's tests),
SURE, SRAND (SURE-RAND). Per brain over its 50 test lives: poison, safe, ordinary and all meals per 1,000 living steps,
survival (means over lives), poison and safe taken / offered (pooled), reflex share of bites, bands.
REUSE CHECK: BLAME's adult phase rerun for seeds 1-2 at both delays (output/repro) equals V2-30's brains bit for bit,
and every re-tested HAZ life here equals V2-30's HAZ test files in every field.
PRIMARY (per delay): poison per 1,000, SURE - HAZ, paired by seed, exact one-sided sign-flip p, 95% bootstrap (10,000,
default_rng(0)), Holm over the delays (0.025, then 0.05). YES only if Holm passes, the reduction is at least 10% of
HAZ's mean, and every guard holds (one-sided 95% bounds): 1 safe, 2 ordinary, 3 all meals per 1,000: lower bound above
-20% of HAZ's mean; 4 poison taken / offered upper bound below 0; 5 poison per 1,000 SURE - SRAND upper bound below 0;
6 survival lower bound above -0.03. INCONCLUSIVE if only guard 6 fails with a survival mean >= 0.
NOT TESTABLE at a delay where SURE's brains, pooled over each brain's training, blamed fewer than 20% of their
sicknesses on average, or took fewer than 100 blame steps per brain on average.
KEY SECONDARIES: SURE - BLAME (safe, all meals, poison, survival, safe taken / offered); safe taken / offered SURE - HAZ;
SURE - SRAND on meals. Others: SRAND - HAZ on every measure; blame per brain (share of sicknesses blamed, share among
later sicknesses, steps, bites per step, clip share, mean gradient norm before clipping); hurt weights; reflex share;
learning curves; home survival; smart vs rigid bands with counts.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
V230 = Path(__file__).parent.parent / "V230" / "output"
KINDS = ("HAZ", "BLAME", "SURE", "SRAND")
SEEDS = range(1, 17)
DELAY = {"S": 14, "L": 42}
BANDS = ("ge150", "125_150", "100_125", "80_100", "lt80")
B = 10_000


def load(arm, s):
    base = V230 if arm.startswith("BLAME") else OUT
    return json.loads((base / "test" / f"{arm}_{s}.json").read_text())


def trainlog(arm, s):
    p = OUT / "adult" / f"trainlog_{arm}_{s}.json"
    if not p.exists():                           # BLAME reused: V2-30's log (HAZ: V2-29b's, no blame)
        p = V230 / "adult" / f"trainlog_{arm}_{s}.json"
    if not p.exists():
        p = Path(__file__).parent.parent / "V229b" / "output" / "adult" / f"trainlog_{arm}_{s}.json"
    return json.loads(p.read_text())


def brain(d):
    lv = d["lives"]
    tot = lambda k: float(sum(x[k] for x in lv))
    m = lambda f: float(np.mean([f(x) for x in lv]))
    rate = lambda a, b: tot(a) / tot(b) if tot(b) > 0 else float("nan")
    out = {"poison": m(lambda x: x["poison_per_1000"]), "safe": m(lambda x: x["safe_per_1000"]),
           "ordinary": m(lambda x: 1000.0 * (x["meals"] - x["bites_p"] - x["bites_s"]) / max(1, x["t"])),
           "meals": m(lambda x: x["meals_per_1000"]), "survival": m(lambda x: x["survived"]),
           "poison_taken": rate("took_p", "opp_p"), "safe_taken": rate("took_s", "opp_s"),
           "reflex_share_bites": 1.0 - rate("bites_own", "bites_all_v230"), "home": float(d["home_survival"])}
    for who in ("own", "rfx"):
        for b in BANDS:
            out[f"opp_{who}_{b}"] = tot(f"opp_p_{who}_{b}")
            out[f"took_{who}_{b}"] = tot(f"took_p_{who}_{b}")
            out[f"rate_{who}_{b}"] = rate(f"took_p_{who}_{b}", f"opp_p_{who}_{b}")
    return out


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def signflip_p(d):
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=len(d))))
    return float(((signs * d).mean(1) <= d.mean() + 1e-12).mean())


def boot_means(d):
    return d[np.random.default_rng(0).integers(0, len(d), (B, len(d)))].mean(1)


def diff(a, b, key, test=False):
    x, y = col(a, key), col(b, key)
    ok = ~(np.isnan(x) | np.isnan(y))
    d = x[ok] - y[ok]
    if len(d) == 0:
        return {"mean": float("nan"), "n": 0}
    m = boot_means(d)
    lo, hi = np.percentile(m, [2.5, 97.5])
    lo1, hi1 = np.percentile(m, [5, 95])
    out = {"mean": float(d.mean()), "lo": float(lo), "hi": float(hi), "lo1": float(lo1), "hi1": float(hi1),
           "n": int(ok.sum()), "minus": int((d < 0).sum()), "plus": int((d > 0).sum())}
    if test:
        out["p"] = signflip_p(d)
    return out


def reuse_check():
    out = {"brains": [], "tests_identical": True, "tests_compared": 0}
    for dl in DELAY:
        for sd in (1, 2):
            x, y = np.load(OUT / "repro" / f"BLAME-{dl}_{sd}.npz"), np.load(V230 / "adult" / f"BLAME-{dl}_{sd}.npz")
            out["brains"].append({"arm": f"BLAME-{dl}", "seed": sd, "identical": all(np.array_equal(x[k], y[k]) for k in y.files)})
        for sd in SEEDS:
            new = json.loads((OUT / "test" / f"HAZ-{dl}_{sd}.json").read_text())["lives"]
            old = json.loads((V230 / "test" / f"HAZ-{dl}_{sd}.json").read_text())["lives"]
            for u, v in zip(new, old):
                for k in v:
                    out["tests_compared"] += 1
                    if u.get(k) != v[k]:
                        out["tests_identical"] = False
    out["pass"] = all(x["identical"] for x in out["brains"]) and out["tests_identical"]
    return out


def blame_per_brain(arm):
    rows = []
    for sd in SEEDS:
        t = trainlog(arm, sd)
        b = t["log"][-1].get("blame") if t["log"] else None
        if b is None:
            continue
        st = max(1, b["blame_steps"])
        rows.append({"share_blamed": b["blame_steps"] / max(1, b["sick_seen"]),
                     "share_blamed_later": b.get("blame_later", float("nan")) / max(1, b.get("sick_later", 0)),
                     "blame_steps": b["blame_steps"], "steps_per_life": b["blame_steps"] / t["lives"],
                     "bites_per_step": b["candidates"] / st, "weight_per_step": b["weight_sum"] / st,
                     "clip_share": b["clip_hits"] / st, "grad_norm_mean": b["grad_norm_sum"] / st})
    return {k: float(np.mean([r[k] for r in rows])) for k in rows[0]} if rows else None


def hurt_curve(arm):
    """Mean over seeds of each body-level map's summed hurt-channel weights at every curve point."""
    curves = []
    for s in SEEDS:
        log = trainlog(arm, s)["log"]
        if not log or "hurt_w" not in log[0]:
            return None
        curves.append([[float(np.sum(row["hurt_w"][k])) for k in ("W0", "Ws", "Wf", "Wc")] for row in log])
    n = min(len(c) for c in curves)
    a = np.array([c[:n] for c in curves])
    return {"steps": [row["step"] for row in trainlog(arm, 1)["log"][:n]],
            "W0_Ws_Wf_Wc": a.mean(0).round(4).tolist()}


def converged(arm):
    sl = []
    for s in SEEDS:
        log = trainlog(arm, s)["log"]
        prev, sh = {"bites_p": 0, "bites_s": 0}, []
        for row in log:
            p, q = row["bites_p"] - prev["bites_p"], row["bites_s"] - prev["bites_s"]
            sh.append(p / (p + q) if p + q else float("nan"))
            prev = row
        if len(sh) >= 3 and not np.isnan([sh[-1], sh[-3]]).any():
            sl.append((sh[-1] - sh[-3]) / 2)
    m = boot_means(np.array(sl))
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"slope_mean": float(np.mean(sl)), "lo": float(lo), "hi": float(hi), "unconverged": bool(hi < 0)}


def main():
    rows = {f"{k}-{d}": [brain(load(f"{k}-{d}", s)) for s in SEEDS] for k in KINDS for d in DELAY}
    reuse = reuse_check()
    res = {"reuse_check": reuse, "primary": {}, "secondary": {}}
    pvals = {}
    for dl in DELAY:
        hz, bl, su, sr = (rows[f"{k}-{dl}"] for k in KINDS)
        pr = diff(su, hz, "poison", test=True)
        hz_mean = {k: float(np.nanmean(col(hz, k))) for k in ("poison", "safe", "ordinary", "meals")}
        g = {"safe": diff(su, hz, "safe"), "ordinary": diff(su, hz, "ordinary"), "meals": diff(su, hz, "meals"),
             "poison_taken": diff(su, hz, "poison_taken"), "specificity": diff(su, sr, "poison"),
             "survival": diff(su, hz, "survival")}
        for k in ("safe", "ordinary", "meals"):
            g[k]["margin"] = -0.20 * hz_mean[k]
        ok = {"1_safe": g["safe"]["lo1"] > g["safe"]["margin"], "2_ordinary": g["ordinary"]["lo1"] > g["ordinary"]["margin"],
              "3_meals": g["meals"]["lo1"] > g["meals"]["margin"], "4_selectivity": g["poison_taken"]["hi1"] < 0,
              "5_specificity": g["specificity"]["hi1"] < 0, "6_survival": g["survival"]["lo1"] > -0.03}
        bpb = blame_per_brain(f"SURE-{dl}")
        res["primary"][dl] = {"poison": pr, "HAZ_mean_poison": hz_mean["poison"],
                              "smallest_effect_met": bool(-pr["mean"] >= 0.10 * hz_mean["poison"]),
                              "guards": g, "guards_ok": {k: bool(v) for k, v in ok.items()},
                              "share_blamed": bpb["share_blamed"] if bpb else float("nan"),
                              "blame_steps_per_brain": bpb["blame_steps"] if bpb else float("nan")}
        pvals[dl] = pr["p"]
        sec = {"SURE-BLAME": {k: diff(su, bl, k) for k in ("safe", "meals", "poison", "survival", "safe_taken",
                                                           "poison_taken")},
               "SURE-HAZ_safe_taken": diff(su, hz, "safe_taken"), "SURE-SRAND_meals": diff(su, sr, "meals"),
               "SRAND-HAZ": {k: diff(sr, hz, k) for k in ("poison", "safe", "ordinary", "meals", "survival",
                                                          "poison_taken", "safe_taken")}}
        sec["bands_SURE-HAZ"] = {f"{who}_{b}": diff(su, hz, f"rate_{who}_{b}") for who in ("own", "rfx")
                                 for b in BANDS}
        res["secondary"][dl] = sec
    order = sorted(DELAY, key=lambda d: pvals[d])
    holm = {order[0]: pvals[order[0]] <= 0.025, order[1]: pvals[order[0]] <= 0.025 and pvals[order[1]] <= 0.05}
    for dl in DELAY:
        p = res["primary"][dl]
        p["holm"] = bool(holm[dl])
        others = [v for k, v in p["guards_ok"].items() if k != "6_survival"]
        if not reuse["pass"]:
            p["verdict"] = "not testable: the reused arms did not reproduce (rerun them in full)"
        elif not (p["share_blamed"] >= 0.20 and p["blame_steps_per_brain"] >= 100):
            p["verdict"] = "NOT TESTABLE: the blame barely acted"
        elif holm[dl] and p["smallest_effect_met"] and all(p["guards_ok"].values()):
            p["verdict"] = "YES"
        elif (holm[dl] and p["smallest_effect_met"] and all(others) and not p["guards_ok"]["6_survival"]
              and p["guards"]["survival"]["mean"] >= 0):
            p["verdict"] = "INCONCLUSIVE"
        else:
            p["verdict"] = "NO"
    res["means"] = {a: {k: float(np.nanmean(col(r, k))) for k in r[0]} for a, r in rows.items()}
    res["band_counts"] = {a: {k: float(np.nansum(col(r, k))) for k in r[0] if k.startswith(("opp_", "took_"))}
                          for a, r in rows.items()}
    res["blame"] = {a: blame_per_brain(a) for a in rows if not a.startswith("HAZ")}
    res["hurt_weights"] = {a: hurt_curve(a) for a in rows if not a.startswith("HAZ")}
    res["curves"] = {a: converged(a) for a in rows if not a.startswith("HAZ")}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))

    L = ["# V2-30b analysis (frozen script)", "",
         f"Reuse check: {'PASS' if reuse['pass'] else 'FAIL'}" + (
         f" (BLAME repro brains identical: {sum(x['identical'] for x in reuse['brains'])}/{len(reuse['brains'])}; "
         f"re-tested fields identical: {reuse['tests_identical']} over {reuse['tests_compared']})"), ""]
    f2 = lambda d, n=2: f"{d['mean']:+.{n}f} [{d['lo']:+.{n}f}, {d['hi']:+.{n}f}]"
    for dl in DELAY:
        p, g = res["primary"][dl], res["primary"][dl]["guards"]
        L += [f"**D {DELAY[dl]}: {p['verdict']}**",
              f"- poison per 1,000, SURE - HAZ: {f2(p['poison'])}, p {p['poison']['p']:.5f} (seeds -/+ "
              f"{p['poison']['minus']}/{p['poison']['plus']}), Holm {'pass' if p['holm'] else 'no'}; at least 10% of HAZ's "
              f"{p['HAZ_mean_poison']:.2f}: {'yes' if p['smallest_effect_met'] else 'no'}; share of sicknesses blamed "
              f"{p['share_blamed']:.2f}, blame steps per brain {p['blame_steps_per_brain']:.0f}",
              f"- guards (one-sided 95%): safe {g['safe']['mean']:+.2f} (lo {g['safe']['lo1']:+.2f}, margin "
              f"{g['safe']['margin']:+.2f}); ordinary {g['ordinary']['mean']:+.2f} (lo {g['ordinary']['lo1']:+.2f}, "
              f"margin {g['ordinary']['margin']:+.2f}); all meals {g['meals']['mean']:+.2f} (lo {g['meals']['lo1']:+.2f}, "
              f"margin {g['meals']['margin']:+.2f}); poison taken/offered {g['poison_taken']['mean']:+.3f} (hi "
              f"{g['poison_taken']['hi1']:+.3f}); SURE - SRAND poison {g['specificity']['mean']:+.2f} (hi "
              f"{g['specificity']['hi1']:+.2f}); survival {g['survival']['mean']:+.3f} (lo {g['survival']['lo1']:+.3f})",
              f"- guards passed: {', '.join(k for k, v in p['guards_ok'].items() if v) or 'none'}; failed: "
              f"{', '.join(k for k, v in p['guards_ok'].items() if not v) or 'none'}"]
        s = res["secondary"][dl]
        sb = s["SURE-BLAME"]
        L += [f"- SURE - BLAME: safe {f2(sb['safe'])}, all meals {f2(sb['meals'])}, poison {f2(sb['poison'])}, "
              f"survival {f2(sb['survival'], 3)}, safe taken/offered {f2(sb['safe_taken'], 3)}, poison taken/offered "
              f"{f2(sb['poison_taken'], 3)}",
              f"- safe taken/offered SURE - HAZ {f2(s['SURE-HAZ_safe_taken'], 3)}; meals SURE - SRAND "
              f"{f2(s['SURE-SRAND_meals'])}",
              f"- SRAND - HAZ: poison {f2(s['SRAND-HAZ']['poison'])}, meals {f2(s['SRAND-HAZ']['meals'])}, survival "
              f"{f2(s['SRAND-HAZ']['survival'], 3)}", ""]
    L += ["| arm | poison/1000 | safe/1000 | ordinary/1000 | meals/1000 | survival | poison taken | safe taken | "
          "reflex share of bites | home |", "|---" * 10 + "|"]
    for a, m in res["means"].items():
        L.append(f"| {a} | {m['poison']:.2f} | {m['safe']:.2f} | {m['ordinary']:.2f} | {m['meals']:.2f} | "
                 f"{m['survival']:.3f} | {m['poison_taken']:.3f} | {m['safe_taken']:.3f} | "
                 f"{m['reflex_share_bites']:.3f} | {m['home']:.3f} |")
    L += ["", "Smart vs rigid: poison taken / offered by energy band, pooled over brains (taken / offered)", "",
          "| arm | " + " | ".join(f"own {b}" for b in BANDS) + " | " + " | ".join(f"reflex {b}" for b in BANDS) + " |",
          "|---" * 11 + "|"]
    for a, c in res["band_counts"].items():
        cells = [f"{c[f'took_{w}_{b}'] / c[f'opp_{w}_{b}']:.3f} ({c[f'took_{w}_{b}']:.0f}/{c[f'opp_{w}_{b}']:.0f})"
                 if c[f"opp_{w}_{b}"] else "- (0/0)" for w in ("own", "rfx") for b in BANDS]
        L.append(f"| {a} | " + " | ".join(cells) + " |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
