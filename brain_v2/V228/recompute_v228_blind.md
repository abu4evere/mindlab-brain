# V2-28 delayed poison: blind recompute (15 Dec 2026)

I recomputed everything from the raw test files and the frozen definitions. I did not open the analysis script, its
output, the findings files, the WORKLOG or the roadmap.

## What I opened
- `questions.md` (frozen plan) and `amendment.md` (A1: D_short = 14, D_long = 42, H = 30). Read in full.
- `v228.py`, only to learn what the raw fields mean (`test_life`, `test`, the credit rules).
- `output/pilot/choice.json` (to confirm D and H).
- Raw data: `output/test/{NOW,MEM,SHUF}-{S,L}_{1..16}.json` (96 files) and
  `D:\mindlab\brain_v2\V227\output\test\HURT_{1..16}.json` (field `home_survival` only).
- Script: `C:\Users\User\AppData\Local\Temp\claude\D--aiiab\cd081e49-8f2c-4a18-ae50-9d73a7d1d91c\scratchpad\recompute228\recompute.py`
  (full output in `recompute_out.json` next to it).

## Method
- Per seed: the mean over its 50 test lives (lands 910001-050) of each field.
- Contrasts are paired by seed (16 differences). Percentile bootstrap: 10,000 resamples of the 16 seed differences,
  a fresh `np.random.default_rng(0)` for every interval, `idx = rng.integers(0, 16, (10000, 16))`.
- One-sided p for "fewer" (MEM − NOW < 0): the share of resampled means >= 0.
- Holm over the two primaries: the smaller p must be <= 0.025, then the larger <= 0.05 (step-down; if the first fails,
  both fail).
- Guard: safe bites per 1,000, MEM − NOW; the 95% lower end must be above −0.20 x NOW's mean safe bites.
- A delay is YES only if its primary passes after Holm and its guard passes.

## Judgement calls
1. **"95% lower end" of the guard and of the home check** = the 2.5th percentile (the lower end of the two-sided 95%
   interval). The one-sided reading (5th percentile) is also shown; it changes no verdict.
2. **Pass-up rate per seed** = sum of `passup` / sum of `passup_opp` over the seed's 50 lives; the arm figure is the
   mean of the 16 seed rates (every seed had opportunities, so none were dropped). The both-safe copy rate per seed =
   `safe_passup / safe_passup_opp`. The pooled rate (all lives together) is shown too. Descriptive only, no test.
3. **Hurt of poison vs safe colour**: per-seed means of `hurt_poison` and `hurt_safe` (the table's final value at the
   end of each test life), and the paired gap poison − safe with a bootstrap interval, plus how many seeds have
   poison > safe.
4. **Home survival** vs V2-27 HURT: per seed `home_survival` (already a mean over 50 home lives) minus HURT's
   `home_survival` for the same seed; pass if the 95% lower end > −0.03.
5. Seeds come from both machines (seeds 1-11 on `mindlab-2`, 12-16 on `mindlab-1...internal`); I pooled them as the
   plan says, with no machine term.

## Data checks (all pass)
| check | result |
|---|---|
| 96 files; `arm` and `seed` fields match the file names | pass |
| D = 14 for every -S file, 42 for every -L file; H = 30 everywhere (matches A1) | pass |
| 50 lives per file, lands 910001-910050 in order | pass |
| `survived` = 1 exactly when t = 3,000 (the full life) | pass (0 exceptions) |
| the four per-1,000 rates = 1000 x count / t | pass, all 4,800 lives |
| poison bites + safe bites <= meals | pass |
| sicknesses <= poison bites (no sickness without a bite) | pass (min gap 0) |
| 0 <= passup <= passup_opp, also in the both-safe copy | pass |
| hurt values in [0, 1]; no NaN or missing fields; home_survival in [0, 1] | pass |
| no two files have identical lives (no copied arm) | pass |
| V2-27 HURT: 16 files with `home_survival` | pass |
| poison eaten in every life of every arm (lives with a poison bite: 1.000 in all six arms) | pass |

## 1. Primary: poison bites per 1,000, MEM − NOW
| delay | NOW mean | MEM mean | MEM − NOW | 95% CI | one-sided p (fewer) | seeds MEM < NOW | Holm |
|---|---|---|---|---|---|---|---|
| D_short (14) | 11.635 | 11.483 | −0.153 | [−0.454, 0.127] | 0.146 | 10 / 16 | fail (needs <= 0.025) |
| D_long (42) | 11.957 | 12.130 | **+0.173** | [0.013, 0.326] | 0.983 | 4 / 16 | fail (step-down; p also > 0.05) |

At D_long MEM eats **more** poison than NOW, and the two-sided 95% interval lies wholly above zero.

## 2. Guard: safe bites per 1,000, MEM − NOW
| delay | NOW mean | MEM mean | MEM − NOW | 95% CI | 5th pct | bar (−0.20 x NOW) | guard |
|---|---|---|---|---|---|---|---|
| D_short | 11.672 | 11.836 | 0.164 | [−0.052, 0.367] | −0.017 | −2.334 | pass |
| D_long | 11.839 | 12.012 | 0.172 | [−0.075, 0.402] | −0.035 | −2.368 | pass |

**Verdicts: D_short NO (primary fails), D_long NO (primary fails; the direction is the wrong way).** The guards pass at
both delays but cannot rescue a failed primary.

## 3. Secondaries

### MEM − SHUF, poison bites per 1,000
| delay | MEM − SHUF | 95% CI | one-sided p (fewer) | seeds MEM < SHUF |
|---|---|---|---|---|
| D_short | −0.144 | [−0.381, 0.081] | 0.110 | 8 / 16 |
| D_long | −0.148 | [−0.398, 0.123] | 0.133 | 10 / 16 |

No clear difference at either delay.

### Per-arm means (mean of 16 seed means)
| arm | poison /1000 | safe /1000 | meals /1000 | survival | sick /1000 | hurt poison | hurt safe | life length t |
|---|---|---|---|---|---|---|---|---|
| NOW-S | 11.635 | 11.672 | 60.605 | 0.994 | 11.580 | 0.002 | 0.011 | 2984.061 |
| MEM-S | 11.483 | 11.836 | 61.104 | 0.990 | 11.428 | 0.422 | 0.141 | 2973.899 |
| SHUF-S | 11.627 | 11.701 | 60.768 | 0.990 | 11.569 | 0.218 | 0.189 | 2977.639 |
| NOW-L | 11.957 | 11.839 | 61.423 | 0.993 | 11.776 | 0.005 | 0.011 | 2980.713 |
| MEM-L | 12.130 | 12.012 | 62.467 | 0.988 | 11.952 | 0.304 | 0.164 | 2967.469 |
| SHUF-L | 12.278 | 12.052 | 62.915 | 0.988 | 12.117 | 0.206 | 0.193 | 2969.155 |

### Final hurt, poison colour − safe colour
| arm | gap | 95% CI | seeds poison > safe |
|---|---|---|---|
| NOW-S | −0.008 | [−0.010, −0.007] | 0 / 16 |
| MEM-S | 0.280 | [0.275, 0.286] | 16 / 16 |
| SHUF-S | 0.029 | [0.019, 0.039] | 15 / 16 |
| NOW-L | −0.006 | [−0.008, −0.005] | 0 / 16 |
| MEM-L | 0.141 | [0.138, 0.144] | 16 / 16 |
| SHUF-L | 0.014 | [0.006, 0.021] | 13 / 16 |

MEM's table clearly marks the poison colour as worse (by 0.28 at D_short and 0.14 at D_long), in every seed. NOW's
table does not: it blames the cell Bob stands on when the sickness strikes, and gives the safe colour slightly more
hurt than the poison. Knowing which colour is bad did not turn into eating less poison.

### Home survival vs V2-27 HURT (V2-27 HURT mean 0.990)
| arm | home survival | − HURT | 95% CI | 5th pct | no loss (lower end > −0.03) |
|---|---|---|---|---|---|
| NOW-S | 0.990 | 0.000 | [−0.011, 0.011] | −0.009 | pass |
| MEM-S | 0.986 | −0.004 | [−0.014, 0.006] | −0.013 | pass |
| SHUF-S | 0.990 | 0.000 | [−0.008, 0.009] | −0.006 | pass |
| NOW-L | 0.991 | 0.001 | [−0.009, 0.011] | −0.008 | pass |
| MEM-L | 0.985 | −0.005 | [−0.015, 0.006] | −0.013 | pass |
| SHUF-L | 0.991 | 0.001 | [−0.010, 0.013] | −0.008 | pass |

### Self-testing: pass-up rate (descriptive)
| arm | pass-up (test) | pooled | opportunities | both-safe copy | opportunities | test − copy (paired) |
|---|---|---|---|---|---|---|
| NOW-S | 0.522 | 0.522 | 148,647 | 0.558 | 162,494 | −0.036 |
| MEM-S | 0.513 | 0.512 | 87,900 | 0.542 | 155,448 | −0.029 |
| SHUF-S | 0.523 | 0.523 | 124,477 | 0.554 | 157,321 | −0.031 |
| NOW-L | 0.509 | 0.509 | 143,542 | 0.555 | 160,138 | −0.046 |
| MEM-L | 0.504 | 0.505 | 138,214 | 0.545 | 158,428 | −0.041 |
| SHUF-L | 0.491 | 0.493 | 124,664 | 0.534 | 155,304 | −0.043 |

In every arm Bob passes up a full new-food cell **less** often after a sickness than in the both-safe copy (by 3-5
points), so no sign of self-testing. MEM-S has far fewer counted opportunities because its two colours' hurt often
differ by 0.3 or more, which takes those steps out of the count by the plan's rule.

## Notes
- H = 30 equals one meal (A1), so a poison bite is energy-neutral; survival is 0.99 in every arm and poison is eaten in
  every life. Each arm eats poison and safe food at almost the same rate (about 11.5-12.3 per 1,000 each).
- At D_long the wrong-direction primary (MEM +0.173, CI above zero) is the one unexpected result. Its size is small
  (about 1.4% of NOW's rate), but it is not noise by this bootstrap.
