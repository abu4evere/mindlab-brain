# V2-30 amendments (each written before the data it touches)

## A1: build notes (17 Dec 2026, before any brain data)
The build of the frozen rule (fast/adult.cpp: World::blame_weights, Adult::blame_step / blame_grad; fast/adultcore.py;
v230.py), with what the plan left to the build:
1. **s = min(the sickness step's reward, 0):** if that reward is not negative (a meal in the same step), no blame step
   is taken (counted: `reward_not_negative`).
2. **Candidates include a bite made at the sickness step itself (gap 0):** HAZ's weight there is 0 (HAZ has no gap 0);
   OLD gives it the meal trace's share (LAM^0, as V2-28's MEM rule does).
3. **"Bob's brain chose it"** = the executed move equals the move his brain sampled (a reflex that happens to pick the
   same move counts as Bob's).
4. **"On the actor only":** the policy-gradient path through the shared planner, as every actor step; the value head's
   two numbers (wv, bv) get no gradient; no entropy term. The gradient clip (1.0) applies to each blame step on its own;
   in the check runs it bit in about half of the blame steps (the blame gradient is large).
5. **HAZ reused** (V2-29b's brains), **re-tested on this build** so that its test files carry V2-30's new fields; every
   V2-29b field of a re-test is identical (check 7, and the analysis's reuse check compares all 32).
6. Poison taken / offered = V2-29's measure (a full poison cell next to Bob; taken when he eats it that step).
   The energy band of a chance = energy before that step.
7. Checks before data: `check_v230.py`, 10/10 on the creator's PC (`checks_v230_Isroil.log`), 20,000 steps per check.

## A2: where it runs (17 Dec 2026, before any brain data)
The plan expected V2-30 to wait until after the clouds stop (18 Dec). The build and its checks were done in time, and
Google had 4 free cores, so the runs start on Google now (checks re-run there first). Any job not finished when Google
stops moves to another machine (Azure for Students if granted, or the PCs) and runs from the start there; every brain
and test records its machine. Nothing else changes. Google's own build was made from the same sources; its previous
engine is kept apart for check 6.
