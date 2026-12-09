# V2-12 blind recompute (independent of analyse_v212.py)

Done 9 Dec 2026 by a separate agent, from the raw output files and the frozen definitions only.
Script: `C:\Users\User\AppData\Local\Temp\claude\D--aiiab\cd081e49-8f2c-4a18-ae50-9d73a7d1d91c\scratchpad\recompute212\recompute.py`
(results dump `results.json` next to it).

## What I opened and did not open
- **Opened:** `questions.md`, `amendment.md` (definitions); `output/PN_*.jsonl` (all arms, seeds, snapshots);
  `output/tests/RMW_*.json`; `V27/v27.py` lines around `run()` / `run_test()` / R2 only, to learn the home-test
  file format (BARE body = reflexes on, BARE planner = reflexes off; R2 planner "disturbed" = detour success list).
  Directory listings of `output/`.
- **Not opened:** `analyse_v212.py`, `output/analysis.md`, `output/analysis.json` (seen in the listing, not read),
  any findings.md, STATUS.md, WORKLOG.md, the roadmap draft, any `analyse_*.py`, `v212.py` (not needed: the
  records are self-describing), the train/test `.out` logs, trainlogs, `calib.json`, the `.npz` files.

## Method
- Per (arm, seed): one record per land (keyed by `land`), mean of each field over the 50 lands 995001-050.
  `never_right` (bool) averaged as a share; `steps_to_right` used as stored (never-right lives already hold 3,000).
- Home: per seed, home = mean of BARE body `survived` (50 lives), A5s = mean of BARE planner `survived` (50 lives),
  R2 = share of `true` in R2 planner `disturbed` (36 trials).
- Differences paired by seed 1-16 (arm − reference, per seed), then mean.
- 95% percentile bootstrap: for **every** interval a fresh `np.random.default_rng(20261208)`,
  `idx = rng.integers(0, 16, (10000, 16))`, resampled means of the 16 paired differences, `np.percentile` 2.5 and 97.5
  (numpy default linear interpolation).
- Rules as frozen: P1, P2 PASS if upper < 0; P3 PASS if lower > 0; no-loss: home lower > −0.03, A5s and R2 lower > −0.05.

## Judgement calls
1. R2 = the planner column's `disturbed` list (as instructed), success share over its 36 trials; the body column's R2
   is not used. No `None` values were present, so no rule for them was needed.
2. Home and A5s come from BARE only (V2-7's other tests are not in these files).
3. `never_right` and `survived` are averaged per seed like any other field (shares).
4. Snapshot comparisons: snapshot arm (250k or 500k) minus FROZEN's final PN file (FROZEN has no snapshots), paired by seed.
5. "No loss" is applied to SHAM-LP too, as the brief lists it; the frozen plan says "each learning arm".
6. Extra descriptive comparisons (not in the plan) are labelled "extra" and judged nothing.

## Data checks (all passed; 0 problems flagged)
- All 96 `PN_{ARM}_{SEED}.jsonl` present; all 160 snapshot files present for the 5 trained arms; no snapshots for FROZEN;
  all 96 `RMW_*.json` present.
- Every PN file: exactly 50 lines, 50 unique lands = 995001-050, no duplicates, the same key set in every record,
  `arm`/`seed` inside match the file name, `tag` empty.
- `survived` ∈ {0, 1}; survived ⇒ lifespan 3,000; lifespan in (0, 3000]; never_right ⇔ steps_to_right = 3,000;
  steps_to_right ≤ lifespan when right; no NaN/None.
- noise_per_1000 × lifespan / 1000, puz_per_1000 × lifespan / 1000 and rest_idle_share × lifespan are whole numbers
  in all 12,800 records (rates are consistent with integer counts).
- RMW files: agent/seed match; tests are exactly R2 and BARE; BARE lists 50 long, R2 lists 36 long.
- Machines: FROZEN, STALE, ERROR (PN and home) ran on mindlab-1 (Google); LP, BOTH, SHAM-LP on mindlab-2 (Oracle).
  So the key contrasts LP/BOTH vs STALE and vs ERROR are also cross-machine (mindlab-1: GCP kernel, Python 3.14.4,
  numpy 2.5.3; mindlab-2: Oracle kernel, Python 3.14.10, numpy 2.5.3). Each arm ran entirely on one machine. Not a
  data error, but noted.
- **Anomaly: SHAM-LP collapses** in all 16 seeds: never_right 0.654, steps_to_right 1,994.5, PN survival 0.105,
  lifespan 575, home 0.316, A5s 0.175 (FROZEN: 0.986, 0.824). Already visible at the 250k snapshot (never_right 0.309)
  and worse at 500k (0.529). Two seeds (5, 6) also lose R2 (0.53, 0.78).
- **Anomaly: LP and BOTH survive at about FROZEN's level** (0.214, 0.245 vs FROZEN 0.220), while STALE reaches 0.586;
  LP/BOTH make far more puzzle attempts (25.9, 23.1 per 1,000 vs STALE 6.2).

## Per-arm means (16 seeds; PN fields over 50 lives each)

| arm | survived | lifespan | noise/1000 | puzzle/1000 | steps_to_right | never_right | idle rest | home | A5s | R2 |
|---|---|---|---|---|---|---|---|---|---|---|
| FROZEN | 0.220 | 1478.134 | 3.218 | 2.349 | 221.399 | 0.050 | 0.044 | 0.986 | 0.824 | 1.000 |
| STALE | 0.586 | 2327.050 | 2.139 | 6.201 | 148.351 | 0.025 | 0.006 | 0.986 | 0.826 | 1.000 |
| LP | 0.214 | 1596.349 | 4.091 | 25.877 | 83.911 | 0.003 | 0.008 | 0.998 | 0.839 | 0.990 |
| BOTH | 0.245 | 1708.773 | 3.444 | 23.105 | 86.918 | 0.004 | 0.007 | 1.000 | 0.850 | 0.995 |
| ERROR | 0.375 | 1934.720 | 2.841 | 10.841 | 87.484 | 0.004 | 0.007 | 0.996 | 0.830 | 1.000 |
| SHAM-LP | 0.105 | 574.695 | 9.364 | 20.305 | 1994.509 | 0.654 | 0.017 | 0.316 | 0.175 | 0.957 |

Snapshot PN means (survived / steps_to_right / never_right / noise / puzzle / lifespan):

| arm | 250k | 500k |
|---|---|---|
| STALE | 0.573 / 255.874 / 0.061 / 2.523 / 2.981 / 2210.594 | 0.574 / 255.597 / 0.061 / 2.248 / 4.024 / 2235.939 |
| LP | 0.219 / 178.803 / 0.035 / 3.592 / 15.922 / 1515.512 | 0.195 / 112.812 / 0.013 / 3.759 / 21.335 / 1495.253 |
| BOTH | 0.321 / 197.371 / 0.041 / 3.074 / 9.706 / 1778.678 | 0.222 / 101.594 / 0.009 / 3.525 / 15.936 / 1595.931 |
| ERROR | 0.451 / 171.002 / 0.033 / 2.317 / 5.569 / 2105.153 | 0.398 / 153.611 / 0.026 / 2.433 / 7.169 / 2030.144 |
| SHAM-LP | 0.237 / 978.884 / 0.309 / 6.326 / 7.400 / 1226.665 | 0.174 / 1627.098 / 0.529 / 7.334 / 15.272 / 886.382 |

## Primaries

| test | difference | mean | 95% CI | rule | result |
|---|---|---|---|---|---|
| P1 noise | LP − ERROR | 1.249 | [0.912, 1.617] | upper < 0 | **FAIL** |
| P1 noise | BOTH − ERROR | 0.603 | [0.314, 0.914] | upper < 0 | **FAIL** |
| P2 steps to right | LP − STALE | −64.440 | [−94.473, −34.586] | upper < 0 | **PASS** |
| P2 steps to right | BOTH − STALE | −61.434 | [−92.000, −33.280] | upper < 0 | **PASS** |
| P3 PN survival | LP − STALE | −0.373 | [−0.434, −0.316] | lower > 0 | **FAIL** |
| P3 PN survival | BOTH − STALE | −0.341 | [−0.394, −0.290] | lower > 0 | **FAIL** |

P1 fails in the wrong direction (LP and BOTH touch noise *more* than ERROR); P3 fails in the wrong direction
(clearly worse survival than STALE).

## No loss at home (arm − FROZEN)

| arm | home (lower > −0.03) | A5s (lower > −0.05) | R2 (lower > −0.05) |
|---|---|---|---|
| STALE | 0.000 [−0.008, 0.006] PASS | 0.003 [−0.039, 0.045] PASS | 0.000 [0.000, 0.000] PASS |
| LP | 0.011 [0.005, 0.018] PASS | 0.015 [−0.024, 0.047] PASS | −0.010 [−0.017, −0.003] PASS |
| BOTH | 0.014 [0.009, 0.020] PASS | 0.026 [0.003, 0.049] PASS | −0.005 [−0.010, 0.000] PASS |
| ERROR | 0.010 [0.003, 0.018] PASS | 0.006 [−0.022, 0.036] PASS | 0.000 [0.000, 0.000] PASS |
| SHAM-LP | −0.670 [−0.750, −0.595] FAIL | −0.649 [−0.703, −0.599] FAIL | −0.043 [−0.116, 0.000] FAIL |

## Is it the progress itself (LP − SHAM-LP)

| measure | mean | 95% CI |
|---|---|---|
| steps_to_right | −1910.597 | [−2124.915, −1710.335] |
| PN survival | 0.109 | [0.056, 0.159] |

Both favour LP, but SHAM-LP is a collapsed control (see anomalies), so this says little about "progress itself".

## Secondaries (arm − STALE)

| arm | puzzle/1000 | lifespan | never_right | idle rest |
|---|---|---|---|---|
| LP | 19.677 [18.125, 21.234] | −730.701 [−899.862, −582.880] | −0.022 [−0.033, −0.013] | 0.002 [0.000, 0.004] |
| BOTH | 16.904 [14.784, 19.126] | −618.278 [−728.941, −507.028] | −0.021 [−0.031, −0.011] | 0.001 [−0.000, 0.003] |
| ERROR | 4.640 [3.534, 5.771] | −392.330 [−513.113, −259.898] | −0.021 [−0.031, −0.011] | 0.001 [−0.001, 0.003] |

Snapshot PN survival (arm − FROZEN final):

| arm | 250k | 500k |
|---|---|---|
| STALE | 0.352 [0.254, 0.445] | 0.354 [0.275, 0.430] |
| LP | −0.001 [−0.081, 0.076] | −0.025 [−0.121, 0.075] |
| BOTH | 0.101 [0.012, 0.182] | 0.002 [−0.081, 0.084] |
| ERROR | 0.231 [0.130, 0.326] | 0.177 [0.081, 0.266] |
| SHAM-LP | 0.018 [−0.100, 0.139] | −0.046 [−0.167, 0.085] |

## Extra (descriptive, not in the plan)

| difference | mean | 95% CI |
|---|---|---|
| ERROR − STALE noise/1000 | 0.702 | [0.429, 1.007] |
| LP − STALE noise/1000 | 1.951 | [1.556, 2.402] |
| BOTH − STALE noise/1000 | 1.305 | [1.019, 1.613] |
| ERROR − STALE steps_to_right | −60.867 | [−91.313, −30.775] |
| ERROR − STALE survival | −0.211 | [−0.275, −0.144] |
| STALE − FROZEN survival | 0.366 | [0.276, 0.448] |
| SHAM-LP − STALE survival | −0.481 | [−0.541, −0.422] |

Note: ERROR learns the table about as fast as LP/BOTH (steps_to_right 87.5 vs 83.9/86.9), so the P2 gain is shared by
any prediction-error-based curiosity, not specific to LP.
