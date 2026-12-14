# V2-23 blind recompute

Date: 14 December 2026. I worked in a fresh assistant session (a subagent) with its own new script,
`recompute_v223_blind.py`. Its printed output is in `recompute_v223_blind_output.txt`.

**Blindness.** I never opened, read, grepped or ran `analyse_v223.py`, `output/analysis.md`, `output/analysis.json` or
any findings file. I read only `recompute_prompt.md`, `questions.md` (the frozen plan) and the raw files
`output/test/*.jsonl`.

## Definitions used
- Each file `{COND}_{ARM}_{SEED}.jsonl` holds one line per test life. Records are keyed by `land`, and if a land repeats
  the first record is kept. No duplicates were found.
- **Onset energy per seed:** all values in `onsetE`, pooled over the seed's 50 lives, then averaged. Lives that reached
  no winter alive add no values.
- **Autumn-end energy per seed:** all `aut_endE` values, pooled the same way, then averaged.
- **Survival past the last winter per seed:** the mean of `past_last_winter` over the 50 lives. No values were missing
  (0 of 2,400 W lives).
- **Contrasts:** paired by seed (arm A minus arm B on the same seed). Each reported number is the mean over the 16 seeds.
- **Intervals:** a 95% percentile bootstrap. The generator is `numpy.random.default_rng(0)`. It draws 10,000 resamples of
  16 seed indices with replacement, takes the mean of each resample, and reads the 2.5 and 97.5 percentiles. One block
  of indices is drawn for each contrast, with the generator re-seeded to 0 each time.

## Population
- Every condition and arm has 16 seeds × 50 lives = 800 lives, with 0 duplicates. This covers 22 condition–arm
  combinations (352 files).
- Pooled `onsetE` values:

  | condition | ONE | MULTI | SLOW | MULTI-no25 | MULTI-no100 |
  |---|---|---|---|---|---|
  | SHORT | 977 | 913 | 939 | 882 | 866 |
  | W | 1,212 | 1,098 | 1,092 | – | – |
  | SHORT-WO | 971 | 941 | – | – | – |

- Pooled `aut_endE` values in SHORT-AO: ONE 1,564, MULTI 1,527.

## Results (mean over 16 seeds, 95% CI, seeds above / below 0)
| # | contrast | mean | 95% CI | >0 / <0 |
|---|---|---|---|---|
| 1 | **PRIMARY** SHORT onset energy, MULTI − SLOW | −2.406 | [−5.507, +0.569] | 6 / 10 |
| 1 | **PRIMARY** SHORT onset energy, MULTI − ONE | −2.277 | [−4.647, −0.080] | 5 / 11 |
| 2 | W onset energy, MULTI − ONE | −1.370 | [−2.618, −0.017] | 4 / 12 |
| 3 | AO gain (SHORT-AO autumn-end energy, MULTI − ONE) | −2.042 | [−4.731, +0.534] | 6 / 10 |
| 3 | WO gain (SHORT-WO onset energy, MULTI − ONE) | −0.430 | [−2.199, +1.303] | 10 / 6 |
| 3 | AO gain − WO gain | −1.613 | [−4.882, +1.515] | 7 / 9 |
| 4 | SHORT onset energy, MULTI − MULTI-no25 | +4.867 | [+3.626, +6.096] | 15 / 1 |
| 4 | SHORT onset energy, MULTI − MULTI-no100 | +7.997 | [+6.454, +9.502] | 16 / 0 |
| 5 | W survival past the last winter, MULTI − ONE | −0.119 | [−0.170, −0.062] | 2 / 14 |

**Primary:** both lower ends are > 0: **NO**. Both point estimates are negative, and the MULTI − ONE interval lies
wholly below 0.

The per-seed arm means are in the output file. For example, SHORT onset energy averages ONE 162.708, MULTI 160.431 and
SLOW 162.836. W survival past the last winter averages ONE 0.453 and MULTI 0.334.
