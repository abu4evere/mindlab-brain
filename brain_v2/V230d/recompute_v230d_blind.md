# V2-30d blind recompute (17 Dec 2026)

By a fresh subagent with its own code, from the frozen plan, amendment A1 and the raw data only; its report was
returned as text and saved here in substance. Code `recompute_v230d_blind.py`, printed output
`recompute_v230d_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `questions.md`, `amendment.md`; `output/test`, `output/adult` (trainlogs, brains), `output/repro`,
`output/retest`, jobs logs, `pilot/choice.json`; V2-30b's HAZ and SURE tests, V2-30c's MEAN tests and MEAN brains
seeds 1-2; definition lines only of earlier plans (per-1,000 rates, taken when offered, per-brain means over lives).
Not opened: any analysis script, analysis.json, findings_numbers.md, findings, diag files, roundtables, checks, study
code, the worklog. Nothing changed; no git, no network.

## Data checks: all pass
16 files per arm and delay, 50 lives each, lands 910001-050 in the same order everywhere, 12,800 lives all finite, 0
violations of every per-life consistency check (meals = poison + safe + ordinary, survived = t of 3,000, rates =
1000 x count / t, took <= offered, death step, early bites <= bites, first bite -1 exactly when none, repeats <= bites
- 1, every poison death has a sickness). No death before a first meal in any arm. WARY and FLAT on Azure (a seed's
pair on one machine); FIXED, MEAN reruns, re-tests and the reused arms on Google. 341-378 training lives per brain.

## Reuse and re-test: pass
MEAN reruns (S, L x seeds 1-2) bit-identical to V2-30c's brains in all 12 arrays. HAZ and MEAN re-tests: 0 of 800
lives differ on the old measures (and on all 58 shared fields), home survival identical.

## NOT TESTABLE: testable
WARY's final pi: 0.2327 (0.186-0.266) at D 14, 0.2378 (0.188-0.285) at D 42; no brain below 0.05.

## Primary and guards (frozen reading: per-life rates, pooled taken / offered; one-sided 95% bounds)
| | D 14 | D 42 |
|---|---|---|
| primary survival WARY - MEAN | +0.0988 [+0.076, +0.123], 16+/0-, p 0.000015, Holm pass | +0.1375 [+0.109, +0.165], 15+/1-, p 0.000031, Holm pass |
| G1 survival WARY - HAZ (lo > -0.03) | -0.0013, lo -0.016: pass | +0.0125, lo -0.006: pass |
| G2 poison WARY - HAZ (hi < 0, cut >= 10%) | -8.23 (-75.9%), hi -7.53: pass | -9.62 (-80.9%), hi -9.14: pass |
| G3 all meals WARY - HAZ (lo > -20%) | -9.15 (-15.0%), lo -10.64 vs -12.17: pass | -10.02 (-16.3%), lo -11.32 vs -12.28: pass |
| G4 safe taken / offered WARY - SURE (lo > 0) | +0.029, lo +0.012: pass | +0.065, lo +0.052: pass |
| G5 survival WARY - FLAT (lo > 0) | +0.061, lo +0.043: pass | +0.050, lo +0.035: pass |
| **verdict** | **YES** | **YES** |

Second reading (pooled rates per brain) and a third (taken / offered as the mean of per-life ratios): YES, YES; **no
verdict differs under any reading.** Closest to the line: G3 (about 1.5 per 1,000 inside), G4 at D 14 in the third
reading (lo +0.001), G1 at D 14.

## Secondaries (the recompute's)
- **Where the survival gain comes from:** WARY - MEAN, poison deaths -3.9 / -4.9 per brain and starvation -1.1 / -1.9;
  poison deaths before step 300: 1.0 vs 5.1 (D 14), 1.1 vs 6.4 (D 42). The gain is mainly fewer poison deaths early in
  life. Against HAZ, WARY's deaths do not differ.
- Deaths (800 lives, D 14 / 42): WARY 61 / 54 (poison 46 / 46), FLAT 110 / 94, FIXED 52 / 50, HAZ 60 / 64, MEAN
  140 / 164. Median death step WARY about 900, MEAN about 222.
- First 300 steps per life: WARY poison 2.1, safe 2.7-2.8, ordinary 11.4-11.6; MEAN 3.3-3.5, 4.1-4.2, 13.7-14.1.
  First meal later and at lower energy (median step 27-28 at about 118, vs 13-14 at about 135).
- Sample, wait, then trust: median first bite of a new food about 95-100 steps (HAZ, MEAN about 50); fewer repeats
  within D (poison 0.93-0.95 vs MEAN 1.45-1.60). FLAT: far more lives never biting a new food (poison 82 / 74, safe
  99 / 64 of 800).
- **pi over training:** rises to about 0.27-0.28 by life 100-150, then drifts down to 0.233 / 0.238; about 24% of
  updates have share 0. Likely cause: as WARY avoids the poison, its colour falls below 3 observed bites and drops out
  while safe and ordinary colours still count.
- FIXED (pi 1/3) - WARY: survival +0.011 / +0.005 (not significant), less safe food (-0.95 / -0.70 per 1,000), safe
  taken when offered -0.042 / -0.031.
- Per-life rates weigh short lives heavily: pooled, MEAN's poison is 1.77 / 1.99 (not 6.76 / 5.46) and WARY - MEAN
  all meals is -1.2 / -1.4 (not -9.2 / -8.1). Against HAZ, WARY eats 13-16% less (safe food about -2; ordinary up).

## Noted by the recompute
**FLAT-L seed 16's yoke:** FLAT trained 353 lives (WARY 356); its trainlog's pi_final (0.2649) is WARY's pi in life
352, not WARY's final (0.2559), which A1.4 says the tests use. See amendment A2: re-tested with 0.2559 on Azure,
survival unchanged (0.86); G5 cannot change.

## Match with the frozen analysis
Every number of the primary and guards equals the frozen analysis's (`findings_numbers.md`); the same verdicts.
