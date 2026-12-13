"""V2-22's frozen analysis (questions.md, V222-frozen), written and committed before any study data.
Per seed values from output/test/{ARM}_{SEED}_{CK}.json; paired by seed; bootstrap over seeds (10,000, seed 0).
  python analyse_v222.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT = HERE / "output"
ARMS = ("EDGE", "RANDOM-FOOD", "HOME")
CKS = ("A500", "B50", "B150", "B250")
SEEDS = range(1, 17)
DOSES = ("0.25", "0.5", "1.0")


def boot(d):
    x = np.array([v for v in d.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x)),
            "plus": int((x > 0).sum()), "minus": int((x < 0).sum())}


def load(arm, seed, ck):
    p = OUT / "test" / f"{arm}_{seed}_{ck}.json"
    return json.loads(p.read_text()) if p.exists() else None


def get(r, path):
    for k in path:
        if r is None:
            return None
        r = r.get(k) if isinstance(r, dict) else None
    return r


def diff(a, b, ck, path):
    out = {}
    for s in SEEDS:
        x, y = get(load(a, s, ck), path), get(load(b, s, ck), path)
        out[s] = None if x is None or y is None else x - y
    return out


def means(arm, ck, path):
    vals = [get(load(arm, s, ck), path) for s in SEEDS]
    vals = [v for v in vals if v is not None]
    return float(np.mean(vals)) if vals else None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"primary": {}, "ladder": {}, "means": {}, "reader": {}, "norms": {}, "training": {}, "sensitivity": {}}
    fw = ("home", "frontier_ward")
    res["primary"] = boot(diff("EDGE", "RANDOM-FOOD", "B250", fw))
    res["primary_pass"] = bool(res["primary"] and res["primary"]["lo"] > 0)
    for ck in CKS:
        res["ladder"][ck] = {"EDGE-RANDOM": boot(diff("EDGE", "RANDOM-FOOD", ck, fw)),
                             "EDGE-HOME": boot(diff("EDGE", "HOME", ck, fw)),
                             "RANDOM-HOME": boot(diff("RANDOM-FOOD", "HOME", ck, fw)),
                             "blocked EDGE-RANDOM": boot(diff("EDGE", "RANDOM-FOOD", ck, ("home", "blocked"))),
                             "natural detour EDGE-RANDOM": boot(diff("EDGE", "RANDOM-FOOD", ck, ("home", "natural_detour"))),
                             "cost": {d: boot(diff("EDGE", "RANDOM-FOOD", ck, ("cost", d, "entries_per_1000_sated")))
                                      for d in DOSES}}
        for arm in ARMS:
            res["means"].setdefault(arm, {})[ck] = {
                "frontier_ward": means(arm, ck, fw), "blocked": means(arm, ck, ("home", "blocked")),
                "n_sated": means(arm, ck, ("home", "n_sated")),
                **{f"cost {d}": means(arm, ck, ("cost", d, "entries_per_1000_sated")) for d in DOSES}}
            res["reader"].setdefault(arm, {})[ck] = {k: means(arm, ck, ("home", k))
                                                     for k in ("c1", "c2", "c2_c0", "c2_c1", "need", "curious", "hshare")}
            res["norms"].setdefault(arm, {})[ck] = {k: means(arm, ck, ("norms", k)) for k in ("W0+ring", "Wc", "Ws")}
        res["reader"].setdefault("EDGE-RANDOM", {})[ck] = {
            k: boot(diff("EDGE", "RANDOM-FOOD", ck, ("home", k))) for k in ("c1", "c2")}
        res["norms"].setdefault("EDGE-RANDOM", {})[ck] = {
            k: boot(diff("EDGE", "RANDOM-FOOD", ck, ("norms", k))) for k in ("W0+ring", "Wc", "Ws")}
    # training logs: meals, eaten share, exposure, TD error after exposure
    tl = {}
    for arm in ARMS:
        for s in SEEDS:
            p = OUT / f"trainlog_{arm}_{s}.json"
            if p.exists():
                tl.setdefault(arm, {})[s] = json.loads(p.read_text())
    for arm, d in tl.items():
        A = [v["A"] for v in d.values()]
        Bp = [v["B"] for v in d.values()]
        res["training"][arm] = {
            "seeds": len(d), "meals_A": float(np.mean([a["meals"] for a in A])),
            "eaten_share_A": float(np.mean([a["eaten"] / a["spawned"] for a in A if a["spawned"]])) if any(a["spawned"] for a in A) else None,
            "spawn_stale_A": float(np.mean([a["spawn_stale_mean"] for a in A if a["spawn_stale_mean"] is not None])) if any(a["spawn_stale_mean"] is not None for a in A) else None,
            "meals_B": float(np.mean([b["meals"] for b in Bp])), "exposure_B": float(np.mean([b["exposure"] for b in Bp])),
            "exp_td_B": float(np.mean([b["exp_td"] for b in Bp if b["exp_td"] is not None])) if any(b["exp_td"] is not None for b in Bp) else None,
            "machines": sorted({v["machine"]["node"] for v in d.values()})}
    # sensitivity: the primary adjusted for phase-B exposure (OLS slope of the seed difference on the exposure difference)
    if "EDGE" in tl and "RANDOM-FOOD" in tl:
        prim = diff("EDGE", "RANDOM-FOOD", "B250", fw)
        xs, ys = [], {}
        for s in SEEDS:
            if prim.get(s) is not None and s in tl["EDGE"] and s in tl["RANDOM-FOOD"]:
                ys[s] = prim[s]
                xs.append(tl["EDGE"][s]["B"]["exposure"] - tl["RANDOM-FOOD"][s]["B"]["exposure"])
        if len(ys) >= 3:
            x = np.array(xs, float)
            y = np.array(list(ys.values()), float)
            xc = x - x.mean()
            beta = float((xc * (y - y.mean())).sum() / max((xc ** 2).sum(), 1e-12))
            adj = {s: float(v - beta * xi) for (s, v), xi in zip(ys.items(), xc)}
            res["sensitivity"] = {"beta": beta, "adjusted": boot(adj)}
    (OUT / "analysis.json").write_text(json.dumps(res, indent=1))

    def f(d):
        return "n/a" if not d else f"{d['mean']:+.4f} [{d['lo']:+.4f}, {d['hi']:+.4f}] ({d['plus']}+/{d['minus']}- of {d['n']})"
    L = ["# V2-22 analysis (frozen script)", "",
         f"**PRIMARY: sated frontier-ward probability at B250, EDGE − RANDOM-FOOD: {f(res['primary'])} -> "
         f"{'RETAINED PREFERENCE UNDER EXTINCTION' if res['primary_pass'] else 'not retained'}**", ""]
    if res["sensitivity"]:
        L.append(f"- Sensitivity (adjusted for phase-B exposure, slope {res['sensitivity']['beta']:+.5f}): {f(res['sensitivity']['adjusted'])}")
    L += ["", "## The ladder (EDGE − RANDOM-FOOD unless named)", "| checkpoint | frontier pull | EDGE − HOME | RANDOM − HOME | blocked route | natural detour | cost 0.25 | cost 0.5 | cost 1.0 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for ck in CKS:
        v = res["ladder"][ck]
        L.append(f"| {ck} | {f(v['EDGE-RANDOM'])} | {f(v['EDGE-HOME'])} | {f(v['RANDOM-HOME'])} | {f(v['blocked EDGE-RANDOM'])} | "
                 f"{f(v['natural detour EDGE-RANDOM'])} | " + " | ".join(f(v["cost"][d]) for d in DOSES) + " |")
    L += ["", "## Means per arm"]
    for arm in ARMS:
        for ck in CKS:
            L.append(f"- {arm} {ck}: " + ", ".join(f"{k} {v:.4f}" if isinstance(v, float) else f"{k} n/a"
                                                  for k, v in res["means"][arm][ck].items()))
    L += ["", "## Reader (V2-21) and storage"]
    for arm in ARMS:
        for ck in CKS:
            r, n = res["reader"][arm][ck], res["norms"][arm][ck]
            L.append(f"- {arm} {ck}: " + ", ".join(f"{k} {v:+.4f}" if isinstance(v, float) else f"{k} n/a" for k, v in r.items())
                     + " | norms " + ", ".join(f"{k} {v:.3f}" if isinstance(v, float) else f"{k} n/a" for k, v in n.items()))
    for ck in CKS:
        L.append(f"- EDGE − RANDOM {ck}: C1 {f(res['reader']['EDGE-RANDOM'][ck]['c1'])}; C2 {f(res['reader']['EDGE-RANDOM'][ck]['c2'])}; "
                 + "; ".join(f"{k} {f(v)}" for k, v in res["norms"]["EDGE-RANDOM"][ck].items()))
    L += ["", "## Training logs"]
    for arm, v in res["training"].items():
        L.append(f"- {arm}: " + ", ".join(f"{k} {x}" for k, x in v.items()))
    (OUT / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
