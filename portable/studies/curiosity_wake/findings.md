# A curiosity that wakes up: findings (23 Dec 2026)

**Plan:** `design/portable_brain/study_curiosity_wake_frozen.md` (tag `curiosity-wake-frozen`, 28d90875); analysis and runner committed
before any run. **Runs:** 1,968, half on this PC, half on Azure, 22 Dec 23:22 to 23 Dec 00:12 EST. Before reading: 18 Azure runs repeated
here, every step the same (`check_azure.py`). **Numbers:** `analysis_out.txt`; recomputed blind from the raw files (`recompute/`): all
rule, sham and level numbers agree.

## Answer
**STALE-300 passes every rule and beats its sham, so by the frozen rule it is adopted.** The longer ago Bob tried a button in a
situation, the more it pulls him again, fully after 300 visits. When the buttons change jobs he now survives 96.9% of lives, not 81.0%.
**Most of that comes from being pushed to try things at all; the part that comes from doubting the right things is small and weakly shown.**

| minus today | 1. new jobs, survival (98.33%) | 2. same jobs, meals | 2. same jobs, survival | 3. Snake, apples | minus its sham |
|---|---|---|---|---|---|
| limit | above 0 | above -15% | above -5 points | above -25% | above 0 |
| STALE-1000 | +7.0 [+1.0, +13.0] | -1.1% [-8.2, +6.3] | -1.0 [**-5.9**, +3.5] fails | -5.1% [-13.3, +3.8] | +5.5 [+1.0, +9.9] |
| **STALE-300** | **+15.9 [+10.7, +21.6]** | +8.7% [+2.0, +16.1] | +4.9 [+2.1, +8.0] | +4.9% [-5.9, +17.5] | **+2.3 [+0.3, +4.4]** |
| SURPRISE | +9.4 [+3.4, +15.6] | +2.0% [-4.8, +9.2] | -1.4 [**-5.9**, +3.1] fails | -15.9% [-24.4, -6.3] | -2.9 [-6.8, +0.8] |

Survival with new jobs, lives 2-5: today 81.0%, STALE-1000 88.0%, **STALE-300 96.9% [95.1, 98.4]**, SURPRISE 90.4%, their shams 82.6%, 94.5%
and 93.2%, random 100%. The two that fail, fail narrowly: a loss is not ruled out, not shown.

## How strong is it
- **The help itself is solid.** Better than today in 48 of 96 Bobs, worse in 5. It holds on the PC's half and on Azure's half alone.
- **The win over the sham is thin.** 9 lives of 384 (14 Bobs better, 77 equal, 5 worse). The frozen test passes by the smallest possible step;
  an exact sign-flip test, not planned, gives p = 0.064; neither half shows it alone. I would not build a claim on it.
- **About 85% of the gain is "any push helps".** The sham alone gives +13.5 points [+9.1, +18.2] over today.
- **The sham is not a like-for-like dose**, and the plan did not say so. It changed 24.1% of his choices, STALE-300 only 9.6%. So the real rule
  reached slightly more survival with far fewer changed choices, but amount and aim cannot be told apart. An equal-dose random arm is missing.
- **SURPRISE did not beat bells at random moments.** Our first idea, "wake up when surprised", gets no support here.

## What it does not show
- **No sign that he relearns better.** His own scores without the pull put the new food button first in 16.2% of early steps (today 15.2%) and
  19.5% of late steps (today 23.1%; a blind pick gives 20%). He gets stuck less because he tries again. He does not know the new buttons better.
- **Random still wins there:** survival -3.1 points [-4.9, -1.6]. "Closes the gap" is allowed by the plan (at least 95%), but it means "nearly ties".
- **Snake says little about it.** The rule changed 0.5% of his choices there. It passed by being quiet.
- Nothing about changes in the middle of a life, or about a new body.

## Against my guesses
Passes rule 1: STALE-300 65% (yes), SURPRISE 45% (yes), STALE-1000 35% (yes). Passes all: 30% each (only STALE-300). Reaches 95%: 25% (yes).
Beats its sham: STALE-300 20% (yes, thinly), STALE-1000 15% (yes), SURPRISE 40% (no). The pilot's choice, T = 1,000, was the wrong speed;
testing both openly is what found it. T = 300 had missed the pilot's cost limit by 0.3 points and turned out to cost nothing in food.

## Notes
- The saved `survived` field is always false in Snake (the runner tests for no death reason, and a finished life has one). No rule uses it.
- `meals` in Snake misses some apples; rule 3 counts apples, so it is not affected.

## Next
1. Turned on for every new Bob: `lp_wake = "stale"`, `lp_stale_t = 300` (`portable/config.py`). `"off"` gives the old Bob back exactly.
2. The real gap is relearning, not trying. The bad-memory study (does danger last, does it move to a new body) comes next, as agreed.
3. If we ever claim that his doubt is well aimed, it needs a new test with an equal-dose random arm.
