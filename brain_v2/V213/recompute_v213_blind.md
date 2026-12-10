# V2-13 blind recompute (independent, from raw data)

Done 9 Dec 2026 by a separate agent. Script: `C:\Users\User\AppData\Local\Temp\claude\D--aiiab\cd081e49-8f2c-4a18-ae50-9d73a7d1d91c\scratchpad\recompute213\recompute.py` (output `results.md` there).

## What was opened / not opened
- Opened: `V213/questions.md`, `V213/amendment.md`, `V212/questions.md`; `V27/v27.py` (only `plan_tests`/`run_test`/`run`, lines 505-583, plus a grep for "disturbed/BARE/planner", to learn the test-file format); raw data: `V213/output/PN_{LP,BOTH,SHAM-LP}_{1..16}[ _snap250k | _snap500k ].jsonl`, `V213/output/tests/RMW_*.json`, `V212/output/PN_{STALE,ERROR,FROZEN,LP}_*.jsonl` (+ STALE/ERROR snapshots, LP snapshots), `V212/output/tests/RMW_{STALE,ERROR,FROZEN}_*.json`. Directory listings of both output folders.
- Not opened: any analyse_*.py, analysis.md/.json (both output folders contain them; not read), findings.md, recompute_*.md, STATUS.md, D:\acl\WORKLOG.md, the roadmap, v212.py/v213.py, calib.json, checks logs, trainlogs, lpseq files.

## Method
- Per seed: mean over the 50 test lives (lands 995001-050) of each field in the PN jsonl. Arms: LP-R = file `LP`, BOTH-R = `BOTH`, SHAM-R = `SHAM-LP` (V213/output); STALE, ERROR, FROZEN, and V2-12 LP (`LP12` below) from V212/output.
- Home tests (RMW json): home = mean `survived` of `tests.BARE.body` (50 fresh lands); A5s = mean `survived` of `tests.BARE.planner`; R2 = mean of `tests.R2.planner.disturbed` (36 booleans).
- Paired by seed: difference vector over 16 seeds; percentile bootstrap of the mean, 10,000 resamples, `rng = np.random.default_rng(20261208)` created fresh for every interval, `idx = rng.integers(0,16,(10000,16))`, 2.5/97.5 percentiles (numpy default linear).
- Snapshots: per-seed PN survival of the 250k/500k snapshot minus FROZEN's per-seed PN survival (paired by seed).

## Judgement calls
1. "home" = BARE body survival, "A5s" = BARE planner survival, "R2" = R2 planner `disturbed` list, as the brief specifies (consistent with v27.py: BARE runs `t_lives` on FRESH_LANDS; `body` = reflexes on, `planner` = reflexes off).
2. A margin test is a strict inequality (lower > margin, upper < 0).
3. LP-R - SHAM-R was judged with the primaries' directions (steps: upper < 0; survival: lower > 0); the plan names no explicit rule.
4. The 10 rows with `survived = 0` and `lifespan = 3000` (see data checks) were kept as recorded (counted as not survived).
5. `never_right` treated as 0/1; snapshot "minus FROZEN's final" uses FROZEN's PN survival (FROZEN has no snapshots).
## Primaries
| contrast | mean | 95% CI | verdict |
|---|---|---|---|
| P1 noise_per_1000 LP-R - ERROR | 1.444 | [0.593, 2.416] | FAIL |
| P1 noise_per_1000 BOTH-R - ERROR | -0.190 | [-0.493, 0.134] | FAIL |
| P2 steps_to_right LP-R - STALE | 273.980 | [49.904, 520.952] | FAIL |
| P2 steps_to_right BOTH-R - STALE | -25.089 | [-72.731, 24.750] | FAIL |
| P3 survived LP-R - STALE | -0.250 | [-0.323, -0.181] | FAIL |
| P3 survived BOTH-R - STALE | -0.181 | [-0.231, -0.129] | FAIL |

## No loss vs FROZEN
| contrast | mean | 95% CI | verdict |
|---|---|---|---|
| home STALE - FROZEN | 0.000 | [-0.008, 0.006] | PASS |
| A5s STALE - FROZEN | 0.003 | [-0.039, 0.045] | PASS |
| R2 STALE - FROZEN | 0.000 | [0.000, 0.000] | PASS |
| home LP-R - FROZEN | -0.124 | [-0.215, -0.039] | FAIL |
| A5s LP-R - FROZEN | -0.097 | [-0.185, -0.016] | FAIL |
| R2 LP-R - FROZEN | -0.003 | [-0.009, 0.000] | PASS |
| home BOTH-R - FROZEN | 0.006 | [-0.001, 0.013] | PASS |
| A5s BOTH-R - FROZEN | -0.027 | [-0.055, 0.000] | FAIL |
| R2 BOTH-R - FROZEN | 0.000 | [0.000, 0.000] | PASS |
| home ERROR - FROZEN | 0.010 | [0.003, 0.018] | PASS |
| A5s ERROR - FROZEN | 0.006 | [-0.022, 0.036] | PASS |
| R2 ERROR - FROZEN | 0.000 | [0.000, 0.000] | PASS |
| home SHAM-R - FROZEN | -0.680 | [-0.741, -0.621] | FAIL |
| A5s SHAM-R - FROZEN | -0.656 | [-0.709, -0.604] | FAIL |
| R2 SHAM-R - FROZEN | -0.047 | [-0.141, 0.000] | FAIL |

## Is it the progress itself / LP-R vs V2-12 LP (descriptive)
| contrast | mean | 95% CI | verdict |
|---|---|---|---|
| steps_to_right LP-R - SHAM-R | -1459.757 | [-1745.330, -1148.426] | PASS |
| survived LP-R - SHAM-R | 0.215 | [0.128, 0.301] | PASS |
| survived LP-R - LP(V2-12) | 0.122 | [0.047, 0.204] |  |
| steps_to_right LP-R - LP(V2-12) | 338.420 | [124.000, 577.140] |  |
| puz_per_1000 LP-R - LP(V2-12) | -12.243 | [-14.025, -10.601] |  |
| noise_per_1000 LP-R - LP(V2-12) | 0.195 | [-0.844, 1.377] |  |

## Secondaries vs STALE
| contrast | mean | 95% CI |
|---|---|---|
| puz_per_1000 LP-R - STALE | 7.433 | [6.064, 9.009] |
| lifespan LP-R - STALE | -600.000 | [-805.826, -411.267] |
| never_right LP-R - STALE | 0.094 | [0.018, 0.177] |
| rest_idle_share LP-R - STALE | -0.001 | [-0.002, 0.001] |
| puz_per_1000 BOTH-R - STALE | 4.212 | [3.247, 5.166] |
| lifespan BOTH-R - STALE | -305.949 | [-431.619, -179.430] |
| never_right BOTH-R - STALE | -0.009 | [-0.025, 0.007] |
| rest_idle_share BOTH-R - STALE | -0.001 | [-0.002, 0.000] |
| puz_per_1000 ERROR - STALE | 4.640 | [3.534, 5.771] |
| lifespan ERROR - STALE | -392.330 | [-513.113, -259.898] |
| never_right ERROR - STALE | -0.021 | [-0.031, -0.011] |
| rest_idle_share ERROR - STALE | 0.001 | [-0.001, 0.003] |

## Snapshot survival minus FROZEN's final PN survival
| contrast | mean | 95% CI |
|---|---|---|
| LP-R_snap250k - FROZEN | 0.133 | [0.033, 0.229] |
| LP-R_snap500k - FROZEN | 0.059 | [-0.051, 0.165] |
| BOTH-R_snap250k - FROZEN | 0.290 | [0.200, 0.375] |
| BOTH-R_snap500k - FROZEN | 0.194 | [0.086, 0.295] |
| SHAM-R_snap250k - FROZEN | -0.179 | [-0.249, -0.116] |
| SHAM-R_snap500k - FROZEN | -0.146 | [-0.224, -0.073] |
| STALE_snap250k - FROZEN | 0.352 | [0.254, 0.445] |
| STALE_snap500k - FROZEN | 0.354 | [0.275, 0.430] |
| ERROR_snap250k - FROZEN | 0.231 | [0.130, 0.326] |
| ERROR_snap500k - FROZEN | 0.177 | [0.081, 0.266] |
| LP12_snap250k - FROZEN | -0.001 | [-0.081, 0.076] |
| LP12_snap500k - FROZEN | -0.025 | [-0.121, 0.075] |

## Per-arm means (over 16 seed means)
| arm | survived | lifespan | noise_per_1000 | puz_per_1000 | steps_to_right | never_right | rest_idle_share | home | A5s | R2 |
|---|---|---|---|---|---|---|---|---|---|---|
| LP-R | 0.336 | 1727.050 | 4.285 | 13.634 | 422.331 | 0.119 | 0.005 | 0.862 | 0.726 | 0.997 |
| BOTH-R | 0.405 | 2021.101 | 2.651 | 10.413 | 123.262 | 0.016 | 0.005 | 0.992 | 0.796 | 1.000 |
| SHAM-R | 0.121 | 656.731 | 9.216 | 19.943 | 1882.089 | 0.615 | 0.022 | 0.306 | 0.168 | 0.953 |
| STALE | 0.586 | 2327.050 | 2.139 | 6.201 | 148.351 | 0.025 | 0.006 | 0.986 | 0.826 | 1.000 |
| ERROR | 0.375 | 1934.720 | 2.841 | 10.841 | 87.484 | 0.004 | 0.007 | 0.996 | 0.830 | 1.000 |
| FROZEN | 0.220 | 1478.134 | 3.218 | 2.349 | 221.399 | 0.050 | 0.044 | 0.986 | 0.824 | 1.000 |
| LP12 | 0.214 | 1596.349 | 4.091 | 25.877 | 83.911 | 0.003 | 0.008 | - | - | - |

Snapshot survival means: LP-R_snap250k 0.352, LP-R_snap500k 0.279, BOTH-R_snap250k 0.510, BOTH-R_snap500k 0.414, SHAM-R_snap250k 0.041, SHAM-R_snap500k 0.074, STALE_snap250k 0.573, STALE_snap500k 0.574, ERROR_snap250k 0.451, ERROR_snap500k 0.398, LP12_snap250k 0.219, LP12_snap500k 0.195

## Data checks
Issues found by row checks: 10
- surv/lifespan mismatch PN_LP_2.jsonl land 995020
- surv/lifespan mismatch PN_LP_3_snap250k.jsonl land 995048
- surv/lifespan mismatch PN_LP_12_snap250k.jsonl land 995045
- surv/lifespan mismatch PN_BOTH_6_snap500k.jsonl land 995013
- surv/lifespan mismatch PN_BOTH_6_snap500k.jsonl land 995041
- surv/lifespan mismatch PN_BOTH_7_snap500k.jsonl land 995028
- surv/lifespan mismatch PN_BOTH_11_snap500k.jsonl land 995048
- surv/lifespan mismatch PN_STALE_6.jsonl land 995024
- surv/lifespan mismatch PN_STALE_9_snap500k.jsonl land 995041
- surv/lifespan mismatch PN_ERROR_12_snap250k.jsonl land 995031
Nodes per arm: LP-R: ['mindlab-1.us-east4-a.c.aiiab-515203.internal', 'test:mindlab-1.us-east4-a.c.aiiab-515203.internal']; BOTH-R: ['mindlab-1.us-east4-a.c.aiiab-515203.internal', 'test:mindlab-1.us-east4-a.c.aiiab-515203.internal']; SHAM-R: ['mindlab-1.us-east4-a.c.aiiab-515203.internal', 'test:mindlab-1.us-east4-a.c.aiiab-515203.internal']; STALE: ['mindlab-1.us-east4-a.c.aiiab-515203.internal', 'test:mindlab-1.us-east4-a.c.aiiab-515203.internal']; ERROR: ['mindlab-1.us-east4-a.c.aiiab-515203.internal', 'test:mindlab-1.us-east4-a.c.aiiab-515203.internal']; FROZEN: ['mindlab-1.us-east4-a.c.aiiab-515203.internal', 'test:mindlab-1.us-east4-a.c.aiiab-515203.internal']; LP12: ['mindlab-2']
Seeds where LP-R rows equal V2-12 LP rows exactly: []
Seeds where LP-R rows equal SHAM-R rows exactly: []
Arm pairs with identical per-seed means on all fields: []
Per-seed survived: LP-R: 0.24 0.28 0.40 0.44 0.50 0.34 0.10 0.16 0.36 0.24 0.16 0.46 0.42 0.32 0.60 0.36; BOTH-R: 0.54 0.42 0.38 0.44 0.42 0.50 0.44 0.32 0.36 0.24 0.38 0.30 0.46 0.42 0.42 0.44; SHAM-R: 0.28 0.14 0.08 0.04 0.08 0.18 0.26 0.10 0.18 0.08 0.08 0.04 0.00 0.10 0.08 0.22; STALE: 0.56 0.76 0.68 0.64 0.50 0.68 0.62 0.62 0.52 0.52 0.34 0.56 0.56 0.50 0.68 0.64; ERROR: 0.52 0.36 0.54 0.52 0.30 0.36 0.22 0.46 0.24 0.20 0.42 0.56 0.26 0.24 0.36 0.44; FROZEN: 0.46 0.26 0.14 0.18 0.10 0.12 0.20 0.22 0.06 0.50 0.00 0.34 0.06 0.46 0.10 0.32; LP12: 0.32 0.34 0.12 0.28 0.30 0.30 0.28 0.04 0.20 0.16 0.18 0.20 0.18 0.22 0.08 0.22
Per-seed steps_to_right: LP-R: 1189 958 81 716 71 79 1536 132 74 718 78 134 77 715 69 130; BOTH-R: 135 257 72 139 74 76 314 73 137 73 72 77 76 129 72 196; SHAM-R: 1486 1601 2004 2258 1840 1891 1594 1670 1498 2127 1889 2300 2260 1771 2190 1734; STALE: 72 131 192 136 134 191 131 81 192 127 130 80 259 189 248 79; ERROR: 75 78 79 198 80 82 79 71 76 73 74 82 72 68 134 78; FROZEN: 250 251 134 253 80 76 428 260 133 487 423 132 131 249 125 132; LP12: 79 72 138 71 78 74 76 133 78 76 81 81 81 73 73 79
Per-seed noise_per_1000: LP-R: 7.56 6.55 2.25 4.33 2.66 3.21 9.42 4.02 3.37 4.99 3.51 2.67 3.96 4.74 1.92 3.39; BOTH-R: 2.26 3.08 3.32 2.33 2.49 2.08 2.91 3.03 2.67 3.08 2.12 2.43 2.21 2.21 2.68 3.53; SHAM-R: 6.80 9.87 9.39 9.87 11.02 8.67 7.71 9.41 7.66 11.13 9.71 10.22 8.66 9.48 10.89 6.98; STALE: 2.14 1.25 1.54 1.84 2.09 2.27 2.75 1.71 2.00 2.29 2.51 2.31 3.04 2.55 2.09 1.83; ERROR: 2.59 2.38 1.96 2.96 2.72 2.45 3.48 2.68 4.13 3.67 2.66 2.30 2.94 2.74 2.63 3.18; FROZEN: 2.35 2.84 3.01 3.14 3.88 3.07 4.36 3.17 3.36 2.78 4.68 2.42 3.49 3.02 3.07 2.85; LP12: 3.84 3.10 4.20 3.52 3.95 3.79 3.35 5.75 5.46 4.32 3.86 3.25 4.58 3.75 4.58 4.15

### Data-check notes
- Every PN file (main and snapshots, all 7 arms) has exactly 50 rows, lands 995001-995050 once each, arm/seed/tag fields matching the file name, values in range, `never_right` true exactly when `steps_to_right` = 3000. Every RMW file has agent/seed matching, 50 BARE lives per column, 36 R2 entries with no None.
- 10 rows (in LP-R, BOTH-R, STALE, ERROR, main and snapshot files) have `survived` 0.0 with `lifespan` 3000: a death on the last step. Benign, spread over new and reference arms; kept as recorded.
- Machine: all of LP-R, BOTH-R, SHAM-R, STALE, ERROR, FROZEN (PN and tests) ran on node `mindlab-1.us-east4-a...` (Google), as the plan requires. V2-12's own LP ran on node `mindlab-2` (a different machine), so the descriptive LP-R - LP comparison crosses machines.
- No two arms are identical; LP-R rows differ from V2-12 LP rows and from SHAM-R rows on every seed. The SHAM-R yoking (seed s takes LP-R seed s+1's term) could not be verified from the test data alone (not checked: lpseq/trainlogs not opened).
- Notable: SHAM-R is far worse than every other arm (PN survival 0.121, home 0.306 vs FROZEN 0.986), consistent with the amendment's warning that the calibrated record signal pays large one-time jackpots, which a yoked arm receives at unrelated moments.

## Summary of verdicts
- Primary 1 (noise, minus ERROR, upper < 0): LP-R +1.444 [0.593, 2.416] FAIL; BOTH-R -0.190 [-0.493, 0.134] FAIL.
- Primary 2 (steps_to_right, minus STALE, upper < 0): LP-R +273.980 [49.904, 520.952] FAIL; BOTH-R -25.089 [-72.731, 24.750] FAIL.
- Primary 3 (survival, minus STALE, lower > 0): LP-R -0.250 [-0.323, -0.181] FAIL; BOTH-R -0.181 [-0.231, -0.129] FAIL.
- No loss vs FROZEN: STALE and ERROR pass all three; LP-R fails home (-0.124, lower -0.215) and A5s (-0.097, lower -0.185), passes R2; BOTH-R passes home and R2, fails A5s narrowly (-0.027, lower -0.055); SHAM-R fails all three.
- LP-R beats SHAM-R on steps (-1459.757) and survival (+0.215), both intervals clear of 0 (but SHAM-R is a collapsed control).
- LP-R vs V2-12 LP (descriptive, cross-machine): survival +0.122 [0.047, 0.204], steps +338.420 [124.000, 577.140], puzzle -12.243 [-14.025, -10.601], noise +0.195 [-0.844, 1.377].
