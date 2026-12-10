"""V2-14's frozen analysis (questions.md), written before any data. python analyse_v214.py -> output/analysis.md"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
OUT, V29 = HERE / "output", HERE.parent / "V29" / "output"
SEEDS = range(1, 17)


def h(path):
    rows = {json.loads(x)["land"]: json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()}
    assert len(rows) == 50, path
    return float(np.mean([r["survived"] for r in rows.values()])), float(np.mean([r["lifespan"] for r in rows.values()]))


def bat(path):
    t = json.loads(Path(path).read_text())["tests"]
    return (float(np.mean([x["survived"] for x in t["BARE"]["body"]])),
            float(np.mean([x["survived"] for x in t["BARE"]["planner"]])),
            float(np.mean([bool(x) for x in t["R2"]["planner"]["disturbed"]])))


def boot(d):
    x = np.asarray(d)
    m = x[np.random.default_rng(20261210).integers(0, len(x), (10_000, len(x)))].mean(1)
    lo, hi = np.percentile(m, [2.5, 97.5])
    return float(x.mean()), float(lo), float(hi)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    s1 = [h(V29 / f"H_FREE_{s}.jsonl")[0] for s in SEEDS]
    s2 = [h(OUT / f"H_C2M_{s}.jsonl")[0] for s in SEEDS]
    s3 = [h(OUT / f"H_C3M_{s}.jsonl")[0] for s in SEEDS]
    l3 = [h(OUT / f"H_C3M_{s}.jsonl")[1] for s in SEEDS]
    fz = [bat(V29 / "tests" / f"RMW_FROZEN_{s}.json") for s in SEEDS]
    c3 = [bat(OUT / "tests" / f"RMW_C3M_{s}.json") for s in SEEDS]
    p = boot([b - a for a, b in zip(s1, s3)])
    L = ["# V2-14 analysis (frozen analyse_v214.py)", "",
         f"H survival: 1M {np.mean(s1):.3f} | 2M {np.mean(s2):.3f} | 3M {np.mean(s3):.3f} (brain share vs the oracle's 1.000"
         f" = the same numbers); lifespan at 3M {np.mean(l3):.0f}",
         f"**Primary, 3M - 1M:** {p[0]:+.3f} [{p[1]:+.3f}, {p[2]:+.3f}] -> {'still learning' if p[1] > 0 else 'not shown'}",
         f"2M - 1M: {boot([b - a for a, b in zip(s1, s2)])}", ""]
    for i, (name, margin) in enumerate((("home", -0.03), ("A5s", -0.05), ("R2", -0.05))):
        b = boot([c[i] - f[i] for c, f in zip(c3, fz)])
        L.append(f"No loss {name} (3M - FROZEN): {b[0]:+.3f} [{b[1]:+.3f}, {b[2]:+.3f}] -> {'ok' if b[1] > margin else 'LOSS'}")
    (OUT / "analysis.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
