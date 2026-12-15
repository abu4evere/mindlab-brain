# V2-27 findings: poison and traps — Bob learns what hurts (final, 15 December 2026)

Plan `questions.md` (V227-frozen; the creator's idea), amendment A1; frozen analysis `analyse_v227.py`
(`findings_numbers.md`, `analysis.json`); blind recompute `recompute_v227_blind.md` (a fresh subagent, blind to the
analysis script): **matches every number**. 4 arms × 16 seeds × 50 test lives on fresh lands; pilot H_p = 20, H_t = 10;
childhoods from C++ step 5; runs on Oracle and Google.

## Answer: YES — the hurt sense helps Bob avoid harm (both primaries pass)
| HURT − TODAY | mean [95%] | seeds |
|---|---|---|
| poison bites per 1,000 living steps | **−10.63 [−11.73, −9.52]** | 16 of 16 fewer |
| trap steps per 1,000 living steps | **−21.10 [−21.83, −20.33]** | 16 of 16 fewer |

## The whole picture (means over 16 seeds)
| arm | bites /1000 | trap steps /1000 | meals /1000 | survival | avoided after the 1st bite | reflex share of bites | home survival |
|---|---|---|---|---|---|---|---|
| TODAY (harm only as lost energy) | 17.00 | 25.40 | 46.73 | 0.294 | 0.612 | 0.143 | 0.976 |
| **HURT** (learned "hurts" on the map) | **6.37** | **4.30** | 42.26 | **0.868** | **0.932** | 0.091 | 0.990 |
| ADAPT (+ the instinct respects it) | 3.92 | 3.42 | 42.29 | **0.975** | 0.930 | 0.007 | 0.991 |
| NOHARM (never met harm in training) | 17.62 | 25.32 | 47.95 | 0.173 | 0.607 | 0.152 | 0.985 |

1. **One painful lesson is enough:** after the first poison bite of a life, HURT avoids the poison in 93% of later
   encounters (TODAY 61%), although his body's food sense still marks it as food.
2. **Survival triples:** 0.29 → 0.87 (HURT) → 0.98 (ADAPT). Traps fall six-fold (25.4 → 4.3 per 1,000).
3. **Knowledge over instinct:** when the hunger reflex also respects what was learned (ADAPT), bites fall further (−2.46
   [−3.30, −1.69]) and almost none come from the reflex (0.7%); traps −0.88 [−1.64, −0.19].
4. **The sense, not the training, makes the difference:** TODAY trained in the same harm world as HURT yet bites and steps
   on traps as often as NOHARM, which never met harm in training. Learning the cost only as lost energy (the reward) did
   not teach avoidance in 1M steps; giving harm its own place on the map did.
5. **Nothing lost:** home survival HURT − TODAY +0.014 [+0.001, +0.028]. Real meals per 1,000 are a little lower with
   the hurt sense (42 vs 47): Bob is more careful.

## Limits (named in the plan)
The hurt consequence and its channel come together (not separated); the poison has its own colour (discrimination, not
caution under ambiguity); Bob alone; one world.

## What it means
The creator's 7 November principle — "The important ability isn't never making mistakes. It's learning from them." —
shown directly: Bob meets an unknown danger, is hurt once, and avoids it from then on while still eating. Next: V2-28,
two real Bobs who both eat: can one Bob's painful lesson pass to another?
