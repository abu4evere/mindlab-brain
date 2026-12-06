# V2-10: blind recompute (independent session, 6 Dec 2026 05:24 EST)

## Blind statement
Done by a fresh assistant session (a subagent with no part in the study's analysis). It did **not** open, read, grep or
run `analyse_v210.py` or `exam_crafter/analyse_cx3.py`, and did not open `output/analysis.*` or any findings or
recompute file. It read `questions.md` and `amendment.md` for definitions, and only peeked at raw output files to learn
their formats. All numbers below come from its own numpy-only script (kept outside `D:\mindlab`, in the session's
scratch area: `rc210.py`), run on the raw files. Machine: the creator's PC (Windows), Python + numpy.

## Files read (all present)
- `home/RMW_{BEST,FREE,REPLAY-IS,CRAFTER-REPLAY,CRITIC-REPLAY}_{1..8}.json` (40): 50 lives in each BARE body and planner
  column; 36 entries in each R2 planner `disturbed` list.
- `output/eval_{arm}_{s}_{50,150,250}.jsonl` (96) + `output/eval_BEST_{s}_0.jsonl` (8) = 104: every file has exactly 200
  lines, 200 unique Crafter seeds 300001-300200 (no duplicates, so the keep-the-last rule changed nothing).
- `home/bp/{L2,R2,R5d,M2,M2e,G2,A2,A5s}_{who}_{s}.json` (320).
- `output/{arm}_{s}_log.json` (32): exactly one `ckpt == 250000` entry each.

## Definitions used
As given in the brief: home = mean BARE body `survived`; A5s = mean BARE planner `survived`; R2 = mean of R2 planner
`disturbed`. Achievement rate = 100 × share of lives where it is present; score = exp(mean(log(1 + rate))) − 1 over the
8 reachable or the 22. Crafter scores pool 8 seeds × 200 lives. Mind Lab differences: paired per seed, 10,000 seed
resamples, `default_rng(0)`, 95% percentile interval of the mean. Crafter differences: paired two-level bootstrap, 2,000
resamples, `default_rng(0)` (per resample: draw 8 seeds with replacement, then within each drawn seed resample 200 lives
separately for each arm; score each pooled sample; difference). Point estimates are on the full data. Sleep share = per
life sleep actions / steps, averaged over lives. Bob Profile score = first present of success, survived, ratio, tracks,
else lifespan/3000; overall = mean of the 8 tests per seed, then mean over 8 seeds. n = 8 seeds everywhere.

## 1. Primary (home fresh-land survival at 250k, n = 8 seeds × 50 lives)
| brain | home | per seed |
|---|---|---|
| BEST | 0.9900 | 1.00 .98 .98 1.00 1.00 1.00 .98 .98 |
| FREE | 0.0050 | 0 .02 .02 0 0 0 0 0 |
| REPLAY-IS | 0.1100 | .04 0 .02 .02 .34 .08 0 .38 |
| CRAFTER-REPLAY | 0.0100 | 0 0 .02 0 .02 0 0 .04 |
| CRITIC-REPLAY | 0.0025 | 0 0 0 0 0 .02 0 0 |

- REPLAY-IS − FREE = **+0.1050 [+0.0125, +0.2225]** (lower end > 0: yes)
- REPLAY-IS − BEST = **−0.8800 [−0.9700, −0.7650]** (lower end ≥ −0.10: no)
- **Verdict: NOT keep** (the first condition holds, the second fails by far).

## 2. Content
REPLAY-IS − CRAFTER-REPLAY (home) = **+0.1000 [+0.0150, +0.2075]**; lower end > 0: **yes** (home memories matter).
(Extra: CRAFTER-REPLAY − FREE = +0.0050 [−0.0050, +0.0175].)

## 3. Mind Lab means per brain, and CRITIC-REPLAY contrasts
| brain | home | A5s | R2 |
|---|---|---|---|
| BEST | 0.9900 | 0.8175 | 1.0000 |
| FREE | 0.0050 | 0.0025 | 0.9375 |
| REPLAY-IS | 0.1100 | 0.0600 | 0.8611 |
| CRAFTER-REPLAY | 0.0100 | 0.0000 | 0.7951 |
| CRITIC-REPLAY | 0.0025 | 0.0000 | 0.5139 |

| contrast | home | A5s | R2 |
|---|---|---|---|
| CRITIC-REPLAY − FREE | −0.0025 [−0.0100, +0.0050] | −0.0025 [−0.0075, +0.0000] | −0.4236 [−0.7535, −0.0903] |
| CRITIC-REPLAY − REPLAY-IS | −0.1075 [−0.2250, −0.0175] | −0.0600 [−0.1400, −0.0025] | −0.3472 [−0.6667, −0.0104] |

## 4. Crafter reachable score (and 22-score), pooled 1,600 lives per cell
| brain | 0k | 50k | 150k | 250k |
|---|---|---|---|---|
| BEST | 9.017 (1.514) | | | |
| FREE | | 8.273 (1.418) | 5.524 (1.015) | 5.315 (0.995) |
| REPLAY-IS | | 9.398 (1.531) | 9.124 (1.485) | 9.071 (1.475) |
| CRAFTER-REPLAY | | 8.576 (1.449) | 6.000 (1.054) | 7.203 (1.212) |
| CRITIC-REPLAY | | 9.680 (1.509) | 10.076 (1.540) | 9.552 (1.450) |

Differences at 250k (two-level bootstrap):
| contrast | reachable | 22-score |
|---|---|---|
| FREE − BEST 0k | −3.703 [−5.153, −2.401] | −0.519 [−0.710, −0.370] |
| REPLAY-IS − FREE | +3.756 [+2.120, +5.181] | +0.481 [+0.322, +0.637] |
| REPLAY-IS − BEST 0k | +0.054 [−1.400, +1.155] | −0.038 [−0.204, +0.070] |
| CRAFTER-REPLAY − FREE | +1.888 [+0.895, +2.913] | +0.217 [+0.077, +0.359] |
| CRAFTER-REPLAY − BEST 0k | −1.815 [−2.852, −0.845] | −0.302 [−0.432, −0.188] |
| CRITIC-REPLAY − FREE | +4.237 [+2.689, +5.718] | +0.456 [+0.294, +0.652] |
| CRITIC-REPLAY − BEST 0k | +0.534 [−0.202, +1.279] | −0.063 [−0.137, +0.010] |

Reachable rates (%) at 250k: eat_plant, collect_sapling and place_plant are 0 for every brain, BEST included.
FREE: drink 21.9, wood 31.7, wake_up 95.2, cow 3.7, zombie 6.5. REPLAY-IS: drink 60.5, wood 71.4, wake_up 74.9,
cow 11.8, zombie 23.4. BEST 0k: drink 87.3, wood 85.7, wake_up 49.6, cow 13.8, zombie 16.8. CRITIC-REPLAY: drink 49.7,
wood 75.2, wake_up 52.1, cow 14.9, zombie 46.2.

## 5. Sleep share and cells visited (mean over 1,600 lives)
| brain | 50k | 150k | 250k |
|---|---|---|---|
| BEST 0k | sleep 0.0825, cells 59.9 | | |
| FREE | 0.2461 / 46.1 | 0.7518 / 12.6 | 0.7483 / 11.9 |
| REPLAY-IS | 0.1229 / 54.9 | 0.2750 / 41.5 | 0.2564 / 42.4 |
| CRAFTER-REPLAY | 0.3041 / 47.8 | 0.6622 / 15.6 | 0.5299 / 17.5 |
| CRITIC-REPLAY | 0.1526 / 49.5 | 0.0365 / 44.2 | 0.0153 / 40.9 |

**Priority rule:** FREE − REPLAY-IS sleep share at 250k (per seed, seed bootstrap) = **+0.4919 [+0.3221, +0.6279]**;
lower end > 0: **yes**, so REPLAY-IS's sleep share is below FREE's and the rule does not by itself force V2-11 next.
Per seed FREE: .724 .966 .506 .703 .669 .694 .998 .727; REPLAY-IS: .129 1.000 .073 .224 .142 .195 .207 .081
(seed 2 of REPLAY-IS sleeps 100% of steps).

## 6. Bob Profile (mean of the 8 tests, n = 8 seeds) and drift
| brain | overall | L2 | R2 | R5d | M2 | M2e | G2 | A2 | A5s |
|---|---|---|---|---|---|---|---|---|---|
| BEST | 0.8654 | 0.981 | 1.000 | 0.688 | 1.000 | 0.445 | 0.993 | 1.000 | 0.818 |
| FREE | 0.5635 | 0.112 | 0.941 | 0.453 | 1.000 | 0.113 | 0.913 | 0.973 | 0.003 |
| REPLAY-IS | 0.5562 | 0.203 | 0.858 | 0.562 | 0.695 | 0.152 | 0.999 | 0.920 | 0.060 |
| CRAFTER-REPLAY | 0.5135 | 0.099 | 0.781 | 0.266 | 1.000 | 0.113 | 0.930 | 0.920 | 0.000 |
| CRITIC-REPLAY | 0.4194 | 0.071 | 0.500 | 0.438 | 0.432 | 0.345 | 1.140 | 0.429 | 0.000 |

Weight drift at 250k (mean of 8): FREE 0.990, REPLAY-IS 2.094, CRAFTER-REPLAY 1.567, CRITIC-REPLAY 3.342.

## Readings
- Replay of home memories with V-trace keeps a little of home (0.11 vs FREE 0.005; reliable but small, and carried
  mostly by seeds 5 and 8 at 0.34 and 0.38) and nowhere near BEST (0.99). By the frozen rule: **not a keep**.
- The content matters: replaying recent Crafter instead keeps nothing (0.01).
- In Crafter, REPLAY-IS and CRITIC-REPLAY hold BEST's level (intervals cover 0 vs BEST 0k) while FREE and CRAFTER-REPLAY
  fall; FREE's fall is the sleep habit (sleep 0.75, cells 12). Replay mainly blocks the drift into sleeping.
- CRITIC-REPLAY keeps no home survival and is worst on R2 and the Bob Profile, though best in Crafter with almost no
  sleep; its weights drift most.

## Issues found
1. No missing files, no short files, no duplicate seeds in the evals; 50 lives per battery column; one 250k log entry
   per run.
2. **G2 `ratio` is not capped at 1**: 16 of 40 files exceed 1 (up to 1.548, CRITIC-REPLAY seed 4), mostly in brains
   whose lives are short (the `dense` lifespans ~200-460), so the ratio of two short lifespans is noisy. Taken as given,
   per the brief; it lifts the collapsed arms' Bob Profile a little (CRITIC-REPLAY G2 mean 1.14). Whether the Bob Profile
   should cap it is for the study's own analysis to state.
3. Bob Profile R2 (`success`) and the battery's R2 (`disturbed`) are close but not identical (e.g. FREE 0.941 vs 0.9375);
   they are different files, read as instructed.
