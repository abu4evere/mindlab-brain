# V2-30: blame the bite (taste aversion for the delay wall), DRAFT v2

**Draft v2, 17 Dec 2026.** History: v1 (`questions_draft_v1.md`, after the creator's "yes we will go ahead with that
option") -> round 1 (ChatGPT, Gemini, DeepSeek; Grok at its free limit; `roundtable_v230_2026-12-17.md`) -> v2 (the
creator: "ok" to the changes). Not frozen: frozen only on the creator's yes (tag `V230-frozen`); any change after that
goes into `amendment.md` before the data it touches.

## Why
V2-29b: the HAZ memory knows the poison and its exact delay (found in 1,599 of 1,600 lives; the poison's hurt 0.95,
the safe food's 0.10), yet knowing alone hardly changes the choice (HAZ - MEM poison share -0.017 at delay 14, -0.001
at 42), and feeling the prediction as present hunger made Bob eat more of everything (survival 0.92 -> 0.16).
After the data (exploratory): the poison is a real cost (a net loss of 20 per bite, 11-12% of meal energy; survival by
poison-rate thirds about 1.00 / 0.98 / 0.75).
Two reasons Bob does not use what he knows (the second from Gemini, round 1):
1. **Credit:** the hurt channel's weight is learned only from reward, and the loss arrives D steps after the bite
   (learning segments of 64 steps), so the credit lands on what Bob does at the sickness, not on the bite.
2. **Short sight:** even with perfect credit, Bob's discount (0.97) values a poison bite at +30 - 50 x 0.97^14 = -2.6
   at delay 14 but **+30 - 50 x 0.97^42 = +16.1 at delay 42**: at the long delay his own time horizon says "eat it".
Animals solve both with taste aversion (the Garcia effect): when nausea comes, the blame goes back to the taste eaten
hours before, at full strength and specifically, without making all food bad. The memory to do it exists: HAZ knows
which colour at which gap brings sickness. The blame below is undiscounted on purpose, so it addresses both reasons.

## Question
When sickness comes, does sending the blame back to Bob's own bite that caused it (chosen by the HAZ memory) make him
eat less poison, specifically, without eating less good food and without dying more? And does the sharp HAZ memory
matter for it, compared with the old, weaker meal memory?

## The new rule: BLAME (a written rule; no new free number)
At a step t where a sickness arrives:
1. **Candidates:** Bob's bites of the last 200 steps (the HAZ window) **that his brain chose**: the action his brain
   picked was the one taken (the hunger or sleep reflex did not override it). Reflex bites get no blame (round 1:
   blaming an action the brain never chose is false credit). Each candidate was stored at the bite as the learning
   step stores it: the map he saw, his body levels, his cell, his action.
2. **Weights:** each candidate i (colour c_i, now k_i steps back) gets w_i = max(0, h[c_i, k_i] - h0), **computed from
   the HAZ counts before this sickness is added** (no circular blame). If the weights sum to more than 1, they are
   divided by their sum.
3. **Size, in Bob's own units:** s = the reward of the sickness step itself (Bob's ordinary reward, r = 10 x the drop in
   drive + 0.05 x the world's own term), which is negative. No new scale is chosen.
4. **One blame step per sickness, on the actor only:** for each candidate, the policy gradient of its stored action
   under Bob's current weights, with advantage w_i x s (negative: less likely to bite this way again). The critic is not
   touched; no entropy term on this step; the same learning rate (0.01) and gradient-norm clip (1.0) as every step.
5. The ordinary sickness reward still enters the ordinary learning when it happens: **the blame is an extra signal on
   top of it, not a reallocation** (stated plainly, as round 1 asked). It never changes Bob's felt energy, his drive or
   his inputs (V2-29's lesson). Everything else is HAZ.

## Arms (16 seeds; delays 14 and 42; everything else exactly V2-29b's HAZ)
- **HAZ:** V2-29b's HAZ brains and test files, reused if HAZ seeds 1-2 at both delays, rerun on the new build, equal
  V2-29b's brains bit for bit; otherwise HAZ is rerun in full.
- **BLAME:** HAZ + the blame rule.
- **BLAME-RAND:** HAZ + the same blame steps with the same weights shuffled at random among the same candidates (the
  same number of steps, the same total blame, the wrong bites).
- **BLAME-OLD:** HAZ + the blame rule with the weights taken from the old meal memory (V2-28's MEM rule: its own blame
  of each candidate at this sickness, scaled the same way). Separates "sharp timing" from "any blame of recent meals".
Adult phase 1M steps from the same childhoods and adult lands as V2-29b; tests on lands 910001-050, 50 lives, learning
off. Not run (named as a limit): a zero-blame arm (extra steps with no blame; DeepSeek); BLAME-RAND has the same number
of steps.

## Primary
**Poison bites per 1,000 living steps, BLAME - HAZ, at each delay** (absolute, not the share: V2-29b showed a share can
fall while poison eaten rises), paired by seed (16 pairs), one-sided exact sign-flip (BLAME lower), 95% bootstrap over
seeds (10,000, default_rng(0)), Holm over the two delays. Rates over the whole 50-life test (learning is off in tests).
**YES at a delay** only if the primary passes Holm, the reduction is **at least 10% of HAZ's mean** (a pre-registered
smallest meaningful effect), and every guard holds (all bounds one-sided 95%, paired by seed):
1. safe bites per 1,000, BLAME - HAZ: lower bound above -20% of HAZ's mean;
2. ordinary meals per 1,000: the same rule;
3. all meals per 1,000: the same rule (no general under-eating);
4. **selectivity:** poison taken / offered (a real chance to eat it), BLAME - HAZ: upper bound below 0;
5. **specificity:** poison bites per 1,000, BLAME - BLAME-RAND: upper bound below 0;
6. survival, BLAME - HAZ: lower bound above -0.03.
**INCONCLUSIVE** (not NO) if everything passes except guard 6 and the survival point estimate is at or above 0 (the
interval too wide to show no harm). **NOT TESTABLE** at a delay where BLAME takes fewer than 20 blame steps per life on
average (the rule barely acted).

## Secondaries (descriptive; intervals, no tests)
- **Does sharp timing matter?** BLAME - BLAME-OLD on poison per 1,000 and taken / offered.
- BLAME-RAND and BLAME-OLD against HAZ on every measure (does misplaced blame make all food bad, V2-29's malaise?).
- Survival BLAME - HAZ (does avoiding the poison pay?).
- The planner's weight on the hurt channel over the adult phase (does the blame teach Bob to use what he knows, or a
  "don't eat here" habit? Gemini); avoidance of the poison on test lands where its place is new.
- Blame steps per life, their size, how often the clip bites, gradient norms; reflex share of all bites.
- The learning curve (V2-29's convergence rule); home survival.
- **Smart or rigid aversion (the creator's question, 17 Dec: "humans eat what disgusts them to survive; can Bob?").**
  The hunger reflex takes over at energy 80, so the bands are set around it: poison taken / offered by Bob's own
  choice at energy >= 150 (fed), 125-150, 100-125, 80-100 (hungry, still his choice); and, separately, how often the
  reflex makes him eat it below 80. Smart aversion: BLAME takes the poison much less than HAZ when fed, and the gap
  narrows as he nears the reflex line; rigid: the same gap at every level. Every rate is shown with its counts.
  A controlled test on fixed maps (fed / starving with safe food reachable / starving with poison the only way to
  survive; ChatGPT) is left for a later study.

## Expected before data (the creator fills in; Claude's guesses)
BLAME passes at delay 14: 55%; at delay 42: 45%. Survival rises with it: 45%. BLAME beats BLAME-OLD on poison: 60%.
BLAME-RAND eats less of every food and survives less: 65%. BLAME's aversion is smart: 45%.

## Checks before data (the build's pass list, written then)
Blame happens only at sicknesses; reflex bites are never candidates; the weights use the counts before the sickness;
the actor gradient matches a finite-difference check; the critic and felt energy are untouched by a blame step; RAND
keeps the weights and the candidate set and only permutes; OLD reproduces V2-28's MEM blame; HAZ reruns bit-exact.

## Compute
96 new adult jobs + 96 tests + 4 reruns (about 1.4 times V2-29b, which took about 9 hours on Google). The clouds stop
on 18 Dec, so V2-30 runs after that: on the PCs when V2-24b allows, or on OSPool if it is granted. Not rushed.
