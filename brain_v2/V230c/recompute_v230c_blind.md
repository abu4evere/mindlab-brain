# V2-30c blind recompute (17 Dec 2026)

By a fresh subagent with its own code, from the frozen plan, the build notes and the raw data only; its report was
returned as text and saved here in substance. Code `recompute_v230c_blind.py`, printed output
`recompute_v230c_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `V230c/questions.md`, `amendment.md`, `output` (tests, brains, trainlogs, repro, logs, jobs log,
pilot/choice.json); `V230b/output/test` (HAZ, SURE) and `V230b/output/adult` (SURE brains, trainlogs); definition lines
only of V230b and V230's questions.md and amendment.md and V229's amendment.md lines 1-30. Not opened: any analysis
script, analysis.json, findings, diag_values, recompute or roundtable file, the worklog, agents/results, any study .py.
Nothing changed; no git, no network.

## Data checks
32 MEAN tests, brains and trainlogs; 32 HAZ and 32 SURE tests; 4 repro brains and trainlogs. Arm, seed and delay match
the names; 50 lives per test; lands 910001-050 in the same order in all 96 tests; no non-finite value; meals = poison +
safe + ordinary in every life. All MEAN tests ran on one Google machine.

## Reuse check: valid
SURE seeds 1-2 at both delays rerun bit-identical to V2-30b (all 12 arrays; trainlogs equal but for seconds and machine).

## NOT TESTABLE: testable
Share of sicknesses blamed 0.610 (0.569-0.663) and 0.639 (0.606-0.696); blame steps per brain 1,593 (min 1,263) and
1,835 (min 1,417).

## Primary and guards (main reading: per-life rates, V2-29's; one-sided 95% bounds)
| test | D14 | D42 |
|---|---|---|
| primary poison per 1,000, MEAN - HAZ | -4.076 (-37.6%) [-5.59, -2.50], 14/16 lower, p 0.000198: pass | -6.433 (-54.1%) [-7.30, -5.59], 16/16, p 1.5e-5: pass |
| smallest effect | 4.08 vs 1.08: pass | 6.43 vs 1.19: pass |
| G1 safe | -0.310, lo -0.894 vs -2.371: pass | -0.704, lo -1.172 vs -2.369: pass |
| G2 ordinary | +4.485, lo +3.139: pass | +5.251, lo +4.370: pass |
| G3 all meals | +0.098, lo -2.589 vs -12.17: pass | -1.886, lo -3.747 vs -12.28: pass |
| G4 poison taken/offered | -0.154, hi -0.134: pass | -0.191, hi -0.176: pass |
| G5 safe taken/offered MEAN - SURE | +0.084, lo +0.067: pass | +0.118, lo +0.098: pass |
| G6 share of SURE's cut kept | 59%: pass | 76%: pass |
| G7 survival | -0.100, lo -0.126 vs -0.03: **fail** | -0.125, lo -0.154: **fail** |

Pooled reading (sums over each brain's 50 lives): primary -7.64 (-81%) and -9.04 (-82%), 16/16; G1 lower -1.565 and
-2.278 (close pass at 42); G3 -7.71 and -8.68; G5 +0.056 (lo +0.040) and +0.072 (lo +0.055); G6 112% and 108%; G7 the
same. **No pass or fail differs between the readings.**

## Verdict by the plan's rules
**D 14: NO. D 42: NO** (guard 7 only; the survival difference is below 0, so not INCONCLUSIVE).

## Secondaries
- Agreeing readings: safe taken/offered MEAN - SURE +0.084 / +0.118 (pooled +0.056 / +0.072); safe per 1,000 MEAN -
  SURE +1.63 [0.73, 2.45] / +2.28 [1.61, 2.95]; all meals MEAN - SURE +12.8 / +15.4 (16/16); survival MEAN - SURE
  -0.108 / -0.145; home survival about equal in all arms (0.97-0.99).
- **Readings disagreeing, and why:** poison MEAN - SURE is +2.82 / +2.01 per life but -0.82 / -0.68 pooled; safe
  taken/offered MEAN - HAZ about 0 per life, -0.037 / -0.046 pooled. MEAN has 140 / 164 deaths in 800 lives (HAZ 60 /
  64). **Lives that end early (median about 220 steps) have very high poison rates (21-32 per 1,000); in the lives MEAN
  survives, poison is 1.4-1.5 per 1,000 against HAZ's 9.3-11.0.** The per-life reading weights the short lives heavily.
- Smart or rigid (own choices, pooled over seeds; >= 150 / 125-150 / 100-125 / 80-100): D14 HAZ 0.168 / 0.399 / 0.864
  / 0.945, MEAN 0.025 / 0.029 / 0.254 / 0.853; D42 HAZ 0.197 / 0.465 / 0.902 / 0.959, MEAN 0.027 / 0.029 / 0.286 /
  0.785; below 80 every arm 0.99-1.00. The per-brain gap shrinks towards the reflex line: smart-leaning, like SURE.

## Match with the frozen analysis
The frozen analysis uses per-life rates and survival and pooled taken / offered per brain (V2-30's definition). Its
primary and guards 1-3, 6 and 7 equal the recompute's main reading; its guard 4 (-0.202 / -0.268) and guard 5 (+0.056,
lo +0.040 / +0.072, lo +0.055) equal the recompute's pooled taken/offered. Every verdict is the same.
