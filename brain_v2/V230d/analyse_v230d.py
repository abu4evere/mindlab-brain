"""V2-30d analysis (questions.md, V230d-frozen; committed before any brain data).  python analyse_v230d.py [DIR]

Arms (S = delay 14, L = 42): HAZ and SURE (V2-30b's tests, reused), MEAN (V2-30c's tests, reused), WARY, FLAT and
FIXED (this study). Per brain over its 50 test lives: poison, safe, ordinary and all meals per 1,000 living steps and
survival (means over lives, V2-29's definition); poison, safe and ordinary taken / offered (pooled per brain).
REUSE CHECK: MEAN's adult phase rerun for seeds 1-2 at both delays (output/repro) equals V2-30c's brains bit for bit.
PRIMARY (per delay): survival, WARY - MEAN, paired by seed, exact one-sided sign-flip p (WARY higher), 95% bootstrap
(10,000, default_rng(0)), Holm over the delays (0.025, then 0.05). YES only if Holm passes and (one-sided 95% bounds,
paired by seed): 1 survival WARY - HAZ: lower bound above -0.03; 2 poison per 1,000 WARY - HAZ: upper bound below 0
and the cut at least 10% of HAZ's mean; 3 all meals per 1,000 WARY - HAZ: lower bound above -20% of HAZ's mean;
4 safe taken / offered WARY - SURE: lower bound above 0; 5 survival WARY - FLAT: lower bound above 0. Otherwise NO.
NOT TESTABLE at a delay where WARY's final pi, averaged over its 16 brains, is below 0.05.
SECONDARIES: cause of death (poison: a sickness in the 50 steps before death; else starvation) and the step of death;
the first 300 steps (poison, safe, ordinary bites; deaths before the first meal; time and energy at the first meal);
poison before the first sickness; repeated bites of a new food within D steps of its first bite; time to the first
bite of each new food; ordinary food taken when offered; pi over training; brain vs reflex bites; bands; home survival;
WARY-FIXED - WARY on every measure; WARY - MEAN and WARY - FLAT on the main measures. HAZ's and MEAN's brains are
re-tested on this build for the new measures (output/retest; their old measures must equal the reused tests').
The planner's reward for a never-eaten food on a fixed map: diag_values_v230d.py.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
ROOT = Path(__file__).parent.parent
V230B, V230C = ROOT / "V230b" / "output", ROOT / "V230c" / "output"
KINDS = ("HAZ", "SURE", "MEAN", "WARY", "FLAT", "FIXED")
NEW = ("WARY", "FLAT", "FIXED")
SEEDS = range(1, 17)
DELAY = {"S": 14, "L": 42}
BANDS = ("ge150", "125_150", "100_125", "80_100", "lt80")
B = 10_000
OLD_KEYS = ("survived", "t", "bites_p", "bites_s", "meals", "sick", "took_p", "opp_p", "took_s", "opp_s")


def test_path(arm, s, retest=False):
    k = arm.split("-")[0]
    if retest:
        return OUT / "retest" / f"{arm}_{s}.json"
    base = OUT if k in NEW else (V230C if k == "MEAN" else V230B)
    return base / "test" / f"{arm}_{s}.json"


def load(arm, s, retest=False):
    return json.loads(test_path(arm, s, retest).read_text())


def trainlog(arm, s):
    return json.loads((OUT / "adult" / f"trainlog_{arm}_{s}.json").read_text())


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
    if "death_poison" in lv[0]:                  # V2-30d's measures (this build's tests and re-tests)
        dead = [x for x in lv if x["dead"]]
        fed = [x for x in lv if x["first_meal"] >= 0]
        mean_or_nan = lambda xs: float(np.mean(xs)) if xs else float("nan")
        out.update({
            "deaths": float(len(dead)), "deaths_poison": tot("death_poison"),
            "deaths_starve": float(len(dead)) - tot("death_poison"), "deaths_before_meal": tot("dead_before_meal"),
            "death_step_median": float(np.median([x["death_step"] for x in dead])) if dead else float("nan"),
            "first_meal_t": mean_or_nan([x["first_meal"] for x in fed]),
            "first_meal_E": mean_or_nan([x["e_first_meal"] for x in fed]),
            "early_p": m(lambda x: x["early_p"]), "early_s": m(lambda x: x["early_s"]),
            "early_o": m(lambda x: x["early_o"]), "poison_before_sick": m(lambda x: x["poison_before_sick"]),
            "repeat_s": m(lambda x: x["repeat_s"]), "repeat_p": m(lambda x: x["repeat_p"]),
            "first_bite_s": mean_or_nan([x["first_bite_s"] for x in lv if x["first_bite_s"] >= 0]),
            "first_bite_p": mean_or_nan([x["first_bite_p"] for x in lv if x["first_bite_p"] >= 0]),
            "never_s": float(sum(x["first_bite_s"] < 0 for x in lv)),
            "never_p": float(sum(x["first_bite_p"] < 0 for x in lv)),
            "ordinary_taken": rate("took_o", "opp_o")})
    return out


def col(rows, k):
    return np.array([r.get(k, float("nan")) for r in rows], float)


def signflip_p(d):                               # one-sided: the chance of a mean this low or lower by sign alone
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=len(d))))
    return float(((signs * d).mean(1) <= d.mean() + 1e-12).mean())


def boot_means(d):
    return d[np.random.default_rng(0).integers(0, len(d), (B, len(d)))].mean(1)


def diff(a, b, key, test=False, higher=False):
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
        out["p"] = signflip_p(-d if higher else d)
    return out


def reuse_check():
    out = {"brains": []}
    for dl in DELAY:
        for sd in (1, 2):
            x, y = np.load(OUT / "repro" / f"MEAN-{dl}_{sd}.npz"), np.load(V230C / "adult" / f"MEAN-{dl}_{sd}.npz")
            out["brains"].append({"arm": f"MEAN-{dl}", "seed": sd,
                                  "identical": all(np.array_equal(x[k], y[k]) for k in y.files)})
    out["pass"] = all(x["identical"] for x in out["brains"])
    return out


def retest_check(rows_re):
    """The re-tests' old measures equal the reused tests' life by life."""
    bad, n = [], 0
    for arm in rows_re:
        for s in SEEDS:
            a, b = load(arm, s), load(arm, s, retest=True)
            n += 1
            if any(x.get(k) != y.get(k) for x, y in zip(a["lives"], b["lives"]) for k in OLD_KEYS):
                bad.append(f"{arm}_{s}")
    return {"brains": n, "differing": bad, "pass": not bad}


def pi_stats(arm):
    fin = [trainlog(arm, s)["pi_final"] for s in SEEDS]
    curves = [[row["pi"] for row in trainlog(arm, s)["log"]] for s in SEEDS]
    n = min(len(c) for c in curves)
    return {"final_mean": float(np.mean(fin)), "final_min": float(np.min(fin)), "final_max": float(np.max(fin)),
            "steps": [row["step"] for row in trainlog(arm, 1)["log"][:n]],
            "curve_mean": np.mean([c[:n] for c in curves], 0).round(4).tolist()}


def main():
    rows = {f"{k}-{d}": [brain(load(f"{k}-{d}", s)) for s in SEEDS] for k in KINDS for d in DELAY}
    re_arms = [f"{k}-{d}" for k in ("HAZ", "MEAN") for d in DELAY
               if all(test_path(f"{k}-{d}", s, True).exists() for s in SEEDS)]
    rows_re = {a: [brain(load(a, s, retest=True)) for s in SEEDS] for a in re_arms}
    reuse = reuse_check()
    res = {"reuse_check": reuse, "retest_check": retest_check(rows_re), "primary": {}, "secondary": {}, "pi": {}}
    pvals = {}
    for dl in DELAY:
        hz, su, mn, wy, fl, fx = (rows[f"{k}-{dl}"] for k in KINDS)
        pr = diff(wy, mn, "survival", test=True, higher=True)
        hz_mean = {k: float(np.nanmean(col(hz, k))) for k in ("poison", "meals")}
        g = {"1_survival_vs_HAZ": diff(wy, hz, "survival"), "2_poison_vs_HAZ": diff(wy, hz, "poison"),
             "3_meals_vs_HAZ": diff(wy, hz, "meals"), "4_safe_taken_vs_SURE": diff(wy, su, "safe_taken"),
             "5_survival_vs_FLAT": diff(wy, fl, "survival")}
        ok = {"1_survival_vs_HAZ": g["1_survival_vs_HAZ"]["lo1"] > -0.03,
              "2_poison_vs_HAZ": g["2_poison_vs_HAZ"]["hi1"] < 0 and -g["2_poison_vs_HAZ"]["mean"] >= 0.10 * hz_mean["poison"],
              "3_meals_vs_HAZ": g["3_meals_vs_HAZ"]["lo1"] > -0.20 * hz_mean["meals"],
              "4_safe_taken_vs_SURE": g["4_safe_taken_vs_SURE"]["lo1"] > 0,
              "5_survival_vs_FLAT": g["5_survival_vs_FLAT"]["lo1"] > 0}
        pi = pi_stats(f"WARY-{dl}")
        res["pi"][dl] = {"WARY": pi, "FLAT_final_mean": pi_stats(f"FLAT-{dl}")["final_mean"]}
        res["primary"][dl] = {"survival": pr, "HAZ_mean": hz_mean, "guards": g, "guards_ok": {k: bool(v) for k, v in ok.items()},
                              "pi_final_mean": pi["final_mean"]}
        pvals[dl] = pr["p"]
        main_keys = ("survival", "poison", "safe", "ordinary", "meals", "poison_taken", "safe_taken")
        new_keys = ("deaths", "deaths_poison", "deaths_starve", "deaths_before_meal", "death_step_median",
                    "first_meal_t", "first_meal_E", "early_p", "early_s", "early_o", "poison_before_sick",
                    "repeat_s", "repeat_p", "first_bite_s", "first_bite_p", "never_s", "never_p", "ordinary_taken")
        sec = {"WARY-MEAN": {k: diff(wy, mn, k) for k in main_keys},
               "WARY-FLAT": {k: diff(wy, fl, k) for k in main_keys + new_keys},
               "FIXED-WARY": {k: diff(fx, wy, k) for k in main_keys + new_keys},
               "WARY-HAZ": {k: diff(wy, hz, k) for k in main_keys}}
        if f"MEAN-{dl}" in rows_re:
            sec["WARY-MEAN_new"] = {k: diff(wy, rows_re[f"MEAN-{dl}"], k) for k in new_keys}
        if f"HAZ-{dl}" in rows_re:
            sec["WARY-HAZ_new"] = {k: diff(wy, rows_re[f"HAZ-{dl}"], k) for k in new_keys}
        sec["bands_WARY-MEAN"] = {f"{who}_{b}": diff(wy, mn, f"rate_{who}_{b}") for who in ("own", "rfx")
                                  for b in BANDS}
        res["secondary"][dl] = sec
    order = sorted(DELAY, key=lambda d: pvals[d])
    holm = {order[0]: pvals[order[0]] <= 0.025, order[1]: pvals[order[0]] <= 0.025 and pvals[order[1]] <= 0.05}
    for dl in DELAY:
        p = res["primary"][dl]
        p["holm"] = bool(holm[dl])
        if not reuse["pass"]:
            p["verdict"] = "not testable: the reused MEAN did not reproduce (rerun it in full)"
        elif p["pi_final_mean"] < 0.05:
            p["verdict"] = "NOT TESTABLE: the prior never formed (WARY's final pi below 0.05)"
        elif holm[dl] and all(p["guards_ok"].values()):
            p["verdict"] = "YES"
        else:
            p["verdict"] = "NO"
    allrows = {**rows, **{f"{a} (re-test)": r for a, r in rows_re.items()}}
    res["means"] = {a: {k: float(np.nanmean(col(r, k))) for k in r[0]} for a, r in allrows.items()}
    res["band_counts"] = {a: {k: float(np.nansum(col(r, k))) for k in r[0] if k.startswith(("opp_", "took_"))}
                          for a, r in rows.items()}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))

    L = ["# V2-30d analysis (frozen script)", "",
         f"Reuse check: {'PASS' if reuse['pass'] else 'FAIL'} (MEAN repro brains identical: "
         f"{sum(x['identical'] for x in reuse['brains'])}/{len(reuse['brains'])}); re-test check: "
         f"{'PASS' if res['retest_check']['pass'] else 'FAIL'} ({res['retest_check']['brains']} brains, differing "
         f"{res['retest_check']['differing']})", ""]
    f2 = lambda d, n=2: f"{d['mean']:+.{n}f} [{d['lo']:+.{n}f}, {d['hi']:+.{n}f}]"
    for dl in DELAY:
        p, g = res["primary"][dl], res["primary"][dl]["guards"]
        L += [f"**D {DELAY[dl]}: {p['verdict']}**",
              f"- survival, WARY - MEAN: {f2(p['survival'], 3)}, p {p['survival']['p']:.5f} (seeds -/+ "
              f"{p['survival']['minus']}/{p['survival']['plus']}), Holm {'pass' if p['holm'] else 'no'}; WARY's final pi "
              f"{p['pi_final_mean']:.3f} (min {res['pi'][dl]['WARY']['final_min']:.3f}, max "
              f"{res['pi'][dl]['WARY']['final_max']:.3f})",
              f"- guards (one-sided 95%): 1 survival WARY - HAZ {g['1_survival_vs_HAZ']['mean']:+.3f} (lo "
              f"{g['1_survival_vs_HAZ']['lo1']:+.3f} vs -0.03); 2 poison WARY - HAZ {g['2_poison_vs_HAZ']['mean']:+.2f} (hi "
              f"{g['2_poison_vs_HAZ']['hi1']:+.2f}; 10% of HAZ's {p['HAZ_mean']['poison']:.2f} = "
              f"{0.1 * p['HAZ_mean']['poison']:.2f}); 3 all meals WARY - HAZ {g['3_meals_vs_HAZ']['mean']:+.2f} (lo "
              f"{g['3_meals_vs_HAZ']['lo1']:+.2f} vs {-0.2 * p['HAZ_mean']['meals']:+.2f}); 4 safe taken/offered WARY - "
              f"SURE {g['4_safe_taken_vs_SURE']['mean']:+.3f} (lo {g['4_safe_taken_vs_SURE']['lo1']:+.3f}); 5 survival "
              f"WARY - FLAT {g['5_survival_vs_FLAT']['mean']:+.3f} (lo {g['5_survival_vs_FLAT']['lo1']:+.3f})",
              f"- guards passed: {', '.join(k for k, v in p['guards_ok'].items() if v) or 'none'}; failed: "
              f"{', '.join(k for k, v in p['guards_ok'].items() if not v) or 'none'}"]
        s = res["secondary"][dl]
        for name in ("WARY-MEAN", "WARY-FLAT", "FIXED-WARY"):
            L.append(f"- {name}: " + "; ".join(f"{k} {f2(v, 3)}" for k, v in s[name].items() if v.get("n")))
        for name in ("WARY-MEAN_new", "WARY-HAZ_new"):
            if name in s:
                L.append(f"- {name.replace('_new', '')} (re-test, new measures): "
                         + "; ".join(f"{k} {f2(v, 2)}" for k, v in s[name].items() if v.get("n")))
        L.append("")
    L += ["| arm | poison/1000 | safe/1000 | ordinary/1000 | meals/1000 | survival | poison taken | safe taken | "
          "ordinary taken | reflex share of bites | home |", "|---" * 11 + "|"]
    for a, m in res["means"].items():
        L.append(f"| {a} | {m['poison']:.2f} | {m['safe']:.2f} | {m['ordinary']:.2f} | {m['meals']:.2f} | "
                 f"{m['survival']:.3f} | {m['poison_taken']:.3f} | {m['safe_taken']:.3f} | "
                 f"{m.get('ordinary_taken', float('nan')):.3f} | {m['reflex_share_bites']:.3f} | {m['home']:.3f} |")
    L += ["", "Deaths and the first meals (sums over each brain's 50 lives, then means over brains; per-life means for "
          "the rest)", "",
          "| arm | deaths | by poison | by starvation | before a meal | median death step | first meal t | E at first "
          "meal | early p / s / o | poison before 1st sickness | repeat s / p | first bite s / p | never s / p |",
          "|---" * 14 + "|"]
    for a, m in res["means"].items():
        if "deaths" not in m:
            continue
        L.append(f"| {a} | {m['deaths']:.2f} | {m['deaths_poison']:.2f} | {m['deaths_starve']:.2f} | "
                 f"{m['deaths_before_meal']:.2f} | {m['death_step_median']:.0f} | {m['first_meal_t']:.0f} | "
                 f"{m['first_meal_E']:.1f} | {m['early_p']:.2f} / {m['early_s']:.2f} / {m['early_o']:.2f} | "
                 f"{m['poison_before_sick']:.2f} | {m['repeat_s']:.2f} / {m['repeat_p']:.2f} | "
                 f"{m['first_bite_s']:.0f} / {m['first_bite_p']:.0f} | {m['never_s']:.1f} / {m['never_p']:.1f} |")
    L += ["", "pi over training (WARY, mean over brains, at each curve point)", ""]
    for dl in DELAY:
        pw = res["pi"][dl]["WARY"]
        L.append(f"- D {DELAY[dl]}: " + ", ".join(f"{s // 1000}k {v:.3f}" for s, v in zip(pw["steps"], pw["curve_mean"])))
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
