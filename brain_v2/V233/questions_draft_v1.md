# V2-33: a clean foundation (Bob grown without written meanings), DRAFT v1

**Draft v1, 19 Dec 2026, after the creator's "yes" to step 1 of the order of fixes** (`AUDIT_meanings_2026-12-18.md`).
Not frozen: the advisers' round 1, then the creator's yes, then freeze (tag `V233-frozen`). All other studies are paused.

## Why
The audit found that every Bob so far was given things he never earned: a hand-written parent he copied in childhood
(A2), reflexes that walk him to the cells the world knows are food or shelter (B1, E4), a memory that stores what each
cell *is* (wall, food, shelter) instead of what he *saw* (E5), a staleness map and curiosity reward that treat walls
specially before he has bumped one (E1), and a replay that starts on the true shelter cell (E6). This study removes
them all and asks the plain question: **can a Bob grown this honestly survive?** ChatGPT's warning, kept as a guide:
if survival collapses, that itself measures how much of Bob's skill was ours.

## The clean foundation (the same in every new arm)
- **Memory of what was seen:** Bob's map memory keeps, per cell, only the colour he saw there and when (the colours are
  dealt anew on every land). The map's channels stay his meaning table's own learned predictions per colour (blocked,
  fed, rested, hurt), as now. No part of Bob reads the world's kinds.
- **Staleness and curiosity without the wall exception:** every seen cell grows stale with time, walls included; the
  curiosity level and reward average over all cells.
- **Replay on rest:** the childhood replay (FR) starts when Bob's tiredness falls (his body rests), not when he stands
  on the true shelter cell.
- Everything else as BEST (V2-8; the C++ childhood of step 5): 4M steps, MoveVIN, A2C, bump lessons, Y, FR, the kept
  copy CS, the lands, the seasons, the random streams.

## Arms (16 seeds each; childhood in the C++ engine)
- **OLD:** BEST as grown in step 5 (`fast/S5/output/C/C_CS_{seed}`), reused: the parent, the walking reflexes, the old
  memory (the reference).
- **NOPARENT:** the clean foundation, no parent, the walking reflexes kept (reading the world's kinds, as before), the
  nursery (below).
- **NOREFLEX:** the clean foundation, the parent kept (as before), no walking reflexes, no nursery.
- **CLEAN:** the clean foundation, no parent, no walking reflexes, the nursery. **The main arm.**
- **CLEAN-HARD** (diagnostic): CLEAN without the nursery.

"No walking reflexes": the hunger reflex (walk to the nearest food) and the sleep reflex (walk to the shelter) are
removed. Eating when stepping onto full food stays (physics), and tiredness still falls only at the shelter (physics).
**The nursery** replaces the parent's protection with physical protection, fixed now, before any data: while the parent
would have been present (the first 2.4M of 4M steps), each step's energy cost and tiredness gain are multiplied by
0.5 + 0.5 x (step / 2.4M), so the child starts with half the hunger and tiredness and reaches the normal world exactly
when the parent used to leave. Nothing about food, walls or the shelter is told.

## Tests (each kept copy, 50 lives each, nothing learns)
Fresh-land survival (Bob's fresh lands 910001-050, W3r's and V2-8's primary) and test-land survival (W3's lands
900001-050), each arm tested **with its own body** (OLD and NOPARENT with the walking reflexes and the old memory or
the clean one as grown; NOREFLEX, CLEAN and CLEAN-HARD without walking reflexes), in the C++ adult engine.

## Primary (decision rule, not a hypothesis test)
**CLEAN's fresh-land survival** (mean over 16 seeds, 95% bootstrap interval, 10,000 resamples, generator 0):
- **Viable** if the lower bound is at least 0.80: the clean foundation replaces BEST for every later study.
- **Weaker but used** if the mean is at least 0.50: it replaces BEST, and the gap is reported in every later study.
- **Not viable** if the mean is below 0.50: the general learning is improved (never by adding written rules) before
  step 2.
Reported beside it: CLEAN - OLD (paired by seed), and the split, with intervals: the parent's part (the parent against
the nursery: NOREFLEX - CLEAN) and the reflexes' part (NOPARENT - CLEAN).

## Secondaries
Test-land survival; life length; meals per 1,000 steps; share of steps hungry; deaths by starvation; what Bob learned
(the meaning table's fed / rested / blocked predictions for the food, shelter and wall colours at the end of test
lives); how often he reaches the shelter; CLEAN-HARD vs CLEAN (does the nursery matter?); the kept copy's step; speed.

## Expected before data (the creator fills in; Claude's guesses)
CLEAN viable (lower bound >= 0.80): 30%; at least 0.50: 60%. The walking reflexes matter more than the parent.

## Build and compute
In `fast/life.cpp` (childhood) and `fast/adult.cpp` (tests): the memory of colours, the staleness without the wall
exception, replay on rest, switches for the parent, the walking reflexes and the nursery. Checks before data: with
every switch in the old position, the engine equals step 5's childhood and the adult engine's tests bit for bit; the
memory holds no kind (a test that swaps the world's hidden kinds while keeping every colour and consequence: Bob's
actions and learning must not change, ChatGPT's test); the nursery factor; replay only on rest; determinism. A pilot
(seed 17, not a study seed) reports survival only. 64 new childhoods (about 26 minutes each) + tests on the Azure VM
(started for the run, stopped after).

## Questions for the advisers (round 1)
1. Is this the right first step, and are the arms right (is the 2 x 2 worth its cost)?
2. Is the nursery honest (physics protection, not instruction), and is its schedule fair?
3. Is the decision rule right (0.80 / 0.50), or should the primary be CLEAN - OLD?
4. Is anything still written in the "clean" Bob (the kept copy rule, the seasons, eating on contact, the shelter's
   physics, the meaning table's four consequences, the planner's design)?
5. What could make CLEAN survive for the wrong reason, or fail for a reason that is not about the clean foundation?
