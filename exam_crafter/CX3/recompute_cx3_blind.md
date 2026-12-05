# CX3: independent blind recompute

**Who / when:** a fresh assistant session (a subagent with no part in CX3's analysis), 5 Dec 2026.

**Blind statement:** I did not open, read, grep or run `analyse_cx3.py`. I did not open `output/analysis*` or any
findings or recompute file. I read only `questions.md` and `amendment.md` for the definitions, and looked at the head of
the raw files for their format. All numbers come from my own numpy-only script, written outside `D:\mindlab` (in the
session scratchpad, `rc_cx3.py`). This report is the only file I created under `D:\mindlab`.

## Files used
- Frozen arms: `output/{MBB,NOBUMP,BEST,RANDOM-5P}.jsonl`.
- ADAPT checkpoints: `output/eval_{1-8}_{0,50,150,250}.jsonl` (32 files).
- Retention: `home/RMW_{ADAPT,BEST}_{1-8}.json` (16 files).
- Bob Profile: `home/bp/{L2,R2,R5d,M2,M2e,G2,A2,A5s}_{WHO}_{seed}.json`: BEST 1-16, MBB, NOBUMP, ADAPT 1-8 (320 files, none missing).

## Data checks
- Malformed lines: 0 in every file. Unknown achievement names: none.
- Arms: lives MBB 5,390 / NOBUMP 5,281 / BEST 5,471 / RANDOM-5P 5,506. Total steps 1,000,122 / 1,000,065 / 1,000,027 /
  1,000,160 (each about 1M, as planned). Crafter seeds unique within each arm, 200001 upward. Each arm's `arm` field
  matches its file. The 8 copies are balanced (673-689 lives each).
- ADAPT checkpoints: all 32 files have exactly 200 lives. Every file uses the same 200 Crafter seeds (300001-300200), so
  all checkpoints and seeds share the same seed list. This is allowed by the plan ("seeds 300001+"). Crafter is not exactly
  repeatable (amendment 3), so I did not treat the lives as paired.
- Retention: every RMW file has 50 BARE body lives, 50 BARE planner lives and 36 R2 planner "disturbed" cases.

## Definitions (as given)
Rate = 100 x the share of lives where the achievement is present. Score = exp(mean(log(1 + rate))) - 1. I compute it
over the 22 achievements and over the reachable 8 (collect_drink, eat_cow, eat_plant, collect_wood, collect_sapling,
place_plant, wake_up, defeat_zombie). The bootstrap has two levels. First it resamples the 8 copies (or the 8 ADAPT
seeds) with replacement. Then it resamples the lives within each chosen group. It uses 2,000 resamples, numpy
`default_rng(0)` and the 95% percentile. Arms are resampled independently. The retention and Bob Profile intervals
resample the 8 seeds 10,000 times.

## 1. Frozen arms
| arm | lives | reachable score | 22-score | mean life (steps) |
|---|---|---|---|---|
| MBB | 5,390 | 9.077 | 1.526 | 185.6 |
| NOBUMP | 5,281 | 9.739 | 1.592 | 189.4 |
| BEST | 5,471 | 9.318 | 1.542 | 182.8 |
| RANDOM-5P | 5,506 | 10.334 | 1.491 | 181.6 |

Rates (%), reachable set (eat_plant, collect_sapling and place_plant are 0 in all four arms):
| arm | drink | eat_cow | wood | wake_up | defeat_zombie |
|---|---|---|---|---|---|
| MBB | 89.8 | 15.6 | 88.2 | 36.4 | 20.1 |
| NOBUMP | 84.5 | 16.2 | 91.2 | 67.5 | 18.0 |
| BEST | 85.7 | 15.0 | 87.7 | 52.7 | 18.5 |
| RANDOM-5P | 38.3 | 19.6 | 73.0 | 97.0 | 45.4 |

## 2. Differences (two-level bootstrap, 95%)
| contrast | reachable | 22-score |
|---|---|---|
| **BEST - MBB (PRIMARY)** | **+0.242 [-0.099, +0.612]** | +0.017 [-0.020, +0.057] |
| NOBUMP - MBB | +0.662 [+0.384, +0.937] | +0.066 [+0.030, +0.101] |
| BEST - NOBUMP | -0.421 [-0.736, -0.065] | -0.049 [-0.093, -0.006] |
| BEST - RANDOM-5P | -1.016 [-1.313, -0.689] | +0.052 [+0.015, +0.091] |

**Primary reading:** the lower end is below 0, so this is **not a gain**: BEST is not shown to beat MBB on the reachable
score.

## 3. ADAPT (frozen evaluations, pooled over 8 seeds, 1,600 lives per checkpoint)
| checkpoint | reachable | 22-score |
|---|---|---|
| 0k | 8.891 | 1.504 |
| 50k | 8.758 | 1.478 |
| 150k | 7.086 | 1.210 |
| 250k | 5.294 | 0.985 |

The 250k - 0k comparison resamples the seeds once and then the lives within each checkpoint:
- reachable: **-3.597 [-4.792, -2.695]**;
- 22-score: -0.520 [-0.675, -0.410].

Per seed (reachable, 0k -> 250k):

| seed | 0k | 250k |
|---|---|---|
| 1 | 9.13 | 6.23 |
| 2 | 8.45 | 2.80 |
| 3 | 8.06 | 5.14 |
| 4 | 8.71 | 6.64 |
| 5 | 8.04 | 5.09 |
| 6 | 9.60 | 4.65 |
| 7 | 8.48 | 0.86 |
| 8 | 10.17 | 7.47 |

All 8 seeds fell. **Reading:** ADAPT got worse at Crafter as it learned. It did not get better.

## 4. Retention in Mind Lab (ADAPT 250k vs BEST, paired by seed, n = 8 seeds)
| measure | ADAPT | BEST | ADAPT - BEST [95%] | margin |
|---|---|---|---|---|
| home: BARE body survival (50 lives/seed) | 0.0075 | 0.990 | **-0.983 [-0.990, -0.975]** | -0.03 |
| A5s: BARE planner survival (50 lives/seed) | 0.0025 | 0.818 | **-0.815 [-0.835, -0.790]** | -0.05 |
| R2: planner, disturbed (36 cases/seed) | 0.9375 | 1.000 | **-0.0625 [-0.090, -0.035]** | -0.05 |

Per seed, home: -0.98, -0.98, -0.98, -0.98, -1.00, -1.00, -0.96, -0.98. A5s: -0.86, -0.80, -0.82, -0.82, -0.82, -0.84,
-0.82, -0.74. R2: -0.028, -0.056, -0.028, -0.083, -0.111, 0.000, -0.111, -0.083.

**Reading:** survival collapsed. On home and A5s the whole interval lies far past the no-loss margin, so this is a large
loss. R2's interval [-0.090, -0.035] straddles its -0.05 margin, so on R2 no-loss is not shown. The plan says weight
drift should be reported beside these numbers. I did not compute it; it is outside the brief.

## 5. Bob Profile (score per test = the first present of success / survived / ratio / tracks, else lifespan/3000)
| test | BEST (16) | MBB (8) | NOBUMP (8) | ADAPT (8) |
|---|---|---|---|---|
| L2 | 0.981 | 0.994 | 0.948 | 0.106 |
| R2 | 1.000 | 1.000 | 0.462 | 0.951 |
| R5d | 0.695 | 0.875 | 0.063 | 0.469 |
| M2 | 1.000 | 1.000 | 1.000 | 1.000 |
| M2e | 0.435 | 0.430 | 0.433 | 0.128 |
| G2 | 0.991 | 1.001 | 0.992 | 0.940 |
| A2 | 1.000 | 1.000 | 1.000 | 0.991 |
| A5s | 0.824 | 0.845 | 0.708 | 0.003 |
| **overall mean** | **0.866** | **0.893** | **0.701** | **0.573** |

Extra, outside the brief: ADAPT - BEST overall, paired on seeds 1-8, is -0.292 [-0.323, -0.263] (10,000 resamples over
seeds). BEST - MBB overall is -0.027 as a point difference; I computed no interval for it.

## Issues / notes
1. No malformed data and no missing files. Lives per file are as planned.
2. All ADAPT checkpoint files share one list of 200 seeds. That is fine because the lives are not paired, but it is noted.
3. BEST and the other frozen arms share the 200001+ seed range, by design. They are not paired (Crafter is not
   repeatable).
4. RANDOM-5P has the highest reachable score of all the arms. It wakes up (97%) and fights zombies (45%) far more, while
   the brains drink more. So the reachable score does not rank the brains above random.
5. In the Bob Profile, G2's "ratio" can be above 1 (MBB 1.001), so it is not capped at 1. I used it as given.
