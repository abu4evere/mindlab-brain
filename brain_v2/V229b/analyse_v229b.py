"""V2-29b analysis (questions.md, V229b-frozen; committed before any brain data).  python analyse_v229b.py [DIR]

Arms (S = delay 14, L = 42): MEM, FELT (V2-29's brains, re-tested on this build), HAZ, HAZF. Per brain over its 50 test
lives (lands 910001-050): poison share of new-food bites (pooled); poison, safe and ordinary meals per 1,000 and
survival (means over lives; ordinary = meals - poison - safe bites); the separation at new-food bites (poison's hurt -
the larger of safe's and ordinary's, pooled over bites); felt measures as V2-29.
REUSE CHECK: V2-29's MEM and FELT adult phases rerun for seeds 1-2 at both delays (output/repro) must equal V2-29's
brains bit for bit, and every re-tested life's fields shared with V2-29's test files must be identical.
MANIPULATION CHECK (per delay): separation HAZ - MEM, paired by seed, bootstrap 95% lower end above 0; otherwise the
primary at that delay reads "not testable: the knowing did not sharpen".
PRIMARY (per delay): HAZF - HAZ in the poison share, exact paired sign-flip one-sided p, bootstrap interval (10,000,
default_rng(0)); Holm over the two delays (0.025, then 0.05). A YES also needs: poison per 1,000 HAZF - HAZ upper end
below 0; safe per 1,000 lower end above -20% of HAZ's mean; ordinary meals per 1,000 lower end above -20% of HAZ's mean;
survival lower end above -0.03.
SECONDARIES: the interaction (HAZF - HAZ) - (FELT - MEM) in share and survival; HAZF - MEM; HAZ - MEM (share); the gap
HAZ finds for the poison against the true delay; felt cost per bite by food; learning curves; home survival vs V2-27.
"""
from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent
OUT = HERE / "output"
V229 = Path(__file__).parent.parent / "V229" / "output"
V227 = Path(__file__).parent.parent / "V227" / "output" / "test"
KINDS = ("MEM", "FELT", "HAZ", "HAZF")
SEEDS = range(1, 17)
DELAY = {"S": 14, "L": 42}
B = 10_000


def load(arm, s):
    return json.loads((OUT / "test" / f"{arm}_{s}.json").read_text())


def brain(d):
    lv = d["lives"]
    tot = lambda k: float(sum(x[k] for x in lv))
    m = lambda f: float(np.mean([f(x) for x in lv]))
    bp, bs = tot("bites_p"), tot("bites_s")
    rate = lambda a, b: tot(a) / tot(b) if tot(b) > 0 else float("nan")
    gaps = [x["haz_gap_poison"] for x in lv if "haz_gap_poison" in x and x["sick"] > 0]
    return {"share": bp / (bp + bs) if bp + bs else float("nan"),
            "poison": m(lambda x: x["poison_per_1000"]), "safe": m(lambda x: x["safe_per_1000"]),
            "ordinary": m(lambda x: 1000.0 * (x["meals"] - x["bites_p"] - x["bites_s"]) / max(1, x["t"])),
            "survival": m(lambda x: x["survived"]), "separation": rate("sep_at_bites", "n_new_bites"),
            "liab_poison_bite": rate("liab_poison", "n_poison"), "liab_safe_bite": rate("liab_safe", "n_safe"),
            "liab_ord_bite": rate("liab_ord", "n_ord"), "bites_felt_below_150": rate("bites_low", "bites_all"),
            "steps_felt_below_0": rate("neg_steps", "steps"), "home": float(d["home_survival"]),
            "gap_found_median": float(np.median(gaps)) if gaps else float("nan"),
            "gap_equals_D": float(np.mean([g == d["D"] for g in gaps])) if gaps else float("nan")}


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def signflip_p(d):
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=len(d))))
    return float(((signs * d).mean(1) <= d.mean() + 1e-12).mean())


def boot(d):
    m = d[np.random.default_rng(0).integers(0, len(d), (B, len(d)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(lo), float(hi)


def diff(a, b, key, test=False):
    x, y = col(a, key), col(b, key)
    ok = ~(np.isnan(x) | np.isnan(y))
    d = x[ok] - y[ok]
    lo, hi = boot(d)
    out = {"mean": float(d.mean()), "lo": lo, "hi": hi, "n": int(ok.sum()), "minus": int((d < 0).sum()),
           "plus": int((d > 0).sum())}
    if test:
        out["p"] = signflip_p(d)
    return out


def interaction(r, dl, key):
    d = (col(r[f"HAZF-{dl}"], key) - col(r[f"HAZ-{dl}"], key)) - (col(r[f"FELT-{dl}"], key) - col(r[f"MEM-{dl}"], key))
    lo, hi = boot(d)
    return {"mean": float(d.mean()), "lo": lo, "hi": hi}


def reuse_check():
    out = {"brains": [], "tests_identical": True, "tests_compared": 0}
    for kind in ("MEM", "FELT"):
        for dl in ("S", "L"):
            arm = f"{kind}-{dl}"
            for s in (1, 2):
                a, b = np.load(OUT / "repro" / f"{arm}_{s}.npz"), np.load(V229 / "adult" / f"{arm}_{s}.npz")
                out["brains"].append({"arm": arm, "seed": s, "identical": all(np.array_equal(a[k], b[k]) for k in b.files)})
            for s in SEEDS:
                new, old = load(arm, s)["lives"], json.loads((V229 / "test" / f"{arm}_{s}.json").read_text())["lives"]
                for x, y in zip(new, old):
                    for k in y:
                        out["tests_compared"] += 1
                        if x[k] != y[k]:
                            out["tests_identical"] = False
    out["pass"] = all(x["identical"] for x in out["brains"]) and out["tests_identical"]
    return out


def converged(arm):
    sl = []
    for s in SEEDS:
        log = json.loads((OUT / "adult" / f"trainlog_{arm}_{s}.json").read_text())["log"]
        prev, sh = {"bites_p": 0, "bites_s": 0}, []
        for row in log:
            p, q = row["bites_p"] - prev["bites_p"], row["bites_s"] - prev["bites_s"]
            sh.append(p / (p + q) if p + q else float("nan"))
            prev = row
        if len(sh) >= 3 and not np.isnan([sh[-1], sh[-3]]).any():
            sl.append((sh[-1] - sh[-3]) / 2)
    lo, hi = boot(np.array(sl))
    return {"slope_mean": float(np.mean(sl)), "lo": lo, "hi": hi, "unconverged": bool(hi < 0)}


def main():
    rows = {f"{k}-{d}": [dict(brain(load(f"{k}-{d}", s)), D=DELAY[d]) for s in SEEDS]
            for k in KINDS for d in DELAY}
    reuse = reuse_check()
    hurt_home = np.array([float(json.loads((V227 / f"HURT_{s}.json").read_text())["home_survival"]) for s in SEEDS])
    res = {"reuse_check": reuse, "primary": {}, "secondary": {}}
    pvals = {}
    for dl in DELAY:
        hz, hf, mm = rows[f"HAZ-{dl}"], rows[f"HAZF-{dl}"], rows[f"MEM-{dl}"]
        man = diff(hz, mm, "separation")
        pr = diff(hf, hz, "share", test=True)
        g = {"poison": diff(hf, hz, "poison"), "safe": diff(hf, hz, "safe"), "ordinary": diff(hf, hz, "ordinary"),
             "survival": diff(hf, hz, "survival")}
        g["safe"]["margin"] = -0.20 * float(np.nanmean(col(hz, "safe")))
        g["ordinary"]["margin"] = -0.20 * float(np.nanmean(col(hz, "ordinary")))
        g_ok = (g["poison"]["hi"] < 0 and g["safe"]["lo"] > g["safe"]["margin"] and
                g["ordinary"]["lo"] > g["ordinary"]["margin"] and g["survival"]["lo"] > -0.03)
        res["primary"][dl] = {"manipulation": {**man, "pass": man["lo"] > 0}, "share": pr, "guards": g,
                              "guards_ok": bool(g_ok)}
        pvals[dl] = pr["p"]
        res["secondary"][dl] = {"interaction_share": interaction(rows, dl, "share"),
                                "interaction_survival": interaction(rows, dl, "survival"),
                                "HAZF-MEM_share": diff(hf, mm, "share", test=True),
                                "HAZ-MEM_share": diff(hz, mm, "share", test=True),
                                "FELT-MEM_share": diff(rows[f"FELT-{dl}"], mm, "share", test=True)}
    order = sorted(DELAY, key=lambda d: pvals[d])
    holm = {order[0]: pvals[order[0]] <= 0.025, order[1]: pvals[order[0]] <= 0.025 and pvals[order[1]] <= 0.05}
    for dl in DELAY:
        p = res["primary"][dl]
        p["holm"] = holm[dl]
        if not reuse["pass"]:
            p["verdict"] = "not testable: the reused arms did not reproduce"
        elif not p["manipulation"]["pass"]:
            p["verdict"] = "not testable: the knowing did not sharpen"
        else:
            p["verdict"] = "YES" if holm[dl] and p["guards_ok"] else "NO"
    res["means"] = {a: {k: float(np.nanmean(col(r, k))) for k in r[0]} for a, r in rows.items()}
    res["home_vs_V227_HURT"] = {a: dict(zip(("lo", "hi"), boot(col(r, "home") - hurt_home)),
                                        mean=float((col(r, "home") - hurt_home).mean())) for a, r in rows.items()}
    res["curves"] = {a: converged(a) for a in rows if not a.startswith(("MEM", "FELT"))}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-29b analysis (frozen script)", "",
         f"Reuse check: {'PASS' if reuse['pass'] else 'FAIL'} (repro brains identical: "
         f"{sum(x['identical'] for x in reuse['brains'])}/{len(reuse['brains'])}; re-tested fields identical: "
         f"{reuse['tests_identical']} over {reuse['tests_compared']})", ""]
    for dl in DELAY:
        p, s = res["primary"][dl], res["primary"][dl]["share"]
        mm, g = p["manipulation"], p["guards"]
        L += [f"**D {DELAY[dl]}: {p['verdict']}**",
              f"- knowing (separation HAZ - MEM): {mm['mean']:+.3f} [{mm['lo']:+.3f}, {mm['hi']:+.3f}] -> "
              f"{'pass' if mm['pass'] else 'FAIL'}",
              f"- poison share HAZF - HAZ: {s['mean']:+.4f} [{s['lo']:+.4f}, {s['hi']:+.4f}], p {s['p']:.4f} "
              f"(seeds -/+ {s['minus']}/{s['plus']}), Holm {'pass' if p['holm'] else 'no'}",
              f"- guards: poison/1000 {g['poison']['mean']:+.2f} [{g['poison']['lo']:+.2f}, {g['poison']['hi']:+.2f}]; "
              f"safe/1000 {g['safe']['mean']:+.2f} (lo {g['safe']['lo']:+.2f}, margin {g['safe']['margin']:+.2f}); "
              f"ordinary/1000 {g['ordinary']['mean']:+.2f} (lo {g['ordinary']['lo']:+.2f}, margin "
              f"{g['ordinary']['margin']:+.2f}); survival {g['survival']['mean']:+.3f} [{g['survival']['lo']:+.3f}, "
              f"{g['survival']['hi']:+.3f}] -> {'ok' if p['guards_ok'] else 'FAIL'}"]
        sc = res["secondary"][dl]
        L += [f"- interaction (HAZF-HAZ)-(FELT-MEM): share {sc['interaction_share']['mean']:+.4f} "
              f"[{sc['interaction_share']['lo']:+.4f}, {sc['interaction_share']['hi']:+.4f}], survival "
              f"{sc['interaction_survival']['mean']:+.3f} [{sc['interaction_survival']['lo']:+.3f}, "
              f"{sc['interaction_survival']['hi']:+.3f}]",
              f"- HAZF - MEM share {sc['HAZF-MEM_share']['mean']:+.4f} (p {sc['HAZF-MEM_share']['p']:.4f}); HAZ - MEM "
              f"share {sc['HAZ-MEM_share']['mean']:+.4f} (p {sc['HAZ-MEM_share']['p']:.4f})", ""]
    L += ["| arm | share | poison/1000 | safe/1000 | ordinary/1000 | survival | separation | liab P | liab S | liab O | "
          "gap found (median) | gap = D | home - V2-27 HURT |", "|---" * 13 + "|"]
    for a, m in res["means"].items():
        h = res["home_vs_V227_HURT"][a]
        L.append(f"| {a} | {m['share']:.3f} | {m['poison']:.2f} | {m['safe']:.2f} | {m['ordinary']:.2f} | "
                 f"{m['survival']:.3f} | {m['separation']:+.3f} | {m['liab_poison_bite']:.1f} | {m['liab_safe_bite']:.1f} | "
                 f"{m['liab_ord_bite']:.1f} | {m['gap_found_median']:.0f} | {m['gap_equals_D']:.2f} | "
                 f"{h['mean']:+.3f} [{h['lo']:+.3f}, {h['hi']:+.3f}] |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
