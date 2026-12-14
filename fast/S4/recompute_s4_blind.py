"""Step 4 blind recompute (written fresh; analyse_s4.py and output/analysis.* never opened).

Definitions from recompute_prompt.md:
- raw files {COND}_{ARM}_{SEED}.jsonl, one JSON line per life; keep one row per "land"
  (if a land appears more than once, the last row is kept; duplicates are counted and reported).
- per seed: onset energy = mean of all "onsetE" values pooled over its lives;
  survival = mean of "past_last_winter".
- paired by seed, C++ minus Python; 95% percentile bootstrap over the 16 seeds,
  10,000 resamples, numpy default_rng(0).
"""
import json
import os

import numpy as np

CPP = "D:/mindlab/fast/S4/output/test"
PY = "D:/mindlab/brain_v2/V223/output/test"
ARMS = ["ONE", "MULTI", "SLOW"]
CONDS = ["W", "SHORT"]
SEEDS = list(range(1, 17))


def load(root, cond, arm, seed):
    path = os.path.join(root, f"{cond}_{arm}_{seed}.jsonl")
    rows = {}
    nlines = 0
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            nlines += 1
            rows[r["land"]] = r
    return list(rows.values()), nlines


def per_seed(root, cond, arm):
    onset, surv, lives, dups, nonset = [], [], [], 0, []
    for s in SEEDS:
        rows, nlines = load(root, cond, arm, s)
        dups += nlines - len(rows)
        pooled = [v for r in rows for v in r["onsetE"]]
        onset.append(np.mean(pooled) if pooled else np.nan)
        nonset.append(len(pooled))
        surv.append(np.mean([r["past_last_winter"] for r in rows]))
        lives.append(len(rows))
    return np.array(onset), np.array(surv), lives, dups, nonset


def boot(d, n=10000):
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(d), size=(n, len(d)))
    means = d[idx].mean(axis=1)
    return np.percentile(means, [2.5, 97.5])


data = {}
print("Population per file set (engine, cond, arm): seeds, lives per seed (min-max, total), duplicate rows dropped, onset values pooled")
for eng, root in (("CPP", CPP), ("PY", PY)):
    for c in CONDS:
        for a in ARMS:
            o, s, lives, dups, nonset = per_seed(root, c, a)
            data[(eng, c, a)] = (o, s)
            print(f"  {eng:3s} {c:5s} {a:5s}: seeds={len(lives)} lives/seed {min(lives)}-{max(lives)} total={sum(lives)} "
                  f"dups_dropped={dups} onset_values total={sum(nonset)} (per seed {min(nonset)}-{max(nonset)}) "
                  f"nan_onset_seeds={int(np.isnan(o).sum())}")


def report(label, d, margin):
    lo, hi = boot(d)
    inside = (lo > -margin) and (hi < margin)
    print(f"  {label}: mean={d.mean():+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  inside +/-{margin}: {inside}  "
          f"seeds>0={int((d > 0).sum())} <0={int((d < 0).sum())} =0={int((d == 0).sum())} (n={len(d)} seeds)")
    return inside


print("\n1. PRIMARY: ONE onset energy, C++ - Python, paired by seed (margin +/-5)")
prim = []
for c in CONDS:
    d = data[("CPP", c, "ONE")][0] - data[("PY", c, "ONE")][0]
    prim.append(report(f"ONE onsetE {c}", d, 5))
print(f"  PRIMARY both inside: {all(prim)}")

print("\n2. SECONDARIES (10 intervals)")
sec = []
for c in CONDS:
    for a in ("MULTI", "SLOW"):
        d = data[("CPP", c, a)][0] - data[("PY", c, a)][0]
        sec.append(report(f"{a} onsetE {c}", d, 5))
for c in CONDS:
    for a in ARMS:
        d = data[("CPP", c, a)][1] - data[("PY", c, a)][1]
        sec.append(report(f"{a} survival past last winter {c}", d, 0.10))
print(f"  secondaries inside: {sum(sec)} of {len(sec)}")

print("\n3. Contrasts on each engine separately: SHORT onset energy (paired by seed)")
for eng in ("CPP", "PY"):
    m = data[(eng, "SHORT", "MULTI")][0]
    for other in ("SLOW", "ONE"):
        d = m - data[(eng, "SHORT", other)][0]
        lo, hi = boot(d)
        print(f"  {eng} MULTI - {other}: mean={d.mean():+.3f} 95% CI [{lo:+.3f}, {hi:+.3f}] "
              f"seeds>0={int((d > 0).sum())} <0={int((d < 0).sum())} (n={len(d)} seeds)")

print("\nPer-arm means (mean over 16 seed means): onsetE, survival")
for c in CONDS:
    for a in ARMS:
        for eng in ("CPP", "PY"):
            o, s = data[(eng, c, a)]
            print(f"  {eng:3s} {c:5s} {a:5s}: onsetE={np.nanmean(o):.3f} survival={s.mean():.4f}")
