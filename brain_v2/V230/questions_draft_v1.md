# V2-30: blame the bite (taste aversion for the delay wall), DRAFT v1

**Draft, 17 Dec 2026, after the creator's "yes we will go ahead with that option" (option c after V2-29b).** Not
frozen. Next: the advisers' round 1, then the creator's yes, then freeze (tag `V230-frozen`).

## Why
V2-29b: the HAZ memory knows the poison and its exact delay (found in 1,599 of 1,600 lives; the poison's hurt 0.95,
the safe food's 0.10), yet knowing alone hardly changes the choice (HAZ - MEM poison share -0.017 at delay 14, -0.001
at 42), and feeling the prediction as present hunger made Bob eat more of everything (survival 0.92 -> 0.16).
After the data (exploratory): the poison is a real cost (a net loss of 20 per bite, 11-12% of meal energy; survival by
poison-rate thirds about 1.00 / 0.98 / 0.75). The reading: Bob learns the weight of the hurt channel only from reward,
and the loss arrives D steps after the bite (learning segments of 64 steps, discount 0.97: 0.97^42 = 0.28), so the
credit lands on what Bob does at the moment of sickness, not on the bite. In V2-27 the pain came at the bite, and Bob
learned to use the hurt channel at once.
Animals solve this with taste aversion (the Garcia effect): when nausea comes, the blame goes back to the taste eaten
hours before, specifically, without making all food bad. The memory to do it already exists: HAZ knows which colour at
which gap brings sickness.

## Question
When sickness comes, does sending the blame back to the bite that caused it (chosen by the HAZ memory) make Bob eat
less poison, without eating less of the good foods and without dying more?

## The new rule: BLAME (a written rule; no new free number beyond the ones fixed below)
- Bob keeps each of his bites of the last 200 steps (the HAZ window) as a stored learning moment: the map he saw, his
  body levels, his cell and his action, exactly what an ordinary learning step uses.
- When a sickness of size H arrives, each stored bite i (colour c_i, now k_i steps back) gets a weight from the HAZ
  memory: w_i = max(0, h[c_i, k_i] - h0), the same quantity HAZ's hurt is built from, but at this bite's own gap. The
  weights are scaled down so that they sum to at most 1 (if their sum is above 1, divide by the sum).
- One extra learning step (Bob's ordinary A2C update, same learning rate, same gradient clipping) is taken on the
  stored bites with weight > 0, each with return = -H x w_i (the sickness, blamed on that bite in proportion to the
  memory's certainty). Nothing else changes: the sickness still enters the ordinary reward when it happens; no felt
  cost; the hurt channel and the map are as in HAZ.
- The blame is a learning signal only: it never changes Bob's felt energy, his drive or his inputs (V2-29's lesson).

## Arms (16 seeds; delays 14 and 42; everything else exactly V2-29b's HAZ)
- **HAZ:** V2-29b's HAZ brains and test files, reused (rerun check below).
- **BLAME:** HAZ + the blame rule.
- **BLAME-RAND:** HAZ + the same blame steps with the same weights, but the weights shuffled at random among the
  bites in the window (the same number of extra steps, the same total blame, the wrong bites). Separates "blame the
  right bite" from "extra negative lessons on food".
Adult phase 1M steps from the same childhoods and adult lands as V2-29b; tests on lands 910001-050, 50 lives, learning
off. Reuse check: HAZ seeds 1-2 at both delays rerun on the build must equal V2-29b's brains bit for bit, else HAZ is
rerun in full.

## Primary
**Poison bites per 1,000 living steps, BLAME - HAZ, at each delay** (absolute rate, not the share: V2-29b showed a
share can fall while poison eaten rises), paired by seed, one-sided exact sign-flip (BLAME lower), 95% bootstrap over
seeds (10,000, default_rng(0)), Holm over the two delays.
**YES at a delay** only if the primary passes and all guards hold:
1. safe bites per 1,000: BLAME - HAZ lower 95% end above -20% of HAZ's mean;
2. ordinary meals per 1,000: the same rule;
3. survival: BLAME - HAZ lower 95% end above -0.03;
4. specificity: poison bites per 1,000, BLAME - BLAME-RAND, upper 95% end below 0.

## Secondaries (descriptive)
Survival BLAME - HAZ (does avoiding the poison pay?); BLAME-RAND - HAZ on every measure (does random blame make all
food bad, V2-29's malaise?); the choice given a real chance (poison taken / offered, safe taken / offered); the planner's
weight on the hurt channel over the adult phase (does blame teach Bob to use what he knows?); the learning curve
(V2-29's convergence rule); number and size of blame steps per life; home survival (the V2-27 HURT reference).
**Smart or rigid aversion (the creator's question, 17 Dec: "humans eat what disgusts them to survive; can Bob?"):**
poison taken / offered, split by Bob's energy at the moment of the chance (fed: energy >= 150; hungry: 50-150;
starving: below 50) and by who chose the bite (Bob's brain or the written hunger reflex). Smart aversion: BLAME takes
the poison less than HAZ when fed, and about as often when starving; rigid aversion: less at every energy level. The
tests record, at every chance to eat a new food, the energy and whether the reflex acted.

## Expected before data (the creator fills in; Claude's guesses)
BLAME eats less poison than HAZ: at delay 14 70%, at delay 42 60%. Survival rises with it: 50%. BLAME-RAND eats less of
every food and survives less: 65%. BLAME's aversion is smart (less poison when fed, about the same when
starving): 45%.

## Compute (an open problem)
64 new adult jobs + 64 tests + 4 reruns (V2-29b's scale, about 9 hours on Google's 4 cores). The clouds stop on 18 Dec;
after that, only the two PCs (both busy with V2-24b) or OSPool (applied 16 Dec, waiting). Options for the creator:
freeze and build fast enough to run before the clouds stop, run it on the PCs after V2-24b, or wait for OSPool.

## Questions for the advisers
1. Is the blame rule a fair test of "taste aversion"? Is return = -H x w at the bite the right size, and should the
   blamed steps use the brain's current weights (a replay) as here?
2. Is BLAME-RAND the right control, or also a blame routed by the old MEM memory (does sharper knowing matter)?
3. Absolute poison rate as the primary, with the four guards: anything missing, or too strict?
4. Any way this could "win" for the wrong reason?
5. The energy bands for smart vs rigid aversion (150 / 50): sensible, and should it stay descriptive or become a test?
