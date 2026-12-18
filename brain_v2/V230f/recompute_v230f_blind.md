# V2-30f blind recompute (18 Dec 2026)

By a fresh subagent with its own code, from the frozen plan, amendment A1 and the raw data only; its report was
returned as text and saved here in substance. Code `recompute_v230f_blind.py`, printed output
`recompute_v230f_blind_out.txt` (unchanged).

## Opened / not opened
Opened: `questions.md`, `amendment.md`; all test files (TRUSTX, TRUST, retest_mix, retest_one; V2-30e's HAZ tests),
trainlogs, repro npz, the first lines of a few logs; V2-30e's and V2-30d's WARY npz (seeds 1-2); a grep of V2-30e/30d
plans for "bound". Not opened: `analyse_v230f.py`, `analysis.json`, `findings_numbers.md`, findings, roundtable,
council, checks, other recomputes, the worklog, git. No network.

## Data checks: 0 problems
160 test files, headers right, 50 lives each (8,000 lives), the same lands across arms, survived lives t = 3000, every
consistency check holds. The learned window recomputed from each trainlog's gaps with the A1 rule matches `w_final`
64/64: **15 at delay 14 and 43 at delay 42 in every seed, both worlds.**

## Numbers (match the frozen analysis)
| | D 14 | D 42 |
|---|---|---|
| primary safe food TRUSTX - WARYX (pooled) | +0.660 [+0.121, +1.213], 11+/5-, p 0.01894 | +0.136 [-0.580, +0.859], 8+/8-, p 0.3620 |
| Holm | pass | fail |
| 1 survival (lo > -0.03) | -0.000 (lo -0.025) pass | +0.040 (lo +0.005) pass |
| 2 poison / bad (hi < 0) | -0.274 (-0.184) / -0.408 (-0.281) pass | -0.325 (-0.203) / -0.454 (-0.261) pass |
| 3 one-poison survival / poison | -0.004 (lo -0.021) / pass | -0.011 (lo -0.0325) **fail** |
| 4 safe taken (lo > 0) | +0.031 (lo +0.015) pass | +0.005 (lo -0.014) **fail** |
| 5 practical size (>= 0.25) | 0.119 **fail** | 0.026 **fail** |
| 6 low share / starvation | pass / pass | pass / pass |
| verdict | **NO** | **NO** |

Reuse check: all 8 reruns bit-exact with the reused WARY brains.

Ambiguities it noted (none changes a verdict): "one-sided 95% bound" undefined in the plan (bootstrap percentile and a t
bound give the same pass/fail); guard 5 "pooled means" read as the mean of per-brain pooled rates (pooling all lives
gives 0.114 / 0.035, fails either way); per-life rates instead of pooled (not the plan's) would give D 14 +0.648,
p 0.016 and D 42 +0.530, p 0.089.

The frozen analysis's numbers (bootstrap 10,000) agree to the third decimal on every mean and verdict; the CI ends
differ slightly from resample counts only (+0.132/+1.210 vs +0.121/+1.213).
