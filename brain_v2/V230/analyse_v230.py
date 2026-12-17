"""V2-30 analysis (questions.md, V230-frozen; committed before any brain data).  python analyse_v230.py [DIR]

Arms (S = delay 14, L = 42): HAZ (V2-29b's brains, re-tested on this build), BLAME, RAND, OLD. Per brain over its 50
test lives (lands 910001-050, all new to every brain, so the poison's place is always new): poison, safe, ordinary and
all meals per 1,000 living steps and survival (means over lives; ordinary = meals - poison - safe bites); poison taken /
offered and safe taken / offered (a full poison / safe cell next to Bob; pooled over the brain's lives).
REUSE CHECK: HAZ's adult phase rerun for seeds 1-2 at both delays (output/repro) equals V2-29b's brains bit for bit,
and every re-tested HAZ life's fields shared with V2-29b's test files are identical. Otherwise HAZ is rerun in full
(then output/adult and output/test hold the new HAZ brains, and this check reads "rerun").
PRIMARY (per delay): poison per 1,000, BLAME - HAZ, paired by seed, exact one-sided sign-flip p (BLAME lower), 95%
bootstrap interval (10,000, default_rng(0)); Holm over the two delays (0.025, then 0.05).
YES only if Holm passes, the mean reduction is at least 10% of HAZ's mean, and every guard holds (one-sided 95% bounds:
the 5th / 95th percentile of the same bootstrap): 1 safe per 1,000 lower bound above -20% of HAZ's mean; 2 ordinary
the same; 3 all meals the same; 4 poison taken / offered upper bound below 0; 5 poison per 1,000 BLAME - RAND upper
bound below 0; 6 survival lower bound above -0.03.
INCONCLUSIVE if everything passes except guard 6 and the survival mean difference is >= 0.
NOT TESTABLE at a delay where BLAME's training took fewer than 20 blame steps per life on average.
SECONDARIES (descriptive): BLAME - OLD (poison, taken / offered); RAND - HAZ and OLD - HAZ on every measure; survival;
the hurt-channel weights over training (the sum of each body-level map's nine weights on channel 5); blame measures per
life (steps, candidates, clip share, mean gradient norm); reflex share of test bites; learning curves (V2-29's rule on
the poison share of training bites); home survival; smart vs rigid aversion: poison taken / offered by energy band,
Bob's own choices and the reflex's apart, with counts, and BLAME - HAZ per band (paired over seeds with chances).
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
V229B = Path(__file__).parent.parent / "V229b" / "output"
KINDS = ("HAZ", "BLAME", "RAND", "OLD")
SEEDS = range(1, 17)
DELAY = {"S": 14, "L": 42}
BANDS = ("ge150", "125_150", "100_125", "80_100", "lt80")
B = 10_000


def load(arm, s):
    return json.loads((OUT / "test" / f"{arm}_{s}.json").read_text())


def trainlog(arm, s):
    p = OUT / "adult" / f"trainlog_{arm}_{s}.json"
    if not p.exists():                           # HAZ reused: V2-29b's log
        p = V229B / "adult" / f"trainlog_{arm}_{s}.json"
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
    out = {"brains": [], "tests_identical": True, "tests_compared": 0, "rerun": False}
    if (OUT / "adult" / "HAZ-S_1.npz").exists():   # HAZ rerun in full on this build
        out["rerun"], out["pass"] = True, True
        return out
    for dl in DELAY:
        arm = f"HAZ-{dl}"
        for s in (1, 2):
            a, b = np.load(OUT / "repro" / f"{arm}_{s}.npz"), np.load(V229B / "adult" / f"{arm}_{s}.npz")
            out["brains"].append({"arm": arm, "seed": s, "identical": all(np.array_equal(a[k], b[k]) for k in b.files)})
        for s in SEEDS:
            new, old = load(arm, s)["lives"], json.loads((V229B / "test" / f"{arm}_{s}.json").read_text())["lives"]
            for x, y in zip(new, old):
                for k in y:
                    out["tests_compared"] += 1
                    if x[k] != y[k]:
                        out["tests_identical"] = False
    out["pass"] = all(x["identical"] for x in out["brains"]) and out["tests_identical"]
    return out


def blame_per_life(arm):
    rows = []
    for s in SEEDS:
        t = trainlog(arm, s)
        b = t["log"][-1].get("blame") if t["log"] else None
        if b is None:
            continue
        lives = t["lives"]
        rows.append({"steps_per_life": b["blame_steps"] / lives, "candidates_per_step":
                     b["candidates"] / max(1, b["blame_steps"]), "clip_share": b["clip_hits"] / max(1, b["blame_steps"]),
                     "grad_norm_mean": b["grad_norm_sum"] / max(1, b["blame_steps"]),
                     "no_candidate": b["no_candidate"], "reward_not_negative": b["reward_not_negative"]})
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
        hz, bl, rd, od = (rows[f"{k}-{dl}"] for k in KINDS)
        pr = diff(bl, hz, "poison", test=True)
        hz_mean = {k: float(np.nanmean(col(hz, k))) for k in ("poison", "safe", "ordinary", "meals")}
        g = {"safe": diff(bl, hz, "safe"), "ordinary": diff(bl, hz, "ordinary"), "meals": diff(bl, hz, "meals"),
             "poison_taken": diff(bl, hz, "poison_taken"), "specificity": diff(bl, rd, "poison"),
             "survival": diff(bl, hz, "survival")}
        for k in ("safe", "ordinary", "meals"):
            g[k]["margin"] = -0.20 * hz_mean[k]
        ok = {"1_safe": g["safe"]["lo1"] > g["safe"]["margin"], "2_ordinary": g["ordinary"]["lo1"] > g["ordinary"]["margin"],
              "3_meals": g["meals"]["lo1"] > g["meals"]["margin"], "4_selectivity": g["poison_taken"]["hi1"] < 0,
              "5_specificity": g["specificity"]["hi1"] < 0, "6_survival": g["survival"]["lo1"] > -0.03}
        bpl = blame_per_life(f"BLAME-{dl}")
        res["primary"][dl] = {"poison": pr, "HAZ_mean_poison": hz_mean["poison"],
                              "smallest_effect_met": bool(-pr["mean"] >= 0.10 * hz_mean["poison"]),
                              "guards": g, "guards_ok": {k: bool(v) for k, v in ok.items()},
                              "blame_steps_per_life": bpl["steps_per_life"] if bpl else float("nan")}
        pvals[dl] = pr["p"]
        sec = {"BLAME-OLD": {k: diff(bl, od, k) for k in ("poison", "poison_taken", "survival")}}
        for name, arm_rows in (("RAND-HAZ", rd), ("OLD-HAZ", od)):
            sec[name] = {k: diff(arm_rows, hz, k) for k in ("poison", "safe", "ordinary", "meals", "survival",
                                                            "poison_taken", "safe_taken")}
        sec["bands_BLAME-HAZ"] = {f"{who}_{b}": diff(bl, hz, f"rate_{who}_{b}") for who in ("own", "rfx")
                                  for b in BANDS}
        res["secondary"][dl] = sec
    order = sorted(DELAY, key=lambda d: pvals[d])
    holm = {order[0]: pvals[order[0]] <= 0.025, order[1]: pvals[order[0]] <= 0.025 and pvals[order[1]] <= 0.05}
    for dl in DELAY:
        p = res["primary"][dl]
        p["holm"] = bool(holm[dl])
        others = [v for k, v in p["guards_ok"].items() if k != "6_survival"]
        if not reuse["pass"]:
            p["verdict"] = "not testable: HAZ did not reproduce (rerun HAZ in full)"
        elif not p["blame_steps_per_life"] >= 20:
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
    res["blame"] = {a: blame_per_life(a) for a in rows if not a.startswith("HAZ")}
    res["hurt_weights"] = {a: hurt_curve(a) for a in rows if not a.startswith("HAZ")}
    res["curves"] = {a: converged(a) for a in rows}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))

    L = ["# V2-30 analysis (frozen script)", "",
         f"Reuse check: {'PASS' if reuse['pass'] else 'FAIL'}" + (" (HAZ rerun in full)" if reuse["rerun"] else
         f" (repro brains identical: {sum(x['identical'] for x in reuse['brains'])}/{len(reuse['brains'])}; "
         f"re-tested fields identical: {reuse['tests_identical']} over {reuse['tests_compared']})"), ""]
    f2 = lambda d, n=2: f"{d['mean']:+.{n}f} [{d['lo']:+.{n}f}, {d['hi']:+.{n}f}]"
    for dl in DELAY:
        p, g = res["primary"][dl], res["primary"][dl]["guards"]
        L += [f"**D {DELAY[dl]}: {p['verdict']}**",
              f"- poison per 1,000, BLAME - HAZ: {f2(p['poison'])}, p {p['poison']['p']:.5f} (seeds -/+ "
              f"{p['poison']['minus']}/{p['poison']['plus']}), Holm {'pass' if p['holm'] else 'no'}; at least 10% of HAZ's "
              f"{p['HAZ_mean_poison']:.2f}: {'yes' if p['smallest_effect_met'] else 'no'}; blame steps per life "
              f"{p['blame_steps_per_life']:.1f}",
              f"- guards (one-sided 95%): safe {g['safe']['mean']:+.2f} (lo {g['safe']['lo1']:+.2f}, margin "
              f"{g['safe']['margin']:+.2f}); ordinary {g['ordinary']['mean']:+.2f} (lo {g['ordinary']['lo1']:+.2f}, "
              f"margin {g['ordinary']['margin']:+.2f}); all meals {g['meals']['mean']:+.2f} (lo {g['meals']['lo1']:+.2f}, "
              f"margin {g['meals']['margin']:+.2f}); poison taken/offered {g['poison_taken']['mean']:+.3f} (hi "
              f"{g['poison_taken']['hi1']:+.3f}); BLAME - RAND poison {g['specificity']['mean']:+.2f} (hi "
              f"{g['specificity']['hi1']:+.2f}); survival {g['survival']['mean']:+.3f} (lo {g['survival']['lo1']:+.3f})",
              f"- guards passed: {', '.join(k for k, v in p['guards_ok'].items() if v) or 'none'}; failed: "
              f"{', '.join(k for k, v in p['guards_ok'].items() if not v) or 'none'}"]
        s = res["secondary"][dl]
        L += [f"- BLAME - OLD: poison {f2(s['BLAME-OLD']['poison'])}, taken/offered "
              f"{f2(s['BLAME-OLD']['poison_taken'], 3)}, survival {f2(s['BLAME-OLD']['survival'], 3)}",
              f"- RAND - HAZ: poison {f2(s['RAND-HAZ']['poison'])}, meals {f2(s['RAND-HAZ']['meals'])}, survival "
              f"{f2(s['RAND-HAZ']['survival'], 3)}; OLD - HAZ: poison {f2(s['OLD-HAZ']['poison'])}, survival "
              f"{f2(s['OLD-HAZ']['survival'], 3)}", ""]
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
