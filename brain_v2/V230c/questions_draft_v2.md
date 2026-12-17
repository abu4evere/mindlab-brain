# V2-30c: blame the meaning, not the move (taste aversion on the map) (draft v2, as frozen)

**Frozen 17 Dec 2026 with the creator's "yes you can freeze it"** (draft v2). Tag `V230c-frozen`; any change goes into
`amendment.md` before the data it touches.

History: v1 (`questions_draft_v1.md`, after the creator's "yes you can go ahead") -> round 1
(ChatGPT, Gemini, DeepSeek; `roundtable_v230c_2026-12-17.md`) -> v2.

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
No random-bite control this time (all three advisers): the hurt-only step scales with the bite's hurt value, so blame
on random bites (hurt near 0 or 0.10) would barely move anything and the comparison would be easy and empty; the
specificity of the blame was already shown in V2-30 and V2-30b. The compute goes to what this study asks.

## Primary
**Poison bites per 1,000 living steps, MEAN - HAZ, per delay**, paired by seed, exact one-sided sign-flip, bootstrap
(10,000, default_rng(0)), Holm over the two delays; reduction at least 10% of HAZ's mean.
**YES** only if, in addition (one-sided 95% bounds, paired by seed):
1. safe bites per 1,000, MEAN - HAZ: lower bound above -20% of HAZ's mean;
2. ordinary meals per 1,000: the same rule;
3. all meals per 1,000: the same rule;
4. selectivity: poison taken / offered, MEAN - HAZ: upper bound below 0;
5. **appetite recovered:** safe food taken when offered, MEAN - SURE: lower bound above 0 (Bob refuses safe food next
   to him less than with SURE; the question of this study, made confirmatory as ChatGPT advised);
6. **avoidance kept:** MEAN keeps at least half of SURE's poison reduction (point estimates: HAZ - MEAN >= 0.5 x
   (HAZ - SURE) in poison per 1,000), so a weaker aversion cannot pass as a more selective one;
7. survival, MEAN - HAZ: lower bound above -0.03.
**INCONCLUSIVE** if only guard 7 fails with a survival mean difference at or above 0.
**NOT TESTABLE** at a delay where MEAN's brains, pooled over each brain's training, took a blame step at fewer than 20%
of their sicknesses on average, or fewer than 100 blame steps per brain.

## Key secondaries
- **Did it stop the general "don't bite"?** Safe food taken when offered, MEAN - HAZ and MEAN - SURE; safe and all meals
  per 1,000, MEAN - SURE.
- **Did it keep the avoidance?** Poison per 1,000 and taken when offered, MEAN - SURE.
- Manipulation checks (all three advisers): the hurt-channel weights over training (MEAN vs SURE); the gradient norm
  before clipping and how often the clip bites (masking removes the other weights from the clip's norm, so the hurt
  weights may move more per step than in SURE; Gemini); the planner's reward and value at poison vs safe cells,
  computed offline from the saved brains on the test lands' first maps.
- Smart or rigid (poison taken when offered by energy band, own choices and reflex
  apart, with counts); home survival; learning curves.

## Expected before data (the creator fills in; Claude's guesses)
MEAN passes at delay 14: 40%; at delay 42: 35%. MEAN refuses safe food less than SURE (safe taken when offered
higher): 70%. MEAN keeps at least half of SURE's poison reduction: 50% (the planner may weigh the hurt channel too
weakly to steer away from food it can see). MEAN's hurt weights end more negative than SURE's: 70%.

## Compute
32 new jobs (MEAN x 2 delays x 16 seeds) + 4 SURE reruns; about 3 hours on Google, which stops about
19 Dec 1-2 AM; else Azure and the PCs.

## Questions for the advisers
1. Is "only the hurt-channel reward weights" a fair test of blaming the meaning rather than the move, or should the
   blame go straight into a per-colour value (a learned aversion number per colour) instead?
2. With 36 of 281 weights, could the planner simply not be able to avoid the poison (weights too weak), and how would
   we tell that apart from "no effect"?
3. (answered in round 1: MEAN-RAND dropped)
4. Anything that could still teach a general "don't bite" through this route?
