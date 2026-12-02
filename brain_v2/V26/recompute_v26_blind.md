# V2-6 blind recompute

Independent recompute from the frozen definitions only. I did not open `analyse_v26.py`, `analysis.md`, `analysis.json`, `analysis_stdout.txt`, or any findings or WORKLOG file. My script lives outside the project, in the session scratchpad (`recompute.py`, plus `diag*.py` for the data checks).

Method as specified:
- Per seed: the mean over its 50 lives of `flash_meals_per_1000`, with lives deduplicated by `land` (the last line wins).
- Differences are paired by seed (n = 16).
- 95% percentile bootstrap: 10,000 resamples, with `rng = np.random.default_rng(20261201)` created fresh for every interval and `idx = rng.integers(0, 16, size=(10000, 16))`. The interval is the 2.5 and 97.5 percentiles of the resampled means.
- "above" and "below" count the seeds with a difference > 0 and < 0.

## File completeness

- All 80 `test_{ARM}_{SEED}.jsonl` and all 80 `unseen_{ARM}_{SEED}.jsonl` files are present (5 arms x 16 seeds).
- Every file has exactly 50 lines and 50 distinct lands. There are no duplicates and no missing or incomplete files.
- The `arm` and `seed` fields inside every line match the file name.
- Test lands are 990001-990050 and unseen lands are 995001-995050. Every arm and seed uses the identical land set, and the two sets do not overlap.
- No NaN values occur in `flash_meals_per_1000`. That field equals 1000 x `flash_eaten` / `lifespan` exactly in every life.
- The snapshot files (`_250k`, `_500k`) were not used.

## Per-arm means over seeds

| Arm | test flash_meals_per_1000 | test survived | unseen flash_meals_per_1000 | unseen survived |
|---|---|---|---|---|
| SIGNAL | 1.676 | 0.826 | 1.698 | 0.796 |
| SHAM | 1.680 | 0.814 | 1.578 | 0.762 |
| NO-SIGNAL | 1.591 | 0.796 | 1.623 | 0.751 |
| FOODMARK | 1.828 | 0.816 | 1.904 | 0.804 |
| SIGNAL-OFF | 1.673 | 0.845 | 1.654 | 0.794 |

Share of marked steps moving closer, as the mean over seeds of per-seed sum(toward_mark) / sum(mark_steps):

| Arm | test | unseen |
|---|---|---|
| SIGNAL | 0.444 | 0.439 |
| SHAM | 0.424 | 0.422 |

## Paired differences on the test lands (decision set)

| Contrast | mean | low | high | above | below |
|---|---|---|---|---|---|
| flash_meals SIGNAL − NO-SIGNAL (primary) | 0.085 | 0.013 | 0.156 | 10 | 6 |
| flash_meals SIGNAL − SHAM | -0.004 | -0.121 | 0.114 | 7 | 9 |
| flash_meals SIGNAL − SIGNAL-OFF | 0.002 | -0.071 | 0.076 | 9 | 7 |
| flash_meals FOODMARK − NO-SIGNAL | 0.237 | 0.119 | 0.363 | 14 | 2 |
| survived SIGNAL − NO-SIGNAL | 0.030 | -0.012 | 0.073 | 10 | 6 |
| share closer SIGNAL − SHAM | 0.020 | 0.016 | 0.025 | 16 | 0 |

No test-land difference is exactly 0.

## Paired differences on the unseen lands

| Contrast | mean | low | high | above | below |
|---|---|---|---|---|---|
| flash_meals SIGNAL − NO-SIGNAL (primary) | 0.075 | -0.010 | 0.170 | 9 | 7 |
| flash_meals SIGNAL − SHAM | 0.120 | 0.053 | 0.184 | 14 | 2 |
| flash_meals SIGNAL − SIGNAL-OFF | 0.045 | -0.030 | 0.122 | 10 | 6 |
| flash_meals FOODMARK − NO-SIGNAL | 0.281 | 0.191 | 0.366 | 15 | 1 |
| survived SIGNAL − NO-SIGNAL | 0.045 | 0.000 | 0.086 | 10 | 3 (3 seeds exactly 0) |
| share closer SIGNAL − SHAM | 0.017 | 0.011 | 0.023 | 14 | 2 |

For the unseen survived contrast, the lower end is exactly 0.000000, so it is not > 0. For the unseen primary contrast, the lower end is -0.009980.

## Verdicts

| Verdict | test (decides) | unseen |
|---|---|---|
| Gain (SIGNAL − NO-SIGNAL low > 0) | YES (low 0.013) | NO (low -0.010) |
| Learned to use the signal (primary, SIGNAL − SHAM and SIGNAL − SIGNAL-OFF all low > 0) | NO: SHAM low is -0.121 and SIGNAL-OFF low is -0.071 | NO: primary low is -0.010 and SIGNAL-OFF low is -0.030. SHAM passes on its own (low 0.053) |
| Test works (FOODMARK − NO-SIGNAL low > 0) | YES (low 0.119) | YES (low 0.191) |

## Per-seed values (test), for audit

- SIGNAL − NO-SIGNAL: -0.152, 0.126, 0.356, -0.031, 0.187, 0.160, 0.182, 0.285, 0.115, -0.030, 0.210, 0.201, 0.014, -0.134, -0.080, -0.047
- SIGNAL − SHAM: -0.343, 0.329, -0.083, -0.058, -0.148, 0.235, -0.019, 0.141, 0.389, -0.428, 0.061, 0.346, -0.216, 0.109, -0.193, -0.192
- SIGNAL − SIGNAL-OFF: 0.019, 0.150, 0.019, -0.113, 0.001, 0.132, 0.100, 0.218, 0.141, -0.159, -0.139, 0.283, -0.096, -0.283, -0.153, -0.081
- FOODMARK − NO-SIGNAL: 0.116, 0.036, 0.875, 0.205, 0.466, 0.389, -0.073, 0.378, -0.244, 0.415, 0.144, 0.190, 0.147, 0.354, 0.089, 0.308

## Things I noticed in the data

1. **The "share closer" contrast does not measure use of the mark.**
   - In SIGNAL, `mark_steps == flash_steps` and `toward_mark == toward_flash` in every life, so the mark sits on the flash. Its "share closer to the mark" is just its share closer to the flash.
   - In SHAM, `mark_steps == flash_steps` but `toward_mark != toward_flash`, so the sham mark sits somewhere else.
   - Every arm moves toward the real flash at almost the same rate (mean over seeds of toward_flash / flash_steps):
     - test: SIGNAL 0.444, SHAM 0.441, NO-SIGNAL 0.439, FOODMARK 0.438, SIGNAL-OFF 0.443
     - unseen: 0.439, 0.439, 0.437, 0.434, 0.439
   - With the same bootstrap on toward_flash share, SIGNAL − SHAM gives:
     - test: 0.003 [-0.003, 0.009]
     - unseen: -0.000 [-0.006, 0.006]
   - Within SHAM, toward_flash minus toward_mark is 0.018 [0.016, 0.019] on test.
   - So the 16/16 SIGNAL − SHAM share result (+0.020) is about the size of the general pull toward the flash, which SHAM lives also show. It is not evidence that SIGNAL agents follow the mark.
   - Also, SIGNAL with the mark switched off (SIGNAL-OFF) moves toward flashes at the same rate as SIGNAL.
2. **FOODMARK, NO-SIGNAL and SIGNAL-OFF record `mark_steps = 0` and `toward_mark = 0`.** For NO-SIGNAL and SIGNAL-OFF this is expected. For FOODMARK the arm presumably has a mark, but it is not logged in these fields, so the share cannot be computed for it. This did not affect any planned number.
3. **Test and unseen disagree on SIGNAL − SHAM.** On test it is -0.004 [-0.121, 0.114]; on unseen it is +0.120 [0.053, 0.184]. The flip comes mostly from SHAM's mean dropping on unseen (1.680 to 1.578) while SIGNAL stays flat (1.676 to 1.698). Per-seed SIGNAL − SHAM differences on test are large and of mixed sign (-0.428 to +0.389), so this contrast is noisy.
4. **The primary gain is marginal.** On test the lower end is only 0.013, with 10 of 16 seeds positive. On unseen the lower end is -0.010, with 9 of 16 seeds positive. SIGNAL's flash-meal rate is indistinguishable from SIGNAL-OFF on both land sets (0.002 and 0.045). That points toward something other than the signal at test time, such as a training difference, as the source of SIGNAL's edge over NO-SIGNAL.
5. **The survived lower end on unseen is exactly 0.000.** It fails the "> 0" rule on a boundary, which is worth stating explicitly in any write-up.
6. **Seeds ran on different machines depending on the arm.**
   - Each seed's runs come from either `mindlab-2` (Python 3.14.10) or a Google machine `mindlab-1...internal` (Python 3.14.4). Both used numpy 2.5.3.
   - The machine assignment for a seed differs by arm. Machine-1 (G) seeds per arm:
     - SIGNAL, FOODMARK, SIGNAL-OFF: 3, 6, 9, 12, 15
     - SHAM: 2, 5, 8, 11, 14
     - NO-SIGNAL: 1, 4, 7, 10, 13, 16
   - So the paired contrasts mix machines within a pair for most seeds. That is harmless if the simulation is deterministic across Python patch versions, but I did not verify that.
7. **Lives with the same seed and land differ across arms almost everywhere.** At seed 1, 0 of 50 test lives (and 0 to 3 of 50 unseen) are identical between SIGNAL and another arm. The number of flashes spawned matches in only 26-35 of 50 lands. So the flash schedule is not fixed per land across arms; it depends on the agent's behaviour or on the arm's random-number stream. This is not an error, but the land pairing is weaker than "same world".
8. **Basic consistency checks found no problems.** `survived` is always 0.0 or 1.0, and it always agrees with `dead`. Lifespans range from 126 to 3000. Every line has the same set of keys, and `copy` is "end" for all lines.
