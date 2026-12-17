# V2-30b blind recompute (17 Dec 2026)

By a fresh subagent with its own code, from the frozen plan, the build notes and the raw data only; its report was
returned as text and saved here in substance. Code `recompute_v230b_blind.py`, printed output
`recompute_v230b_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `V230b/questions.md`, `amendment.md`; `V230b/output` tests (96), adult brains and trainlogs (128), repro (8),
one job log and the jobs log; `V230/output/test` (HAZ, BLAME), `V230/output/adult` (BLAME brains 1-2, all BLAME
trainlogs); `V230/questions.md` lines 56-90 (definitions) and `V230/amendment.md` (27 lines). Not opened: any analysis
script, analysis.json, findings, recompute or roundtable file, the worklog, agents/results, any study .py. No file
changed.

## Data checks
96 V2-30b tests and V2-30's HAZ and BLAME tests: 50 lives each on lands 910001-050 in the same order; seed, delay,
felt, H, gamma match; no NaN or inf; poison + safe + ordinary = meals = bites_all and the per-life rates consistent;
every SURE and SRAND trainlog ends at 1,000,000 with counters only rising.

## Reuse check: passes
BLAME S1, S2, L1, L2 in repro byte-identical to V2-30's brains (trainlogs equal but for seconds, machine and the two new
fields); HAZ re-tests equal V2-30's HAZ tests in all 92,800 life values and every top-level field.

## Rates: the two readings
The recomputer's main reading pooled each brain's rates (sum of bites / sum of steps); the frozen analysis follows
V2-29's committed definition (the mean of per-life rates), which V2-30's recompute also used. It reported both; **under
the frozen definition its numbers equal the frozen analysis's**: poison SURE - HAZ -6.895 [-7.852, -5.854] (D14) and
-8.439 [-8.826, -8.019] (D42); safe -1.939 (lower -2.503 vs line -2.371) and -2.982 (lower -3.193 vs -2.369); ordinary
-3.888 (lower -4.913 vs -7.627) and -5.831 (lower -6.611 vs -7.531); all meals -12.723 (lower -14.721 vs -12.166) and
-17.251 (lower -18.391 vs -12.278). **Every pass and fail is the same under both readings.**

## Primary and guards (pooled reading, as reported)
| | D14 | D42 |
|---|---|---|
| poison/1000 HAZ -> SURE | 9.407 -> 2.583 (-72.5%) | 11.030 -> 2.661 (-75.9%) |
| 95% CI; exact p (16/16 seeds); Holm | [-7.245, -6.403]; 1.53e-5; pass | [-8.723, -8.012]; 1.53e-5; pass |
| smallest effect (10% of HAZ) | pass | pass |
| G1 safe | -2.335, lower -2.668 vs -2.316: **FAIL** | -2.979, lower -3.185 vs -2.323: **FAIL** |
| G2 ordinary | -3.927, lower -4.813 vs -7.496: pass | -5.581, lower -6.224 vs -7.386: pass |
| G3 all meals | -13.085, lower -14.426 vs -11.693: **FAIL** | -16.929, lower -17.827 vs -11.915: **FAIL** |
| G4 poison taken/offered | -0.192, upper -0.181: pass | -0.262, upper -0.252: pass |
| G5 poison SURE - SRAND | -4.743, upper -4.414: pass | -4.905, upper -4.628: pass |
| G6 survival | +0.0075, lower -0.010: pass | +0.020, lower -0.001: pass |

NOT TESTABLE: share of sicknesses blamed 0.692 (min 0.665) and 0.732 (min 0.701); blame steps per brain 2,098 (min
1,815) and 2,404 (min 1,930): testable. blame_later = blame_steps in every brain (no first sickness ever blamed).

## Verdict by the plan's rules
**D 14: NO. D 42: NO** (guards 1 and 3). INCONCLUSIVE does not apply.

## Secondaries (pooled reading)
- SURE - BLAME: safe +0.71 [0.33, 1.11] (D14), +0.36 [0.19, 0.53] (D42); all meals +3.30 [1.67, 4.98], +1.85
  [1.15, 2.52]; poison +0.23, +0.32 (SURE keeps 96-97% of BLAME's reduction); survival -0.014, +0.015; safe taken /
  offered +0.036 [0.018, 0.054], +0.018 [0.009, 0.028].
- Safe taken / offered SURE - HAZ: -0.094 [-0.113, -0.073] (16/16) and -0.118 [-0.128, -0.107]: HAZ 0.356 / 0.348,
  BLAME 0.227 / 0.212, SURE 0.263 / 0.230. Most of the overreach is a general "don't bite", not misplaced blame.
- All meals SURE - SRAND: +1.62 [0.27, 3.11] and -1.71 [-2.71, -0.69]: about the same drop (dose, not target).
- SRAND - HAZ: survival 0.925 -> 0.185 and 0.920 -> 0.189; reflex share of bites 0.39 / 0.50; home survival -0.52 /
  -0.49; so guard 5 compares SURE with an arm in malaise. SRAND got sick far more often (about 7,000-7,500 sicknesses
  per brain) and took about 4,100 blame steps.
- Blame: SURE weight per step 0.83-0.84, clip share 0.52 / 0.59 (BLAME 0.61 / 0.67), gradient norm per step 14.2 / 17.6.
- Smart or rigid (own choices, poison taken / offered; >= 150 / 125-150 / 100-125 / 80-100): D14 HAZ 0.17 / 0.40 /
  0.86 / 0.95, SURE 0.030 / 0.048 / 0.37 / 0.75; D42 HAZ 0.20 / 0.47 / 0.90 / 0.96, SURE 0.028 / 0.036 / 0.26 / 0.69;
  below 80 about 0.99 in every arm: the gap narrows towards the hunger line (smart-leaning).
- Training poison per 1,000: SURE 5.6 -> about 2.5 (D14) and 6.0 -> 2.8 (D42); SRAND stays about 7-8.
