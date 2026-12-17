# V2-29b blind recompute (17 Dec 2026)

By a fresh subagent with its own code, from the frozen plan and the raw data. Its sandbox refused to write this file, so
the main session saved its report here word for word in substance; its code is `recompute_v229b_blind.py` and its
printed output `recompute_v229b_blind_out.txt` (both unchanged).

## What it opened, and what it did not
Opened: `V229b/questions.md`, `V229b/amendment.md`; raw data `V229b/output/` (test, repro, adult trainlogs and npz,
logs, the jobs log); V2-29's raw `output/test` and `output/adult`; V2-29's `questions.md` (lines 25-35, 66-92) and
`amendment.md` (lines 8-30) only for definitions the V2-29b plan defers to V2-29 (poison share, sign-flip, bootstrap,
pooling, learning-curve rule). Not opened: `analyse_v229b.py`, `analysis.json`, `findings_numbers.md`, any findings or
recompute file, roundtables, council files, `questions_draft_v1.md`, the worklog, `agents/results`, or any study `.py`.
No V2-27 files (the plan names none). No file changed, no git, no network.

## Data checks
128/128 test files, 50 lives each (6,400), the same lands 910001-050 in the same order everywhere; headers match file
names; `felt` NONE for MEM/HAZ and FELT for the felt arms; 0 NaN/inf/None; n_new_bites = bites_p + bites_s in every
life; every per-1,000 rate = 1000 x count / t; no brain without new-food bites (no pair excluded); `haz_gap_poison`
only in HAZ/HAZF files. 136 job logs; the jobs log ends "all finished".

## Reuse check: PASS
The 8 repro brains (MEM and FELT, seeds 1-2, D 14 and 42) are byte-identical to V2-29's; trainlogs equal except
wall-clock seconds; the 64 MEM/FELT brains in V2-29b equal V2-29's; every shared life field of the re-tested MEM/FELT
files identical (105,600 values); headers equal except `machine` (43 files).

## Manipulation check (separation HAZ - MEM, lower 95% end > 0): PASS
| D | HAZ - MEM | 95% CI | seeds > 0 |
|---|---|---|---|
| 14 | +0.410 | [+0.404, +0.417] | 16/16 |
| 42 | +0.551 | [+0.545, +0.557] | 16/16 |

## Primary and guards, HAZF - HAZ (16 seed pairs per delay)
| D | measure | HAZF - HAZ | 95% CI | test | passes |
|---|---|---|---|---|---|
| 14 | poison share | -0.0343 | [-0.0486, -0.0222] | exact one-sided p = 3.05e-5 (15/16 lower) | yes |
| 14 | poison per 1,000 | +2.72 | [+1.79, +3.66] | upper end < 0 | **no** |
| 14 | safe per 1,000 | +2.46 | [+1.81, +3.19] | lower > -2.37 | yes |
| 14 | ordinary per 1,000 | +4.93 | [+3.57, +6.31] | lower > -7.63 | yes |
| 14 | survival | -0.596 | [-0.634, -0.560] | lower > -0.03 | **no** |
| 42 | poison share | -0.0903 | [-0.1133, -0.0697] | exact one-sided p = 1.53e-5 (16/16 lower) | yes |
| 42 | poison per 1,000 | +2.73 | [+1.82, +3.58] | upper end < 0 | **no** |
| 42 | safe per 1,000 | +3.67 | [+3.38, +3.95] | lower > -2.37 | yes |
| 42 | ordinary per 1,000 | +11.03 | [+9.99, +12.19] | lower > -7.53 | yes |
| 42 | survival | -0.758 | [-0.799, -0.710] | lower > -0.03 | **no** |
Holm passes the share test at both delays.

## Verdict by the plan's rule
**D 14: NO. D 42: NO.** The share falls, but poison bites per 1,000 rise and survival collapses (0.925 -> 0.329;
0.920 -> 0.163): HAZ-FELT eats more of everything (all meals per 1,000: 60.8 -> 70.9 and 61.4 -> 78.8).

## Secondaries (descriptive)
- Interaction (HAZF - HAZ) - (FELT - MEM): share -0.0298 [-0.0458, -0.0147] (D 14), -0.0744 [-0.0973, -0.0521]
  (D 42); survival -0.491 [-0.550, -0.426], -0.495 [-0.571, -0.418]: sharp knowing makes the feeling more harmful.
- Knowing alone, HAZ - MEM share: -0.0165 [-0.0263, -0.0071] (D 14), -0.0007 [-0.0070, +0.0053] (D 42); survival
  +0.011 and +0.001.
- HAZ finds the true delay in 799/800 (D 14) and 800/800 (D 42) lives.
- Choices given a real opportunity (taken poison / safe): D 14 HAZ 0.236/0.356, HAZF 0.214/0.404; D 42 HAZ 0.307/0.348,
  HAZF 0.232/0.446.
- Felt cost per bite (poison/safe/ordinary): MEM-FELT 18.8/6.0/5.6 and 13.4/7.0/7.1; HAZ-FELT 36.2/9.0/5.5 and
  30.9/9.9/6.3. Steps with felt energy below 0: HAZ-FELT 0.005 / 0.040.
- Home survival 0.976-0.994 in every arm (lowest brain 0.90).
- Learning curves: HAZ-FELT **unconverged at both delays** (share still falling at 1M steps: 0.481 -> 0.400 and 0.497
  -> 0.399); MEM, MEM-FELT, HAZ converged.

## Definitions it had to interpret
Poison share pooled per brain (V2-29); rates and survival as means over lives; exact sign-flip over 65,536 assignments
and percentile bootstrap (10,000, default_rng(0), a fresh generator per quantity: could move interval ends only in the
3rd-4th decimal); guards 2-3 as lower end above -0.2 x HAZ's mean; separation pooled over bites (`sep_at_bites` read as
a per-life sum), with the mean of per-life means giving the same verdict; secondaries descriptive.

## Match with the frozen analysis
Every number above equals the frozen script's output (`findings_numbers.md`) to the shown decimals: reuse PASS,
separations +0.410/+0.551, shares -0.0343/-0.0903, guards and survival differences, interactions, and both verdicts.
