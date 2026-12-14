"""V2-23 blind recompute, written fresh from the raw test files only.

Never opened analyse_v223.py, output/analysis.md, output/analysis.json or any findings file.
"""
import glob
import json
import os
import re
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TEST = os.path.join(HERE, "output", "test")
SEEDS = list(range(1, 17))

# ---- load: one record per land per (cond, arm, seed) ----
data = {}  # (cond, arm, seed) -> {land: rec}
dups = defaultdict(int)
pat = re.compile(r"^(?P<cond>W|SHORT|SHORT-AO|SHORT-WO)_(?P<arm>.+)_(?P<seed>\d+)\.jsonl$")
for path in sorted(glob.glob(os.path.join(TEST, "*.jsonl"))):
    m = pat.match(os.path.basename(path))
    if not m:
        print("skip (name)", path)
        continue
    key = (m["cond"], m["arm"], int(m["seed"]))
    lives = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r["land"] in lives:
                dups[key] += 1
                continue  # keep the first
            lives[r["land"]] = r
    data[key] = lives


def pooled_mean(cond, arm, seed, field):
    vals = []
    for r in data[(cond, arm, seed)].values():
        vals.extend(r.get(field) or [])
    return (float(np.mean(vals)) if vals else float("nan")), len(vals)


def per_seed(cond, arm, field):
    out = []
    for s in SEEDS:
        if field == "past_last_winter":
            v = [r["past_last_winter"] for r in data[(cond, arm, s)].values()
                 if r.get("past_last_winter") is not None]
            out.append(float(np.mean(v)))
        else:
            out.append(pooled_mean(cond, arm, s, field)[0])
    return np.array(out)


def boot(d):
    d = np.asarray(d, dtype=float)
    rng = np.random.default_rng(0)
    idx = rng.integers(0, len(d), size=(10000, len(d)))
    means = d[idx].mean(axis=1)
    return d.mean(), np.percentile(means, 2.5), np.percentile(means, 97.5)


def report(label, d):
    m, lo, hi = boot(d)
    print(f"{label}: mean {m:+.3f}  95% CI [{lo:+.3f}, {hi:+.3f}]  "
          f"seeds >0: {int((d > 0).sum())}, <0: {int((d < 0).sum())}, =0: {int((d == 0).sum())}  (n=16 seeds x 50 lives)")
    return m, lo, hi


# ---- 6. population check ----
print("=== Population check (seeds, lives per seed, duplicates dropped, pooled values) ===")
combos = sorted({(c, a) for (c, a, s) in data})
for c, a in combos:
    seeds = sorted(s for (cc, aa, s) in data if cc == c and aa == a)
    lives = [len(data[(c, a, s)]) for s in seeds]
    nd = sum(dups[(c, a, s)] for s in seeds)
    nonset = sum(pooled_mean(c, a, s, "onsetE")[1] for s in seeds)
    naut = sum(pooled_mean(c, a, s, "aut_endE")[1] for s in seeds)
    print(f"{c:9s} {a:13s} seeds={len(seeds):2d} lives/seed min={min(lives)} max={max(lives)} total={sum(lives)} "
          f"dups={nd} onsetE values={nonset} aut_endE values={naut}")
print()

# ---- per-seed means of main arms ----
print("=== Per-seed means ===")
for c, a, f in [("SHORT", "ONE", "onsetE"), ("SHORT", "MULTI", "onsetE"), ("SHORT", "SLOW", "onsetE"),
                ("W", "ONE", "onsetE"), ("W", "MULTI", "onsetE"),
                ("SHORT-AO", "ONE", "aut_endE"), ("SHORT-AO", "MULTI", "aut_endE"),
                ("SHORT-WO", "ONE", "onsetE"), ("SHORT-WO", "MULTI", "onsetE"),
                ("SHORT", "MULTI-no25", "onsetE"), ("SHORT", "MULTI-no100", "onsetE"),
                ("W", "ONE", "past_last_winter"), ("W", "MULTI", "past_last_winter")]:
    v = per_seed(c, a, f)
    print(f"{c:9s} {a:12s} {f:17s} mean over seeds {v.mean():.3f}  per seed: " + " ".join(f"{x:.2f}" for x in v))
print()

print("=== 1. PRIMARY (SHORT, onset energy) ===")
s_one, s_multi, s_slow = (per_seed("SHORT", a, "onsetE") for a in ("ONE", "MULTI", "SLOW"))
_, lo1, _ = report("SHORT MULTI - SLOW", s_multi - s_slow)
_, lo2, _ = report("SHORT MULTI - ONE ", s_multi - s_one)
print("Both lower ends > 0:", bool(lo1 > 0 and lo2 > 0))
print()

print("=== 2. W, onset energy ===")
report("W MULTI - ONE", per_seed("W", "MULTI", "onsetE") - per_seed("W", "ONE", "onsetE"))
print()

print("=== 3. Anticipation, MULTI vs ONE ===")
ao = per_seed("SHORT-AO", "MULTI", "aut_endE") - per_seed("SHORT-AO", "ONE", "aut_endE")
wo = per_seed("SHORT-WO", "MULTI", "onsetE") - per_seed("SHORT-WO", "ONE", "onsetE")
report("AO gain (SHORT-AO aut_endE MULTI - ONE)", ao)
report("WO gain (SHORT-WO onsetE MULTI - ONE)  ", wo)
report("AO gain - WO gain                      ", ao - wo)
print()

print("=== 4. Clamps (SHORT, onset energy) ===")
report("MULTI - MULTI-no25 ", s_multi - per_seed("SHORT", "MULTI-no25", "onsetE"))
report("MULTI - MULTI-no100", s_multi - per_seed("SHORT", "MULTI-no100", "onsetE"))
print()

print("=== 5. Survival past the last winter, W ===")
report("W past_last_winter MULTI - ONE", per_seed("W", "MULTI", "past_last_winter") - per_seed("W", "ONE", "past_last_winter"))
