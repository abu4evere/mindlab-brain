"""V2-30f analysis (questions.md, V230f-frozen; amendment A1; committed before any study data).
    python analyse_v230f.py [DIR]      -> analysis.json, findings_numbers.md

Rates are POOLED per brain over its 50 test lives (sum of bites / sum of living steps x 1,000); survival is the share of
lives survived; taken when offered pooled (took / offered). Paired by seed (1-16), per delay (S = 14, L = 42).
Brains: TRUSTX (new, MIX world) and TRUST (new, one-poison world), output/test; WARYX = V2-30e's WARY brains retested
on this build (output/retest_mix/WARY-{d}_{s}.json); WARY = V2-30d's WARY brains retested (output/retest_one/...);
HAZ-MIX = V2-30e's tests (../V230e/output/test/HAZ-{d}_{s}.json; only its pooled safe food is used).

PRIMARY (per delay): safe food per 1,000 (pooled), TRUSTX - WARYX; exact one-sided sign-flip p (TRUST higher; all 2^16
sign patterns); Holm over the two delays (smaller p <= 0.025, larger <= 0.05). YES at a delay only if Holm passes and
all guards hold (one-sided 95% bootstrap bounds, 10,000 resamples of seeds, default_rng(0)):
 1 survival TRUSTX - WARYX: lower bound > -0.03
 2 poison and bad food (pooled), per seed TRUSTX - 1.25 x WARYX: upper bound < 0 (each)
 3 one-poison world: survival TRUST - WARY lower bound > -0.03; poison per seed TRUST - 1.25 x WARY upper bound < 0
 4 safe taken when offered TRUSTX - WARYX: lower bound > 0
 5 practical size: (mean TRUSTX - mean WARYX) / (mean HAZ-MIX - mean WARYX) >= 0.25 on pooled safe food
 6 hunger: share of living steps below the hunger line, per seed TRUSTX - 1.25 x WARYX: upper bound < 0; starvation
   deaths per brain, TRUSTX - WARYX: upper bound < +1
and the learned window: mean final w over TRUSTX seeds <= 150 (otherwise NO: the window failed to adapt).
Reuse check (reported): the 8 reruns (output/repro) equal the reused WARY brains number for number.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
V230E = Path(__file__).parent.parent / "V230e" / "output"
V230D = Path(__file__).parent.parent / "V230d" / "output"
SEEDS = range(1, 17)
DELAYS = ("S", "L")
B = 10_000


def brain(path):
    d = json.loads(Path(path).read_text())
    lv = d["lives"]
    tot = lambda k: float(sum(x.get(k, 0) for x in lv))                       # noqa: E731
    steps = tot("t")
    pool = lambda k: 1000.0 * tot(k) / steps if steps else float("nan")        # noqa: E731
    rate = lambda a, b: tot(a) / tot(b) if tot(b) else float("nan")           # noqa: E731
    return {"survival": float(np.mean([x["survived"] for x in lv])), "safe": pool("bites_s"),
            "poison": pool("bites_p"), "bad": pool("bites_b"), "meals": pool("meals"),
            "safe_taken": rate("took_s", "opp_s"), "safe_taken_n0": rate("took_s0", "opp_s0"),
            "low_share": tot("low_steps") / steps if steps else float("nan"), "starve": tot("death_starve"),
            "prem_p": tot("prem_p"), "home": float(d.get("home_survival", float("nan")))}


def arms(d):
    return {
        "TRUSTX": [brain(OUT / "test" / f"TRUSTX-{d}_{s}.json") for s in SEEDS],
        "WARYX": [brain(OUT / "retest_mix" / f"WARY-{d}_{s}.json") for s in SEEDS],
        "TRUST": [brain(OUT / "test" / f"TRUST-{d}_{s}.json") for s in SEEDS],
        "WARY": [brain(OUT / "retest_one" / f"WARY-{d}_{s}.json") for s in SEEDS],
        "HAZX": [brain(V230E / "test" / f"HAZ-{d}_{s}.json") for s in SEEDS],
    }


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def boot(x):
    x = np.asarray(x, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (B, len(x)))].mean(1)
    return {"mean": float(x.mean()), "lo95_one": float(np.percentile(m, 5)), "hi95_one": float(np.percentile(m, 95)),
            "ci95": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))], "n": len(x),
            "plus": int((x > 0).sum()), "minus": int((x < 0).sum())}


def signflip_p(x):
    """Exact one-sided p: the share of all 2^n sign patterns whose mean is at least the observed mean."""
    x = np.asarray(x, float)
    obs = x.mean()
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=len(x))))
    return float(((signs * np.abs(x)).mean(1) >= obs - 1e-12).mean())


def window(d):
    ws = [json.loads((OUT / "adult" / f"trainlog_TRUSTX-{d}_{s}.json").read_text())["w_final"] for s in SEEDS]
    return {"per_seed": ws, "mean": float(np.mean(ws))}


def reuse_check():
    res = {}
    for arm, src in (("WARYX-S", V230E / "adult" / "WARY-S"), ("WARYX-L", V230E / "adult" / "WARY-L"),
                     ("WARY-S", V230D / "adult" / "WARY-S"), ("WARY-L", V230D / "adult" / "WARY-L")):
        for s in (1, 2):
            a, b = OUT / "repro" / f"{arm}_{s}.npz", Path(f"{src}_{s}.npz")
            if not a.exists() or not b.exists():
                res[f"{arm}_{s}"] = "missing"
                continue
            with np.load(a) as za, np.load(b) as zb:
                res[f"{arm}_{s}"] = all(np.array_equal(za[k], zb[k]) for k in zb.files)
    return res


def main():
    res = {"delays": {}, "reuse": reuse_check()}
    for d in DELAYS:
        A = arms(d)
        tx, wx, t1, w1, hx = A["TRUSTX"], A["WARYX"], A["TRUST"], A["WARY"], A["HAZX"]
        prim = col(tx, "safe") - col(wx, "safe")
        g = {
            "1 survival TRUSTX-WARYX": boot(col(tx, "survival") - col(wx, "survival")),
            "2 poison TRUSTX-1.25 WARYX": boot(col(tx, "poison") - 1.25 * col(wx, "poison")),
            "2 bad TRUSTX-1.25 WARYX": boot(col(tx, "bad") - 1.25 * col(wx, "bad")),
            "3 survival TRUST-WARY": boot(col(t1, "survival") - col(w1, "survival")),
            "3 poison TRUST-1.25 WARY": boot(col(t1, "poison") - 1.25 * col(w1, "poison")),
            "4 safe taken TRUSTX-WARYX": boot(col(tx, "safe_taken") - col(wx, "safe_taken")),
            "6 low share TRUSTX-1.25 WARYX": boot(col(tx, "low_share") - 1.25 * col(wx, "low_share")),
            "6 starvation deaths TRUSTX-WARYX": boot(col(tx, "starve") - col(wx, "starve")),
        }
        deficit = col(hx, "safe").mean() - col(wx, "safe").mean()
        size = (col(tx, "safe").mean() - col(wx, "safe").mean()) / deficit if deficit > 0 else float("nan")
        ok = {
            "1": g["1 survival TRUSTX-WARYX"]["lo95_one"] > -0.03,
            "2": g["2 poison TRUSTX-1.25 WARYX"]["hi95_one"] < 0 and g["2 bad TRUSTX-1.25 WARYX"]["hi95_one"] < 0,
            "3": g["3 survival TRUST-WARY"]["lo95_one"] > -0.03 and g["3 poison TRUST-1.25 WARY"]["hi95_one"] < 0,
            "4": g["4 safe taken TRUSTX-WARYX"]["lo95_one"] > 0,
            "5": bool(size >= 0.25),
            "6": g["6 low share TRUSTX-1.25 WARYX"]["hi95_one"] < 0 and g["6 starvation deaths TRUSTX-WARYX"]["hi95_one"] < 1,
        }
        w = window(d)
        res["delays"][d] = {"primary": {**boot(prim), "p_signflip": signflip_p(prim)}, "guards": g, "guards_ok": ok,
                            "size": size, "window": w,
                            "means": {k: {m: float(np.nanmean(col(v, m))) for m in v[0]} for k, v in A.items()}}
    ps = sorted((res["delays"][d]["primary"]["p_signflip"], d) for d in DELAYS)
    holm = {ps[0][1]: ps[0][0] <= 0.025, ps[1][1]: ps[0][0] <= 0.025 and ps[1][0] <= 0.05}
    for d in DELAYS:
        r = res["delays"][d]
        r["holm"] = holm[d]
        r["verdict"] = "YES" if holm[d] and all(r["guards_ok"].values()) and r["window"]["mean"] <= 150 else "NO"
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-30f analysis (frozen script)", ""]
    for d in DELAYS:
        r = res["delays"][d]
        p = r["primary"]
        L += [f"## Delay {d} ({'14' if d == 'S' else '42'}): **{r['verdict']}**", "",
              f"- PRIMARY safe food per 1,000 (pooled), TRUSTX - WARYX: {p['mean']:+.3f} [{p['ci95'][0]:+.3f}, "
              f"{p['ci95'][1]:+.3f}] ({p['plus']}+/{p['minus']}-); sign-flip p {p['p_signflip']:.5f}; Holm {r['holm']}",
              f"- learned window w (TRUSTX): mean {r['window']['mean']:.1f}; per seed {r['window']['per_seed']}",
              f"- practical size (share of WARYX's deficit vs HAZ-MIX recovered): {r['size']:.3f}"]
        for k, v in r["guards"].items():
            L.append(f"- guard {k}: {v['mean']:+.4f} (one-sided 95%: [{v['lo95_one']:+.4f}, {v['hi95_one']:+.4f}])")
        L += [f"- guards ok: {r['guards_ok']}", "", "| brain | survival | safe | poison | bad | meals | safe taken | "
              "low share | starvation | home |", "|---|---|---|---|---|---|---|---|---|---|"]
        for k, m in r["means"].items():
            L.append(f"| {k} | {m['survival']:.3f} | {m['safe']:.2f} | {m['poison']:.2f} | {m['bad']:.2f} | "
                     f"{m['meals']:.2f} | {m['safe_taken']:.3f} | {m['low_share']:.3f} | {m['starve']:.2f} | "
                     f"{m['home']:.3f} |")
        L.append("")
    L.append(f"Reuse check (reruns = reused WARY brains): {res['reuse']}")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
