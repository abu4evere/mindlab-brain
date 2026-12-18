"""V2-30e analysis (questions.md, V230e-frozen; committed before any brain data).  python analyse_v230e.py [DIR]

Arms (S = poison delay 14, L = 42), all trained and tested in MIX: HAZ, MEAN, WARY, SURE (SURE a diagnostic). Per
brain over its 50 test lives: survival and per-1,000 rates as means over lives (V2-29's definition): poison, bad food,
safe, ordinary (meals - poison - safe - bad), harmless (safe + ordinary), all meals; taken / offered pooled per brain.
PRIMARY (per delay): survival, WARY - MEAN, paired by seed, exact one-sided sign-flip (WARY higher), 95% bootstrap
(10,000, default_rng(0)), Holm over the delays (0.025, then 0.05). YES only if Holm passes and, against HAZ (one-sided
95% bounds, per delay): 1 survival lower bound > -0.03; 2 poison upper bound < 0 and the cut >= 10% of HAZ's mean;
3 bad food upper bound < +10% of HAZ's mean; 4 all meals lower bound > -20% of HAZ's mean; 5 harmless food lower bound
> -20% of HAZ's mean. Otherwise NO. No NOT TESTABLE rule.
SECONDARIES: cross-blame matrix (the trainlogs' last record: cause poison / bad / both x blamed colour poison / safe /
ordinary / bad, weights and counts, summed over brains); each harmful food learned (bites before and after its first
harm, raw sums); time to trust (second bite - first bite, per colour, median over lives with two bites); causes of death
(poison, bad food, starvation) with raw counts; first bites; pi; safe and bad taken / offered; SURE on every measure;
WARY in MIX against V2-30d's WARY (descriptive); home survival.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
V230D = Path(__file__).parent.parent / "V230d" / "output"
KINDS = ("HAZ", "MEAN", "WARY", "SURE")
SEEDS = range(1, 17)
DELAY = {"S": 14, "L": 42}
B = 10_000
K4 = ("p", "s", "o", "b")


def load(arm, s, base=None):
    return json.loads(((base or OUT) / "test" / f"{arm}_{s}.json").read_text())


def trainlog(arm, s):
    return json.loads((OUT / "adult" / f"trainlog_{arm}_{s}.json").read_text())


def brain(d):
    lv = d["lives"]
    tot = lambda k: float(sum(x[k] for x in lv))
    m = lambda f: float(np.mean([f(x) for x in lv]))
    rate = lambda a, b: tot(a) / tot(b) if tot(b) > 0 else float("nan")
    per = lambda x, n: 1000.0 * n / max(1, x["t"])
    ordn = lambda x: x["meals"] - x["bites_p"] - x["bites_s"] - x.get("bites_b", 0)
    out = {"survival": m(lambda x: x["survived"]), "poison": m(lambda x: x["poison_per_1000"]),
           "bad": m(lambda x: per(x, x.get("bites_b", 0))), "safe": m(lambda x: x["safe_per_1000"]),
           "ordinary": m(lambda x: per(x, ordn(x))), "harmless": m(lambda x: per(x, x["bites_s"] + ordn(x))),
           "meals": m(lambda x: x["meals_per_1000"]), "poison_taken": rate("took_p", "opp_p"),
           "safe_taken": rate("took_s", "opp_s"), "home": float(d["home_survival"])}
    if "bites_b" in lv[0]:
        dead = [x for x in lv if x["dead"]]
        out.update({"bad_taken": rate("took_b", "opp_b"), "ordinary_taken": rate("took_o", "opp_o"),
                    "deaths": float(len(dead)), "deaths_poison": tot("death_by_poison"), "deaths_bad": tot("death_by_bad"),
                    "deaths_starve": tot("death_starve"),
                    "p_pre": tot("p_pre"), "p_post": tot("p_post"), "b_pre": tot("b_pre"), "b_post": tot("b_post")})
        for k in K4:
            gaps = [x[f"t2_{k}"] - x[f"t1_{k}"] for x in lv if x[f"t2_{k}"] >= 0]
            out[f"trust_{k}"] = float(np.median(gaps)) if gaps else float("nan")
            firsts = [x[f"t1_{k}"] for x in lv if x[f"t1_{k}"] >= 0]
            out[f"first_{k}"] = float(np.median(firsts)) if firsts else float("nan")
    return out


def col(rows, k):
    return np.array([r.get(k, float("nan")) for r in rows], float)


def signflip_p(d):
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


def xblame(arm):
    w, n = np.zeros((3, 4)), np.zeros((3, 4))
    for s in SEEDS:
        x = trainlog(arm, s)["log"][-1]["xblame"]
        w += np.array(x["blame_w"])
        n += np.array(x["blame_n"])
    return {"weights": w.round(2).tolist(), "counts": n.tolist(),
            "rows": ["poison sickness", "bad-food sickness", "both"], "cols": ["poison", "safe", "ordinary", "bad"]}


def main():
    rows = {f"{k}-{d}": [brain(load(f"{k}-{d}", s)) for s in SEEDS] for k in KINDS for d in DELAY}
    res = {"primary": {}, "secondary": {}, "pi": {}}
    pvals = {}
    for dl in DELAY:
        hz, mn, wy, su = (rows[f"{k}-{dl}"] for k in KINDS)
        pr = diff(wy, mn, "survival", test=True, higher=True)
        hm = {k: float(np.nanmean(col(hz, k))) for k in ("poison", "bad", "meals", "harmless")}
        g = {"1_survival": diff(wy, hz, "survival"), "2_poison": diff(wy, hz, "poison"), "3_bad": diff(wy, hz, "bad"),
             "4_meals": diff(wy, hz, "meals"), "5_harmless": diff(wy, hz, "harmless")}
        ok = {"1_survival": g["1_survival"]["lo1"] > -0.03,
              "2_poison": g["2_poison"]["hi1"] < 0 and -g["2_poison"]["mean"] >= 0.10 * hm["poison"],
              "3_bad": g["3_bad"]["hi1"] < 0.10 * hm["bad"],
              "4_meals": g["4_meals"]["lo1"] > -0.20 * hm["meals"],
              "5_harmless": g["5_harmless"]["lo1"] > -0.20 * hm["harmless"]}
        fin = [trainlog(f"WARY-{dl}", s)["pi_final"] for s in SEEDS]
        res["pi"][dl] = {"final_mean": float(np.mean(fin)), "min": float(np.min(fin)), "max": float(np.max(fin)),
                         "curve": np.mean([[r["pi"] for r in trainlog(f"WARY-{dl}", s)["log"]] for s in SEEDS], 0)
                         .round(4).tolist()}
        res["primary"][dl] = {"survival": pr, "HAZ_mean": hm, "guards": g, "guards_ok": {k: bool(v) for k, v in ok.items()}}
        pvals[dl] = pr["p"]
        keys = ("survival", "poison", "bad", "safe", "ordinary", "harmless", "meals", "safe_taken", "bad_taken",
                "deaths", "deaths_poison", "deaths_bad", "deaths_starve")
        res["secondary"][dl] = {"WARY-MEAN": {k: diff(wy, mn, k) for k in keys},
                                "WARY-HAZ": {k: diff(wy, hz, k) for k in keys},
                                "SURE-WARY": {k: diff(su, wy, k) for k in keys},
                                "xblame": {k: xblame(f"{k}-{dl}") for k in ("MEAN", "WARY", "SURE")}}
        d30 = [brain(load(f"WARY-{dl}", s, V230D)) for s in SEEDS]
        res["secondary"][dl]["WARY_MIX_vs_V230d_WARY"] = {k: diff(wy, d30, k) for k in ("survival", "poison", "safe",
                                                                                         "meals")}
    order = sorted(DELAY, key=lambda d: pvals[d])
    holm = {order[0]: pvals[order[0]] <= 0.025, order[1]: pvals[order[0]] <= 0.025 and pvals[order[1]] <= 0.05}
    for dl in DELAY:
        p = res["primary"][dl]
        p["holm"] = bool(holm[dl])
        p["verdict"] = "YES" if holm[dl] and all(p["guards_ok"].values()) else "NO"
    res["means"] = {a: {k: float(np.nanmean(col(r, k))) for k in r[0]} for a, r in rows.items()}
    res["sums"] = {a: {k: float(np.nansum(col(r, k))) for k in ("deaths", "deaths_poison", "deaths_bad", "deaths_starve",
                                                                 "p_pre", "p_post", "b_pre", "b_post")}
                   for a, r in rows.items()}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))

    f2 = lambda d, n=2: f"{d['mean']:+.{n}f} [{d['lo']:+.{n}f}, {d['hi']:+.{n}f}]"
    L = ["# V2-30e analysis (frozen script)", ""]
    for dl in DELAY:
        p, g, hm = res["primary"][dl], res["primary"][dl]["guards"], res["primary"][dl]["HAZ_mean"]
        L += [f"**D {DELAY[dl]}: {p['verdict']}**",
              f"- survival, WARY - MEAN: {f2(p['survival'], 3)}, p {p['survival']['p']:.5f} (seeds -/+ "
              f"{p['survival']['minus']}/{p['survival']['plus']}), Holm {'pass' if p['holm'] else 'no'}; WARY's final pi "
              f"{res['pi'][dl]['final_mean']:.3f} ({res['pi'][dl]['min']:.3f}-{res['pi'][dl]['max']:.3f})",
              f"- guards vs HAZ (one-sided 95%): 1 survival {g['1_survival']['mean']:+.3f} (lo {g['1_survival']['lo1']:+.3f} "
              f"vs -0.03); 2 poison {g['2_poison']['mean']:+.2f} (hi {g['2_poison']['hi1']:+.2f}; 10% of {hm['poison']:.2f}); "
              f"3 bad {g['3_bad']['mean']:+.2f} (hi {g['3_bad']['hi1']:+.2f} vs +{0.1 * hm['bad']:.2f}); 4 meals "
              f"{g['4_meals']['mean']:+.2f} (lo {g['4_meals']['lo1']:+.2f} vs {-0.2 * hm['meals']:+.2f}); 5 harmless "
              f"{g['5_harmless']['mean']:+.2f} (lo {g['5_harmless']['lo1']:+.2f} vs {-0.2 * hm['harmless']:+.2f})",
              f"- guards passed: {', '.join(k for k, v in p['guards_ok'].items() if v) or 'none'}; failed: "
              f"{', '.join(k for k, v in p['guards_ok'].items() if not v) or 'none'}"]
        s = res["secondary"][dl]
        for name in ("WARY-MEAN", "WARY-HAZ", "SURE-WARY", "WARY_MIX_vs_V230d_WARY"):
            L.append(f"- {name}: " + "; ".join(f"{k} {f2(v, 3)}" for k, v in s[name].items() if v.get("n")))
        for a, x in s["xblame"].items():
            L.append(f"- cross-blame {a}-{dl} (rows: poison / bad / both sickness; cols: poison, safe, ordinary, bad; "
                     f"weights): {x['weights']}; counts {x['counts']}")
        L.append(f"- pi curve (WARY): {res['pi'][dl]['curve']}")
        L.append("")
    L += ["| arm | survival | poison | bad | safe | ordinary | harmless | meals | safe taken | bad taken | home |",
          "|---" * 11 + "|"]
    for a, m in res["means"].items():
        L.append(f"| {a} | {m['survival']:.3f} | {m['poison']:.2f} | {m['bad']:.2f} | {m['safe']:.2f} | "
                 f"{m['ordinary']:.2f} | {m['harmless']:.2f} | {m['meals']:.2f} | {m['safe_taken']:.3f} | "
                 f"{m['bad_taken']:.3f} | {m['home']:.3f} |")
    L += ["", "| arm | deaths (800 lives) | by poison | by bad food | starvation | poison bites before / after its first "
          "harm | bad bites before / after | median first bite p / s / o / b | median time to trust p / s / o / b |",
          "|---" * 9 + "|"]
    for a, m in res["means"].items():
        sm = res["sums"][a]
        L.append(f"| {a} | {sm['deaths']:.0f} | {sm['deaths_poison']:.0f} | {sm['deaths_bad']:.0f} | "
                 f"{sm['deaths_starve']:.0f} | {sm['p_pre']:.0f} / {sm['p_post']:.0f} | {sm['b_pre']:.0f} / "
                 f"{sm['b_post']:.0f} | " + " / ".join(f"{m[f'first_{k}']:.0f}" for k in K4) + " | "
                 + " / ".join(f"{m[f'trust_{k}']:.0f}" for k in K4) + " |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
