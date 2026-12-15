"""Step 5 analysis (frozen before data; S5/questions.md). Per seed: survival over 50 test lives of the kept copy (CS).
Primary: fresh-land survival C++ - Python, paired by seed (1-16), 95% percentile bootstrap (10,000, default_rng(0)),
inside +-0.03 -> SAME. Secondaries: test-land survival (+-0.03), training measures (descriptive).
Raw files: S5/output/test_{fresh_}{ENGINE}_{seed}.json (ENGINE in C, PY), lists of life measures with "survived";
S5/output/C/C_{seed}_meta.json and V28's BEST_{seed}_meta.json.   python analyse_s5.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
O = HERE / "output"
V28 = HERE.parents[1] / "brain_v2" / "V28" / "output"
SEEDS = range(1, 17)


def surv(kind, eng, s):
    lv = json.loads((O / f"test_{'fresh_' if kind == 'fresh' else ''}{eng}_{s}.json").read_text())
    return float(np.mean([x["survived"] for x in lv]))


def boot(x):
    x = np.asarray(x, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x)}


def main():
    res = {}
    for kind in ("fresh", "test"):
        c = np.array([surv(kind, "C", s) for s in SEEDS])
        p = np.array([surv(kind, "PY", s) for s in SEEDS])
        b = boot(c - p)
        res[kind] = {"C": float(c.mean()), "PY": float(p.mean()), "diff": b, "inside": -0.03 < b["lo"] and b["hi"] < 0.03}
    meta = {}
    for s in SEEDS:
        mc = json.loads((O / "C" / f"C_{s}_meta.json").read_text())
        mp = json.loads((V28 / f"BEST_{s}_meta.json").read_text())
        meta[s] = {"cs_best": [mc.get("cs_best"), mp.get("cs_best")], "cs_step": [mc.get("cs_step"), mp.get("cs_step")]}
    res["meta"] = meta
    res["verdict"] = "SAME" if res["fresh"]["inside"] else "NOT SHOWN THE SAME"
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    for kind in ("fresh", "test"):
        r = res[kind]
        print(f"{kind}: C++ {r['C']:.3f}, Python {r['PY']:.3f}; C++ - Python {r['diff']['mean']:+.3f} "
              f"[{r['diff']['lo']:+.3f}, {r['diff']['hi']:+.3f}] inside +-0.03: {r['inside']}")
    print("VERDICT:", res["verdict"])


if __name__ == "__main__":
    main()
