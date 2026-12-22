"""Frozen analysis of the curiosity v1.2 check (study_curiosity_v12_check_frozen.md), committed before any data.

  python portable/studies/curiosity_v12/analyse_check.py [OUT_DIR]
"""
from __future__ import annotations

import json
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\mindlab\portable\output\curiosity_v12_check")
SEEDS = list(range(400, 432))
B = 10_000


def load(arm, s):
    d = json.loads((OUT / f"{arm}_{s}.json").read_text(encoding="utf-8"))
    c = {k: i for i, k in enumerate(d["cols"])}
    return d, c


def ci(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    m = v[np.random.default_rng(0).integers(0, len(v), (B, len(v)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(v.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(v))}


def enabling(d, c):
    return [r for r in d["rows"] if r[c["enabling"]] == 1 and r[c["t"]] > 1000]


def p1_overlap(d, c):
    vals = []
    for life in range(5):
        R = [r for r in enabling(d, c) if r[c["life"]] == life]
        on = [r[c["situation"]] for r in R if r[c["lamp_on"]] == 1]
        off = {r[c["situation"]] for r in R if r[c["lamp_on"]] == 0}
        if len(on) >= 10 and sum(r[c["lamp_on"]] == 0 for r in R) >= 10:
            vals.append(sum(x in off for x in on) / len(on))
    return float(np.mean(vals)) if vals else np.nan


def p2(d, c):
    steps = sum(L["steps"] for L in d["lives"])
    on = [r for r in enabling(d, c) if r[c["lamp_on"]] == 1]
    rate = 1000.0 * len(on) / steps
    late = [r[c["e_action"]] for r in on if 2000 <= r[c["t"]] <= 3000]
    return rate, (float(np.mean(late)) if late else np.nan)


def p3(d, c):
    keys = defaultdict(list)
    for r in d["rows"]:
        keys[(r[c["life"]], r[c["situation"]], r[c["a"]])].append((r[c["e_action"]], r[c["lp_sig"]]))
    lev, fal = [], []
    for v in keys.values():
        if len(v) < 160:
            continue
        nb = len(v) // 40
        blocks = [v[i * 40:(i + 1) * 40] for i in range(nb)]
        e = [np.mean([x[0] for x in b]) for b in blocks]
        g = [np.mean([x[1] for x in b]) for b in blocks]
        for i in range(2, nb):
            (lev if (e[i - 2] - e[i - 1]) < 0.10 * e[i - 2] else fal).append(g[i])
    return (float(np.mean(lev)) if lev else np.nan), (float(np.mean(fal)) if fal else np.nan)


def lp_per_step(d):
    return d["lp_sum"] / max(1, d["total_steps"])


def main():
    D = {arm: {s: load(arm, s) for s in SEEDS} for arm in ("v12-real", "v12-sham", "v11-real", "v11-sham")}
    res = {}
    o12 = np.array([p1_overlap(*D["v12-real"][s]) for s in SEEDS]); o11 = np.array([p1_overlap(*D["v11-real"][s]) for s in SEEDS])
    d1 = ci(o12 - o11)
    res["P1"] = {"v12_mean": float(np.nanmean(o12)), "v11_mean": float(np.nanmean(o11)), "diff": d1,
                 "pass": bool(np.nanmean(o12) < 0.5 and d1["hi"] < 0)}
    a12 = [p2(*D["v12-real"][s]) for s in SEEDS]; a11 = [p2(*D["v11-real"][s]) for s in SEEDS]
    dr = ci([x[0] - y[0] for x, y in zip(a12, a11)]); de = ci([x[1] - y[1] for x, y in zip(a12, a11)])
    res["P2"] = {"rate_v12": float(np.mean([x[0] for x in a12])), "rate_v11": float(np.mean([x[0] for x in a11])),
                 "rate_diff": dr, "late_err_v12": float(np.nanmean([x[1] for x in a12])),
                 "late_err_v11": float(np.nanmean([x[1] for x in a11])), "late_err_diff": de,
                 "pass": bool(dr["lo"] > 0 and de["hi"] < 0)}
    q = [p3(*D["v12-real"][s]) for s in SEEDS]
    lev = np.array([x[0] for x in q]); fal = np.array([x[1] for x in q])
    d3 = ci(lev - fal)
    res["P3"] = {"levelled": float(np.nanmean(lev)), "falling": float(np.nanmean(fal)), "diff": d3,
                 "pass": bool(np.nanmean(lev) < 0.5 * np.nanmean(fal) and d3["hi"] < 0)}
    q11 = [p3(*D["v11-real"][s]) for s in SEEDS]
    res["P3_v11_reported"] = {"levelled": float(np.nanmean([x[0] for x in q11])), "falling": float(np.nanmean([x[1] for x in q11]))}
    r12 = np.array([lp_per_step(D["v12-real"][s][0]) for s in SEEDS]); s12 = np.array([lp_per_step(D["v12-sham"][s][0]) for s in SEEDS])
    p4a = ci(r12 - s12)
    sham_splits = [D["v12-sham"][s][0]["life_end"][-1]["splits"] for s in SEEDS]
    surv = lambda arm, s: np.mean([L["survived"] for L in D[arm][s][0]["lives"]])
    meals = lambda arm, s: np.mean([L["meals"] for L in D[arm][s][0]["lives"]])
    p4d = ci([surv("v12-real", s) - surv("v11-real", s) for s in SEEDS])
    m11 = np.mean([meals("v11-real", s) for s in SEEDS])
    p4e = ci([(meals("v12-real", s) - meals("v11-real", s)) / m11 for s in SEEDS])
    res["P4"] = {"a_real_minus_sham": p4a, "a": bool(p4a["lo"] > 0),
                 "b_sham_over_real": float(s12.mean() / r12.mean()), "b": bool(s12.mean() <= 0.15 * r12.mean()),
                 "c_sham_splits_mean": float(np.mean(sham_splits)), "c": bool(np.mean(sham_splits) <= 1),
                 "d_survival_diff": p4d, "d": bool(p4d["lo"] > -0.05),
                 "e_meals_rel_diff": p4e, "e": bool(p4e["lo"] > -0.10)}
    res["P4"]["pass"] = all(res["P4"][k] for k in "abcde")
    res["verdict"] = "ADOPT v1.2" if all(res[p]["pass"] for p in ("P1", "P2", "P3", "P4")) else "v1.2 stays off"
    res["reported"] = {arm: {"splits_mean": float(np.mean([D[arm][s][0]["life_end"][-1]["splits"] for s in SEEDS])),
                             "situations_mean": float(np.mean([D[arm][s][0]["life_end"][-1]["situations"] for s in SEEDS])),
                             "at_ceiling": int(sum(D[arm][s][0]["life_end"][-1]["situations"] >= 16 for s in SEEDS)),
                             "buttons_tried_all5": float(np.mean([L["buttons_tried"] == 5 for s in SEEDS for L in D[arm][s][0]["lives"]])),
                             "survival": float(np.mean([surv(arm, s) for s in SEEDS])),
                             "meals": float(np.mean([meals(arm, s) for s in SEEDS])),
                             "lp_per_step": float(np.mean([lp_per_step(D[arm][s][0]) for s in SEEDS]))}
                       for arm in D}
    (OUT / "analysis_check.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
