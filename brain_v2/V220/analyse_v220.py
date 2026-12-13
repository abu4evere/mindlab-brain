"""V2-20 frozen analysis (questions.md, V220-frozen), written and committed before any data.
  python analyse_v220.py   -> output/analysis.json, analysis.md
Per seed the mean over 50 test lives; paired by seed 1-16; percentile bootstrap over seeds, 10,000 resamples, 95%.
Energy at onset is pooled over the winters reached alive (as V2-17); probes as V2-17 (autumn-end energy in AO, onset
energy in WO). "Passes" = the lower end of the 95% interval is above 0. SHORT's anticipation = the AO gain passes and
(AO gain - WO gain) passes.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
SEEDS = list(range(1, 17))
SEED = 20261220
ARMS = ("FROZEN", "RULE", "FREE", "ANTIC2", "ANTIC2R")
MAIN = ("LONG", "THREE", "SPARSE")
ALL = MAIN + ("SHORT",)


def rows(cond, arm, s):
    seen = {}
    p = OUT / "test" / f"{cond}_{arm}_{s}.jsonl"
    for x in (json.loads(y) for y in p.read_text().splitlines() if y.strip()):
        seen[x["land"]] = x
    assert len(seen) == 50, (p, len(seen))
    return list(seen.values())


def mean_or_nan(e):
    return float(np.mean(e)) if len(e) else float("nan")


def onset(lv):
    return mean_or_nan([x for r in lv for x in r["onsetE"]])


def onset_k(k):
    return lambda lv: mean_or_nan([r["onsetE"][k] for r in lv if len(r["onsetE"]) > k])


def past(lv):
    return float(np.mean([r["past_last_winter"] for r in lv]))


def autend(lv):
    return mean_or_nan([x for r in lv for x in r["aut_endE"]])


def life(lv):
    return float(np.mean([r["lifespan"] for r in lv]))


def reached(lv):
    return float(np.mean([r["winters_reached"] for r in lv]))


def calm(lv):
    return mean_or_nan([r["calmE"] for r in lv if r["calmE"] is not None])


def warn(lv):
    return mean_or_nan([r["warnE"] for r in lv if r["warnE"] is not None])


def died_out(lv):
    """As V2-17's amendment A1: died, and the step of death is not in any winter [w0, w0 + L)."""
    return float(np.mean([(not r["survived"]) and not any(w0 <= r["lifespan"] < w0 + r["L"] for w0 in r["wins"])
                          for r in lv]))


def hph(k):
    return lambda lv: mean_or_nan([r["h_by_phase"][k] for r in lv if k in r.get("h_by_phase", {})])


def per(cond, arm, f):
    return {s: f(rows(cond, arm, s)) for s in SEEDS}


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def boot(d, level=95.0):
    x = np.array([d[s] for s in SEEDS], float)
    rng = np.random.default_rng(SEED)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    a = (100.0 - level) / 2
    lo, hi = np.percentile(m, [a, 100.0 - a])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum()), "passes": bool(lo > 0)}


def ratio(num, den):
    """Share of the written rule's gain closed: mean(num) / mean(den), with the same resamples for both."""
    x = np.array([num[s] for s in SEEDS], float)
    y = np.array([den[s] for s in SEEDS], float)
    rng = np.random.default_rng(SEED)
    i = rng.integers(0, len(x), size=(10_000, len(x)))
    with np.errstate(divide="ignore", invalid="ignore"):
        r = x[i].mean(1) / y[i].mean(1)
    lo, hi = np.nanpercentile(r, [2.5, 97.5])
    return {"ratio": float(x.mean() / y.mean()) if y.mean() != 0 else float("nan"), "lo": float(lo), "hi": float(hi),
            "num": float(x.mean()), "den": float(y.mean())}


def fmt(b, nd=3):
    return f"{b['mean']:+.{nd}f} [{b['lo']:+.{nd}f}, {b['hi']:+.{nd}f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def three(cond, who):
    P1 = boot(diff(per(cond, who, onset), per(cond, "FROZEN", onset)))
    P2 = boot(diff(per(cond, who, onset), per(cond, "FREE", onset)))
    P3 = boot(diff(per(cond, who, past), per(cond, "FROZEN", past)))
    return {"P1": P1, "P2": P2, "P3": P3, "all": P1["passes"] and P2["passes"] and P3["passes"]}


def main():
    res = {"primary": {}, "secondary": {}, "means": {}}
    for c in ALL:
        res["primary"][c] = three(c, "ANTIC2R")
    res["HOLDS"] = all(res["primary"][c]["all"] for c in MAIN)
    sec = res["secondary"]
    sec["ANTIC2"] = {c: three(c, "ANTIC2") for c in ALL}
    sec["calm_vs_FROZEN"] = {c: {a: boot(diff(per(c, a, calm), per(c, "FROZEN", calm))) for a in ("ANTIC2", "ANTIC2R")}
                             for c in ALL}
    sec["gap_closed"] = {c: {"P1": ratio(diff(per(c, "ANTIC2R", onset), per(c, "FREE", onset)),
                                         diff(per(c, "RULE", onset), per(c, "FREE", onset))),
                             "P3": ratio(diff(per(c, "ANTIC2R", past), per(c, "FREE", past)),
                                         diff(per(c, "RULE", past), per(c, "FREE", past)))} for c in ALL}
    sec["P3_vs_FREE"] = {c: {a: boot(diff(per(c, a, past), per(c, "FREE", past))) for a in ("ANTIC2", "ANTIC2R")}
                         for c in ALL}
    sec["THREE_per_winter"] = {a: {"reached": float(np.mean(list(per("THREE", a, reached).values()))),
                                   "onset": [float(np.nanmean(list(per("THREE", a, onset_k(k)).values())))
                                             for k in range(3)]} for a in ARMS}
    sec["THREE_per_winter_diff"] = {k: boot(diff(per("THREE", "ANTIC2R", onset_k(k)), per("THREE", "FROZEN", onset_k(k))))
                                    for k in range(3)}
    sec["h_late_minus_calm"] = {c: {a: boot(diff(per(c, a, hph("late")), per(c, a, hph("calm"))))
                                    for a in ("ANTIC2", "ANTIC2R")} for c in ALL}
    ao = {a: per("SHORT-AO", a, autend) for a in ("FROZEN", "ANTIC2", "ANTIC2R")}
    wo = {a: per("SHORT-WO", a, onset) for a in ("FROZEN", "ANTIC2", "ANTIC2R")}
    sec["SHORT_probes"] = {}
    for a in ("ANTIC2", "ANTIC2R"):
        g_ao, g_wo = diff(ao[a], ao["FROZEN"]), diff(wo[a], wo["FROZEN"])
        b_ao, b_wo, b_d = boot(g_ao), boot(g_wo), boot(diff(g_ao, g_wo))
        sec["SHORT_probes"][a] = {"AO_gain": b_ao, "WO_gain": b_wo, "AO_minus_WO": b_d,
                                  "anticipation": b_ao["passes"] and b_d["passes"]}
    for c in ALL + ("SHORT-AO", "SHORT-WO"):
        res["means"][c] = {}
        for a in ARMS:
            res["means"][c][a] = {k: float(np.nanmean(list(per(c, a, f).values()))) for k, f in
                                  (("onsetE", onset), ("past", past), ("lifespan", life), ("reached", reached),
                                   ("calmE", calm), ("warnE", warn), ("autendE", autend), ("died_out", died_out),
                                   ("h_late", hph("late")), ("h_early", hph("early")), ("h_calm", hph("calm")),
                                   ("h_winter", hph("winter")))}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    md = ["# V2-20 analysis (frozen script; per seed mean over 50 lives, 16 seeds, 95% bootstrap)", "",
          "## Primary: ANTIC2R (felt and hurts), zero-shot", "",
          "| condition | P1 onset vs FROZEN | P2 onset vs FREE | P3 past last winter vs FROZEN | all three |",
          "|---|---|---|---|---|"]
    for c in ALL:
        p = res["primary"][c]
        md.append(f"| {c}{' (separate)' if c == 'SHORT' else ''} | {fmt(p['P1'], 1)} | {fmt(p['P2'], 1)} | "
                  f"{fmt(p['P3'])} | **{p['all']}** |")
    md += ["", f"**HOLDS (all three in LONG, THREE and SPARSE): {res['HOLDS']}**", "",
           "## Secondary: ANTIC2 (felt only)", "", "| condition | P1 | P2 | P3 | all |", "|---|---|---|---|---|"]
    for c in ALL:
        p = sec["ANTIC2"][c]
        md.append(f"| {c} | {fmt(p['P1'], 1)} | {fmt(p['P2'], 1)} | {fmt(p['P3'])} | {p['all']} |")
    md += ["", "## SHORT probes (warning 100 steps)", ""]
    for a in ("ANTIC2", "ANTIC2R"):
        q = sec["SHORT_probes"][a]
        md.append(f"- {a}: AO gain {fmt(q['AO_gain'], 1)}; WO gain {fmt(q['WO_gain'], 1)}; AO - WO "
                  f"{fmt(q['AO_minus_WO'], 1)}; anticipation **{q['anticipation']}**")
    md += ["", "## Calm-time energy vs FROZEN (no chronic overeating if near 0)", ""]
    md += [f"- {c}: " + "; ".join(f"{a} {fmt(sec['calm_vs_FROZEN'][c][a], 1)}" for a in ("ANTIC2", "ANTIC2R"))
           for c in ALL]
    md += ["", "## Share of the written rule's gain closed, (ANTIC2R - FREE) / (RULE - FREE)", ""]
    md += [f"- {c}: onset {g['P1']['ratio']:.2f} [{g['P1']['lo']:.2f}, {g['P1']['hi']:.2f}] "
           f"(num {g['P1']['num']:+.1f}, den {g['P1']['den']:+.1f}); past {g['P3']['ratio']:.2f} "
           f"[{g['P3']['lo']:.2f}, {g['P3']['hi']:.2f}] (num {g['P3']['num']:+.3f}, den {g['P3']['den']:+.3f})"
           for c, g in sec["gap_closed"].items()]
    md += ["", "## Survival past the last winter vs FREE", ""]
    md += [f"- {c}: " + "; ".join(f"{a} {fmt(sec['P3_vs_FREE'][c][a])}" for a in ("ANTIC2", "ANTIC2R")) for c in ALL]
    md += ["", "## THREE per winter (means over seeds)", "", "| arm | winters reached | onset 1 | onset 2 | onset 3 |",
           "|---|---|---|---|---|"]
    md += [f"| {a} | {v['reached']:.2f} | " + " | ".join(f"{x:.1f}" for x in v["onset"]) + " |"
           for a, v in sec["THREE_per_winter"].items()]
    md += ["", "ANTIC2R - FROZEN onset per winter: " + "; ".join(f"winter {k + 1} {fmt(b, 1)}"
                                                                for k, b in sec["THREE_per_winter_diff"].items())]
    md += ["", "## h, late warning minus calm", ""]
    md += [f"- {c}: " + "; ".join(f"{a} {fmt(sec['h_late_minus_calm'][c][a], 4)}" for a in ("ANTIC2", "ANTIC2R"))
           for c in ALL]
    md += ["", "## Means per arm (over seeds)", "",
           "| condition | arm | onset E | past last winter | lifespan | winters reached | calm E | warning E | autumn-end E | died outside winter | h late | h calm |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c, d in res["means"].items():
        for a, m in d.items():
            md.append(f"| {c} | {a} | {m['onsetE']:.1f} | {m['past']:.3f} | {m['lifespan']:.0f} | {m['reached']:.2f} | "
                      f"{m['calmE']:.1f} | {m['warnE']:.1f} | {m['autendE']:.1f} | {m['died_out']:.3f} | "
                      f"{m['h_late']:.4f} | {m['h_calm']:.4f} |")
    (OUT / "analysis.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
