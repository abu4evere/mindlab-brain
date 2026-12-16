"""Step 6 analysis (frozen before data; questions.md).

Per seed (1-16), per arm-delay: the mean over its 50 test lives of each rate. C++ (output/test) minus Python
(V2-28b's output/test), paired by seed; percentile bootstrap (10,000, default_rng(0)); 95% interval.
PRIMARY: poison bites per 1,000, MEM-L and NOW-L: both intervals inside +-1.0 -> SAME.
Secondaries: poison bites (+-1.0) for the other four; survival (+-0.03) and safe bites (+-1.0) for all six; V2-28b's
frozen analysis run unchanged on the C++ data (output/v228b_on_cpp/), its verdicts set beside the Python ones.
  python analyse_s6.py   -> analysis.json, findings_numbers.md
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parents[1]
CT = HERE / "output" / "test"
PT = MIND / "brain_v2" / "V228b" / "output" / "test"
SEEDS = range(1, 17)
ARMS = [f"{k}-{d}" for d in ("S", "L") for k in ("NOW", "MEM", "SHUF")]
MEAS = {"poison_per_1000": 1.0, "safe_per_1000": 1.0, "survived": 0.03}


def per(base, arm, key):
    return np.array([np.mean([x[key] for x in json.loads((base / f"{arm}_{s}.json").read_text())["lives"]])
                     for s in SEEDS], float)


def boot(d):
    x = np.asarray(d, float)
    m = x[np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(x.mean()), "lo": float(lo), "hi": float(hi), "n": len(x)}


def v228b_on(test_dir, out_dir):
    sys.path.insert(0, str(MIND / "brain_v2" / "V228b"))
    import analyse_v228b as a
    out_dir.mkdir(parents=True, exist_ok=True)
    a.T, a.HERE = test_dir, out_dir
    a.main()
    return json.loads((out_dir / "analysis.json").read_text())


def main():
    res = {"contrasts": {}}
    for arm in ARMS:
        for k, margin in MEAS.items():
            b = boot(per(CT, arm, k) - per(PT, arm, k))
            b.update(margin=margin, inside=bool(-margin < b["lo"] and b["hi"] < margin),
                     cpp_mean=float(per(CT, arm, k).mean()), py_mean=float(per(PT, arm, k).mean()))
            res["contrasts"][f"{k} {arm}"] = b
    prim = [res["contrasts"][f"poison_per_1000 {a}"]["inside"] for a in ("MEM-L", "NOW-L")]
    res["SAME"] = bool(all(prim))
    py = json.loads((MIND / "brain_v2" / "V228b" / "analysis.json").read_text())
    cc = v228b_on(CT, HERE / "output" / "v228b_on_cpp")
    res["verdicts"] = {"python": {"yes": py["yes"], "guard": {k: v["pass"] for k, v in py["guard"].items()}},
                       "cpp": {"yes": cc["yes"], "guard": {k: v["pass"] for k, v in cc["guard"].items()}}}
    res["verdicts_same"] = res["verdicts"]["python"] == res["verdicts"]["cpp"]
    (HERE / "analysis.json").write_text(json.dumps(res, indent=1))
    L = ["# Step 6 analysis (frozen script)", "", f"**SAME RESULTS: {res['SAME']}** (primary: poison bites MEM-L and "
         f"NOW-L, C++ - Python inside +-1.0)", "", f"V2-28b verdicts the same on both engines: {res['verdicts_same']}",
         f"- Python: {res['verdicts']['python']}", f"- C++: {res['verdicts']['cpp']}", "",
         "| measure arm | C++ | Python | C++ - Python [95%] | margin | inside |", "|---|---|---|---|---|---|"]
    for k, b in res["contrasts"].items():
        L.append(f"| {k} | {b['cpp_mean']:.3f} | {b['py_mean']:.3f} | {b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] "
                 f"| +-{b['margin']} | {b['inside']} |")
    (HERE / "findings_numbers.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
