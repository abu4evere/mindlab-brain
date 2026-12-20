# V2-35: Paper 1's winter studies on the clean Bob, DRAFT v1

**Draft v1, 19 Dec 2026.** Not frozen. The creator: Paper 1 is written fresh from runs on the clean Bob only, within
about a month (by ~19 Jan 2027); "remove that part season part from brain ... that should be something that belongs to
world"; the autumn proposal (food regrows slower in autumn, seen by the eye) "thats fine". For the council, then the
creator's sign-off. Reference: the old studies V2-15 (the tomorrow test), V2-17 (the felt forecast), V2-20 (transfer),
V2-21 (reading the brain), V2-23 (trace time constants), V2-24 (standard agents), as summarised in
`papers/paper1_winter/draft_methods.md`.

## The question (Paper 1's question, asked again honestly)
Can a small learning agent prepare for a winter it has never been told about, when the only sign of winter is in the
world itself? And is a longer horizon enough, or does it need a felt forecast of its own hunger (V2-17's mechanism)?

## What changes from the old studies (and only this)
1. **The agent is the clean Bob** (V2-34's CLEAN kept copies, 16 seeds): the 1D eye (32 receptors, fog 5), a memory of
   only what he sensed (colours, "light passed"), no wall gifts, **no walking reflexes, no parent**; replay on rest.
2. **No season sense anywhere.** The brain's fourth level and its filter W_a are removed (the levels are hunger,
   tiredness, curiosity), and the forecast's inputs lose the season sense.
3. **Autumn is in the world:** during the 200 steps before each winter, **food regrows twice as slowly** (R = 400
   instead of 200). Bob can only notice this through what he sees and eats: fewer full food cells, longer waits. The
   factor 2 is fixed here, before any pilot (not tuned).
4. **The forecast's inputs** (V2-17's linear TD predictor of his own future hunger) become: the body levels (hunger,
   tiredness, curiosity, stored energy e) **plus a summary of his own map**: the mean over his remembered cells of each
   of his map channels (predicted blocked, unseen, predicted fed, predicted rested, staleness), each with its trace (time
   constant 100). Nothing about food is singled out: the forecast gets every channel and learns which ones predict
   hunger. (Open question for the council: is a map summary honest, or a gift?)
5. **The sham world U:** the same winters, and two "slow autumns" (regrowth twice as slow for 200 steps) at random times
   that never come within 300 steps before a winter: slow regrowth carries no information about winter.
6. **Winter length L** is fixed again by V2-15's pilot rule, frozen in advance, on separate pilot lands, with the clean
   Bob's body: the smallest L in {150, 165, 180, 195, 210} at which O-FILL (a script that sees the true world: walk to
   food when E < 150, and in autumn whenever E < 175) survives both winters in >= 0.90 of lives while O-FED (E < 150
   only) and the untrained clean Bob survive in <= 0.50. If no L qualifies, the study stops and is redrafted (the world
   is not made easier).

## Arms (16 seeds each; adult learning 1M steps from CLEAN's kept copies, in W, each with a twin in U)
- **FROZEN:** CLEAN, no adult learning.
- **FREE:** adult learning, discount 0.97 (V2-15).
- **LONG:** adult learning, discount 0.995 (V2-15).
- **FELT:** adult learning with the felt forecast, felt in the brain's levels and in the drive (V2-17's ANTIC2R; V2-23's
  ONE time constant 100).
- (V2-15's RULE arm, "walk to food while warned", is dropped: there is no warning signal to write a rule on; O-FILL is
  the informed reference.)
Each in W and U (FROZEN once). Secondary: FELT with traces 25/100/400 (MULTI), as V2-23.

## Tests (50 lives per brain per world, on lands never used in training; learning off)
W and U (996001-050 / 995001-050), probes AO (slow autumns, no winters) and WO (winters, no slow autumns) on W's lands;
the transfer worlds of V2-20 (longer winters, three winters, scarcer food, a 100-step slow autumn).

## Primary (one, as Paper 1's headline)
**FELT - FREE in W: energy at winter onset** and **survival past the last winter** (co-primary, Holm), paired by seed,
bootstrap over brains (10,000, generator 0); counted as "preparation" only if the **season signature** holds: the
FELT - FREE difference in W exceeds the same difference in U (lower bound > 0). Beside it: LONG - FREE (is a longer
horizon enough?), FELT - LONG, FROZEN, O-FILL and O-FED as references.

## Secondaries
The mind reader (V2-21) on FELT: on autumn steps, the forecast's share of the food-ward pull and the effect of unplugging
it against a size-matched random change; the probes; transfer worlds; how fast the forecast learns; which map channels
the forecast's weights use.

## Standard agents (V2-24 again, clean inputs, a separate frozen study V2-35b)
A2C-GRU (16 seeds, discounts 0.97 / 0.995) and PPO-LSTM (8 seeds) given exactly the clean Bob's inputs (his map
channels plus his own cell, three levels), no reflexes; home phase to 0.9 or 10M steps, then W and U; and the library
agent (RecurrentPPO, defaults) if it fits in time.

## Build (after the freeze)
In `fast/life.cpp`'s adult loop (`run()`): the clean switches (cmem, no reflexes) as in V2-34; the season level and the
forecast's season input removed; the map-summary inputs to the forecast; the autumn regrowth factor in the world.
Checks before data: with every switch off, the engine equals the old V2-17 path bit for bit; no part of Bob reads the
season clock (a check that replaces the clock with noise: Bob unchanged); regrowth doubles exactly in autumn; the
forecast's inputs contain no world truth (the swap check of V2-34). A pilot (L) as above.

## Expected before data (the creator fills in; Claude's guesses)
FELT prepares (W > U): 45%. LONG alone prepares: 15%. No L qualifies (the clean Bob cannot reach food well enough to
fill up): 20%.

## Compute
4 arms x 2 worlds x 16 seeds x 1M steps (+ tests) on the creator's PC, the Uzbekistan PC and Azure (started for the run,
stopped after): about 1-2 days.
