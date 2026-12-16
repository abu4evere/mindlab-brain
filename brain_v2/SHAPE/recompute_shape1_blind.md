# SHAPE-1: blind recompute (16 Dec 2026)

Done by an independent agent (Claude), working only from the plan and the raw test data, with its own code
written from scratch. Nothing existing was modified; no git command was run.

## What I opened
- Plan: `SHAPE/questions.md` (frozen), `SHAPE/amendment.md` (A1, A2, A3, build and pilot notes).
- Pilot rule: `SHAPE/output/pilot/choice.json` (`meaningful` per world: 2D, 3D, 4D, IRR true; 1D, 5D false).
- Raw data: every file in `SHAPE/output/test/` (102 files: `G_*` 80, `NP_*` 16, `scripts_*` 6).
- NOT opened: `analyse_shape1.py`, `analysis.json`, `findings_numbers.md`, any `findings.md`, any `recompute_*.md`,
  `agents/results/`, `D:/acl/WORKLOG.md`.

## Method
- Survival of a brain in a world = mean of `survived` over its 50 lives there. ORACLE and RANDOM survival per world
  from `scripts_{KIND}.json`, same way. Brain share = (brain - RANDOM) / (ORACLE - RANDOM), not clipped; undefined
  (nan) where the gap is 0 (only 1D).
- Bootstrap: 10,000 resamples of brains, `rng.integers(0, n, (10000, n))`; 95% interval = 2.5th / 97.5th
  percentiles of the resampled means; one-sided p = share of resampled means <= 0.5.
- Primary 1: per world in 2D, 3D, 4D, the 16 native brains; a fresh `default_rng(0)` per world.
- Primary 2: per target t in 2D, 3D, 4D, the 32 brains grown in the other two of 2D-4D; one `default_rng(0)` per
  target; 16 drawn within the first source world (order 2D, 3D, 4D skipping t), then 16 within the second; the
  resampled statistic is the pooled mean of the 32.
- Each primary's p = the largest of its three; Holm on the two primaries (smaller p <= 0.025, then larger <= 0.05).
  "Not testable" if any of 2D, 3D, 4D is not `meaningful` in `choice.json` or has a test-land gap <= 0 (A3 guard).
- Secondaries as asked; details below each table. Reflex shares, energy and meals pool all lives of all brains in a
  cell (totals, not a mean of per-brain ratios); mean energy = mean of `meanE` over all lives in the cell.
- Data checks: every expected file present and its header (`arm`, `kind`, `seed`) matching its name; 50 lives per
  world in every brain file and both scripts; the land IDs of the 50 lives in each world identical, in order, across
  every brain and both scripts (the plan: "the same for every brain"); `survived` in {0, 1}; every survivor has t = 3000.

## Verdicts
- **Primary 1 (lives in 2, 3, 4 dimensions): YES.** Native mean brain share 2D 0.964 [0.945, 0.980], 3D 0.996
  [0.991, 1.000], 4D 0.867 [0.789, 0.938]; all one-sided p = 0.0000 (no resample of the 10,000 at or below 0.5).
- **Primary 2 (lives in a dimension it did not grow up in): YES.** Transferred mean brain share into 2D 0.966
  [0.955, 0.976], 3D 0.981 [0.972, 0.989], 4D 0.914 [0.859, 0.961]; all p = 0.0000.
- Holm: both p = 0.0000; smaller <= 0.025 and larger <= 0.05: both rejected. All three primary worlds passed the
  pilot's meaningful rule and have a positive gap on the test lands, so both are testable.

## Judgement calls and things to flag
1. **4D's gap on the test lands is thin: 0.160** (ORACLE 1.000, RANDOM 0.840: RANDOM died in 8 of 50 lives), against
   0.30 on the pilot lands. It still clears 0.15, and the frozen meaningful rule is on the pilot lands, so 4D stays
   testable. But in 4D one lost life (0.02 survival) moves a brain's share by 0.125, so 4D shares are coarse; the
   lowest native 4D brain (survival 0.92) has share exactly 0.500. On raw survival all 16 native 4D brains are at 0.92
   or higher (ORACLE 1.00).
2. 3D's test gap is 0.660 (pilot 0.58). 5D's test gap is 0.040 (pilot 0.10): 5D shares are not interpretable (one
   life = 0.5 share units); reported only.
3. 1D: ORACLE and RANDOM both 0.000 on the test lands, so 1D shares are undefined (nan); 1D raw survival is 0.000 for
   every arm, every grown-in world. Shares of 1D-grown brains in 4D and 5D (-3.297, -15.250) are large negatives only
   because those gaps are small; read raw survival.
4. Primary 1 rng: I used a fresh `default_rng(0)` per world (the task did not say shared vs per world). It cannot
   matter here: every resampled mean in every world is far above 0.5.
5. The Holm step uses the one-sided p's; the "95% lower end > 0.5" reading gives the same answer (all lower ends
   > 0.5).
6. Transferred minus native: the point estimates are the asked ones. I added (my own choice, labelled) a bootstrap
   interval: one `default_rng(0)` per target, the two source worlds drawn in order (16 each), then the 16 natives;
   and a version with 48 transferred brains (5D sources included, as in the plan's original wording).
7. NO-PLAN vs graph-Bob: paired by seed (G seeds 1-8), tested in their own world (2D in 2D, 5D in 5D). Bootstrap of
   the 8 paired differences, `default_rng(0)` (a fresh one for the share and for the raw difference). In 2D the share
   and raw differences are identical because ORACLE = 1 and RANDOM = 0 there.
8. Data checks found **no problem**: 102 of 102 files; 50 lives per world in all; land IDs identical across all
   brains and scripts per world.

## Key secondary findings (from the tables below)
- NO-PLAN is clearly **below** graph-Bob in 2D (raw survival 0.728 vs 0.975, paired difference -0.248
  [-0.315, -0.190]; every seed lower), but **not** below in 5D (0.998 vs 0.978, +0.020 [0.008, 0.035]; share +0.500
  [0.188, 0.875] on a 0.04 gap). The expectation "NO-PLAN clearly below graph-Bob in 5D" did not happen; in 5D,
  survival is near ceiling for everything, RANDOM included.
- Reflex share of meals for graph-Bob grown in 2D-5D or IRR is at most 0.010 when tested in any of 2D-5D, and at most
  0.048 in IRR (5D-grown), so navigation is not being done by the reflexes. It is high only in 1D (0.091-0.266 across
  grown-in worlds), for 1D-grown brains elsewhere (0.203-0.480), and for RANDOM (0.250-0.528). No graph-Bob cell has reflex meal share above
  one half.
- Transfer is near native: transferred minus native share 2D +0.002, 3D -0.015, 4D +0.047.
- The 5D-grown brains transfer well into 2D-4D on raw survival (0.831, 0.975, 0.979) but less into 2D and IRR; the
  IRR-grown brains survive 0.920-0.945 across 2D-5D; 1D-grown brains do not live anywhere that needs navigation.

## Script output (every number)

## Data checks
files expected 102, found 102; other files in folder: []
problems: 0
| world | ORACLE | RANDOM | gap | pilot meaningful |
|---|---|---|---|---|
| 1D | 0.000 | 0.000 | 0.000 | False |
| 2D | 1.000 | 0.000 | 1.000 | True |
| 3D | 1.000 | 0.340 | 0.660 | True |
| 4D | 1.000 | 0.840 | 0.160 | True |
| 5D | 1.000 | 0.960 | 0.040 | False |
| IRR | 1.000 | 0.000 | 1.000 | True |

## Primary 1 (native, 16 brains)
| world | mean share | sd | min | max | 95% lo | 95% hi | p one-sided |
|---|---|---|---|---|---|---|---|
| 2D | 0.964 | 0.037 | 0.880 | 1.000 | 0.945 | 0.980 | 0.0000 |
| 3D | 0.996 | 0.010 | 0.970 | 1.000 | 0.991 | 1.000 | 0.0000 |
| 4D | 0.867 | 0.161 | 0.500 | 1.000 | 0.789 | 0.938 | 0.0000 |
P1: testable=True, p(max)=0.0000, all lower ends > 0.5: True

## Primary 2 (transfer, 32 brains per target)
| target | mean share | by source | 95% lo | 95% hi | p one-sided |
|---|---|---|---|---|---|
| 2D | 0.966 | 3D 0.985, 4D 0.948 | 0.955 | 0.976 | 0.0000 |
| 3D | 0.981 | 2D 0.985, 4D 0.977 | 0.972 | 0.989 | 0.0000 |
| 4D | 0.914 | 2D 0.883, 3D 0.945 | 0.859 | 0.961 | 0.0000 |
P2: testable=True, p(max)=0.0000, all lower ends > 0.5: True
Holm order [('P1', 0.0), ('P2', 0.0)]; decisions {'P1': True, 'P2': True}; verdicts P1=YES, P2=YES

## 6x6 mean brain share (rows grown in, columns tested in)
| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | nan | 0.037 | -0.193 | -3.297 | -15.250 | 0.005 |
| 2D | nan | 0.964 | 0.985 | 0.883 | 0.438 | 0.938 |
| 3D | nan | 0.985 | 0.996 | 0.945 | 0.906 | 0.971 |
| 4D | nan | 0.948 | 0.977 | 0.867 | 0.469 | 0.891 |
| 5D | nan | 0.831 | 0.962 | 0.867 | 0.438 | 0.719 |
| IRR | nan | 0.920 | 0.879 | 0.656 | -0.562 | 0.927 |

## 6x6 mean raw survival
| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | 0.000 | 0.037 | 0.213 | 0.312 | 0.350 | 0.005 |
| 2D | 0.000 | 0.964 | 0.990 | 0.981 | 0.978 | 0.938 |
| 3D | 0.000 | 0.985 | 0.998 | 0.991 | 0.996 | 0.971 |
| 4D | 0.000 | 0.948 | 0.985 | 0.979 | 0.979 | 0.891 |
| 5D | 0.000 | 0.831 | 0.975 | 0.979 | 0.978 | 0.719 |
| IRR | 0.000 | 0.920 | 0.920 | 0.945 | 0.938 | 0.927 |

## Transferred minus native (share)
| target | native | transferred (32) | diff | boot 95% lo | hi | transferred (48, incl 5D) | diff48 |
|---|---|---|---|---|---|---|---|
| 2D | 0.964 | 0.966 | 0.002 | -0.017 | 0.024 | 0.921 | -0.042 |
| 3D | 0.996 | 0.981 | -0.015 | -0.026 | -0.006 | 0.975 | -0.021 |
| 4D | 0.867 | 0.914 | 0.047 | -0.043 | 0.141 | 0.898 | 0.031 |

## NO-PLAN minus graph-Bob (seeds 1-8, native world)
| world | G surv | NP surv | diff surv | 95% | G share | NP share | diff share | 95% |
|---|---|---|---|---|---|---|---|---|
| 2D | 0.975 | 0.728 | -0.248 | [-0.315, -0.190] | 0.975 | 0.728 | -0.248 | [-0.315, -0.190] |
| 5D | 0.978 | 0.998 | 0.020 | [0.008, 0.035] | 0.438 | 0.938 | 0.500 | [0.188, 0.875] |
NP 2D per-seed surv diff: [-0.42, -0.16, -0.22, -0.36, -0.16, -0.2, -0.28, -0.18]
NP 2D raw survival in every world: 1D 0.000, 2D 0.728, 3D 0.950, 4D 0.950, 5D 0.942, IRR 0.172
NP 5D per-seed surv diff: [0.0, 0.0, 0.02, 0.06, 0.02, 0.0, 0.04, 0.02]
NP 5D raw survival in every world: 1D 0.000, 2D 0.792, 3D 0.985, 4D 0.985, 5D 0.998, IRR 0.237

## Reflex shares, energy, meals
| arm | world | reflex steps | reflex meals | mean energy | meals/1000 |
|---|---|---|---|---|---|
| G native | 1D | 0.160 | 0.155 | 110.926 | 33.119 |
| G native | 2D | 0.004 | 0.004 | 155.852 | 39.235 |
| G native | 3D | 0.003 | 0.001 | 139.475 | 33.695 |
| G native | 4D | 0.003 | 0.002 | 134.589 | 33.349 |
| G native | 5D | 0.003 | 0.002 | 134.366 | 33.276 |
| G native | IRR | 0.009 | 0.011 | 149.556 | 37.923 |
| NO-PLAN | 2D | 0.134 | 0.095 | 142.534 | 40.755 |
| NO-PLAN | 5D | 0.012 | 0.004 | 138.699 | 33.301 |
| ORACLE | 1D | 0.237 | 0.228 | 117.391 | 29.923 |
| ORACLE | 2D | 0.031 | 0.004 | 160.835 | 33.747 |
| ORACLE | 3D | 0.003 | 0.000 | 161.863 | 33.507 |
| ORACLE | 4D | 0.000 | 0.000 | 162.344 | 33.613 |
| ORACLE | 5D | 0.000 | 0.000 | 162.357 | 33.473 |
| ORACLE | IRR | 0.052 | 0.008 | 159.378 | 33.573 |
| RANDOM | 1D | 0.004 | 0.250 | 84.984 | 3.990 |
| RANDOM | 2D | 0.110 | 0.425 | 96.300 | 26.112 |
| RANDOM | 3D | 0.188 | 0.481 | 108.376 | 33.016 |
| RANDOM | 4D | 0.187 | 0.528 | 109.312 | 33.483 |
| RANDOM | 5D | 0.172 | 0.489 | 111.704 | 33.670 |
| RANDOM | IRR | 0.059 | 0.291 | 97.212 | 19.135 |

### G mean energy (rows grown in, columns tested in)
| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | 110.926 | 94.855 | 105.306 | 107.985 | 110.824 | 90.503 |
| 2D | 111.882 | 155.852 | 158.097 | 157.078 | 157.011 | 147.378 |
| 3D | 111.832 | 142.832 | 139.475 | 138.753 | 138.747 | 137.112 |
| 4D | 111.553 | 136.778 | 135.002 | 134.589 | 135.085 | 131.732 |
| 5D | 111.251 | 134.890 | 134.172 | 133.811 | 134.366 | 128.573 |
| IRR | 111.624 | 157.344 | 162.465 | 164.242 | 164.846 | 149.556 |

### G meals per 1000 steps (rows grown in, columns tested in)
| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | 33.119 | 28.865 | 32.505 | 33.054 | 33.400 | 25.405 |
| 2D | 34.491 | 39.235 | 37.117 | 36.289 | 36.067 | 36.226 |
| 3D | 34.342 | 35.016 | 33.695 | 33.526 | 33.514 | 34.340 |
| 4D | 33.010 | 34.257 | 33.443 | 33.349 | 33.383 | 33.836 |
| 5D | 30.955 | 34.015 | 33.389 | 33.253 | 33.276 | 33.487 |
| IRR | 35.550 | 42.109 | 42.548 | 42.952 | 43.595 | 37.923 |

### G reflex share of steps (rows grown in, columns tested in)
| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | 0.160 | 0.117 | 0.068 | 0.056 | 0.048 | 0.142 |
| 2D | 0.205 | 0.004 | 0.003 | 0.003 | 0.003 | 0.010 |
| 3D | 0.204 | 0.008 | 0.003 | 0.003 | 0.003 | 0.030 |
| 4D | 0.177 | 0.009 | 0.003 | 0.003 | 0.003 | 0.030 |
| 5D | 0.143 | 0.009 | 0.003 | 0.003 | 0.003 | 0.032 |
| IRR | 0.215 | 0.004 | 0.003 | 0.003 | 0.003 | 0.009 |

### G reflex share of meals (rows grown in, columns tested in)
| grown \ tested | 1D | 2D | 3D | 4D | 5D | IRR |
|---|---|---|---|---|---|---|
| 1D | 0.155 | 0.335 | 0.248 | 0.225 | 0.203 | 0.480 |
| 2D | 0.220 | 0.004 | 0.002 | 0.002 | 0.002 | 0.010 |
| 3D | 0.222 | 0.005 | 0.001 | 0.002 | 0.001 | 0.024 |
| 4D | 0.163 | 0.008 | 0.002 | 0.002 | 0.002 | 0.034 |
| 5D | 0.091 | 0.010 | 0.001 | 0.002 | 0.002 | 0.048 |
| IRR | 0.266 | 0.006 | 0.005 | 0.006 | 0.006 | 0.011 |

## Full script (`blind_shape1.py`, run with Python + numpy 2.5.3; sha256 f7f19edd0303a0038e436a0768f462a95299382f939d7a534aabb680928fd1a2)

```python
"""Blind recompute of SHAPE-1 (written from questions.md + amendment.md only)."""
import json, os
import numpy as np

D = "D:/mindlab/brain_v2/SHAPE/output/test"
CHOICE = "D:/mindlab/brain_v2/SHAPE/output/pilot/choice.json"
WORLDS = ["1D", "2D", "3D", "4D", "5D", "IRR"]
NSEED = {"1D": 8, "2D": 16, "3D": 16, "4D": 16, "5D": 16, "IRR": 8}
PRIM = ["2D", "3D", "4D"]
B = 10000
f3 = lambda x: "nan" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.3f}"

def load(p):
    with open(p) as fh:
        return json.load(fh)

# ---------------- load + data checks ----------------
problems, G, NP, S = [], {}, {}, {}
for k in WORLDS:
    for s in range(1, NSEED[k] + 1):
        p = f"{D}/G_{k}_{s}.json"
        if not os.path.exists(p): problems.append(f"missing {p}"); continue
        d = load(p); G[(k, s)] = d
        if d.get("arm") != "G" or d.get("kind") != k or d.get("seed") != s: problems.append(f"header {p}")
for k in ["2D", "5D"]:
    for s in range(1, 9):
        p = f"{D}/NP_{k}_{s}.json"
        if not os.path.exists(p): problems.append(f"missing {p}"); continue
        d = load(p); NP[(k, s)] = d
        if d.get("kind") != k or d.get("seed") != s: problems.append(f"header {p}")
for k in WORLDS:
    p = f"{D}/scripts_{k}.json"
    if not os.path.exists(p): problems.append(f"missing {p}"); continue
    d = load(p); S[k] = d
    if d.get("kind") != k: problems.append(f"header {p}")
expected = sum(NSEED.values()) + 16 + 6
found = len(G) + len(NP) + len(S)
extra = sorted(set(os.listdir(D)) - {f"G_{k}_{s}.json" for k in WORLDS for s in range(1, NSEED[k] + 1)}
               - {f"NP_{k}_{s}.json" for k in ["2D", "5D"] for s in range(1, 9)} - {f"scripts_{k}.json" for k in WORLDS})

# lives counts and land sets
landref = {}
for k in WORLDS:
    landref[k] = [l["land"] for l in S[k]["lives"]["oracle"]]
    for mode in ["oracle", "random"]:
        L = S[k]["lives"][mode]
        if len(L) != 50: problems.append(f"scripts_{k} {mode} has {len(L)} lives")
        if [l["land"] for l in L] != landref[k]: problems.append(f"scripts_{k} {mode} lands differ")
nlife_bad = 0; land_bad = 0
for (arm, dd) in [("G", G), ("NP", NP)]:
    for key, d in dd.items():
        for t in WORLDS:
            L = d["lives"].get(t)
            if L is None or len(L) != 50: nlife_bad += 1; problems.append(f"{arm}{key} {t} lives {None if L is None else len(L)}"); continue
            if [l["land"] for l in L] != landref[t]: land_bad += 1; problems.append(f"{arm}{key} {t} lands differ")
            for l in L:
                if l["survived"] not in (0, 1, 0.0, 1.0): problems.append(f"{arm}{key} {t} survived={l['survived']}")
                if l["survived"] == 1 and l["t"] != 3000: problems.append(f"{arm}{key} {t} survived but t={l['t']}")

surv = lambda L: float(np.mean([l["survived"] for l in L]))
OR = {k: surv(S[k]["lives"]["oracle"]) for k in WORLDS}
RA = {k: surv(S[k]["lives"]["random"]) for k in WORLDS}
GAP = {k: OR[k] - RA[k] for k in WORLDS}
share = lambda sv, t: (sv - RA[t]) / GAP[t] if GAP[t] > 0 else float("nan")

choice = load(CHOICE)
meaningful = {k: bool(choice[k]["meaningful"]) for k in WORLDS}

# per-brain survival / share
gs = {(k, s, t): surv(G[(k, s)]["lives"][t]) for (k, s) in G for t in WORLDS}
gsh = {key: share(v, key[2]) for key, v in gs.items()}

def boot(vals, rng):
    v = np.asarray(vals, float); n = len(v)
    m = v[rng.integers(0, n, (B, n))].mean(axis=1)
    return m

def summarize(point, m):
    return dict(mean=point, lo=float(np.percentile(m, 2.5)), hi=float(np.percentile(m, 97.5)),
                p=float(np.mean(m <= 0.5)))

# ---------------- Primary 1 ----------------
P1 = {}
for t in PRIM:
    v = [gsh[(t, s, t)] for s in range(1, 17)]
    rng = np.random.default_rng(0)
    P1[t] = summarize(float(np.mean(v)), boot(v, rng))
    P1[t]["sd"] = float(np.std(v, ddof=1)); P1[t]["min"] = float(min(v)); P1[t]["max"] = float(max(v))

# ---------------- Primary 2 ----------------
P2 = {}
for t in PRIM:
    rng = np.random.default_rng(0)
    srcs = [w for w in PRIM if w != t]
    ms, allv = [], []
    for w in srcs:
        v = np.array([gsh[(w, s, t)] for s in range(1, 17)])
        allv.append(v)
        ms.append(v[rng.integers(0, 16, (B, 16))].sum(axis=1))
    m = (ms[0] + ms[1]) / 32.0
    P2[t] = summarize(float(np.concatenate(allv).mean()), m)
    P2[t]["by_source"] = {w: float(v.mean()) for w, v in zip(srcs, allv)}

def verdict(P):
    testable = all(meaningful[t] and GAP[t] > 0 for t in PRIM)
    p = max(P[t]["p"] for t in PRIM)
    allabove = all(P[t]["lo"] > 0.5 for t in PRIM)
    return testable, p, allabove

t1, p1, a1 = verdict(P1); t2, p2, a2 = verdict(P2)
ps = sorted([("P1", p1), ("P2", p2)], key=lambda x: x[1])
holm = {}
if ps[0][1] <= 0.025:
    holm[ps[0][0]] = True
    holm[ps[1][0]] = ps[1][1] <= 0.05
else:
    holm[ps[0][0]] = False; holm[ps[1][0]] = False
V1 = "not testable" if not t1 else ("YES" if holm["P1"] else "NO")
V2 = "not testable" if not t2 else ("YES" if holm["P2"] else "NO")

# ---------------- 6x6 tables ----------------
T_sh = {(g, t): float(np.mean([gsh[(g, s, t)] for s in range(1, NSEED[g] + 1)])) for g in WORLDS for t in WORLDS}
T_sv = {(g, t): float(np.mean([gs[(g, s, t)] for s in range(1, NSEED[g] + 1)])) for g in WORLDS for t in WORLDS}

# ---------------- transferred minus native ----------------
TMN = {}
for t in PRIM:
    nat = np.array([gsh[(t, s, t)] for s in range(1, 17)])
    srcs = [w for w in PRIM if w != t]
    tr = np.concatenate([[gsh[(w, s, t)] for s in range(1, 17)] for w in srcs])
    srcs4 = [w for w in ["2D", "3D", "4D", "5D"] if w != t]
    tr4 = np.concatenate([[gsh[(w, s, t)] for s in range(1, 17)] for w in srcs4])
    # extra (my choice): bootstrap, one rng per target, sources in order then native
    rng = np.random.default_rng(0)
    acc = np.zeros(B)
    for w in srcs:
        v = np.array([gsh[(w, s, t)] for s in range(1, 17)]); acc += v[rng.integers(0, 16, (B, 16))].sum(axis=1)
    d = acc / 32.0 - nat[rng.integers(0, 16, (B, 16))].mean(axis=1)
    TMN[t] = dict(native=float(nat.mean()), trans=float(tr.mean()), diff=float(tr.mean() - nat.mean()),
                  lo=float(np.percentile(d, 2.5)), hi=float(np.percentile(d, 97.5)),
                  trans48=float(tr4.mean()), diff48=float(tr4.mean() - nat.mean()))

# ---------------- NO-PLAN vs graph-Bob ----------------
NPR = {}
for w in ["2D", "5D"]:
    gv = np.array([gs[(w, s, w)] for s in range(1, 9)])
    nv = np.array([surv(NP[(w, s)]["lives"][w]) for s in range(1, 9)])
    dsh = np.array([share(a, w) - share(b, w) for a, b in zip(nv, gv)])
    dsv = nv - gv
    rng = np.random.default_rng(0)
    m = dsh[rng.integers(0, 8, (B, 8))].mean(axis=1)
    rng = np.random.default_rng(0)
    m2 = dsv[rng.integers(0, 8, (B, 8))].mean(axis=1)
    NPR[w] = dict(G_sv=float(gv.mean()), NP_sv=float(nv.mean()),
                  G_sh=float(np.mean([share(x, w) for x in gv])), NP_sh=float(np.mean([share(x, w) for x in nv])),
                  dsh=float(dsh.mean()), dsh_lo=float(np.percentile(m, 2.5)), dsh_hi=float(np.percentile(m, 97.5)),
                  dsv=float(dsv.mean()), dsv_lo=float(np.percentile(m2, 2.5)), dsv_hi=float(np.percentile(m2, 97.5)),
                  per_seed_dsv=[float(x) for x in dsv])
    # cross-world NO-PLAN survival (extra)
    NPR[w]["np_all"] = {t: float(np.mean([surv(NP[(w, s)]["lives"][t]) for s in range(1, 9)])) for t in WORLDS}

# ---------------- reflex shares, energy, meals ----------------
def pooled(lives):
    T = sum(l["t"] for l in lives); M = sum(l["meals"] for l in lives)
    RS = sum(l["reflex_steps"] for l in lives); RM = sum(l["reflex_meals"] for l in lives)
    return dict(rs=RS / T if T else float("nan"), rm=RM / M if M else float("nan"),
                E=float(np.mean([l["meanE"] for l in lives])), mpk=1000.0 * M / T if T else float("nan"),
                T=T, M=M)
Gpair = {(g, t): pooled([l for s in range(1, NSEED[g] + 1) for l in G[(g, s)]["lives"][t]]) for g in WORLDS for t in WORLDS}
NPpair = {w: pooled([l for s in range(1, 9) for l in NP[(w, s)]["lives"][w]]) for w in ["2D", "5D"]}
Spair = {(k, mode): pooled(S[k]["lives"][mode]) for k in WORLDS for mode in ["oracle", "random"]}

# ---------------- print ----------------
out = []
P = out.append
P("## Data checks")
P(f"files expected {expected}, found {found}; other files in folder: {extra}")
P(f"problems: {len(problems)}"); [P("  " + x) for x in problems[:50]]
P("| world | ORACLE | RANDOM | gap | pilot meaningful |"); P("|---|---|---|---|---|")
for k in WORLDS: P(f"| {k} | {f3(OR[k])} | {f3(RA[k])} | {f3(GAP[k])} | {meaningful[k]} |")
P("\n## Primary 1 (native, 16 brains)")
P("| world | mean share | sd | min | max | 95% lo | 95% hi | p one-sided |"); P("|---|---|---|---|---|---|---|---|")
for t in PRIM:
    r = P1[t]; P(f"| {t} | {f3(r['mean'])} | {f3(r['sd'])} | {f3(r['min'])} | {f3(r['max'])} | {f3(r['lo'])} | {f3(r['hi'])} | {r['p']:.4f} |")
P(f"P1: testable={t1}, p(max)={p1:.4f}, all lower ends > 0.5: {a1}")
P("\n## Primary 2 (transfer, 32 brains per target)")
P("| target | mean share | by source | 95% lo | 95% hi | p one-sided |"); P("|---|---|---|---|---|---|")
for t in PRIM:
    r = P2[t]; bs = ", ".join(f"{w} {f3(v)}" for w, v in r["by_source"].items())
    P(f"| {t} | {f3(r['mean'])} | {bs} | {f3(r['lo'])} | {f3(r['hi'])} | {r['p']:.4f} |")
P(f"P2: testable={t2}, p(max)={p2:.4f}, all lower ends > 0.5: {a2}")
P(f"Holm order {ps}; decisions {holm}; verdicts P1={V1}, P2={V2}")
P("\n## 6x6 mean brain share (rows grown in, columns tested in)")
P("| grown \\ tested | " + " | ".join(WORLDS) + " |"); P("|---|" + "---|" * 6)
for g in WORLDS: P(f"| {g} | " + " | ".join(f3(T_sh[(g, t)]) for t in WORLDS) + " |")
P("\n## 6x6 mean raw survival")
P("| grown \\ tested | " + " | ".join(WORLDS) + " |"); P("|---|" + "---|" * 6)
for g in WORLDS: P(f"| {g} | " + " | ".join(f3(T_sv[(g, t)]) for t in WORLDS) + " |")
P("\n## Transferred minus native (share)")
P("| target | native | transferred (32) | diff | boot 95% lo | hi | transferred (48, incl 5D) | diff48 |"); P("|---|---|---|---|---|---|---|---|")
for t in PRIM:
    r = TMN[t]; P(f"| {t} | {f3(r['native'])} | {f3(r['trans'])} | {f3(r['diff'])} | {f3(r['lo'])} | {f3(r['hi'])} | {f3(r['trans48'])} | {f3(r['diff48'])} |")
P("\n## NO-PLAN minus graph-Bob (seeds 1-8, native world)")
P("| world | G surv | NP surv | diff surv | 95% | G share | NP share | diff share | 95% |"); P("|---|---|---|---|---|---|---|---|---|")
for w in ["2D", "5D"]:
    r = NPR[w]
    P(f"| {w} | {f3(r['G_sv'])} | {f3(r['NP_sv'])} | {f3(r['dsv'])} | [{f3(r['dsv_lo'])}, {f3(r['dsv_hi'])}] | {f3(r['G_sh'])} | {f3(r['NP_sh'])} | {f3(r['dsh'])} | [{f3(r['dsh_lo'])}, {f3(r['dsh_hi'])}] |")
for w in ["2D", "5D"]:
    P(f"NP {w} per-seed surv diff: {[round(x,3) for x in NPR[w]['per_seed_dsv']]}")
    P(f"NP {w} raw survival in every world: " + ", ".join(f"{t} {f3(v)}" for t, v in NPR[w]['np_all'].items()))
P("\n## Reflex shares, energy, meals")
P("| arm | world | reflex steps | reflex meals | mean energy | meals/1000 |"); P("|---|---|---|---|---|---|")
for k in WORLDS:
    r = Gpair[(k, k)]; P(f"| G native | {k} | {f3(r['rs'])} | {f3(r['rm'])} | {f3(r['E'])} | {f3(r['mpk'])} |")
for w in ["2D", "5D"]:
    r = NPpair[w]; P(f"| NO-PLAN | {w} | {f3(r['rs'])} | {f3(r['rm'])} | {f3(r['E'])} | {f3(r['mpk'])} |")
for mode in ["oracle", "random"]:
    for k in WORLDS:
        r = Spair[(k, mode)]; P(f"| {mode.upper()} | {k} | {f3(r['rs'])} | {f3(r['rm'])} | {f3(r['E'])} | {f3(r['mpk'])} |")
for name, key in [("mean energy", "E"), ("meals per 1000 steps", "mpk"), ("reflex share of steps", "rs"), ("reflex share of meals", "rm")]:
    P(f"\n### G {name} (rows grown in, columns tested in)")
    P("| grown \\ tested | " + " | ".join(WORLDS) + " |"); P("|---|" + "---|" * 6)
    for g in WORLDS: P(f"| {g} | " + " | ".join(f3(Gpair[(g, t)][key]) for t in WORLDS) + " |")
print("\n".join(out))
```
