# V2-30b: a surer blame (taste aversion without the overreach) (draft v2, as frozen)

**Frozen 17 Dec 2026 with the creator's "yes"** (draft v2). Tag `V230b-frozen`; any change goes into
`amendment.md` before the data it touches.

History: v1 (`questions_draft_v1.md`, after the creator's "you can draft it") -> round 1
(ChatGPT, Gemini, DeepSeek; `roundtable_v230b_2026-12-17.md`) -> v2.

## Why
V2-30: sending the sickness back to the bite the HAZ memory blames cut poison by 70% (16/16 brains, both delays), and
when the poison was offered Bob took it 4% of the time instead of 24-31%, with no loss of survival and an aversion that
fades as he gets hungry. But he also ate about a quarter less of all food (safe -25%, all meals -28%), so two guards
failed (and a mis-set line made the verdict NOT TESTABLE). The blame step had about 9.5 candidate bites, the poison's
weight near 0.8 and the rest spread over other recent bites, many of them safe or ordinary food; and the gradient clip
bit in 61-67% of blame steps, so each step pushed at full size. The overreach looks like blame spilling onto good food.
**A warning from round 1, already visible in V2-30's data:** safe food *taken when offered* fell 0.36 -> 0.23 and
0.35 -> 0.21, so BLAME made Bob refuse safe food next to him, not only meet less of it: part of the overreach may be a
general "don't bite" learned through shared weights, which SURE may fix only in part. V2-30b tests the one change
anyway (one change at a time, as all three advisers advised) and measures that general part directly.

## Question
If the blame goes only to the bites the memory is sure of, does Bob keep avoiding the poison while eating the good foods
as much as before?

## The change: SURE (one number, fixed in advance)
Exactly V2-30's BLAME rule, except that **a candidate bite is blamed only if its raw weight is at least 0.5**: the sickness rate after
that colour at that gap is at least 0.5 above the base rate (a high excess-hazard line; not a probability that the bite
caused it). Bites under 0.5 get no blame. If the kept weights sum to more than 1 they are divided by their
sum (as V2-30). A consequence to know: after one poison bite and one sickness the memory's weight for that gap is
(1 + h0) / 2 - h0, just under 0.5, so the first poison sickness of a life is never blamed; from the second
(2 / 3 and up) it is. Nothing else changes: own bites only, actor only, s = min(step reward, 0), one step per sickness, the
same learning rate and clip, no felt cost.

## Arms (16 seeds; delays 14 and 42; everything else as V2-30)
- **HAZ** and **BLAME**: V2-30's brains and test files, reused (HAZ re-tested as in V2-30; a bit-exact rerun of
  BLAME seeds 1-2 at both delays on the new build, else BLAME is rerun in full).
- **SURE**: the change above.
- **SURE-RAND**: at each sickness, the weights SURE would keep are given to the same number of bites drawn at random
  without replacement from all that sickness's candidates (the culprit can be drawn by chance); when SURE blames
  nothing, SURE-RAND blames nothing. The same count, weights and timing; the wrong bites.

## Primary
**Poison bites per 1,000 living steps, SURE - HAZ, per delay**, paired by seed, exact one-sided sign-flip, bootstrap
(10,000, default_rng(0)), Holm over the two delays; reduction at least 10% of HAZ's mean.
**YES** only if, in addition (one-sided 95% bounds, paired by seed):
1. safe bites per 1,000, SURE - HAZ: lower bound above -20% of HAZ's mean;
2. ordinary meals per 1,000: the same rule;
3. all meals per 1,000: the same rule;
4. selectivity: poison taken / offered, SURE - HAZ: upper bound below 0;
5. specificity: poison per 1,000, SURE - SURE-RAND: upper bound below 0;
6. survival, SURE - HAZ: lower bound above -0.03.
**INCONCLUSIVE** if only guard 6 fails with a survival mean difference at or above 0.
**NOT TESTABLE** at a delay where SURE's brains, pooled over each brain's whole training, took a blame step at fewer
than 20% of their sicknesses on average, or fewer than 100 blame steps per brain (the blame barely acted; this replaces
V2-30's mis-set line, which counted steps per life although blame comes only with sickness). Reported per seed: total
sicknesses, the share blamed, blame steps, and the share blamed among poison sicknesses after the first of each life.

## Key secondaries: did the threshold fix the overreach, and is a general "don't bite" left?
- SURE - BLAME on safe and all meals per 1,000 (expected up), on poison per 1,000 (expected about the same) and on
  survival; with intervals, no test.
- **Safe food taken when offered** (a full safe cell next to Bob), SURE - HAZ and SURE - BLAME: the direct measure of
  a general "don't bite". If SURE eats more safe food than BLAME but still refuses it more than HAZ, the rest is
  generalisation, not misplaced blame.
- SURE - SURE-RAND on meals: a similar drop in both points to the dose of blame steps, not their target.

## Other secondaries (descriptive)
SURE-RAND - HAZ on every measure (malaise); blamed bites per step and their weights; how often the clip bites and the gradient norms before clipping; the
hurt-channel weights over training; reflex share of bites; learning curves; home survival; **smart or rigid** as V2-30
(poison taken / offered by energy band, own choices and reflex apart, with counts).

## Expected before data (the creator fills in; Claude's guesses)
SURE passes at delay 14: 45%; at delay 42: 40%. SURE eats more safe food than BLAME: 75%. SURE keeps most of BLAME's
poison avoidance (at least 50% of its reduction): 65%. Smart aversion again: 60%.

## Compute
32 new adult jobs per arm-pair (SURE, SURE-RAND x 2 delays x 16 seeds = 64), 64 tests, 4 BLAME reruns, 32 HAZ re-tests.
Google finished V2-30's 132 jobs in about 6 hours and stops about 19 Dec 1-2 AM; if frozen in time it can run there,
else on Azure and the PCs.

## Questions for the advisers
(Round 1's answers are in the round-table file.)
1. Is 0.5 a sensible "sure" line, or should it be relative (only the bite with the largest weight)?
2. Should the blame also be smaller (a lower learning rate for blame steps), or test one change at a time?
3. Is SURE-RAND the right control now that fewer bites are blamed?
4. Is the new NOT TESTABLE rule right?
5. Anything else that could make Bob eat less of everything?
