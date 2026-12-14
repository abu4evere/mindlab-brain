"""Step 4's frozen analysis (questions.md, CPP4-frozen), committed before any step 4 data.
C++ (fast/S4/output/test) against Python (brain_v2/V223/output/test), paired by seed, bootstrap over the 16 seeds
(10,000, seed 0).  python analyse_s4.py  -> output/analysis.json, output/analysis.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
CC = HERE / "output" / "test"
PY = MIND / "brain_v2" / "V223" / "output" / "test"
V217 = MIND / "brain_v2" / "V217" / "output" / "test"
SEEDS = range(1, 17)
ARMS = ("ONE", "MULTI", "SLOW")
M_ON, M_PAST = 5.0, 0.10


def lives(path):
    if not path.exists():
        return []
    out = {}
    for line in open(path):
        if line.strip():
            d = json.loads(line)
            out[d["land"]] = d
    return list(out.values())


def per_seed(folder, cond, tag, measure):
    res = {}
    for s in SEEDS:
        ls = lives(folder / f"{cond}_{tag}_{s}.jsonl")
        if not ls:
            res[s] = None
            continue
        if measure == "onset":
            v = [e for l in ls for e in l["onsetE"]]
        elif measure == "past":
            v = [l["past_last_winter"] for l in ls]
        elif measure == "aut_end":
            v = [e for l in ls for e in l["aut_endE"]]
        res[s] = float(np.mean(v)) if v else None
    return res


def diff(a, b):
    return {s: None if a.get(s) is None or b.get(s) is None else a[s] - b[s] for s in SEEDS}


def boot(d):
    x = np.array([v for v in d.values() if v is not None and np.isfinite(v)], float)
    if len(x) == 0:
        return None
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), size=(10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(x))}


def inside(b, margin):
    return bool(b is not None and b["n"] == 16 and -margin < b["lo"] and b["hi"] < margin)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    res = {"equivalence": {}, "contrasts": {}}
    for arm in ARMS:
        for cond in ("W", "SHORT"):
            for meas, margin in (("onset", M_ON), ("past", M_PAST)):
                b = boot(diff(per_seed(CC, cond, arm, meas), per_seed(PY, cond, arm, meas)))
                res["equivalence"][f"{arm} {cond} {meas}"] = {"c++ - python": b, "margin": margin,
                                                             "inside": inside(b, margin)}
    res["primary_pass"] = all(res["equivalence"][f"ONE {c} onset"]["inside"] for c in ("W", "SHORT"))
    res["secondaries_inside"] = sum(v["inside"] for k, v in res["equivalence"].items()
                                    if not (k.startswith("ONE") and k.endswith("onset")))
    for name, folder in (("python", PY), ("c++", CC)):
        on = {a: per_seed(folder, "SHORT", a, "onset") for a in ARMS}
        ao = {a: per_seed(folder, "SHORT-AO", a, "aut_end") for a in ARMS}
        wo = {a: per_seed(folder, "SHORT-WO", a, "onset") for a in ARMS}
        gain_ao, gain_wo = diff(ao["MULTI"], ao["ONE"]), diff(wo["MULTI"], wo["ONE"])
        res["contrasts"][name] = {"SHORT onset MULTI-SLOW": boot(diff(on["MULTI"], on["SLOW"])),
                                  "SHORT onset MULTI-ONE": boot(diff(on["MULTI"], on["ONE"])),
                                  "MULTI AO gain - WO gain": boot(diff(gain_ao, gain_wo))}
    res["yardstick python vs python (V2-17 ANTIC2R - V2-23 ONE, W onset)"] = boot(
        diff(per_seed(V217, "W", "ANTIC2R", "onset"), per_seed(PY, "W", "ONE", "onset")))
    res["yardstick python vs python (V2-17 ANTIC2R - V2-23 ONE, W past)"] = boot(
        diff(per_seed(V217, "W", "ANTIC2R", "past"), per_seed(PY, "W", "ONE", "past")))
    (HERE / "output").mkdir(exist_ok=True)
    (HERE / "output" / "analysis.json").write_text(json.dumps(res, indent=1))

    def f(b):
        return "n/a" if not b else f"{b['mean']:+.2f} [{b['lo']:+.2f}, {b['hi']:+.2f}] (n {b['n']})"
    L = ["# Step 4 analysis (frozen script)", "",
         f"**PRIMARY (ONE onset energy, C++ - Python, inside ±{M_ON:g} in W and SHORT): "
         f"{'SAME RESULTS' if res['primary_pass'] else 'not shown'}**", "", "## Equivalence (C++ - Python, paired by seed)"]
    for k, v in res["equivalence"].items():
        L.append(f"- {k}: {f(v['c++ - python'])}, margin ±{v['margin']:g} -> {'inside' if v['inside'] else 'OUTSIDE'}")
    L += ["", f"Secondaries inside their margins: {res['secondaries_inside']} of {len(res['equivalence']) - 2}", "",
          "## V2-23's contrasts on each engine (descriptive)"]
    for name, c in res["contrasts"].items():
        L.append(f"- {name}: " + "; ".join(f"{k} {f(b)}" for k, b in c.items()))
    L += ["", "## Yardstick: Python against Python"]
    L += [f"- {k}: {f(v)}" for k, v in res.items() if k.startswith("yardstick")]
    (HERE / "output" / "analysis.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
