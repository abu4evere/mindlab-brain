# Look inside: does Bob's own brain come to mark a wall as bad? (plan, 22 Dec 2026)

**Status:** a read-only look, not a frozen study; nothing about Bob changes. This plan, the runner and the analysis are
committed before any run. Asked by the creator: Bob should have no pain sense, he must learn by himself what is bad and
good, and the brain should keep it ("yes go ahead look inside his brain after those tests").

## What is rerun
Exact reruns of finished runs, with a probe between lives that only reads:
- **EYES:** Snake with eyes, seeds 200..215, lives 1-40 (must equal the saved Candidate B runs: steps, apples, death).
- **NO EYES:** SmellSnake, SMELL arm, seeds 700..715, lives 1-60 (must equal the saved smell study).

## The probe (at birth and after lives 1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50, 60)
Bob is shown a made-up walk: a 3-long snake, no apples, hunger 0.30, going straight at a wall from 7 cells away to 1 (4
columns, averaged). His weights are read, never trained; his memory state is a copy. The control is a **treadmill**: the
same number of steps and the same hunger, but the wall stays 7 cells away. Read at each distance:
1. **The act.** One cell from the wall, the planner's own one-step score (predicted hunger relief + 0.97 x the scorer's
   value of what follows) of the better turn minus that of going straight. Above 0 = crashing looks worse than turning.
   Also the predicted hunger change of going straight (true: +0.67), and whether his planner would go straight.
2. **The place.** The scorer's value on the treadmill minus on the walk, 1, 2 and 3 cells from the wall. Above 0 = being
   near the wall itself looks worse, before anything happens.
A good player can turn away at the last moment, so **the act should look bad; the place need not** look much worse.

## Reading (fixed now; per seed, 10,000-draw bootstrap over seeds, `default_rng(0)`, 95%)
- **The act has a learned meaning** if, at the last checkpoint, the turn - straight gap is above 0 and has grown since
  birth (both intervals above 0).
- **The place has a learned meaning** if the drop 1 cell from the wall has grown since birth (interval above 0).
- How fast: the same gaps against the number of wall crashes so far (described).

**Guesses before data:** act, eyes 80%; act, no eyes 35%; place, eyes 55%; place, no eyes 45%.

## Limits
A made-up walk with no apples; one hunger level; curiosity left out of the scores; 16 seeds per body; "looks bad" means a
lower number in his brain, never a claim that he feels it.
