# LV1: blind independent recompute

**Computed blind** on 4 Dec 2026 by a fresh assistant session (a subagent with no view of the study's analysis). I did
**not** open, read, search or run `analyse_lv1.py`, and did not open `output/analysis.json`, `output/analysis.md`,
`output/analysis_stdout.txt` or any findings file. I read `questions.md` and `amendment.md` (definitions) and `lv1.py`
(only to learn the raw file format). The numbers come from my own numpy-only script, kept outside `D:\mindlab` (in the
session scratchpad, `lv1rc/rc.py`).

## Files read
`D:\mindlab\levin\LV1\output\LV1_{AGENT}_{SEED}.json` for AGENT in BEST, NAIVE, BEST-NOPLAN, NAIVE-NOPLAN, RAND, SCRIPT
and SEED 1-16. **All 96 present**; each file's `agent` and `seed` fields match its name. Every file reports the same
machine: DESKTOP-B9PA260, Windows-10-10.0.19045, Python 3.14.10, numpy 2.5.3.

## Definitions used
- Per agent, seed, test and column: the success rate = the mean of the boolean list (`disturbed`, `sham` or
  `undisturbed`), ignoring nulls (there were none). BARE: the mean of `survived` over the lives.
- "Planner" = the `planner` column (reflexes off); "body" = the `body` column (reflexes on). SCRIPT has planner only.
- Differences are paired by seed (seed s of agent A minus seed s of agent B), then averaged over the 16 seeds.
- Interval: 95% percentile bootstrap over the 16 seeds (or seed differences), 10,000 resamples, numpy
  `default_rng(20261204)`, the same resample indices for every 16-seed quantity.
- Signature rate (per seed): the mean of the non-null `signature` values in the BROKEN planner `cases`; then averaged
  over seeds. (In `lv1.py`, `signature` is null when the broken move was never tried, and true only when the food was
  reached and the undamaged-map distance rose after the first failed attempt.)
- p_broken and attempts: per seed, the mean over that seed's BROKEN planner cases, then averaged over seeds (the pooled
  mean over all cases is given too; they agree to 3 decimals).

## Data checks
- Counts per list: R2 = 36 and R5d = 8 per seed and column for every agent; BARE = 50 lives per seed and column; body
  column BLOCK and BROKEN = 50 per seed for every agent.
- Planner column BLOCK and BROKEN counts vary by agent and seed (cases where the walk had not reached step 3, or no
  direction could be picked, are dropped by `lv1.py`): BROKEN planner totals over 16 seeds: BEST 800 (50 each), NAIVE 741
  (44-48), BEST-NOPLAN 763 (46-49), NAIVE-NOPLAN 743 (44-48), RAND 738 (45-48), SCRIPT 800. BLOCK planner totals: BEST
  800, NAIVE 734, BEST-NOPLAN 764, NAIVE-NOPLAN 745, RAND 743, SCRIPT 800. So paired differences on BROKEN/BLOCK compare
  case sets that are not identical between agents (most of the 50 lands are shared).
- No malformed entries: all success values are booleans, no nulls; in BROKEN, `disturbed`, `sham`, `undisturbed` and
  `cases` have equal lengths; every case's `goal` equals the matching `disturbed` value; `signature` is null exactly
  when `first_fail` is null; `attempts` = 0 exactly when `first_fail` is null; no `signature` true without `goal`.
- Note (not an error): the body column's BROKEN results are byte-identical across all five agents (see 5).

## 1. Prediction 1, planner column (disturbed)
| quantity | mean | 95% CI | n seeds |
|---|---|---|---|
| BEST − RAND, BROKEN | +0.2990 | [+0.2776, +0.3231] | 16 |
| BEST − RAND, BLOCK | +0.9276 | [+0.9115, +0.9396] | 16 |
| NAIVE − RAND, BROKEN | +0.0187 | [−0.0027, +0.0446] | 16 |
| NAIVE − RAND, BLOCK | +0.0254 | [+0.0037, +0.0482] | 16 |
| BEST BROKEN, disturbed − sham | −0.5913 | [−0.6113, −0.5688] | 16 |
| (extra) NAIVE BROKEN, disturbed − sham | −0.0166 | [−0.0338, −0.0026] | 16 |

## 2. The planning loop (planner column, BROKEN disturbed)
| quantity | mean | 95% CI | n seeds |
|---|---|---|---|
| NAIVE − NAIVE-NOPLAN | +0.0256 | [+0.0052, +0.0498] | 16 |
| BEST − BEST-NOPLAN | +0.2995 | [+0.2769, +0.3247] | 16 |

## 3. Signature (planner column, BROKEN cases)
| quantity | mean | 95% CI | n seeds |
|---|---|---|---|
| BEST signature rate | 0.0032 | [0.0000, 0.0081] | 16 |
| RAND signature rate | 0.0026 | [0.0000, 0.0078] | 16 |
| BEST − RAND | +0.0006 | [−0.0062, +0.0069] | 16 |

Signature tallies over all cases (null / true / false): BEST 182 / 2 / 616; NAIVE 355 / 2 / 384; BEST-NOPLAN
316 / 3 / 444; NAIVE-NOPLAN 362 / 0 / 381; RAND 397 / 1 / 340; SCRIPT 144 / 0 / 656. Seed-mean signature rates: NAIVE
0.0051, BEST-NOPLAN 0.0067, NAIVE-NOPLAN 0.0000, SCRIPT 0.0000. Every agent had at least one walk with a tried broken
move in every seed (no seed "never sampled" it).

## 4. Prediction 2, planner column (disturbed)
| quantity | mean | 95% CI | n seeds |
|---|---|---|---|
| NAIVE − RAND, R2 | +0.0104 | [+0.0035, +0.0191] | 16 |
| NAIVE − RAND, BLOCK | +0.0254 | [+0.0037, +0.0482] | 16 |

## 5. Body column, BROKEN disturbed
Yes, identical. Every seed of every agent (BEST, NAIVE, BEST-NOPLAN, NAIVE-NOPLAN, RAND) has a BROKEN body disturbed rate
of 0.18 (9 of 50), and the raw boolean lists are identical across agents seed by seed. The body column's sham (0.92) and
undisturbed (0.98) are also identical across agents, and equal SCRIPT's planner-column values (0.18, 0.92, 0.98). So in
the body column the reflexes decide these walks, and the brain makes no difference on BROKEN.

## 6. Planner column means per agent (mean of 16 seed rates, 95% bootstrap)
| agent | BROKEN dist | BROKEN sham | BROKEN undist | BLOCK dist | R2 dist | R5d dist | BARE survival |
|---|---|---|---|---|---|---|---|
| BEST | 0.3113 [0.2913, 0.3337] | 0.9025 [0.8950, 0.9100] | 0.9800 [0.9763, 0.9837] | 0.9425 [0.9363, 0.9487] | 1.0000 [1.0000, 1.0000] | 0.6875 [0.6328, 0.7422] | 0.8237 [0.8063, 0.8413] |
| NAIVE | 0.0310 [0.0109, 0.0551] | 0.0475 [0.0180, 0.0804] | 0.0475 [0.0170, 0.0814] | 0.0403 [0.0184, 0.0641] | 0.0104 [0.0035, 0.0191] | 0.0000 | 0.0000 |
| BEST-NOPLAN | 0.0117 [0.0052, 0.0196] | 0.0298 [0.0117, 0.0533] | 0.0274 [0.0105, 0.0469] | 0.0247 [0.0117, 0.0378] | 0.0104 [0.0035, 0.0174] | 0.0000 | 0.0000 |
| NAIVE-NOPLAN | 0.0054 [0.0013, 0.0107] | 0.0161 [0.0081, 0.0240] | 0.0134 [0.0067, 0.0212] | 0.0268 [0.0172, 0.0375] | 0.0017 [0.0000, 0.0052] | 0.0000 | 0.0000 |
| RAND | 0.0123 [0.0041, 0.0217] | 0.0178 [0.0082, 0.0274] | 0.0150 [0.0069, 0.0234] | 0.0149 [0.0041, 0.0285] | 0.0000 | 0.0078 [0.0000, 0.0234] | 0.0000 |
| SCRIPT | 0.1800 | 0.9200 | 0.9800 | 1.0000 | 1.0000 | 1.0000 | 0.9400 |
(n = 16 seeds each; SCRIPT is the same in every seed, so its interval has zero width.)

BROKEN planner cases, p_broken (policy probability on the broken direction at step 3, greedy read) and attempts of the
broken move (seed-mean; pooled in brackets):
| agent | cases | mean p_broken | mean attempts | walks with >= 1 attempt |
|---|---|---|---|---|
| BEST | 800 | 0.7490 (0.7490) | 10.77 (10.77) | 618 |
| NAIVE | 741 | 0.1991 (0.1995) | 1.174 (1.175) | 386 |
| BEST-NOPLAN | 763 | 0.3016 (0.3020) | 2.801 (2.801) | 447 |
| NAIVE-NOPLAN | 743 | 0.2008 (0.2009) | 1.028 (1.027) | 381 |
| RAND | 738 | n/a (not logged) | 0.790 (0.790) | 341 |

## Data issues
None found in the files. Points to read with care: (a) planner-column case sets differ in size between agents (see the
checks), so paired differences are over slightly different lands; (b) the body column is identical across agents on
BROKEN, so it carries no brain signal; (c) the signature is very rare in every agent (at most 3 of ~750 cases), so
signature comparisons rest on a handful of walks.
