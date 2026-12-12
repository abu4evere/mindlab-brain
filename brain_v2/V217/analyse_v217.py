"""V2-17 frozen analysis (questions.md, V217-frozen), written before any data.
  python analyse_v217.py gate   -> output/gate/gate.json, gate.md (G1, G2, G3; PASS starts the main runs)
  python analyse_v217.py        -> output/analysis.json, analysis.md
FROZEN and FREE are V2-15's outputs, ANTIC is V2-16's. Per seed the mean over 50 test lives (pooled meal counts for the
signature); paired by seed 1-16; percentile bootstrap over seeds, 10,000 resamples, 95%.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
SRC = {"FROZEN": HERE.parent / "V215" / "output", "FREE": HERE.parent / "V215" / "output",
       "ANTIC": HERE.parent / "V216" / "output"}
SEEDS = list(range(1, 17))
SEED = 20261212
GATE_SEEDS = (1, 2, 3, 4)


def gate():
    rows, g1, g2, g3 = [], True, True, True
    for s in GATE_SEEDS:
        ev = json.loads((OUT / "gate" / f"eval_{s}.json").read_text())
        be = json.loads((OUT / "gate" / f"behave_{s}.json").read_text())
        W, U = ev["W"], ev["U"]
        a = W["late"] - W["early"] > 0
        b = W["late"] > U["late"]
        c = be["clamped"] > be["plain"]
        d = W["calm"] < W["late"]
        g1, g2, g3 = g1 and a and b, g2 and c, g3 and d
        rows.append({"seed": s, "W_late": W["late"], "W_early": W["early"], "W_calm": W["calm"],
                     "W_winter": W.get("winter"), "U_late": U["late"], "behave_plain": be["plain"],
                     "behave_clamped": be["clamped"], "w_a_W": W["w"][4], "w_atrace_W": W["w"][9],
                     "w_a_U": U["w"][4], "w_atrace_U": U["w"][9]})
    res = {"G1_prediction": g1, "G2_behaviour": g2, "G3_specificity": g3, "PASS": g1 and g2 and g3, "seeds": rows}
    (OUT / "gate" / "gate.json").write_text(json.dumps(res, indent=1))
    md = ["# V2-17 gate (frozen rule; seeds 1-4, held-out pilot lives, memory frozen)", "",
          "| seed | W late | W early | W calm | U late | meals above setpoint /1000: plain -> clamped | weight a / a~ (W) | weight a / a~ (U) |",
          "|---|---|---|---|---|---|---|---|"]
    md += [f"| {r['seed']} | {r['W_late']:.4f} | {r['W_early']:.4f} | {r['W_calm']:.4f} | {r['U_late']:.4f} | "
           f"{r['behave_plain']:.2f} -> {r['behave_clamped']:.2f} | {r['w_a_W']:+.2f} / {r['w_atrace_W']:+.2f} | "
           f"{r['w_a_U']:+.2f} / {r['w_atrace_U']:+.2f} |" for r in rows]
    md += ["", f"- G1 prediction (late > early in W, and W late > U late, all seeds): **{g1}**",
           f"- G2 behaviour (clamped h raises meals above the setpoint, all seeds): **{g2}**",
           f"- G3 specificity (W calm < W late, all seeds): **{g3}**",
           f"- **GATE: {'PASS: the main runs start' if res['PASS'] else 'FAIL: the study stops and returns to the creator'}**"]
    (OUT / "gate" / "gate.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def rows(world, arm, s, tag=""):
    seen = {}
    p = SRC.get(arm, OUT) / "test" / f"{world}_{arm}_{s}{tag}.jsonl"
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


def died_out(lv):
    """Amendment A1 (12 Dec, before the main data were read): computed the same way for every arm from fields all
    files share (V2-15's files have no died_outside_winter field): died = not survived; outside winter = the step of
    death t (= lifespan) is not in any [w0, w0 + L)."""
    return float(np.mean([(not r["survived"]) and not any(w0 <= r["lifespan"] < w0 + r["L"] for w0 in r["wins"])
                          for r in lv]))


def hph(lv, k):
    v = [r["h_by_phase"][k] for r in lv if k in r.get("h_by_phase", {})]
    return float(np.mean(v)) if v else float("nan")


def per(world, arm, f, tag=""):
    return {s: f(rows(world, arm, s, tag)) for s in SEEDS}


def battery(arm):
    res = {"home": {}, "A5s": {}, "R2": {}}
    for s in SEEDS:
        t = json.loads((SRC.get(arm, OUT) / "tests" / f"RMW_{arm}_{s}.json").read_text())["tests"]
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


def mem_w(arm, i):
    out = {}
    for s in SEEDS:
        with np.load(OUT / f"net_{arm}_{s}.npz") as z:
            out[s] = float(z["mem_w"][i])
    return out


def main():
    P1 = {a: per("W", a, onset) for a in ("FROZEN", "FREE", "ANTIC", "ANTIC2", "ANTIC2R")}
    P3 = {a: per("W", a, past) for a in ("FROZEN", "FREE", "ANTIC", "ANTIC2", "ANTIC2R")}
    LS = {a: per("W", a, life) for a in ("FROZEN", "FREE", "ANTIC2", "ANTIC2R")}
    SG = {"ANTIC2": per("W", "ANTIC2", signature), "ANTIC2-U": per("U", "ANTIC2-U", signature),
          "ANTIC2R": per("W", "ANTIC2R", signature), "ANTIC2R-U": per("U", "ANTIC2R-U", signature)}
    AO = {a: per("AO", a, autend) for a in ("FROZEN", "ANTIC2", "ANTIC2R")}
    WO = {a: per("WO", a, onset) for a in ("FROZEN", "ANTIC2", "ANTIC2R")}
    bat = {a: battery(a) for a in ("FROZEN", "FREE", "ANTIC2", "ANTIC2-U", "ANTIC2R", "ANTIC2R-U")}
    res = {"primary": {}, "secondary": {}, "means": {}}
    for arm in ("ANTIC2", "ANTIC2R"):
        p1 = boot(diff(P1[arm], P1["FROZEN"]))
        p2 = boot(diff(SG[arm], SG[arm + "-U"]))
        p3 = boot(diff(P3[arm], P3["FROZEN"]))
        p4 = boot(diff(P1[arm], P1["FREE"]))
        last = boot(diff(P1[arm], per("W", arm, onset, "_snap750k")))
        yes = p1["lo"] > 10 and p2["lo"] > 0 and p3["lo"] > 0 and p4["lo"] > 0
        ao, wo = boot(diff(AO[arm], AO["FROZEN"])), boot(diff(WO[arm], WO["FROZEN"]))
        aw = boot({s: (AO[arm][s] - AO["FROZEN"][s]) - (WO[arm][s] - WO["FROZEN"][s]) for s in SEEDS})
        late = per("W", arm, lambda lv: hph(lv, "late"))
        calm = per("W", arm, lambda lv: hph(lv, "calm"))
        lateU = per("U", arm + "-U", lambda lv: hph(lv, "late"))
        res["primary"][arm] = {
            "P1_fill_vs_FROZEN": p1, "P2_signature_vs_U": p2, "P3_survival_vs_FROZEN": p3, "P4_fill_vs_FREE": p4,
            "YES": yes, "P1_1M_minus_750k": last, "inconclusive_if_no": (not yes) and last["lo"] > 0,
            "probe_AO": ao, "probe_WO": wo, "probe_AO_minus_WO": aw,
            "anticipation_by_probes": ao["lo"] > 0 and aw["lo"] > 0,
            "vs_ANTIC_P1": boot(diff(P1[arm], P1["ANTIC"])), "vs_ANTIC_P3": boot(diff(P3[arm], P3["ANTIC"])),
            "lifespan_vs_FREE": boot(diff(LS[arm], LS["FREE"])),
            "died_outside_winter_vs_FROZEN": boot(diff(per("W", arm, died_out), per("W", "FROZEN", died_out))),
            "h_late_minus_calm_W": boot(diff(late, calm)), "h_late_W_minus_U": boot(diff(late, lateU)),
            "mem_weight_a_W": boot(mem_w(arm, 4)), "mem_weight_atrace_W": boot(mem_w(arm, 9)),
            "mem_weight_a_U": boot(mem_w(arm + "-U", 4)), "mem_weight_atrace_U": boot(mem_w(arm + "-U", 9)),
            "no_loss_vs_FROZEN": {k: boot(diff(bat[arm][k], bat["FROZEN"][k])) for k in ("home", "A5s", "R2")},
            "no_loss_vs_FREE": {k: boot(diff(bat[arm][k], bat["FREE"][k])) for k in ("home", "A5s", "R2")}}
        g = res["primary"][arm]["no_loss_vs_FROZEN"]
        res["primary"][arm]["no_loss_ok"] = g["home"]["lo"] > -0.03 and g["A5s"]["lo"] > -0.05 and g["R2"]["lo"] > -0.05
    res["secondary"]["ANTIC2R_minus_ANTIC2_P1"] = boot(diff(P1["ANTIC2R"], P1["ANTIC2"]))
    res["secondary"]["ANTIC2R_minus_ANTIC2_P3"] = boot(diff(P3["ANTIC2R"], P3["ANTIC2"]))
    for a in P1:
        res["means"][a] = {"onsetE": float(np.mean(list(P1[a].values()))),
                           "past_last_winter": float(np.mean(list(P3[a].values())))}
    res["means"]["signature"] = {a: float(np.mean(list(SG[a].values()))) for a in SG}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))
    md = ["# V2-17 analysis (frozen script)", "", "| arm (W) | energy at winter onset | alive past the last winter |",
          "|---|---|---|"] + [f"| {a} | {m['onsetE']:.1f} | {m['past_last_winter']:.3f} |"
                               for a, m in res["means"].items() if a in P1]
    for arm in ("ANTIC2", "ANTIC2R"):
        p = res["primary"][arm]
        md += ["", f"## {arm}{' (the planned primary)' if arm == 'ANTIC2' else ' (the council arm: felt hunger also hurts)'}",
               f"- P1 fill-up vs FROZEN (> +10): {fmt(p['P1_fill_vs_FROZEN'], 1)}",
               f"- P2 signature vs {arm}-U (> 0): {fmt(p['P2_signature_vs_U'])}",
               f"- P3 alive past the last winter vs FROZEN (> 0): {fmt(p['P3_survival_vs_FROZEN'])}",
               f"- P4 fill-up vs FREE (> 0): {fmt(p['P4_fill_vs_FREE'], 1)}",
               f"- **YES: {p['YES']}**; inconclusive if no: {p['inconclusive_if_no']} ({fmt(p['P1_1M_minus_750k'], 1)})",
               f"- Probes: AO {fmt(p['probe_AO'], 1)}; WO {fmt(p['probe_WO'], 1)}; AO - WO {fmt(p['probe_AO_minus_WO'], 1)}; "
               f"anticipation by probes: {p['anticipation_by_probes']}",
               f"- Memory: weight on a W {fmt(p['mem_weight_a_W'], 2)}, U {fmt(p['mem_weight_a_U'], 2)}; on a~ W "
               f"{fmt(p['mem_weight_atrace_W'], 2)}, U {fmt(p['mem_weight_atrace_U'], 2)}",
               f"- h late autumn - calm (W): {fmt(p['h_late_minus_calm_W'], 4)}; late autumn W - U: {fmt(p['h_late_W_minus_U'], 4)}",
               f"- vs V2-16's ANTIC: P1 {fmt(p['vs_ANTIC_P1'], 1)}; P3 {fmt(p['vs_ANTIC_P3'])}",
               f"- Deaths outside winter vs FROZEN: {fmt(p['died_outside_winter_vs_FROZEN'])}",
               f"- No loss vs FROZEN: home {fmt(p['no_loss_vs_FROZEN']['home'])}; A5s {fmt(p['no_loss_vs_FROZEN']['A5s'])}; "
               f"R2 {fmt(p['no_loss_vs_FROZEN']['R2'])}; ok {p['no_loss_ok']}",
               f"- No loss vs FREE: home {fmt(p['no_loss_vs_FREE']['home'])}; A5s {fmt(p['no_loss_vs_FREE']['A5s'])}"]
    md += ["", "## Secondary", f"- ANTIC2R - ANTIC2: P1 {fmt(res['secondary']['ANTIC2R_minus_ANTIC2_P1'], 1)}; "
           f"P3 {fmt(res['secondary']['ANTIC2R_minus_ANTIC2_P3'])}",
           f"- Signatures (means): {json.dumps({k: round(v, 4) for k, v in res['means']['signature'].items()})}"]
    (OUT / "analysis.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    gate() if len(sys.argv) > 1 and sys.argv[1] == "gate" else main()
