"""Frozen analysis of "Bob without eyes" (study_smell_snake_frozen.md), committed before any data.

  python portable/studies/smell_snake/analyse_smell_snake.py [OUT_DIR]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\mindlab\portable\output\smell_snake")
SEEDS = list(range(700, 732))
ARMS = ("smell", "sham", "nosmell", "nojoint")
B = 10_000


def load(arm, s):
    return json.loads((OUT / f"{arm}_{s}.json").read_text(encoding="utf-8"))["lives"]


def ci(v):
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    m = v[np.random.default_rng(0).integers(0, len(v), (B, len(v)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return {"mean": float(v.mean()), "lo": float(lo), "hi": float(hi), "n": int(len(v)), "plus": int((v > 0).sum()),
            "minus": int((v < 0).sum())}


def late(L):
    return [x for x in L if 41 <= x["life"] <= 120]


def apples(L):
    return float(np.mean([x["apples"] for x in late(L)]))


def self_per_1000(L, lo=None, hi=None):
    xs = late(L)
    if lo is not None:
        xs = [x for x in xs if lo <= x["length_end"] <= hi]
    steps = sum(x["steps"] for x in xs)
    return 1000.0 * sum(x["death"] == "self" for x in xs) / steps if steps else np.nan


def turn_gap(L, where=("edge", "open")):
    t = {k: 0 for k in ("fell_turn", "fell_straight", "rose_turn", "rose_straight")}
    for x in late(L):
        for e in where:
            for k in t:
                t[k] += x["turns"][f"{e}_{k}"]
    nf, nr = t["fell_turn"] + t["fell_straight"], t["rose_turn"] + t["rose_straight"]
    if not nf or not nr:
        return np.nan
    return t["fell_turn"] / nf - t["rose_turn"] / nr


def verdict(d, higher_is_good=True):
    if (d["lo"] > 0) == higher_is_good and (d["lo"] > 0 or d["hi"] < 0):
        return "YES"
    if d["lo"] <= 0 <= d["hi"]:
        return "INCONCLUSIVE"
    return "WORSE"


def main():
    D = {a: {s: load(a, s) for s in SEEDS} for a in ARMS}
    A = {a: np.array([apples(D[a][s]) for s in SEEDS]) for a in ARMS}
    p1 = ci(A["smell"] - A["sham"])
    p2 = ci(np.array([self_per_1000(D["smell"][s]) - self_per_1000(D["nojoint"][s]) for s in SEEDS]))
    res = {"primary_1_uses_smell": {**p1, "reading": verdict(p1, True)},
           "primary_2_uses_joint_sense": {**p2, "reading": verdict(p2, False)}}
    res["smell_minus_nosmell"] = ci(A["smell"] - A["nosmell"])
    res["sham_minus_nosmell"] = ci(A["sham"] - A["nosmell"])
    res["worm_turn_gap"] = {a: {w: ci([turn_gap(D[a][s], w) for s in SEEDS])
                                for w in (("edge", "open"), ("open",), ("edge",))} for a in ("smell", "sham")}
    res["worm_turn_gap"] = {a: {"+".join(k): v for k, v in d.items()} for a, d in
                            {a: {w: res["worm_turn_gap"][a][w] for w in res["worm_turn_gap"][a]} for a in res["worm_turn_gap"]}.items()}
    summary = {}
    for a in ARMS:
        Ls = [x for s in SEEDS for x in D[a][s]]
        summary[a] = {"apples_41_120": float(A[a].mean()),
                      "steps_per_life": float(np.mean([x["steps"] for x in Ls])),
                      "survived": float(np.mean([x["death"] == "survived" for x in Ls])),
                      "deaths": {k: int(sum(x["death"] == k for x in Ls)) for k in ("wall", "self", "starved", "survived", "full")},
                      "edge_share": float(sum(x["edge_steps"] for x in Ls) / sum(x["steps"] for x in Ls)),
                      "self_per_1000_by_length": {f"{lo}-{hi}": float(np.nanmean([self_per_1000(D[a][s], lo, hi) for s in SEEDS]))
                                                  for lo, hi in ((3, 5), (6, 9), (10, 10_000))},
                      "curve_apples_by_20": [float(np.mean([x["apples"] for s in SEEDS for x in D[a][s] if b < x["life"] <= b + 20]))
                                             for b in range(0, 120, 20)]}
    res["summary"] = summary
    (OUT / "analysis_smell_snake.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
