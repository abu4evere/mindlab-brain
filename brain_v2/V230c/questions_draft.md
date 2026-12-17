# V2-30c: blame the meaning, not the move (taste aversion on the map), DRAFT v1

**Draft, 17 Dec 2026, after the creator's "yes you can go ahead" (following V2-30b's findings).** Not frozen. Next: the
advisers' round 1, then the creator's yes, then freeze (tag `V230c-frozen`).

## Why
V2-30 and V2-30b: sending the sickness back to the bite (one extra actor step on the bite move) cut poison by 64-76%
in 16/16 brains with survival held and a smart-leaning aversion, but Bob also ate less of every food: safe -16% to -25%,
all meals -21% to -28%. V2-30b made the blame land almost only on the poison (about one bite per sickness), yet Bob
still refused safe food next to him (taken when offered 0.26 / 0.23 vs HAZ 0.36 / 0.35). So the overreach is not blame
on the wrong bites: it is the push on the *move*. The actor step changes every weight that led to that bite, and most
of them (food, approach, the planner's reading of the map) are shared by all foods: "don't bite this" becomes "don't
bite".
Bob's map already has a colour-specific channel for this: the hurt channel, filled by the HAZ memory (poison about 0.95,
safe about 0.10). The planner turns the map into rewards with learned weights, and only the weights on the hurt
channel decide how bad "hurt" is. In V2-30 they grew a little (mean |W0| on the hurt channel 0.08 -> 0.14), mixed with
everything else the step changed.

## Question
If the same blame changes only how bad the hurt channel is on Bob's map, does Bob avoid the poison while eating the
good foods as before?

## The change: MEAN (no new number)
Exactly V2-30b's SURE (the same sure bites, w >= 0.5, the same weights, s = min(step reward, 0), one step per sickness,
the same learning rate and clip), except that **the blame step changes only the planner's reward weights on the hurt
channel**: the 9 weights on channel 5 in each of the four body-level reward maps (W0, Ws, Wf, Wc), 36 of Bob's 281
numbers. The gradient of the same loss is computed as before and every other component is set to 0 before the clip.
The ordinary learning (every A2C step, the bumps) is untouched and still changes all weights, including these 36.
Because the hurt channel marks the poison (about 0.95) far more than the safe food (about 0.10), the change should
lower the poison's value on the map, and the planner should avoid it while the other foods keep their value. Taste
aversion as animals have it: the taste becomes bad, eating does not.

## Arms (16 seeds; delays 14 and 42; everything else as V2-30b)
- **HAZ** and **SURE**: reused (V2-30b's; HAZ's tests as re-tested there; SURE seeds 1-2 rerun bit-exact on the new
  build, else SURE is rerun in full).
- **MEAN**: the change above.
- **MEAN-RAND** (MRAND in files): SURE-RAND's random bites (the kept weights on as many candidates drawn at random),
  with the same hurt-channel-only step.

## Primary
**Poison bites per 1,000 living steps, MEAN - HAZ, per delay**, paired by seed, exact one-sided sign-flip, bootstrap
(10,000, default_rng(0)), Holm over the two delays; reduction at least 10% of HAZ's mean.
**YES** only if, in addition (one-sided 95% bounds, paired by seed):
1. safe bites per 1,000, MEAN - HAZ: lower bound above -20% of HAZ's mean;
2. ordinary meals per 1,000: the same rule;
3. all meals per 1,000: the same rule;
4. selectivity: poison taken / offered, MEAN - HAZ: upper bound below 0;
5. specificity: poison per 1,000, MEAN - MEAN-RAND: upper bound below 0;
6. survival, MEAN - HAZ: lower bound above -0.03.
**INCONCLUSIVE** if only guard 6 fails with a survival mean difference at or above 0.
**NOT TESTABLE** at a delay where MEAN's brains, pooled over each brain's training, took a blame step at fewer than 20%
of their sicknesses on average, or fewer than 100 blame steps per brain.

## Key secondaries
- **Did it stop the general "don't bite"?** Safe food taken when offered, MEAN - HAZ and MEAN - SURE; safe and all meals
  per 1,000, MEAN - SURE.
- **Did it keep the avoidance?** Poison per 1,000 and taken when offered, MEAN - SURE.
- The hurt-channel weights over training (MEAN vs SURE); how often the clip bites now that the step is small.
- MEAN-RAND - HAZ on every measure; smart or rigid (poison taken when offered by energy band, own choices and reflex
  apart, with counts); home survival; learning curves.

## Expected before data (the creator fills in; Claude's guesses)
MEAN passes at delay 14: 40%; at delay 42: 35%. MEAN refuses safe food less than SURE (safe taken when offered
higher): 70%. MEAN keeps at least half of SURE's poison reduction: 50% (the planner may weigh the hurt channel too
weakly to steer away from food it can see). MEAN-RAND hurts Bob much less than SURE-RAND did: 60%.

## Compute
64 new jobs (MEAN, MEAN-RAND x 2 delays x 16 seeds) + 4 SURE reruns + tests; about 5 hours on Google, which stops about
19 Dec 1-2 AM; else Azure and the PCs.

## Questions for the advisers
1. Is "only the hurt-channel reward weights" a fair test of blaming the meaning rather than the move, or should the
   blame go straight into a per-colour value (a learned aversion number per colour) instead?
2. With 36 of 281 weights, could the planner simply not be able to avoid the poison (weights too weak), and how would
   we tell that apart from "no effect"?
3. Is MEAN-RAND still a useful control when the step only touches the hurt channel (random bites have low hurt values)?
4. Anything that could still teach a general "don't bite" through this route?
