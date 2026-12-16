"""V2-29 analysis (questions.md, V229-frozen; committed before any data).  python analyse_v229.py [DIR]

Per brain (its 50 test lives on lands 910001-050): the poison share of new-food bites = all poison bites / all new-food
bites (undefined if none); poison, safe and all meals per 1,000 steps, survival, sicknesses per 1,000 = the means over
its lives (V2-28's way); the table's hurt at the end of lives (mean); V2-29's measures pooled over its lives.
PRIMARY at each delay (S = 14, L = 42): FELT - MEM in the poison share, paired by seed (a pair with an undefined share
left out and counted); one-sided p by the exact paired sign-flip test (all 2^n sign assignments; p = the share with a
mean difference at or below the observed); 95% interval by percentile bootstrap (10,000, default_rng(0)). Holm over
the two delays (smaller p <= 0.025, larger <= 0.05). A YES at a delay also needs: (1) poison bites per 1,000, FELT - MEM,
bootstrap 95% upper end below 0; (2) safe bites per 1,000, FELT - MEM, lower end above -20% of MEM's mean; (3) survival,
FELT - MEM, lower end above -0.03.
SECONDARIES: FELT - BLIND, FELT - WRONG, FAR - MEM (poison share; the same p and guards reported); every arm's means;
the table's hurt at the moments of choice; learning curves (the poison share per 100,000 training steps; an arm whose
mean slope over the last three windows has a 95% upper end below 0 is "unconverged"); bites with felt energy below 150,
steps with felt energy below 0, mean open liability, mean liability per bite by food; choices given an opportunity;
home survival against V2-27's HURT brains (same seeds; lower end above -0.03); V2-27's immediate harm (HURT vs NOHARM
poison bites per 1,000) as the reference effect; self-testing pass-up rates.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
V227 = Path(__file__).parent.parent / "V227" / "output" / "test"
KINDS = ("MEM", "FELT", "BLIND", "WRONG", "FAR")
DELAYS = ("S", "L")
SEEDS = range(1, 17)
B = 10_000


def load(arm, s):
    return json.loads((OUT / "test" / f"{arm}_{s}.json").read_text())


def brain(d):
    lv = d["lives"]
    tot = lambda k: float(sum(x[k] for x in lv))
    bp, bs = tot("bites_p"), tot("bites_s")
    m = lambda k: float(np.mean([x[k] for x in lv]))
    rate = lambda a, b: tot(a) / tot(b) if tot(b) > 0 else float("nan")
    return {"share": bp / (bp + bs) if bp + bs > 0 else float("nan"),
            "poison": m("poison_per_1000"), "safe": m("safe_per_1000"), "meals": m("meals_per_1000"),
            "survival": m("survived"), "sick": m("sick_per_1000"), "hurt_poison_end": m("hurt_poison"),
            "hurt_safe_end": m("hurt_safe"), "home": float(d["home_survival"]),
            "hurt_poison_at_bites": rate("hurt_p_at_bites", "n_new_bites"),
            "hurt_safe_at_bites": rate("hurt_s_at_bites", "n_new_bites"),
            "liab_poison_bite": rate("liab_poison", "n_poison"), "liab_safe_bite": rate("liab_safe", "n_safe"),
            "liab_ord_bite": rate("liab_ord", "n_ord"), "bites_felt_below_150": rate("bites_low", "bites_all"),
            "steps_felt_below_0": rate("neg_steps", "steps"), "open_liability": rate("liab_step_sum", "steps"),
            "take_poison_given_opp": rate("took_p", "opp_p"), "take_safe_given_opp": rate("took_s", "opp_s"),
            "passup_after_sick": rate("passup", "passup_opp"),
            "passup_both_safe": d["safe_passup"] / d["safe_passup_opp"] if d["safe_passup_opp"] else float("nan")}


def per(arm):
    return [brain(load(arm, s)) for s in SEEDS]


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def signflip_p(d):
    """Exact paired sign-flip: share of all 2^n sign assignments whose mean is at or below the observed mean."""
    n = len(d)
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=n)))
    means = (signs * d).mean(1)
    return float((means <= d.mean() + 1e-15).mean())


def boot(d):
    m = d[np.random.default_rng(0).integers(0, len(d), (B, len(d)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(lo), float(hi)


def compare(a, b, key, test=False):
    x, y = col(a, key), col(b, key)
    ok = ~(np.isnan(x) | np.isnan(y))
    d = x[ok] - y[ok]
    lo, hi = boot(d)
    out = {"mean": float(d.mean()), "lo": lo, "hi": hi, "n": int(ok.sum()), "left_out": int((~ok).sum()),
           "minus": int((d < 0).sum()), "plus": int((d > 0).sum())}
    if test:
        out["p"] = signflip_p(d)
    return out


def guards(arm_rows, mem_rows):
    g1 = compare(arm_rows, mem_rows, "poison")
    g2 = compare(arm_rows, mem_rows, "safe")
    g3 = compare(arm_rows, mem_rows, "survival")
    margin = -0.20 * float(np.nanmean(col(mem_rows, "safe")))
    return {"poison_per_1000": g1, "safe_per_1000": {**g2, "margin": margin}, "survival": g3,
            "ok": bool(g1["hi"] < 0 and g2["lo"] > margin and g3["lo"] > -0.03)}


def curve(arm):
    """Per seed, the poison share of training bites in each 100,000-step window (from the training logs)."""
    out = []
    for s in SEEDS:
        log = json.loads((OUT / "adult" / f"trainlog_{arm}_{s}.json").read_text())["log"]
        prev, sh = {"bites_p": 0, "bites_s": 0}, []
        for row in log:
            p, q = row["bites_p"] - prev["bites_p"], row["bites_s"] - prev["bites_s"]
            sh.append(p / (p + q) if p + q else float("nan"))
            prev = row
        out.append(sh)
    return out


def converged(arm):
    sh = curve(arm)
    slopes = np.array([(x[-1] - x[-3]) / 2 for x in sh if len(x) >= 3 and not np.isnan([x[-1], x[-3]]).any()])
    lo, hi = boot(slopes)
    k = min(len(x) for x in sh)
    return {"windows_mean": [float(np.nanmean([x[i] for x in sh])) for i in range(k)], "slope_mean": float(slopes.mean()),
            "slope_lo": lo, "slope_hi": hi, "unconverged": bool(hi < 0)}


def v227():
    out = {}
    for arm in ("HURT", "NOHARM"):
        f = [json.loads((V227 / f"{arm}_{s}.json").read_text()) for s in SEEDS]
        out[arm] = {"home": [float(x["home_survival"]) for x in f],
                    "bites_per_1000": [float(np.mean([v["bites_per_1000"] for v in x["lives"]])) for x in f]}
    return out


def main():
    rows = {f"{k}-{d}": per(f"{k}-{d}") for k in KINDS for d in DELAYS}
    ref = v227()
    prim, holm_p = {}, {}
    for d in DELAYS:
        f, m = rows[f"FELT-{d}"], rows[f"MEM-{d}"]
        prim[d] = {"share": compare(f, m, "share", test=True), "guards": guards(f, m)}
        holm_p[d] = prim[d]["share"]["p"]
    order = sorted(DELAYS, key=lambda d: holm_p[d])
    holm = {order[0]: holm_p[order[0]] <= 0.025, order[1]: holm_p[order[0]] <= 0.025 and holm_p[order[1]] <= 0.05}
    for d in DELAYS:
        prim[d]["holm"] = holm[d]
        prim[d]["verdict"] = "YES" if holm[d] and prim[d]["guards"]["ok"] else "NO"
    sec = {}
    for d in DELAYS:
        f = rows[f"FELT-{d}"]
        sec[d] = {"FELT-BLIND": compare(f, rows[f"BLIND-{d}"], "share", test=True),
                  "FELT-WRONG": compare(f, rows[f"WRONG-{d}"], "share", test=True),
                  "FAR-MEM": compare(rows[f"FAR-{d}"], rows[f"MEM-{d}"], "share", test=True),
                  "guards_vs_MEM": {k: guards(rows[f"{k}-{d}"], rows[f"MEM-{d}"]) for k in ("BLIND", "WRONG", "FAR")}}
    hurt_home = np.array(ref["HURT"]["home"])
    home = {a: {**dict(zip(("lo", "hi"), boot(col(r, "home") - hurt_home))),
                "mean": float((col(r, "home") - hurt_home).mean())} for a, r in rows.items()}
    means = {a: {k: float(np.nanmean(col(r, k))) for k in r[0]} for a, r in rows.items()}
    curves = {a: converged(a) for a in rows}
    ceiling = {"HURT_bites_per_1000": float(np.mean(ref["HURT"]["bites_per_1000"])),
               "NOHARM_bites_per_1000": float(np.mean(ref["NOHARM"]["bites_per_1000"]))}
    res = {"primary": prim, "secondary": sec, "home_vs_V227_HURT": home, "means": means, "curves": curves,
           "V227_immediate_harm": ceiling}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-29 analysis (frozen script)", ""]
    for d, D in (("S", 14), ("L", 42)):
        p, g = prim[d], prim[d]["guards"]
        s = p["share"]
        L += [f"**D {D}: {p['verdict']}**  poison share FELT - MEM {s['mean']:+.4f} [{s['lo']:+.4f}, {s['hi']:+.4f}], "
              f"p {s['p']:.4f} (sign-flip, n {s['n']}, left out {s['left_out']}, seeds -/+ {s['minus']}/{s['plus']}), "
              f"Holm {'pass' if p['holm'] else 'no'}; guards: poison/1000 {g['poison_per_1000']['mean']:+.3f} "
              f"[{g['poison_per_1000']['lo']:+.3f}, {g['poison_per_1000']['hi']:+.3f}], safe/1000 "
              f"{g['safe_per_1000']['mean']:+.3f} [{g['safe_per_1000']['lo']:+.3f}, {g['safe_per_1000']['hi']:+.3f}] "
              f"(margin {g['safe_per_1000']['margin']:+.3f}), survival {g['survival']['mean']:+.3f} "
              f"[{g['survival']['lo']:+.3f}, {g['survival']['hi']:+.3f}] -> {'ok' if g['ok'] else 'FAIL'}", ""]
    L += ["## Secondaries (poison share differences)", ""]
    for d in DELAYS:
        for k in ("FELT-BLIND", "FELT-WRONG", "FAR-MEM"):
            s = sec[d][k]
            L.append(f"- {k}-{d}: {s['mean']:+.4f} [{s['lo']:+.4f}, {s['hi']:+.4f}], p {s['p']:.4f}")
    L += ["", "| arm | share | poison/1000 | safe/1000 | survival | sick/1000 | hurt P at bites | hurt S at bites | "
          "liab P | liab S | felt<150 bites | felt<0 steps | home - V2-27 HURT | unconverged |",
          "|---" * 15 + "|"]
    for a, m in means.items():
        h = home[a]
        L.append(f"| {a} | {m['share']:.3f} | {m['poison']:.2f} | {m['safe']:.2f} | {m['survival']:.3f} | "
                 f"{m['sick']:.2f} | {m['hurt_poison_at_bites']:.3f} | {m['hurt_safe_at_bites']:.3f} | "
                 f"{m['liab_poison_bite']:.2f} | {m['liab_safe_bite']:.2f} | {m['bites_felt_below_150']:.3f} | "
                 f"{m['steps_felt_below_0']:.4f} | {h['mean']:+.3f} [{h['lo']:+.3f}, {h['hi']:+.3f}] | "
                 f"{curves[a]['unconverged']} |")
    L += ["", f"V2-27 immediate harm (reference): poison bites per 1,000 HURT {ceiling['HURT_bites_per_1000']:.2f} vs "
          f"NOHARM {ceiling['NOHARM_bites_per_1000']:.2f}"]
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
