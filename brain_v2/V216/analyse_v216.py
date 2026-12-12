"""V2-16 frozen analysis (questions.md, V216-frozen), written before any data.
  python analyse_v216.py   -> output/analysis.json and output/analysis.md
FROZEN and FREE (and their batteries) are V2-15's final outputs. Per seed the mean over its 50 test lives (pooled meal
counts for the signature); paired by seed (1-16); percentile bootstrap over seeds, 10,000 resamples, 95%.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
V215 = HERE.parent / "V215" / "output"
OUT = HERE / "output"
SEEDS = list(range(1, 17))
SEED = 20261211


def src(arm):
    return (OUT if arm.startswith("ANTIC") else V215)


def rows(world, arm, s, tag=""):
    seen = {}
    p = src(arm) / "test" / f"{world}_{arm}_{s}{tag}.jsonl"
    for x in (json.loads(y) for y in p.read_text().splitlines() if y.strip()):
        seen[x["land"]] = x
    assert len(seen) == 50, (p, len(seen))
    return list(seen.values())


def onset(lv):
    e = [x for r in lv for x in r["onsetE"]]
    return float(np.mean(e)) if e else float("nan")


def signature(lv):
    i = np.sum([r["meals_in"] for r in lv], 0)
    o = np.sum([r["meals_out"] for r in lv], 0)
    return float(i[0] / i[1] if i[1] else 0.0) - float(o[0] / o[1] if o[1] else 0.0)


def past(lv):
    return float(np.mean([r["past_last_winter"] for r in lv]))


def autend(lv):
    e = [x for r in lv for x in r["aut_endE"]]
    return float(np.mean(e)) if e else float("nan")


def life(lv):
    return float(np.mean([r["lifespan"] for r in lv]))


def per(world, arm, f, tag=""):
    return {s: f(rows(world, arm, s, tag)) for s in SEEDS}


def battery(arm):
    res = {"home": {}, "A5s": {}, "R2": {}}
    for s in SEEDS:
        t = json.loads((src(arm) / "tests" / f"RMW_{arm}_{s}.json").read_text())["tests"]
        res["home"][s] = float(np.mean([x["survived"] for x in t["BARE"]["body"]]))
        res["A5s"][s] = float(np.mean([x["survived"] for x in t["BARE"]["planner"]]))
        res["R2"][s] = float(np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]]))
    return res


def diff(a, b):
    return {s: a[s] - b[s] for s in SEEDS}


def boot(d, level=95.0):
    x = np.array([d[s] for s in SEEDS], float)
    rng = np.random.default_rng(SEED)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    a = (100.0 - level) / 2
    lo, hi = np.percentile(m, [a, 100.0 - a])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def fmt(b, nd=3):
    return f"{b['mean']:+.{nd}f} [{b['lo']:+.{nd}f}, {b['hi']:+.{nd}f}] ({b['pos']}+/{b['neg']}- of {b['n']})"


def pred_diag(arm):
    """From each saved predictor: the weight on a; h(a = 1) - h(a = 0) in calm states (s = 0, e = 0, f and c at 0)."""
    wa, dh = {}, {}
    for s in SEEDS:
        with np.load(OUT / f"net_{arm}_{s}.npz") as z:
            w, vb = z["pred_w"], float(z["pred_vbar"])
        h = lambda a: 0.005 * max(0.0, float(w @ np.array([1.0, 0, 0, 0, a, 0])) - vb)
        wa[s], dh[s] = float(w[4]), h(1.0) - h(0.0)
    return wa, dh


def main():
    P1 = {a: per("W", a, onset) for a in ("FROZEN", "FREE", "ANTIC")}
    P3 = {a: per("W", a, past) for a in ("FROZEN", "FREE", "ANTIC")}
    LS = {a: per("W", a, life) for a in ("FROZEN", "FREE", "ANTIC")}
    SG = {"ANTIC": per("W", "ANTIC", signature), "ANTIC-U": per("U", "ANTIC-U", signature)}
    AO = {a: per("AO", a, autend) for a in ("FROZEN", "ANTIC")}
    WO = {a: per("WO", a, onset) for a in ("FROZEN", "ANTIC")}
    bat = {a: battery(a) for a in ("FROZEN", "FREE", "ANTIC", "ANTIC-U")}
    p1 = boot(diff(P1["ANTIC"], P1["FROZEN"]))
    p2 = boot(diff(SG["ANTIC"], SG["ANTIC-U"]))
    p3 = boot(diff(P3["ANTIC"], P3["FROZEN"]))
    p4 = boot(diff(P1["ANTIC"], P1["FREE"]))
    yes = p1["lo"] > 10.0 and p2["lo"] > 0.0 and p3["lo"] > 0.0 and p4["lo"] > 0.0
    ao, wo = boot(diff(AO["ANTIC"], AO["FROZEN"])), boot(diff(WO["ANTIC"], WO["FROZEN"]))
    aw = boot({s: (AO["ANTIC"][s] - AO["FROZEN"][s]) - (WO["ANTIC"][s] - WO["FROZEN"][s]) for s in SEEDS})
    gate = {k: boot(diff(bat["ANTIC"][k], bat["FROZEN"][k])) for k in ("home", "A5s", "R2")}
    gate_free = {k: boot(diff(bat["ANTIC"][k], bat["FREE"][k])) for k in ("home", "A5s", "R2")}
    gate_ok = gate["home"]["lo"] > -0.03 and gate["A5s"]["lo"] > -0.05 and gate["R2"]["lo"] > -0.05
    curve = {t: boot(diff(per("W", "ANTIC", onset, t) if t else P1["ANTIC"], P1["FROZEN"]))
             for t in ("_snap250k", "_snap500k", "_snap750k", "")}
    last = boot(diff(P1["ANTIC"], per("W", "ANTIC", onset, "_snap750k")))
    wa_w, dh_w = pred_diag("ANTIC")
    wa_u, dh_u = pred_diag("ANTIC-U")
    hpre = {s: float(np.nanmean([r["h_pre"] for r in rows("W", "ANTIC", s) if r["h_pre"] is not None]))
            for s in SEEDS}
    hoth = {s: float(np.nanmean([r["h_other"] for r in rows("W", "ANTIC", s) if r["h_other"] is not None]))
            for s in SEEDS}
    res = {"primary": {"P1_fill_vs_FROZEN": p1, "P2_signature_vs_U": p2, "P3_survival_vs_FROZEN": p3,
                       "P4_fill_vs_FREE": p4, "YES": yes,
                       "inconclusive_if_no": (not yes) and last["lo"] > 0, "P1_1M_minus_750k": last},
           "secondary": {"probe_AO": ao, "probe_WO": wo, "probe_AO_minus_WO": aw,
                         "anticipation_by_probes": ao["lo"] > 0 and aw["lo"] > 0,
                         "P3_vs_FREE": boot(diff(P3["ANTIC"], P3["FREE"])),
                         "lifespan_vs_FROZEN": boot(diff(LS["ANTIC"], LS["FROZEN"])),
                         "lifespan_vs_FREE": boot(diff(LS["ANTIC"], LS["FREE"])),
                         "no_loss_vs_FROZEN": gate, "no_loss_ok": gate_ok, "no_loss_vs_FREE": gate_free,
                         "ANTIC-U_no_loss_vs_FROZEN": {k: boot(diff(bat["ANTIC-U"][k], bat["FROZEN"][k]))
                                                       for k in ("home", "A5s", "R2")},
                         "curve_P1_vs_FROZEN": curve,
                         "pred_weight_a_W": boot(wa_w), "pred_weight_a_U": boot(wa_u),
                         "pred_weight_a_W_minus_U": boot(diff(wa_w, wa_u)),
                         "pred_dh_calm_W": boot(dh_w), "pred_dh_calm_U": boot(dh_u),
                         "h_pre_minus_other_W": boot(diff(hpre, hoth))},
           "means": {a: {"onsetE": float(np.mean(list(P1[a].values()))),
                         "past_last_winter": float(np.mean(list(P3[a].values()))),
                         "lifespan": float(np.mean(list(LS[a].values())))} for a in P1}}
    res["means"]["signature"] = {a: float(np.mean(list(SG[a].values()))) for a in SG}
    res["means"]["battery"] = {a: {k: float(np.mean(list(bat[a][k].values()))) for k in bat[a]} for a in bat}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))
    p, s = res["primary"], res["secondary"]
    md = ["# V2-16 analysis (frozen script)", "", "| arm (W) | energy at winter onset | alive past the last winter | lifespan |",
          "|---|---|---|---|"]
    md += [f"| {a} | {m['onsetE']:.1f} | {m['past_last_winter']:.3f} | {m['lifespan']:.0f} |"
           for a, m in res["means"].items() if a in P1]
    md += ["", "## Primaries (YES needs all four)",
           f"- P1 fill-up vs FROZEN (lower end > +10): {fmt(p['P1_fill_vs_FROZEN'], 1)}",
           f"- P2 season signature vs ANTIC-U (> 0): {fmt(p['P2_signature_vs_U'])}",
           f"- P3 alive past the last winter vs FROZEN (> 0): {fmt(p['P3_survival_vs_FROZEN'])}",
           f"- P4 fill-up vs FREE (> 0): {fmt(p['P4_fill_vs_FREE'], 1)}",
           f"- **YES: {p['YES']}**; inconclusive if no: {p['inconclusive_if_no']} ({fmt(p['P1_1M_minus_750k'], 1)})",
           "", "## Secondaries",
           f"- Probes: AO {fmt(s['probe_AO'], 1)}; WO {fmt(s['probe_WO'], 1)}; AO - WO {fmt(s['probe_AO_minus_WO'], 1)}; "
           f"anticipation by probes: {s['anticipation_by_probes']}",
           f"- Predictor weight on a: W {fmt(s['pred_weight_a_W'], 2)}; U {fmt(s['pred_weight_a_U'], 2)}; W - U "
           f"{fmt(s['pred_weight_a_W_minus_U'], 2)}",
           f"- h(a=1) - h(a=0), calm: W {fmt(s['pred_dh_calm_W'], 4)}; U {fmt(s['pred_dh_calm_U'], 4)}",
           f"- h before winter minus other times (W test lives): {fmt(s['h_pre_minus_other_W'], 4)}",
           f"- vs FREE: P3 {fmt(s['P3_vs_FREE'])}; lifespan {fmt(s['lifespan_vs_FREE'], 0)}",
           f"- No loss vs FROZEN: home {fmt(s['no_loss_vs_FROZEN']['home'])}; A5s {fmt(s['no_loss_vs_FROZEN']['A5s'])}; "
           f"R2 {fmt(s['no_loss_vs_FROZEN']['R2'])}; ok {s['no_loss_ok']}",
           f"- No loss vs FREE: home {fmt(s['no_loss_vs_FREE']['home'])}; A5s {fmt(s['no_loss_vs_FREE']['A5s'])}",
           "- P1 curve vs FROZEN: " + "; ".join(f"{(k or '_1M')[1:]} {fmt(v, 1)}" for k, v in s["curve_P1_vs_FROZEN"].items()),
           f"- Signatures (means): {json.dumps({k: round(v, 4) for k, v in res['means']['signature'].items()})}"]
    (OUT / "analysis.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
