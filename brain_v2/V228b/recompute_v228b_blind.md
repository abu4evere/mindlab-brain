# V2-28b: blind recompute (16 Dec 2026)

Done by a separate assistant agent on the local PC only. I did not open the project's analysis code or results files.

## What I opened
- Plans: `V228b/questions.md`, `V228/questions.md` (V2-28's frozen plan, which V2-28b reuses except for the stated
  changes), `V228b/amendment.md`.
- `V228/v228.py`, read only for what the raw fields mean (`SickWorld.step`, `test_life`, `test`, plus the file header and
  the world class above them). I did not read any analysis code.
- Raw data: `V228b/output/test/{ARM}_{SEED}.json` (96 files), `V228/output/test/{ARM}_{SEED}.json` (96 files, only for the
  V2-28b minus V2-28 comparison), and `V227/output/test/HURT_{SEED}.json` (only `home_survival`).
- **Not opened:** `analyse_v228b.py`, `analysis.json`, `findings_numbers.md`, any `findings*.md`, `analyse_v228.py`,
  V2-28's `analysis.json` and `recompute_v228_blind.md`, `D:/acl/WORKLOG.md`, `D:/mindlab/papers`.

Script: `C:/Users/User/AppData/Local/Temp/claude/D--aiiab/cd081e49-8f2c-4a18-ae50-9d73a7d1d91c/scratchpad/recompute228b/recompute.py`
(its printed output is `output.txt` in the same folder).

## Method (from the plans)
- Per seed, each field is the mean over that seed's 50 test lives. An arm's mean is the mean of its 16 seed means.
- Contrasts are paired by seed, giving 16 differences. Percentile bootstrap: a fresh `np.random.default_rng(0)` for every
  interval, indices `rng.integers(0, 16, (10000, 16))`, resample means; the 95% interval is the 2.5th and 97.5th
  percentiles. One-sided p for "fewer" is the share of resampled means >= 0.
- Holm over the two primaries: the smaller p must be <= 0.025, then the larger p must be <= 0.05. If the smaller p fails,
  both fail.
- Guard (needed for a YES at that delay): safe bites per 1,000, MEM minus NOW; the 95% lower end must be above
  -0.20 x NOW's mean safe bites at that delay.
- Home survival: each arm-delay's `home_survival` minus V2-27 HURT's `home_survival` for the same seed. "No loss" if the
  95% lower end is above -0.03.
- Pass-up rate after sickness: per seed, sum of `passup` / sum of `passup_opp` over its 50 lives; the arm's rate is the mean
  of the seed rates. The both-safe copy: per seed `safe_passup / safe_passup_opp`, then the mean of the seed rates.

## Judgement calls
1. Holm read as the plan writes it: a step-down test with thresholds 0.025 and 0.05 on the raw one-sided p values.
2. Guard threshold uses NOW's mean of the 16 seed means of safe bites at the same delay.
3. A seed with zero pass-up chances would have been left out of that arm's pass-up mean. This did not happen: every seed
   had chances in every arm, in both the poison lands and the both-safe copy.
4. For the MEM minus SHUF and V2-28b minus V2-28 contrasts I also give the one-sided "fewer" p, for information only. No
   test decision rests on them.
5. "Seeds below/above zero" counts the 16 seed differences; ties at exactly 0 are shown separately.
6. The plan's "table's hurt" secondary is given as the arm means of `hurt_poison` and `hurt_safe`, plus their seed-paired
   difference (poison minus safe) as a description.

## 1. Primary (poison bites per 1,000 living steps, MEM minus NOW)
| delay | mean | 95% interval | seeds below / above 0 | one-sided p (fewer) |
|---|---|---|---|---|
| D_short = 14 | **-0.4647** | [-1.2004, +0.1842] | 8 / 8 | **0.0926** |
| D_long = 42 | **+0.1931** | [-0.7054, +1.0715] | 8 / 8 | **0.6607** |

Holm: the smaller p is 0.0926, which is above 0.025, so **neither delay passes**. (Holm-adjusted p: 0.185 and 0.661.)

**Guard** (safe bites per 1,000, MEM minus NOW):
| delay | mean | 95% interval | seeds below / above 0 | NOW mean safe | threshold (-20%) | holds |
|---|---|---|---|---|---|---|
| D_short | -0.1696 | [-0.5154, +0.2193] | 10 / 6 | 12.1966 | -2.4393 | yes |
| D_long | -0.1633 | [-0.5528, +0.2250] | 9 / 7 | 12.1702 | -2.4340 | yes |

**Verdicts:** D_short **NO** (Holm fails; guard holds). D_long **NO** (Holm fails; guard holds).

## 2. Secondaries
**MEM minus SHUF, poison bites per 1,000**
| delay | mean | 95% interval | seeds below / above 0 | one-sided p (fewer) |
|---|---|---|---|---|
| D_short | -0.0302 | [-0.6286, +0.6013] | 10 / 6 | 0.4518 |
| D_long | +0.3876 | [-0.3712, +1.2064] | 8 / 8 | 0.8312 |

**Home survival minus V2-27 HURT (same seed)**. V2-27 HURT mean is 0.9900.
| arm-delay | mean | 95% interval | below / above / tied | no loss (lower end > -0.03) |
|---|---|---|---|---|
| NOW-S | -0.0075 | [-0.0250, +0.0075] | 5 / 3 / 8 | yes |
| MEM-S | -0.0013 | [-0.0138, +0.0125] | 7 / 5 / 4 | yes |
| SHUF-S | -0.0063 | [-0.0175, +0.0075] | 9 / 3 / 4 | yes |
| NOW-L | -0.0013 | [-0.0150, +0.0125] | 6 / 5 / 5 | yes |
| MEM-L | -0.0150 | [-0.0288, -0.0013] | 9 / 2 / 5 | yes (but the interval is entirely below 0: a small loss, within the margin) |
| SHUF-L | -0.0088 | [-0.0200, +0.0025] | 6 / 3 / 7 | yes |

**Per arm-delay means (mean of 16 seed means)**
| arm | poison /1000 | safe /1000 | meals /1000 | survival | sick /1000 | hurt_poison | hurt_safe | home survival |
|---|---|---|---|---|---|---|---|---|
| NOW-S | 11.8946 | 12.1966 | 61.6456 | 0.9362 | 11.8500 | 0.0018 | 0.0099 | 0.9825 |
| MEM-S | 11.4299 | 12.0269 | 61.1151 | 0.9387 | 11.3879 | 0.4443 | 0.1255 | 0.9888 |
| SHUF-S | 11.4601 | 11.7261 | 60.3997 | 0.9387 | 11.4196 | 0.2187 | 0.1740 | 0.9838 |
| NOW-L | 12.3140 | 12.1702 | 62.5729 | 0.9050 | 12.1882 | 0.0045 | 0.0116 | 0.9888 |
| MEM-L | 12.5071 | 12.0069 | 62.9607 | 0.8975 | 12.3428 | 0.3194 | 0.1567 | 0.9750 |
| SHUF-L | 12.1195 | 12.0419 | 62.1371 | 0.9087 | 11.9700 | 0.2077 | 0.1876 | 0.9812 |

**The table's hurt, poison minus safe colour (seed-paired, descriptive)**
| arm | mean | 95% interval | seeds below / above 0 |
|---|---|---|---|
| NOW-S | -0.0081 | [-0.0095, -0.0066] | 16 / 0 |
| MEM-S | +0.3188 | [+0.3124, +0.3254] | 0 / 16 |
| SHUF-S | +0.0447 | [+0.0353, +0.0535] | 1 / 15 |
| NOW-L | -0.0070 | [-0.0090, -0.0050] | 15 / 1 |
| MEM-L | +0.1627 | [+0.1561, +0.1692] | 0 / 16 |
| SHUF-L | +0.0201 | [+0.0102, +0.0293] | 1 / 15 |

**Self-testing (exploratory, descriptive): pass-up rate**
| arm | after sickness (mean of seed rates) | total chances | both-safe copy | total chances |
|---|---|---|---|---|
| NOW-S | 0.5663 | 147,165 | 0.6386 | 178,834 |
| MEM-S | 0.5646 | 67,948 | 0.6313 | 172,479 |
| SHUF-S | 0.5735 | 124,403 | 0.6421 | 177,436 |
| NOW-L | 0.5528 | 140,688 | 0.6376 | 181,667 |
| MEM-L | 0.5558 | 132,316 | 0.6387 | 177,746 |
| SHUF-L | 0.5582 | 122,742 | 0.6430 | 178,810 |
All 16 seeds have chances in every arm, in both copies. In every arm the pass-up rate after sickness is lower than in the
both-safe copy, so there is no sign of self-testing.

## 3. Descriptive: poison bites per 1,000, V2-28b minus V2-28 (same arm and seed)
| arm | V2-28 mean | V2-28b mean | difference | 95% interval | seeds below / above 0 | one-sided p (fewer, info only) |
|---|---|---|---|---|---|---|
| NOW-S | 11.6354 | 11.8946 | +0.2592 | [-0.4369, +1.0336] | 9 / 7 | 0.7398 |
| MEM-S | 11.4826 | 11.4299 | -0.0526 | [-0.5516, +0.5012] | 10 / 6 | 0.4080 |
| SHUF-S | 11.6268 | 11.4601 | -0.1667 | [-0.6159, +0.2735] | 8 / 8 | 0.2257 |
| NOW-L | 11.9573 | 12.3140 | +0.3567 | [-0.1392, +0.9190] | 6 / 10 | 0.9155 |
| MEM-L | 12.1301 | 12.5071 | +0.3770 | [-0.2193, +1.0296] | 8 / 8 | 0.8795 |
| SHUF-L | 12.2784 | 12.1195 | -0.1589 | [-0.6079, +0.2867] | 9 / 7 | 0.2443 |
All six intervals include 0. Three arms ate a little more poison than in V2-28 and three a little less: the larger cost
(H = 50) did not clearly change how much poison any arm ate.

## 4. Data checks
- All 96 V2-28b files are present; each has 50 lives; the lands are exactly 910001-910050 with no duplicates; the arm and
  seed labels inside each file match its name. The same checks pass for V2-28's 96 files.
- Recorded D and H in V2-28b: every `-S` file has D = 14, every `-L` file has D = 42, and every file has H = 50.0, as
  expected (amendment A1). V2-28's files have D 14 / 42 and H = 30.0.
- V2-27's `HURT_1` to `HURT_16` files are all present (only `home_survival` used).

## Verdicts
- **D_short: NO.** MEM - NOW poison -0.46 per 1,000 [-1.20, +0.18], p = 0.093 (needed <= 0.025 under Holm). Guard holds.
- **D_long: NO.** MEM - NOW poison +0.19 per 1,000 [-0.71, +1.07], p = 0.661. Guard holds.
- MEM does not beat SHUF at either delay. Home survival: no loss in all six arm-delays. The meal memory still blames the
  right colour in all 16 seeds (MEM-S +0.32, MEM-L +0.16), but behaviour does not follow. No self-testing.
