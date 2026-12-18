"""V2-31 analysis (questions.md, V231-frozen; amendment A1; committed before any study data).
    python analyse_v231.py [DIR]      -> analysis.json, findings_numbers.md

Brains (16 seeds per delay; S = 14, L = 42): WATCH, SHAM, HARM (output/test/{ARM}-{d}_{s}.json) and NOWATCH = V2-30d's
WARY brains retested with the companion present (output/retest/WARY-{d}_{s}.json). 50 test lives each.
P1 avoid: poison bites before Bob's own first sickness (per life; a life with no sickness counts all its poison bites),
  mean over the brain's lives; WATCH - NOWATCH (lower is the hypothesis).
P2 trust: safe food per 1,000 living steps, pooled per brain (1000 x sum of safe bites / sum of living steps);
  WATCH - NOWATCH (higher).
Exact one-sided sign-flip p over all 2^16 sign patterns; Holm over the 4 tests (P1, P2 x 2 delays) at 0.05.
Bounds: one-sided 95% from the bootstrap (10,000 resamples of seeds, default_rng(0)): the 5th / 95th percentile.
YES (avoid) at a delay: P1 passes Holm; WATCH - SHAM on P1 upper bound < 0; guards 1-2.
YES (trust) at a delay: P2 passes Holm; guards 1-3.
 1 survival WATCH - NOWATCH: lower bound > -0.03
 2 poison per 1,000 (pooled, whole life), per seed WATCH - 1.25 x NOWATCH: upper bound < 0
 3 all meals per 1,000 (pooled), WATCH - NOWATCH: lower bound > -10% of NOWATCH's mean
NOT TESTABLE at a delay if fewer than half of WATCH's test lives (all brains) have a companion poison taste with its cry
heard before Bob's own first sickness (c_cries_before > 0).
Reuse check (reported): output/repro WARY-{d}_{1,2}.npz equal V2-30d's WARY brains number for number.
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
    fs = [x["first_sick"] for x in lv if x["first_sick"] >= 0]
    return {"p1": float(np.mean([x["poison_before_sick"] for x in lv])), "safe": pool("bites_s"),
            "survival": float(np.mean([x["survived"] for x in lv])), "poison": pool("bites_p"), "meals": pool("meals"),
            "safe_taken": rate("took_s", "opp_s"), "safe_taken_n0": rate("took_s0", "opp_s0"),
            "safe_taken_sm": rate("took_sm", "opp_sm"), "opp_sm": tot("opp_sm"),
            "poison_taken_pw": rate("took_pw", "opp_pw"), "opp_pw": tot("opp_pw"),
            "early_p": float(np.mean([x["early_p"] for x in lv])), "early_p_any": float(np.mean([x["early_p"] > 0 for x in lv])),
            "first_sick_median": float(np.median(fs)) if fs else float("nan"),
            "gate": float(np.mean([x["c_cries_before"] > 0 for x in lv])), "gate_n": sum(x["c_cries_before"] > 0 for x in lv),
            "tastes": tot("c_tastes") / len(lv), "cries": tot("c_cries") / len(lv),
            "death_poison": tot("death_poison"), "dead": tot("dead"),
            "home": float(d.get("home_survival", float("nan"))),
            # P1 / P2 split by lives where the companion tasted the poison (safe food) before Bob's first sickness
            "p1_seen": _mean([x["poison_before_sick"] for x in lv if _before(x, "c_first_p")]),
            "p1_unseen": _mean([x["poison_before_sick"] for x in lv if not _before(x, "c_first_p")]),
            "safe_seen": _pool(lv, lambda x: x["c_first_s"] >= 0, "bites_s"),
            "safe_unseen": _pool(lv, lambda x: x["c_first_s"] < 0, "bites_s")}


def _before(x, key):
    return x[key] >= 0 and (x["first_sick"] < 0 or x[key] < x["first_sick"])


def _mean(v):
    return float(np.mean(v)) if v else float("nan")


def _pool(lv, keep, k):
    s = [x for x in lv if keep(x)]
    t = sum(x["t"] for x in s)
    return 1000.0 * sum(x[k] for x in s) / t if t else float("nan")


def arms(d):
    return {"WATCH": [brain(OUT / "test" / f"WATCH-{d}_{s}.json") for s in SEEDS],
            "NOWATCH": [brain(OUT / "retest" / f"WARY-{d}_{s}.json") for s in SEEDS],
            "SHAM": [brain(OUT / "test" / f"SHAM-{d}_{s}.json") for s in SEEDS],
            "HARM": [brain(OUT / "test" / f"HARM-{d}_{s}.json") for s in SEEDS]}


def col(rows, k):
    return np.array([r[k] for r in rows], float)


def boot(x):
    x = np.asarray(x, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (B, len(x)))].mean(1)
    return {"mean": float(x.mean()), "lo95_one": float(np.percentile(m, 5)), "hi95_one": float(np.percentile(m, 95)),
            "ci95": [float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))], "n": len(x),
            "plus": int((x > 0).sum()), "minus": int((x < 0).sum())}


def signflip_p(x, lower):
    """Exact one-sided p: the share of the 2^n sign patterns whose mean is at least as extreme as observed."""
    x = np.asarray(x, float)
    obs = x.mean()
    signs = np.array(list(itertools.product((1.0, -1.0), repeat=len(x))))
    means = (signs * np.abs(x)).mean(1)
    return float((means <= obs + 1e-12).mean() if lower else (means >= obs - 1e-12).mean())


def pi_of(arm, d):
    src = OUT / "adult" if arm != "NOWATCH" else V230D / "adult"
    name = arm if arm != "NOWATCH" else "WARY"
    return float(np.mean([json.loads((src / f"trainlog_{name}-{d}_{s}.json").read_text())["pi_final"] for s in SEEDS]))


def reuse_check():
    res = {}
    for d in DELAYS:
        for s in (1, 2):
            a, b = OUT / "repro" / f"WARY-{d}_{s}.npz", V230D / "adult" / f"WARY-{d}_{s}.npz"
            if not a.exists() or not b.exists():
                res[f"WARY-{d}_{s}"] = "missing"
                continue
            with np.load(a) as za, np.load(b) as zb:
                res[f"WARY-{d}_{s}"] = all(np.array_equal(za[k], zb[k]) for k in zb.files)
    return res


def main():
    res = {"delays": {}, "reuse": reuse_check()}
    tests = []
    for d in DELAYS:
        A = arms(d)
        w, n, sh = A["WATCH"], A["NOWATCH"], A["SHAM"]
        p1, p2 = col(w, "p1") - col(n, "p1"), col(w, "safe") - col(n, "safe")
        r = {"P1": {**boot(p1), "p": signflip_p(p1, lower=True)}, "P2": {**boot(p2), "p": signflip_p(p2, lower=False)}}
        tests += [(r["P1"]["p"], d, "P1"), (r["P2"]["p"], d, "P2")]
        g = {"sham P1 WATCH-SHAM": boot(col(w, "p1") - col(sh, "p1")),
             "1 survival WATCH-NOWATCH": boot(col(w, "survival") - col(n, "survival")),
             "2 poison WATCH-1.25 NOWATCH": boot(col(w, "poison") - 1.25 * col(n, "poison")),
             "3 meals WATCH-NOWATCH": boot(col(w, "meals") - col(n, "meals"))}
        meals_line = -0.10 * float(col(n, "meals").mean())
        ok = {"sham": g["sham P1 WATCH-SHAM"]["hi95_one"] < 0,
              "1": g["1 survival WATCH-NOWATCH"]["lo95_one"] > -0.03,
              "2": g["2 poison WATCH-1.25 NOWATCH"]["hi95_one"] < 0,
              "3": g["3 meals WATCH-NOWATCH"]["lo95_one"] > meals_line}
        gate = float(sum(x["gate_n"] for x in w)) / (50.0 * len(w))
        sec = {"P2 WATCH-SHAM": boot(col(w, "safe") - col(sh, "safe")),
               "safe WATCH-HARM": boot(col(w, "safe") - col(A["HARM"], "safe")),
               "safe taken at n_c=0, m_c>=1 (WATCH, pooled)": float(np.nansum(col(w, "safe_taken_sm") * col(w, "opp_sm"))
                                                                    / max(1.0, col(w, "opp_sm").sum())),
               "safe taken at n_c=0 (WATCH / NOWATCH)": [float(np.nanmean(col(w, "safe_taken_n0"))),
                                                          float(np.nanmean(col(n, "safe_taken_n0")))],
               "poison taken, harm only watched (WATCH, pooled)": float(np.nansum(col(w, "poison_taken_pw") * col(w, "opp_pw"))
                                                                         / max(1.0, col(w, "opp_pw").sum())),
               "pi": {k: pi_of(k, d) for k in ("WATCH", "SHAM", "HARM", "NOWATCH")}}
        res["delays"][d] = {"primary": r, "guards": g, "guards_ok": ok, "meals_line": meals_line, "gate_share": gate,
                            "secondary": sec,
                            "means": {k: {m: float(np.nanmean(col(v, m))) for m in v[0]} for k, v in A.items()}}
    # Holm over the 4 tests
    tests.sort()
    passed, alive = {}, True
    for i, (p, d, k) in enumerate(tests):
        alive = alive and p <= 0.05 / (len(tests) - i)
        passed[(d, k)] = alive
    for d in DELAYS:
        r = res["delays"][d]
        r["holm"] = {k: passed[(d, k)] for k in ("P1", "P2")}
        ok = r["guards_ok"]
        if r["gate_share"] < 0.5:
            r["verdict"] = {"avoid": "NOT TESTABLE", "trust": "NOT TESTABLE"}
        else:
            r["verdict"] = {"avoid": "YES" if r["holm"]["P1"] and ok["sham"] and ok["1"] and ok["2"] else "NO",
                            "trust": "YES" if r["holm"]["P2"] and ok["1"] and ok["2"] and ok["3"] else "NO"}
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# V2-31 analysis (frozen script)", ""]
    for d in DELAYS:
        r = res["delays"][d]
        L += [f"## Delay {'14' if d == 'S' else '42'}: avoid **{r['verdict']['avoid']}**, trust **{r['verdict']['trust']}**", "",
              f"- gate (WATCH lives with a seen poison taste and its cry before Bob's first sickness): {r['gate_share']:.3f}"]
        for k in ("P1", "P2"):
            p = r["primary"][k]
            L.append(f"- {k} WATCH - NOWATCH: {p['mean']:+.3f} [{p['ci95'][0]:+.3f}, {p['ci95'][1]:+.3f}] "
                     f"({p['plus']}+/{p['minus']}-); sign-flip p {p['p']:.5f}; Holm {r['holm'][k]}")
        for k, v in r["guards"].items():
            L.append(f"- {k}: {v['mean']:+.4f} (one-sided 95%: [{v['lo95_one']:+.4f}, {v['hi95_one']:+.4f}])")
        L.append(f"- guards ok: {r['guards_ok']} (meals line {r['meals_line']:+.3f})")
        for k, v in r["secondary"].items():
            L.append(f"- {k}: {json.dumps(v) if not isinstance(v, dict) or 'mean' not in v else round(v['mean'], 4)}")
        L += ["", "| brain | P1 | safe | survival | poison | meals | safe taken | early poison | first sick (median) | gate | tastes | home |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, m in r["means"].items():
            L.append(f"| {k} | {m['p1']:.3f} | {m['safe']:.2f} | {m['survival']:.3f} | {m['poison']:.2f} | "
                     f"{m['meals']:.2f} | {m['safe_taken']:.3f} | {m['early_p']:.3f} | {m['first_sick_median']:.0f} | "
                     f"{m['gate']:.3f} | {m['tastes']:.1f} | {m['home']:.3f} |")
        L.append("")
    L.append(f"Reuse check (reruns = V2-30d's WARY brains): {res['reuse']}")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
