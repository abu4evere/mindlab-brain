# V2-30d findings: caution with new food

**Answer: YES at both delays.** When Bob treats a food he has not yet eaten this life as somewhat suspect, with the
suspicion fading after each bite that turns out safe, he **survives as well as before blame was added** (0.924 / 0.933
vs HAZ's 0.925 / 0.920; V2-30c's MEAN 0.825 / 0.795), **eats 76-81% less poison than HAZ** (2.6 / 2.3 per 1,000 vs
10.8 / 11.9), keeps most of his appetite (all meals -15% / -16% vs HAZ, inside the 20% line), takes safe food next to
him more often than SURE, and **beats the same suspicion that never fades** (FLAT) on survival. The first YES of the
delay-wall line (V2-28 to V2-30d).

Plan: `questions.md` (tag `V230d-frozen`); `amendment.md` (A1 build notes; A2 after the data, one FLAT brain's test pi).
Checks 7/7 on the PC, Google and Azure. Runs: 132 jobs on Azure and Google, 17 Dec 2026, none failed. Numbers: the frozen
`analyse_v230d.py` -> `findings_numbers.md`; `diag_values_v230d.py` -> `diag_values.md`.
**Blind recompute** (`recompute_v230d_blind.md`): the same verdicts and numbers; no verdict differs under three
readings (per-life rates, pooled rates, per-life taken / offered). Reuse: MEAN reruns bit-identical; HAZ and MEAN
re-tests identical to the reused tests in all 3,200 lives.

## Primary and guards (one-sided 95% bounds, paired by seed)
| | delay 14 | delay 42 |
|---|---|---|
| **survival, WARY - MEAN (primary)** | **+0.099 [+0.076, +0.123], 16/16, p 0.00002: pass** | **+0.138 [+0.109, +0.165], 15/16, p 0.00003: pass** |
| 1 survival, WARY - HAZ (lo > -0.03) | -0.001 (lo -0.016): pass | +0.013 (lo -0.006): pass |
| 2 poison per 1,000, WARY - HAZ | -8.23 (-76%), hi -7.53: pass | -9.62 (-81%), hi -9.14: pass |
| 3 all meals per 1,000, WARY - HAZ (lo > -20%) | -9.15 (-15%), lo -10.64 vs -12.17: pass | -10.02 (-16%), lo -11.32 vs -12.28: pass |
| 4 safe taken when offered, WARY - SURE | +0.029 (lo +0.012): pass | +0.065 (lo +0.052): pass |
| 5 survival, WARY - FLAT | +0.061 (lo +0.043): pass | +0.050 (lo +0.035): pass |
| pi learned (NOT TESTABLE below 0.05) | 0.233 (0.19-0.27) | 0.238 (0.19-0.29) |

## How it works (secondaries)
- **Fewer early poison deaths.** Deaths in 800 test lives: WARY 61 / 54, MEAN 140 / 164, HAZ 60 / 64, FLAT 110 / 94.
  Poison deaths before step 300 fell from 82 / 102 (MEAN) to 16 / 18 (recompute). The whole survival gain over MEAN is
  fewer deaths, mainly early poison deaths (and fewer starvation deaths). Median death step about 900 vs MEAN's 222.
- **Sample, wait, then trust** (the rats' pattern, emerged): the first bite of a new food comes about 200-260 steps
  into a life on average (median about 95-100) instead of about 60 (median about 50); fewer repeated bites of a new
  food before its first possible sickness (poison 0.93 vs MEAN 1.5-1.6 per life); the first meal a little later (step
  about 33 vs 16) at lower energy (118 vs 135); nobody starved before a first meal.
- **Fading matters:** FLAT (never fading) refuses new food far more often (lives never biting the poison 82 / 74 of 800
  and never biting the safe food 99 / 64, vs WARY 10 / 13 and 4 / 16), eats its first new food later, and dies more
  (5.1 poison deaths per brain vs 2.9).
- **The brain did not change; the map did.** On a fixed map (`diag_values.md`), WARY's brains value a new food at
  hurt pi and a trusted food just as MEAN's brains do (reward +0.55 vs +0.85; positive in 16/16). The caution works
  through the map's hurt channel, as built. FLAT's brains learned to value **all** food higher (+0.77 / +1.17), a
  compensation for constant suspicion.
- **pi, learned by Bob:** rises to about 0.27-0.28 by life 100-150, then drifts down to 0.23-0.24 (not 1/3). About a
  quarter of the updates had share 0: when WARY avoids the poison, its colour falls below 3 observed bites and drops
  out, while the safe and ordinary colours still count (the recompute's reading; not tested). FIXED (pi 1/3) does as
  well (survival +0.011 / +0.005, not significant) with less safe food (-0.95 / -0.70 per 1,000); learning pi was not
  needed here, but it also did not hurt.
- **Eating:** WARY eats 15-16% less than HAZ in all (safe food about -2 per 1,000; ordinary food up +1.3 to +2.5). Per
  life rates weigh short lives heavily: pooled over each brain's steps, WARY's meals are within 1.2-1.4 per 1,000 of
  MEAN's. Guard 3 was the closest to its line.
- Home survival unchanged (0.98-0.99).

## Reading (after the data, labelled as such; not tested)
Three studies, three pieces: V2-30 showed the late harm can be sent back to the bite; V2-30c made the lesson land on
the poison's meaning rather than on eating; V2-30d adds what animals have before the first bad meal: **caution with
the new, fading with safe experience.** Together they make the first Bob that both avoids the poison and survives as
well as the Bob that ignores it. The caution rule is general (any event kind the memory tracks); here it was tested on
food. Open points: pi's downward drift (a better evidence rule for "how often is the new harmful"), the 15% lower
eating, and whether the same rule helps with places and other Bobs (roadmap).

## The pi drift: noted, not rerun (the creator, 17 Dec 2026: "note it and move on")
Possible fix, for when the caution rule is applied to new kinds of event: a life updates pi only if **every** food colour's
outcome is known in it (HAZ hurt >= 0.5, or at least 3 observed bites); lives with an untested colour are skipped, so an
avoided poison no longer counts as "new food is safe". Not run because FIXED (pi 1/3, what the fix would reach) already
shows the result here: the same survival, less safe food. The drift may also be adaptive (caution relaxes when it costs
nothing). Revisit where a wrongly lowered caution could cost more (places, other Bobs).
