# V2-26 blind recompute

- **Who:** a fresh Claude Code subagent, blind to the analysis. It did not open `analyse_v226.py`, `analysis.json`, `findings.md` or `findings_numbers.md`. It worked only from `recompute_prompt.md` and the raw files in `output/test/`.
- **Date:** Tue Dec 15 12:21:57 EST 2026 (from `date`).
- **Script:** `recompute_v226_blind.py`. **Output:** `recompute_v226_blind_output.txt`.

## Method (as in recompute_prompt.md)
For each arm (ALONE, SEE, COPY, NAIVE, EXPOSED, COPY-CH6OFF) and seed 1-16, every event of every life in `{ARM}_{SEED}.json` was pooled. The script then took, per seed:
- `meals_after`: the mean over events.
- `meals_present`: the mean over events.
- `found_median`: the median of the non-null `found` values.
- `found_share`: the share of events where `found` is not null.
- `old_survival`: taken from the file.
- total: the mean of (`meals_present` + `meals_after`) per event.

Arm differences are paired by seed. The bootstrap drew 10,000 resamples of the 16 seeds (`numpy default_rng(0)`, `rng.integers(0, 16, size=(10000, 16))`). Intervals are the 95% percentile interval. The one-sided p is the share of resampled means that are <= 0.

## Population
- 96 files: 6 arms x 16 seeds.
- 50 lives per file, so 800 lives per arm.
- Events per file range from 282 to 300.
- Events per arm: ALONE 4776, SEE 4776, COPY 4784, NAIVE 4788, EXPOSED 4752, COPY-CH6OFF 4788.
- Machines: mindlab-1 (Google) and mindlab-2 (Oracle).

## 1. Primary: meals_after (n = 16 seeds)
| contrast | mean | 95% CI | one-sided p |
|---|---|---|---|
| COPY - ALONE | -1.0343 | [-1.1665, -0.9010] | 1.0000 |
| COPY - NAIVE | -1.2707 | [-1.4719, -1.0749] | 1.0000 |

The primary needs the smaller p <= 0.025 and the larger p <= 0.05. Here the smaller p is 1.0000 and the larger p is 1.0000. **Both fail.** COPY eats less after the patch moves than ALONE or NAIVE, and the whole interval is below zero.

## 2. Secondaries (n = 16 seeds)
| contrast | mean | 95% CI | one-sided p |
|---|---|---|---|
| meals_after COPY - SEE | -1.0156 | [-1.1775, -0.8573] | 1.0000 |
| meals_after COPY - EXPOSED | -1.0733 | [-1.2210, -0.9297] | 1.0000 |
| meals_after COPY - COPY-CH6OFF | -0.7235 | [-0.7832, -0.6596] | 1.0000 |
| old_survival COPY - ALONE | -0.0013 | [-0.0113, +0.0088] | 0.6449 |

## 3. Per-arm means over 16 seeds
| arm | meals_after | meals_present | found_share | found_median | old_survival | total (present+after) |
|---|---|---|---|---|---|---|
| ALONE | 11.1759 | 1.5361 | 1.0000 | 24.031 | 0.9912 | 12.7120 |
| SEE | 11.1572 | 1.5638 | 1.0000 | 23.656 | 0.9975 | 12.7210 |
| COPY | 10.1416 | 3.4600 | 0.9998 | 10.938 | 0.9900 | 13.6016 |
| NAIVE | 11.4123 | 1.0446 | 1.0000 | 44.406 | 0.9950 | 12.4569 |
| EXPOSED | 11.2149 | 1.5713 | 0.9998 | 23.594 | 0.9875 | 12.7861 |
| COPY-CH6OFF | 10.8651 | 1.4483 | 1.0000 | 22.688 | 0.9900 | 12.3134 |

No seed lacked a found event, so every `found_median` mean uses all 16 seeds.

## 4. Total meals at the moved patch per event (descriptive)
- COPY - ALONE on (meals_present + meals_after) = **+0.8896**, 95% CI [+0.7382, +1.0370], one-sided p = 0.0000 (0 of 10,000 resamples <= 0), n = 16 seeds.
- COPY finds the moved patch sooner: median `found` is 10.9, against 24.0 for ALONE and 44.4 for NAIVE.
- COPY eats more while the patch is present: 3.46, against 1.54 for ALONE.
- COPY eats less afterwards, so the primary fails. Its total is still higher than ALONE's.
