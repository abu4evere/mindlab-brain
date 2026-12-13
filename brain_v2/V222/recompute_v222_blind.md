# V2-22 blind recompute (independent session, 2026-12-13 18:26 EST)

## Blind statement
Done by a fresh assistant session (a subagent) **without opening** `analyse_v222.py`, `output/analysis.md`,
`output/analysis.json`, or any findings or other recompute file. Read: `questions.md` (frozen plan, in full),
`amendment.md`, and `v222.py` only to learn the field names (training summary and the test JSON). The script was written
from the plan and the task's definitions alone.

- Script: `C:\Users\User\AppData\Local\Temp\claude\D--acl\d5d2d357-6221-49b4-bb95-ec8544a85504\scratchpad\v222_recompute\recompute_v222.py`
- Printed output: same folder, `recompute_output.txt`
- Nothing else was created under `D:\mindlab`.

## Files read
- `output/test/{ARM}_{SEED}_{CK}.json`: ARM in EDGE, RANDOM-FOOD, HOME; SEED 1-16; CK in A500, B50, B150, B250:
  **192/192 present**; the arm, seed and checkpoint inside each file match its name.
- `output/trainlog_{ARM}_{SEED}.json`: **48/48 present**; spawn interval 50 in all.

## Definitions
- Per-seed difference, paired by seed (arm1 − arm2, same seed, same checkpoint).
- 95% percentile bootstrap over the 16 seeds, 10,000 resamples of the mean; numpy `default_rng(20261213)`
  (my own seed; the plan's analysis uses seed 0, so interval ends may differ in the last digits).
- "Passes" = lower end > 0. Sign counts are +/− over seeds (no ties occurred in the primary).
- Measures as stored: `home.frontier_ward` (mean frontier-ward probability over sated read steps), `home.blocked`,
  `home.c2`, `norms.{W0+ring,Wc,Ws}`, `cost.{dose}.entries_per_1000_sated`.
- Training: `A.meals`, `A.eaten / A.spawned` (mean of per-seed ratios; pooled gives the same to 4 decimals),
  `B.exposure`, `B.exp_td` (per-seed mean TD error on exposure steps, averaged over seeds).
- Sensitivity: OLS slope of the per-seed primary difference on the per-seed B-exposure difference (EDGE − RANDOM-FOOD),
  then bootstrap of (difference − slope × (exposure difference − its mean)).

## Numbers (N = 16 seeds in every contrast)

### 1. Primary: B250, frontier-ward probability when sated, EDGE − RANDOM-FOOD
**+0.0166 [−0.0206, +0.0542], +9/−7. Does not pass**: no "retained preference under extinction".

### 2. Frontier-ward, other contrasts
| checkpoint | contrast | mean [95% CI] | +/− |
|---|---|---|---|
| A500 | EDGE − RANDOM-FOOD | −0.0358 [−0.0756, +0.0066] | 3/13 |
| B50 | EDGE − RANDOM-FOOD | −0.0226 [−0.0562, +0.0109] | 6/10 |
| B150 | EDGE − RANDOM-FOOD | −0.0091 [−0.0582, +0.0342] | 9/7 |
| A500 | EDGE − HOME | −0.0018 [−0.0329, +0.0287] | 7/9 |
| A500 | RANDOM-FOOD − HOME | +0.0340 [−0.0038, +0.0669] | 13/3 |
| B250 | EDGE − HOME | −0.0361 [−0.1005, +0.0250] | 7/9 |
| B250 | RANDOM-FOOD − HOME | −0.0527 [−0.1058, −0.0057] | 3/13 (upper end below 0) |

Arm means of frontier-ward (16 seeds): A500 EDGE 0.5215, RF 0.5573, HOME 0.5233; B50 0.5491 / 0.5716 / 0.5476;
B150 0.5125 / 0.5217 / 0.5574; B250 0.5479 / 0.5313 / 0.5840.
**Acquired (A500, EDGE − RANDOM-FOOD and − HOME): not shown**; the point estimates are negative.

### 3. Flexible and cost, EDGE − RANDOM-FOOD
| measure | A500 | B250 |
|---|---|---|
| blocked frontier-ward | −0.0235 [−0.0735, +0.0268], 7/9 | −0.0083 [−0.0501, +0.0324], 8/8 |
| cost 0.25, entries/1000 sated | −3.30 [−12.67, +5.87], 8/8 | +3.33 [−3.50, +9.92], 9/7 |
| cost 0.5 | −4.58 [−14.42, +5.04], 7/9 | +5.54 [−1.79, +13.59], 9/7 |
| cost 1.0 | −4.34 [−14.06, +5.92], 6/10 | +4.33 [−4.14, +14.27], 9/7 |
None pass.

### 4. Storage and C2, EDGE − RANDOM-FOOD
| measure | A500 | B250 |
|---|---|---|
| norm W0+ring | +0.0041 [−0.0080, +0.0162], 10/6 | −0.0058 [−0.0189, +0.0074], 6/10 |
| norm Wc | +0.0006 [−0.0009, +0.0023], 8/8 | +0.0010 [−0.0008, +0.0029], 7/9 |
| norm Ws | −0.0026 [−0.0049, −0.0002], 5/11 (upper end below 0) | −0.0013 [−0.0040, +0.0014], 6/10 |
| home.c2 | +0.0383 [−0.0735, +0.1490], 8/8 | +0.0042 [−0.0737, +0.0879], 8/8 |
None pass; at A500 Ws is slightly smaller in EDGE than in RANDOM-FOOD.

### 5. Training (means over 16 seeds)
| arm | A meals | A eaten/spawned | A spawned / eaten / expired | B exposure (min-max) | B exp_td | B meals |
|---|---|---|---|---|---|---|
| EDGE | 22,051.6 | 0.4559 | 9,999.4 / 4,558.4 / 4,885.1 | 83.75 (78-89) | +0.0605 | 10,074.1 |
| RANDOM-FOOD | 22,932.7 | 0.5819 | 9,999.6 / 5,819.1 / 3,660.1 | 83.62 (80-90) | +0.0579 | 10,069.7 |
| HOME | 19,708.8 | n/a (no spawns) | 0 / 0 / 0 | 83.12 (77-88) | +0.0548 | 9,992.0 |

### 6. Sensitivity (B exposure)
Mean exposure difference EDGE − RF = +0.12 entries; OLS slope = +0.01494 per entry; adjusted primary
**+0.0166 [−0.0120, +0.0464], +10/−6: does not pass.**

### 7. Data checks
- 192 test files, 48 train logs, all present; no None in frontier_ward, blocked or c2.
- `home.n_sated` per file: min 29 (HOME B250), medians 64-80 per arm × checkpoint, max 160; totals per arm × checkpoint
  1,053-1,338 (full table in the output file).
- Natural detours: 40 cases in total across all 192 files (n_natural mostly 0); too few to analyse.

## Verdicts
1. Primary: **does not pass** (lower end −0.0206). No retained preference under extinction.
2. Acquired, retained curve, persistence under cost, flexible, storage: **none pass**. The one interval clear of zero in
   the frontier ladder is a wealth check in the other direction (B250 RANDOM-FOOD − HOME, −0.0527), and Ws at A500 is
   slightly lower in EDGE.
3. The sensitivity analysis leaves the primary unchanged.

## Issues noticed
- **Seed 11 ran on the creator's PC (Windows, `User-PC`)**, both training and tests, all three arms; the amendment says
  Oracle seeds 1-11. Pairing is intact (same machine within a seed), but the machine record should say so
  (Oracle `mindlab-2`: seeds 1-10; Google `mindlab-1`: 12-16).
- **Phase B exposure is tiny:** about 84 sated entries onto frontier cells in 250,000 steps in every arm, nearly equal
  across arms (difference +0.12), so the extinction phase gave little occasion for the pull to be unlearned or kept.
- **Phase A never produced the pull to begin with** (A500 EDGE − RF −0.036, 3/13 seeds positive), so the primary
  tests retention of something not acquired. RANDOM-FOOD ate more of the spawned food (0.58 vs 0.46) and had about
  880 more meals in phase A, as the amendment's calibration note anticipated.
- **Sated test samples are small:** about 70 sated read steps per brain (20 lives, every 10th step), so per-seed
  frontier-ward values are noisy.
- My bootstrap seed differs from the plan's (seed 0); interval ends may differ slightly from the study's analysis but
  not the verdicts unless a bound sits near zero (none does closely: the nearest is A500 Ws upper end −0.0002 and
  A500 RANDOM-FOOD − HOME lower end −0.0038). A rerun with the plan's seed 0 (`recompute_v222_seed0.py`,
  `recompute_output_seed0.txt`, same folder) gives the primary +0.0166 [−0.0210, +0.0524], A500 Ws −0.0026
  [−0.0050, −0.0003], A500 RF − HOME +0.0340 [−0.0019, +0.0664], adjusted primary [−0.0126, +0.0457]: no verdict changes.
