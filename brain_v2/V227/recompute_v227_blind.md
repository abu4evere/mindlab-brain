# V2-27 independent blind recompute

- **Who:** a fresh subagent session, blind to the analysis. It did not open, read, grep or import `analyse_v227.py`,
  `analysis.json`, `findings.md` or `findings_numbers.md`. It read only `recompute_prompt.md` and the raw files.
- **Date:** Tue Dec 15 16:22 EST 2026 (from `date`).
- **Script:** `recompute_v227_blind.py`; printed output saved as `recompute_v227_blind_output.txt`.
- **Raw data:** `output/test/{TODAY,HURT,ADAPT,NOHARM}_{1..16}.json`: 64 files. Each has 50 lives (checked: min = max =
  50 in every arm). Machines: `mindlab-1` (Google) and `mindlab-2`.

## Method (as in `recompute_prompt.md`)
- **Per seed and arm:**
  - the mean over 50 lives of `bites_per_1000`, `trap_per_1000`, `meals_per_1000` and `survived`;
  - reflex share = sum of `reflex_bites` / sum of `bites`;
  - avoided after the first bite = sum of `avoid_after` / sum of `enc_after`;
  - home = `home_survival`.
- No seed had a zero denominator.
- **Bootstrap:**
  - contrasts are paired by seed (per-seed difference);
  - `np.random.default_rng(0)`, `rng.integers(0, 16, size=(10000, 16))`, one index matrix shared by all contrasts;
  - 95% percentile interval (2.5, 97.5);
  - p = share of resampled mean differences >= 0.

## 1. Primary: HURT − TODAY (16 seeds × 50 lives per arm)
| measure | mean difference | 95% interval | p |
|---|---|---|---|
| poison bites per 1,000 | −10.6289 | [−11.7308, −9.5204] | 0.0000 (0 of 10,000) |
| trap steps per 1,000 | −21.1021 | [−21.8270, −20.3297] | 0.0000 (0 of 10,000) |

Smaller p = 0.0000 ≤ 0.025, larger p = 0.0000 ≤ 0.05. **Both pass.**

## 2. Secondaries (16 seeds × 50 lives per arm)
| contrast | mean difference | 95% interval | p |
|---|---|---|---|
| ADAPT − HURT, bites per 1,000 | −2.4596 | [−3.3044, −1.6874] | 0.0000 |
| ADAPT − HURT, trap steps per 1,000 | −0.8789 | [−1.6439, −0.1911] | 0.0049 |
| HURT − TODAY, home survival | +0.01375 | [+0.00125, +0.02750] | (interval only) |

The lower end of the home-survival interval is +0.00125, which is above −0.03.

## 3. Per-arm means over 16 seeds (each seed is a mean or ratio over its 50 lives)
| measure | TODAY | HURT | ADAPT | NOHARM |
|---|---|---|---|---|
| bites per 1,000 | 17.0036 | 6.3747 | 3.9151 | 17.6177 |
| trap steps per 1,000 | 25.4005 | 4.2984 | 3.4195 | 25.3190 |
| meals per 1,000 | 46.7295 | 42.2590 | 42.2859 | 47.9472 |
| survived | 0.2938 | 0.8675 | 0.9750 | 0.1725 |
| reflex share of bites | 0.1430 | 0.0907 | 0.0070 | 0.1516 |
| avoided after the first bite | 0.6123 | 0.9323 | 0.9296 | 0.6071 |
| home survival | 0.9763 | 0.9900 | 0.9912 | 0.9850 |

The per-seed values are listed in `recompute_v227_blind_output.txt`, so they can be compared with the study's own
numbers.
