"""V2-15 frozen analysis (questions.md, V215-frozen), written before any data.
  python analyse_v215.py pilot   -> L.json and output/pilot/pilot.md (the frozen rule for L)
  python analyse_v215.py         -> output/analysis.json and output/analysis.md
Per seed: the mean over its 50 test lives (pooled meal counts for the signature); paired by seed (1-16); percentile
bootstrap over the seeds, 10,000 resamples, 95%.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
TEST, TESTS, PILOT = OUT / "test", OUT / "tests", OUT / "pilot"
SEEDS = list(range(1, 17))
SEED = 20261210
L_LIST = (150, 165, 180, 195, 210)
TRAINED = ("FREE", "LONG", "FREE-U", "LONG-U")
TWIN = {"FREE": "FREE-U", "LONG": "LONG-U"}
SNAPS = ("_snap250k", "_snap500k", "_snap750k", "")


def rows(path, n=50):
    seen = {}
    for x in (json.loads(y) for y in Path(path).read_text().splitlines() if y.strip()):
        seen[x["land"]] = x
    assert len(seen) == n, (path, len(seen))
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


def per_seed(world, arm, f, tag=""):
    return {s: f(rows(TEST / f"{world}_{arm}_{s}{tag}.jsonl")) for s in SEEDS}


def battery(arm):
    res = {"home": {}, "A5s": {}, "R2": {}}
    for s in SEEDS:
        t = json.loads((TESTS / f"RMW_{arm}_{s}.json").read_text())["tests"]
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
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "level": level, "n": len(x),
            "pos": int((x > 0).sum()), "neg": int((x < 0).sum())}


def fmt(b, nd=3):
    return (f"{b['mean']:+.{nd}f} [{b['lo']:+.{nd}f}, {b['hi']:+.{nd}f}] "
            f"({b['pos']}+/{b['neg']}- of {b['n']})")


def pilot():
    """The frozen rule: the smallest L with O-FILL >= 0.90, O-FED <= 0.50, FROZEN (mean of seeds 1-4) <= 0.50."""
    table, chosen = [], None
    for L in L_LIST:
        fill = past(rows(PILOT / f"O-FILL_L{L}.jsonl"))
        fed = past(rows(PILOT / f"O-FED_L{L}.jsonl"))
        froz = float(np.mean([past(rows(PILOT / f"FROZEN-{s}_L{L}.jsonl")) for s in (1, 2, 3, 4)]))
        ok = fill >= 0.90 and fed <= 0.50 and froz <= 0.50
        table.append({"L": L, "O-FILL": fill, "O-FED": fed, "FROZEN": froz, "qualifies": ok,
                      "O-FILL_onsetE": onset(rows(PILOT / f"O-FILL_L{L}.jsonl")),
                      "O-FED_onsetE": onset(rows(PILOT / f"O-FED_L{L}.jsonl"))})
        if ok and chosen is None:
            chosen = L
    (HERE / "L.json").write_text(json.dumps({"L": chosen, "table": table}, indent=1))
    md = ["# V2-15 feasibility pilot (pilot lands 999101-999150; world W)", "",
          "| L | O-FILL past both winters | O-FED | FROZEN (seeds 1-4) | O-FILL energy at onset | O-FED energy at onset | qualifies |",
          "|---|---|---|---|---|---|---|"]
    md += [f"| {r['L']} | {r['O-FILL']:.3f} | {r['O-FED']:.3f} | {r['FROZEN']:.3f} | {r['O-FILL_onsetE']:.1f} | "
           f"{r['O-FED_onsetE']:.1f} | {'yes' if r['qualifies'] else 'no'} |" for r in table]
    md += ["", f"**Chosen L: {chosen}**" if chosen else "**No L qualifies: the study stops (frozen rule).**"]
    PILOT.mkdir(parents=True, exist_ok=True)
    (PILOT / "pilot.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


def main():
    res = {"means": {}, "primary": {}, "secondary": {}}
    P1 = {a: per_seed("W", a, onset) for a in ("FROZEN", "RULE", "FREE", "LONG")}
    P3 = {a: per_seed("W", a, past) for a in ("FROZEN", "RULE", "FREE", "LONG")}
    SG = {a: per_seed("W", a, signature) for a in ("FREE", "LONG")}
    SG.update({a: per_seed("U", a, signature) for a in ("FREE-U", "LONG-U")})
    AO = {a: per_seed("AO", a, autend) for a in ("FROZEN", "FREE", "LONG")}
    WO = {a: per_seed("WO", a, onset) for a in ("FROZEN", "FREE", "LONG")}
    bat = {a: battery(a) for a in ("FROZEN",) + TRAINED}
    for arm in ("FREE", "LONG"):
        p1 = boot(diff(P1[arm], P1["FROZEN"]))
        p2 = boot(diff(SG[arm], SG[TWIN[arm]]))
        p3 = boot(diff(P3[arm], P3["FROZEN"]))
        yes = p1["lo"] > 10.0 and p2["lo"] > 0.0 and p3["lo"] > 0.0
        gate = {k: boot(diff(bat[arm][k], bat["FROZEN"][k])) for k in ("home", "A5s", "R2")}
        gate_ok = gate["home"]["lo"] > -0.03 and gate["A5s"]["lo"] > -0.05 and gate["R2"]["lo"] > -0.05
        ao = boot(diff(AO[arm], AO["FROZEN"]))
        wo = boot(diff(WO[arm], WO["FROZEN"]))
        aw = boot({s: (AO[arm][s] - AO["FROZEN"][s]) - (WO[arm][s] - WO["FROZEN"][s]) for s in SEEDS})
        curve = {}
        for tag in SNAPS:
            src = P1[arm] if tag == "" else per_seed("W", arm, onset, tag)
            curve[tag or "_1M"] = boot(diff(src, P1["FROZEN"]))
        last = boot(diff(P1[arm], per_seed("W", arm, onset, "_snap750k")))
        res["primary"][arm] = {"P1_fill_vs_FROZEN": p1, "P2_signature_vs_U": p2, "P3_survival_vs_FROZEN": p3,
                               "YES": yes, "no_loss": gate, "no_loss_ok": gate_ok,
                               "probe_AO_vs_FROZEN": ao, "probe_WO_vs_FROZEN": wo, "probe_AO_minus_WO": aw,
                               "anticipation_by_probes": ao["lo"] > 0 and aw["lo"] > 0,
                               "curve_P1": curve, "P1_1M_minus_750k": last,
                               "inconclusive_if_no": (not yes) and last["lo"] > 0}
    for arm in ("FREE-U", "LONG-U"):
        res["secondary"][f"{arm}_no_loss"] = {k: boot(diff(bat[arm][k], bat["FROZEN"][k])) for k in ("home", "A5s", "R2")}
    res["secondary"]["RULE_P1_vs_FROZEN"] = boot(diff(P1["RULE"], P1["FROZEN"]))
    res["secondary"]["RULE_P3_vs_FROZEN"] = boot(diff(P3["RULE"], P3["FROZEN"]))
    res["secondary"]["LONG_minus_FREE_P1"] = boot(diff(P1["LONG"], P1["FREE"]))
    for a in ("FROZEN", "RULE", "FREE", "LONG"):
        lv = [r for s in SEEDS for r in rows(TEST / f"W_{a}_{s}.jsonl")]
        res["means"][a] = {"onsetE": onset(lv), "past_last_winter": past(lv),
                           "survived": float(np.mean([r["survived"] for r in lv])),
                           "winters_reached_per_life": float(np.mean([r["winters_reached"] for r in lv])),
                           "died_before_first_winter": float(np.mean([r["winters_reached"] == 0 for r in lv]))}
    res["means"]["signature"] = {a: float(np.mean(list(SG[a].values()))) for a in SG}
    res["means"]["battery"] = {a: {k: float(np.mean(list(bat[a][k].values()))) for k in bat[a]} for a in bat}
    logs = {}
    for a in TRAINED:
        tl = [json.loads((OUT / f"trainlog_{a}_{s}.json").read_text()) for s in SEEDS]
        logs[a] = {"Wa_norm": float(np.mean([t["log"][-1]["Wa_norm"] for t in tl])),
                   "planner_gamma": float(np.mean([t["log"][-1]["planner_gamma"] for t in tl])),
                   "machines": sorted({t["machine"]["node"] for t in tl})}
    res["secondary"]["trainlogs"] = logs
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))
    md = ["# V2-15 analysis (frozen script)", "", "| arm (W) | energy at winter onset | alive past the last winter | whole life | died before winter 1 |",
          "|---|---|---|---|---|"]
    for a in ("FROZEN", "RULE", "FREE", "LONG"):
        m = res["means"][a]
        md.append(f"| {a} | {m['onsetE']:.1f} | {m['past_last_winter']:.3f} | {m['survived']:.3f} | "
                  f"{m['died_before_first_winter']:.3f} |")
    for arm in ("LONG", "FREE"):
        p = res["primary"][arm]
        md += ["", f"## {arm}{' (the study primary)' if arm == 'LONG' else ' (secondary, same reading)'}",
               f"- P1 fill-up vs FROZEN (needs lower end > +10): {fmt(p['P1_fill_vs_FROZEN'], 1)}",
               f"- P2 season signature vs {TWIN[arm]} (needs > 0): {fmt(p['P2_signature_vs_U'])}",
               f"- P3 alive past the last winter vs FROZEN (needs > 0): {fmt(p['P3_survival_vs_FROZEN'])}",
               f"- **YES: {p['YES']}**; inconclusive if no (still rising 750k -> 1M): {p['inconclusive_if_no']} "
               f"({fmt(p['P1_1M_minus_750k'], 1)})",
               f"- No loss: home {fmt(p['no_loss']['home'])}; A5s {fmt(p['no_loss']['A5s'])}; R2 "
               f"{fmt(p['no_loss']['R2'])}; ok: {p['no_loss_ok']}",
               f"- Probes: AO {fmt(p['probe_AO_vs_FROZEN'], 1)}; WO {fmt(p['probe_WO_vs_FROZEN'], 1)}; AO - WO "
               f"{fmt(p['probe_AO_minus_WO'], 1)}; anticipation by probes: {p['anticipation_by_probes']}",
               "- P1 curve vs FROZEN: " + "; ".join(f"{k[1:]} {fmt(v, 1)}" for k, v in p["curve_P1"].items())]
    s = res["secondary"]
    md += ["", "## Secondary", f"- RULE vs FROZEN: P1 {fmt(s['RULE_P1_vs_FROZEN'], 1)}; P3 {fmt(s['RULE_P3_vs_FROZEN'])}",
           f"- LONG - FREE, P1: {fmt(s['LONG_minus_FREE_P1'], 1)}",
           f"- Signatures (means): {json.dumps({k: round(v, 4) for k, v in res['means']['signature'].items()})}",
           f"- Train logs: {json.dumps(s['trainlogs'])}"]
    (OUT / "analysis.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    pilot() if len(sys.argv) > 1 and sys.argv[1] == "pilot" else main()
