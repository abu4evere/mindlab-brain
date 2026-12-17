# V2-30 blind recompute (17 Dec 2026)

By a fresh subagent with its own code, from the frozen plan, the build notes and the raw data only. It returned its report
as text; the main session saved it here in substance. Code `recompute_v230_blind.py`, printed output
`recompute_v230_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `V230/questions.md`, `V230/amendment.md`; `V230/output` (128 tests, 192 adult brains and trainlogs, 8 repro
files, logs, the jobs log, pilot/choice.json); V2-29b's HAZ brains and tests; for definitions only V229b/questions.md
lines 50-62 and V229/amendment.md lines 10-24. Not opened: `analyse_v230.py`, `analysis.json`, `findings_numbers.md`,
any findings or recompute file, roundtables, the worklog, `agents/results`, any study `.py`. No file changed, no git, no
network.

## Data checks
128 tests, 50 lives each on lands 910001-050 in the same order; arm, seed and D match the names; no NaN or inf; all
brains finite; every trainlog ends at 1,000,000; meals = poison + safe + ordinary, poison_per_1000 = 1000 x bites_p / t,
and the band counts add up to took_p and opp_p in every life.

## Reuse check: valid
The 4 HAZ reruns are bit-identical to V2-29b's brains (all 12 arrays); the 32 HAZ re-tests match V2-29b's on all 57,952
shared values.

## Primary and guards (paired by seed, n = 16; guard bounds one-sided 95%)
| | D14 | D42 |
|---|---|---|
| poison/1000 HAZ -> BLAME | 10.837 -> 3.276 | 11.891 -> 3.573 |
| BLAME - HAZ [two-sided 95%] | -7.561 [-8.288, -6.790] | -8.318 [-8.960, -7.660] |
| exact sign-flip p; Holm | 1.5e-5 (16/16 lower); pass | 1.5e-5 (16/16); pass |
| smallest effect (>= 10% of HAZ) | 69.8%, pass | 70.0%, pass |
| G1 safe: diff, lower bound vs threshold | -2.918, -3.282 vs -2.371: **FAIL** | -3.168, -3.381 vs -2.369: **FAIL** |
| G2 ordinary | -6.455, -7.191 vs -7.627: pass | -6.575, -7.209 vs -7.531: pass |
| G3 all meals | -16.934, -18.323 vs -12.165: **FAIL** | -18.061, -19.161 vs -12.278: **FAIL** |
| G4 poison taken/offered: diff, upper | -0.195, -0.184: pass | -0.269, -0.259: pass |
| G5 BLAME - RAND poison: diff, upper | -8.142, -7.521: pass | -6.441, -5.852: pass |
| G6 survival: diff, lower vs -0.03 | +0.021, +0.004: pass | +0.005, -0.019: pass |
| blame steps per life in training (need 20) | **6.64** (5.88-7.68) | **7.33** (6.29-9.43) |

## Verdict by the plan's rules
**D 14: NOT TESTABLE. D 42: NOT TESTABLE** (fewer than 20 blame steps per life). Setting that rule aside, guards 1 and 3
fail at both delays, so the verdict would be NO; YES is unreachable under any reading. The recomputer flags the tension:
the rule says the blame "barely acted" while poison falls about 70% in 16/16 seeds; the threshold sits above the
sickness rate BLAME itself produces (about 8 per life). Under a reading "one gradient per candidate" (about 9.5 per
step) the rule would not trigger and the verdict would be NO.

## Secondaries
- BLAME - OLD: D14 poison -0.32 [-1.52, +0.60], taken/offered -0.002; D42 poison -4.14 [-4.87, -3.33], taken/offered
  -0.110.
- RAND - HAZ: survival -0.81 (D14), -0.74 (D42); less of every food, poison +0.58 [-0.07, +1.23] at D14 and -1.88 at
  D42; 60-70% of RAND's bites by the reflex; home survival about 0.40. Guard 5 passes partly because RAND breaks down.
- OLD - HAZ: D14 poison -7.24, survival -0.03 [-0.15, +0.04]; D42 collapse (survival -0.86, home 0.05, reflex 0.84).
- Survival BLAME - HAZ +0.021 [0.000, +0.039] (D14), +0.005 [-0.024, +0.035] (D42); home survival -0.013 and -0.035
  [-0.050, -0.020].
- Blame diagnostics: 8.1 / 8.6 sicknesses per life in training; about 9.5 candidates per step, weight sum about 0.87;
  clip bit in 61% / 67% of blame steps; reward not negative at 11.5% / 4.6% of sicknesses. Some sicknesses had all
  candidate weights 0 (no step taken; the recomputer did not check this, the build returns before counting then).
- All eight groups "converged" by V2-29's rule. BLAME's mean |hurt-channel weight| (W0) rose 0.08 -> 0.14.
- Smart or rigid (own choices, poison taken/offered, HAZ -> BLAME): D14 fed 0.168 -> 0.028, 125-150 0.399 -> 0.038,
  100-125 0.864 -> 0.274, 80-100 0.945 -> 0.715, below 80 0.993 -> 0.994; D42 0.197 -> 0.024, 0.465 -> 0.028,
  0.902 -> 0.221, 0.959 -> 0.596, about 0.996 both. In absolute terms the gap is largest at 100-125; relative to HAZ
  the aversion fades with hunger (BLAME/HAZ about 0.15 fed, 0.7 at 80-100, 1.0 below 80): mixed, leaning smart.

## Match with the frozen analysis
Every primary and guard number, the verdicts and the secondaries equal `findings_numbers.md` to the shown decimals.
