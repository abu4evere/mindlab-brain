"""V2-23's frozen analysis (questions.md, V223-frozen), written and committed before any study data.
Per seed: the mean over its 50 lives (onset energy pooled over every winter reached alive; autumn-end energy pooled
likewise; calm energy and felt hunger by phase: mean over the lives that have a value). Paired by seed; bootstrap over
the 16 seeds (10,000, seed 0).
  python analyse_v223.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
OUT = HERE / "output"
SEEDS = range(1, 17)
ARMS = ("ONE", "MULTI", "SLOW")


def boot(d):
    x = np.array([v for v in d.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x)),
            "plus": int((x > 0).sum()), "minus": int((x < 0).sum())}


def lives(path):
    if not path.exists():
        return []
    out = {}
    for line in open(path):
        if line.strip():
            d = json.loads(line)
            out[d["land"]] = d
    return list(out.values())


def per_seed(arm, cond, measure, base=None):
    """measure: onset, aut_end, past, lifespan, calm, h_late, h_calm. base: an alternative folder and arm name."""
    res = {}
    for s in SEEDS:
        path = (base[0] / "test" / f"{cond}_{base[1]}_{s}.jsonl") if base else OUT / "test" / f"{cond}_{arm}_{s}.jsonl"
        ls = lives(path)
        if not ls:
            res[s] = None
            continue
        if measure == "onset":
            v = [e for l in ls for e in l["onsetE"]]
        elif measure == "aut_end":
            v = [e for l in ls for e in l["aut_endE"]]
        elif measure == "past":
            v = [l["past_last_winter"] for l in ls]
        elif measure == "lifespan":
            v = [l["lifespan"] for l in ls]
        elif measure == "calm":
            v = [l["calmE"] for l in ls if l.get("calmE") is not None]
        elif measure in ("h_late", "h_calm"):
            k = measure[2:]
            v = [l["h_by_phase"][k] for l in ls if k in l.get("h_by_phase", {})]
        res[s] = float(np.mean(v)) if v else None
    return res


def diff(a, b):
    return {s: None if a.get(s) is None or b.get(s) is None else a[s] - b[s] for s in SEEDS}


def mean(d):
    v = [x for x in d.values() if x is not None]
    return float(np.mean(v)) if v else None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {}
    on = {a: {c: per_seed(a, c, "onset") for c in ("W", "SHORT", "SHORT-WO")} for a in ARMS}
    res["primary"] = {"MULTI-SLOW": boot(diff(on["MULTI"]["SHORT"], on["SLOW"]["SHORT"])),
                      "MULTI-ONE": boot(diff(on["MULTI"]["SHORT"], on["ONE"]["SHORT"]))}
    res["primary_pass"] = bool(all(v and v["lo"] > 0 for v in res["primary"].values()))
    # anticipation (SHORT probes), each arm vs ONE
    ae = {a: per_seed(a, "SHORT-AO", "aut_end") for a in ARMS}
    res["anticipation"] = {}
    for a in ("MULTI", "SLOW"):
        ao, wo = diff(ae[a], ae["ONE"]), diff(on[a]["SHORT-WO"], on["ONE"]["SHORT-WO"])
        r = {"AO gain": boot(ao), "WO gain": boot(wo), "AO-WO": boot(diff(ao, wo))}
        r["anticipation"] = bool(r["AO gain"] and r["AO gain"]["lo"] > 0 and r["AO-WO"] and r["AO-WO"]["lo"] > 0)
        res["anticipation"][a] = r
    # no loss in W; survival; calm energy
    res["W"] = {"MULTI-ONE onset": boot(diff(on["MULTI"]["W"], on["ONE"]["W"])),
                "SLOW-ONE onset": boot(diff(on["SLOW"]["W"], on["ONE"]["W"]))}
    res["W"]["no_loss"] = bool(res["W"]["MULTI-ONE onset"] and res["W"]["MULTI-ONE onset"]["lo"] > -10)
    pa = {a: {c: per_seed(a, c, "past") for c in ("W", "SHORT")} for a in ARMS}
    cm = {a: {c: per_seed(a, c, "calm") for c in ("W", "SHORT")} for a in ARMS}
    res["secondary"] = {
        f"{c} past {x}-{y}": boot(diff(pa[x][c], pa[y][c])) for c in ("W", "SHORT") for x, y in (("MULTI", "ONE"), ("MULTI", "SLOW"))}
    res["secondary"].update({f"{c} calm MULTI-ONE": boot(diff(cm["MULTI"][c], cm["ONE"][c])) for c in ("W", "SHORT")})
    res["secondary"]["SHORT onset SLOW-ONE"] = boot(diff(on["SLOW"]["SHORT"], on["ONE"]["SHORT"]))
    # clamps
    res["clamps"] = {}
    for full, cl in (("MULTI", "MULTI-no25"), ("MULTI", "MULTI-no100"), ("MULTI", "MULTI-no400"), ("MULTI", "MULTI-swap"),
                     ("SLOW", "SLOW-no1600")):
        r = {}
        for meas, cond in (("onset", "SHORT"), ("h_late", "SHORT"), ("aut_end", "SHORT-AO")):
            r[f"{cond} {meas}"] = boot(diff(per_seed(full, cond, meas), per_seed(cl, cond, meas)))
        res["clamps"][f"{full} − {cl}"] = r
    # pipeline check: ONE vs V2-17's saved ANTIC2R (V2-17 W tests; V2-20 SHORT tests)
    v217 = {"W": per_seed(None, "W", "onset", base=(MIND / "brain_v2" / "V217" / "output", "ANTIC2R")),
            "SHORT": per_seed(None, "SHORT", "onset", base=(MIND / "brain_v2" / "V220" / "output", "ANTIC2R"))}
    res["pipeline"] = {c: {"ONE": mean(on["ONE"][c]), "V2-17 ANTIC2R": mean(v217[c]),
                           "ONE-saved": boot(diff(on["ONE"][c], v217[c]))} for c in ("W", "SHORT")}
    # means and felt hunger
    res["means"] = {a: {c: {"onset": mean(on[a][c]) if c in on[a] else None,
                            "past": mean(pa[a][c]) if c in pa[a] else None,
                            "h_late": mean(per_seed(a, c, "h_late")), "h_calm": mean(per_seed(a, c, "h_calm"))}
                        for c in ("W", "SHORT")} for a in ARMS}
    # the memory's weights by time constant (descriptive)
    wts = {}
    for a in ("MULTI", "SLOW"):
        blocks = []
        for s in SEEDS:
            p = OUT / f"net_{a}_{s}.npz"
            if p.exists():
                z = np.load(p)
                w = z["mem_w"]
                blocks.append([float(np.abs(w[6 + 5 * i: 11 + 5 * i]).sum()) for i in range(3)])
        if blocks:
            wts[a] = {"taus": [float(t) for t in np.load(OUT / f"net_{a}_{SEEDS[0]}.npz")["taus"]],
                      "abs_weight_by_tau": [float(x) for x in np.mean(blocks, 0)]}
    res["weights"] = wts
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    def f(d):
        return "n/a" if not d else f"{d['mean']:+.2f} [{d['lo']:+.2f}, {d['hi']:+.2f}] ({d['plus']}+/{d['minus']}- of {d['n']})"
    L = ["# V2-23 analysis (frozen script)", "",
         f"**PRIMARY (SHORT onset energy; both must pass): MULTI − SLOW {f(res['primary']['MULTI-SLOW'])}; "
         f"MULTI − ONE {f(res['primary']['MULTI-ONE'])} -> {'A FASTER SENSE OF TOMORROW' if res['primary_pass'] else 'not shown'}**", "",
         "## Anticipation in SHORT (vs ONE)"]
    for a, r in res["anticipation"].items():
        L.append(f"- {a}: AO gain {f(r['AO gain'])}; WO gain {f(r['WO gain'])}; AO − WO {f(r['AO-WO'])} -> "
                 f"anticipation {r['anticipation']}")
    L += ["", f"## W: MULTI − ONE onset {f(res['W']['MULTI-ONE onset'])} (no loss: {res['W']['no_loss']}); "
              f"SLOW − ONE {f(res['W']['SLOW-ONE onset'])}", "", "## Secondaries"]
    L += [f"- {k}: {f(v)}" for k, v in res["secondary"].items()]
    L += ["", "## Clamps (full − clamped)"]
    for k, r in res["clamps"].items():
        L.append(f"- {k}: " + "; ".join(f"{m} {f(v)}" for m, v in r.items()))
    L += ["", "## Pipeline check: ONE vs V2-17's saved ANTIC2R"]
    for c, r in res["pipeline"].items():
        L.append(f"- {c}: ONE {r['ONE']}, saved {r['V2-17 ANTIC2R']}, difference {f(r['ONE-saved'])}")
    L += ["", "## Means per arm"]
    for a, d in res["means"].items():
        for c, r in d.items():
            L.append(f"- {a} {c}: " + ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} n/a" for k, v in r.items()))
    L += ["", f"## Memory weights by time constant (mean |w| per trace block): {res['weights']}"]
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
