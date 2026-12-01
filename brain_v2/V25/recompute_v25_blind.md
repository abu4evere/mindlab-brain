# V2-5 blind recompute of the key numbers

**Computed blind**, 1 Dec 2026, by an independent agent from the raw output files only, with a fresh numpy script written outside D:\mindlab (`scratchpad\rc25.py`). **Not opened:** `analyse_v25.py`, any `analysis.json` / `analysis.md` / `analysis_stdout.txt`, any `findings*.md`, any `recompute*.md`, `STATUS.md`, or any other study's analysis script. **Opened:** `questions.md` (the frozen plan; its "PROPOSED FINAL PLAN" section binding), the first lines of a few output files to learn their format, and the data files listed below. `v25.py` was not needed and not opened.

## Files read

- Test lives (lands 990001-990050): `V25/output/test_{ARM}_{SEED}.jsonl`, ARM in CHILD-GOAL, CHILD-NOGOAL, CHILD-SHAM, ABLATE-ALL, ABLATE-PLACE, seeds 1-16 (80 files).
- Retirement reference: `V22/output/ref_GUIDE-REFLEX_{SEED}.jsonl`, seeds 1-16 (16 files).
- Home lands (910001-910050): `V25/output/H_{ARM}_{SEED}.jsonl`, ARM in CHILD-GOAL, CHILD-NOGOAL, CHILD-SHAM (48 files); reference `V23/output/H_FROZEN_{SEED}.jsonl` (16 files).
- Bob Profile: `V25/bp_output/{TEST}_{ARM}_{SEED}.json`, 8 tests x 3 arms x 16 seeds (384 files); reference `V23/bp_output/{TEST}_RMS_{SEED}.json` (128 files).
- Total data files read: 768.

## Data checks

- Missing files / wrong land counts / land sets / Bob Profile label mismatches: **0**
- Every jsonl file has exactly 50 distinct lands, equal to the expected land set (990001-050 or 910001-050).
- Duplicate land records (last kept): none
- Every Bob Profile file's `test` and `agent` labels match its file name (agent = `{ARM}_{SEED}`, RMS as `RMS_{SEED}`).
- The `arm` / `seed` fields inside the 80 test jsonl files match the file name: yes, all lives.
- Bob Profile score key used per test: L2 = lifespan/3000; R2 = success; R5d = success; M2 = success; M2e = success; G2 = ratio; A2 = tracks; A5s = survived.
- Snapshot files (`_1000k`, `_end`, etc.) exist but were not analysed.

## Definitions

- Per-seed value = mean over the seed's 50 lives (chains per life; survival = mean of `survived`), or the single Bob Profile score (first key present among success, survived, ratio, tracks; otherwise lifespan/3000).
- Paired by seed: difference = arm − reference per seed, n = 16.
- Interval: 95% percentile bootstrap over the 16 seed differences; `numpy.random.default_rng(20261206)`, fresh for every interval, `rng.integers(0, 16, size=(10000, 16))`, percentiles 2.5 and 97.5 of the resampled means.

## Arm means (test lands 990001-050; mean of 16 seed means)

| arm | chains per life | survival |
|---|---|---|
| CHILD-GOAL | 0.711 | 0.820 |
| CHILD-NOGOAL | 0.699 | 0.810 |
| CHILD-SHAM | 0.771 | 0.864 |
| ABLATE-ALL | 0.761 | 0.824 |
| ABLATE-PLACE | 0.758 | 0.823 |
| GUIDE-REFLEX | 1.749 | 0.818 |

## Primary and goal-use comparisons

| comparison | mean | 95% interval | seeds >0 | seeds <0 |
|---|---|---|---|---|
| chains CHILD-GOAL − CHILD-NOGOAL (PRIMARY) | +0.012 | [-0.154, +0.172] | 8 | 8 |
| chains CHILD-GOAL − ABLATE-ALL | -0.050 | [-0.095, -0.005] | 4 | 10 |
| chains CHILD-GOAL − CHILD-SHAM | -0.060 | [-0.254, +0.114] | 6 | 10 |
| chains CHILD-GOAL − ABLATE-PLACE | -0.046 | [-0.110, +0.021] | 5 | 10 |
| survival CHILD-GOAL − CHILD-NOGOAL | +0.010 | [-0.048, +0.071] | 7 | 8 |

## No-loss gates

### CHILD-GOAL

| Bob Profile test | arm mean | RMS mean | arm − RMS | 95% interval | seeds >0 | seeds <0 | lower end ≥ −0.05 |
|---|---|---|---|---|---|---|---|
| L2 | 0.876 | 0.896 | -0.020 | [-0.057, +0.019] | 6 | 10 | **no** |
| R2 | 0.212 | 0.260 | -0.049 | [-0.106, +0.009] | 5 | 10 | **no** |
| R5d | 0.102 | 0.125 | -0.023 | [-0.086, +0.039] | 5 | 6 | **no** |
| M2 | 0.782 | 0.818 | -0.035 | [-0.111, +0.027] | 7 | 9 | **no** |
| M2e | 0.468 | 0.502 | -0.035 | [-0.079, +0.010] | 5 | 9 | **no** |
| G2 | 0.800 | 0.820 | -0.021 | [-0.076, +0.041] | 4 | 12 | **no** |
| A2 | 0.759 | 0.804 | -0.045 | [-0.152, +0.058] | 7 | 7 | **no** |
| A5s | 0.240 | 0.274 | -0.034 | [-0.111, +0.048] | 7 | 8 | **no** |
| 8-test mean | 0.530 | 0.562 | -0.033 | [-0.074, +0.008] | 6 | 10 | (descriptive) |

Home survival (lands 910001-050): CHILD-GOAL 0.828, H_FROZEN 0.859, difference -0.031 [-0.086, +0.028], seeds >0 / <0: 4 / 9; lower end > −0.03: **no**.

**Bob Profile gate: FAIL** (lower end below −0.05 on: L2, R2, R5d, M2, M2e, G2, A2, A5s); **home survival gate: FAIL**.

### CHILD-NOGOAL

| Bob Profile test | arm mean | RMS mean | arm − RMS | 95% interval | seeds >0 | seeds <0 | lower end ≥ −0.05 |
|---|---|---|---|---|---|---|---|
| L2 | 0.855 | 0.896 | -0.041 | [-0.084, -0.002] | 6 | 10 | **no** |
| R2 | 0.229 | 0.260 | -0.031 | [-0.092, +0.030] | 7 | 8 | **no** |
| R5d | 0.133 | 0.125 | +0.008 | [-0.055, +0.070] | 5 | 6 | **no** |
| M2 | 0.788 | 0.818 | -0.030 | [-0.094, +0.022] | 4 | 10 | **no** |
| M2e | 0.474 | 0.502 | -0.029 | [-0.064, +0.009] | 3 | 10 | **no** |
| G2 | 0.819 | 0.820 | -0.001 | [-0.062, +0.060] | 9 | 7 | **no** |
| A2 | 0.741 | 0.804 | -0.063 | [-0.165, +0.040] | 5 | 9 | **no** |
| A5s | 0.244 | 0.274 | -0.030 | [-0.103, +0.039] | 7 | 7 | **no** |
| 8-test mean | 0.535 | 0.562 | -0.027 | [-0.065, +0.008] | 6 | 10 | (descriptive) |

Home survival (lands 910001-050): CHILD-NOGOAL 0.821, H_FROZEN 0.859, difference -0.037 [-0.090, +0.015], seeds >0 / <0: 7 / 8; lower end > −0.03: **no**.

**Bob Profile gate: FAIL** (lower end below −0.05 on: L2, R2, R5d, M2, M2e, G2, A2, A5s); **home survival gate: FAIL**.

### CHILD-SHAM

| Bob Profile test | arm mean | RMS mean | arm − RMS | 95% interval | seeds >0 | seeds <0 | lower end ≥ −0.05 |
|---|---|---|---|---|---|---|---|
| L2 | 0.893 | 0.896 | -0.003 | [-0.047, +0.035] | 8 | 8 | yes |
| R2 | 0.210 | 0.260 | -0.050 | [-0.108, +0.005] | 5 | 10 | **no** |
| R5d | 0.156 | 0.125 | +0.031 | [-0.031, +0.086] | 9 | 4 | yes |
| M2 | 0.790 | 0.818 | -0.028 | [-0.101, +0.032] | 7 | 7 | **no** |
| M2e | 0.468 | 0.502 | -0.035 | [-0.090, +0.020] | 6 | 9 | **no** |
| G2 | 0.797 | 0.820 | -0.023 | [-0.091, +0.042] | 6 | 10 | **no** |
| A2 | 0.750 | 0.804 | -0.054 | [-0.183, +0.076] | 7 | 8 | **no** |
| A5s | 0.294 | 0.274 | +0.020 | [-0.056, +0.091] | 10 | 5 | **no** |
| 8-test mean | 0.545 | 0.562 | -0.018 | [-0.067, +0.028] | 10 | 6 | (descriptive) |

Home survival (lands 910001-050): CHILD-SHAM 0.865, H_FROZEN 0.859, difference +0.006 [-0.059, +0.063], seeds >0 / <0: 8 / 6; lower end > −0.03: **no**.

**Bob Profile gate: FAIL** (lower end below −0.05 on: R2, M2, M2e, G2, A2, A5s); **home survival gate: FAIL**.

## Retirement test (CHILD-GOAL against GUIDE-REFLEX, lands 990001-050)

| comparison | mean | 95% interval | seeds >0 | seeds <0 |
|---|---|---|---|---|
| chains CHILD-GOAL − GUIDE-REFLEX | -1.038 | [-1.478, -0.594] | 2 | 14 |
| survival CHILD-GOAL − GUIDE-REFLEX | +0.002 | [-0.065, +0.075] | 7 | 9 |

Chains lower end > −0.2: **no**; survival lower end > −0.03: **no**; CHILD-GOAL's no-loss gates: **fail**. **Carry reflex can be retired: NO.**

## Readings (the plan's rules)

- **"Learned to use the goal"** (primary lower end > 0 AND CHILD-GOAL − ABLATE-ALL lower end > 0): primary lower end -0.154, ABLATE-ALL lower end -0.095 → **NO**.
- **"Uses the place information"** (both of the above AND CHILD-GOAL − CHILD-SHAM lower end > 0): SHAM lower end -0.254 → **NO**.
- No-loss gates (Bob Profile / home survival): CHILD-GOAL fail / fail; CHILD-NOGOAL fail / fail; CHILD-SHAM fail / fail.
- Retirement test: **not passed**.
- Notes: CHILD-GOAL − ABLATE-ALL is -0.050 [-0.095, -0.005]: the only goal-use interval that excludes 0, and it lies below 0 (switching the goal input off at test slightly raised chains). Seed counts >0 and <0 need not sum to 16 (some seed differences are exactly 0). Home survival compared with V23's H_FROZEN, as instructed for this recompute.

## Per-seed values (seeds 1-16)

| seed | chains CHILD-GOAL | chains CHILD-NOGOAL | chains CHILD-SHAM | chains ABLATE-ALL | chains ABLATE-PLACE | chains GUIDE-REFLEX |
|---|---|---|---|---|---|---|
| 1 | 0.800 | 0.900 | 0.440 | 1.000 | 0.800 | 2.020 |
| 2 | 0.940 | 0.640 | 0.600 | 0.940 | 1.260 | 3.080 |
| 3 | 0.720 | 0.480 | 1.220 | 0.760 | 0.780 | 1.640 |
| 4 | 0.420 | 0.900 | 1.460 | 0.520 | 0.520 | 2.120 |
| 5 | 1.140 | 0.660 | 0.580 | 1.000 | 0.900 | 1.640 |
| 6 | 1.080 | 0.800 | 1.200 | 1.180 | 0.940 | 0.800 |
| 7 | 0.600 | 0.920 | 0.680 | 0.700 | 0.580 | 2.020 |
| 8 | 0.540 | 0.600 | 0.520 | 0.560 | 0.480 | 1.760 |
| 9 | 0.660 | 0.520 | 0.640 | 0.740 | 0.720 | 0.820 |
| 10 | 0.360 | 0.600 | 0.660 | 0.340 | 0.480 | 1.680 |
| 11 | 0.680 | 0.640 | 0.720 | 0.640 | 0.820 | 3.120 |
| 12 | 0.420 | 0.760 | 0.700 | 0.380 | 0.520 | 3.200 |
| 13 | 0.580 | 0.640 | 0.720 | 0.760 | 0.740 | 1.200 |
| 14 | 0.320 | 0.900 | 0.400 | 0.520 | 0.460 | 0.980 |
| 15 | 0.920 | 0.400 | 0.980 | 0.920 | 0.820 | 1.380 |
| 16 | 1.200 | 0.820 | 0.820 | 1.220 | 1.300 | 0.520 |

