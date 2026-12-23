# Findings: Bob without eyes (smell, heat, joint sense)

**Frozen protocol:** `design/portable_brain/study_smell_snake_frozen.md` (`smell-snake-frozen`).
**Runs:** 128 (SMELL, SMELL-SHAM, NO-SMELL, NO-JOINT; seeds 700..731; 120 lives each) on this PC, 22 Dec 2026, 16:45 to
19:09 EST, stopped at 17:48 for an app update and resumed at 18:12; runs cut off then were started again from zero.
Analysis: the frozen `analyse_smell_snake.py`, checked against the frozen text and on invented data before it ran.
**Blind recompute** (`recompute_smell_blind.md`, code and output beside it): every number and both readings match.

## Answer: INCONCLUSIVE on both questions
| primary (lives 41-120, paired by seed, 95% interval) | difference | seeds up / down | sign-flip p | reading |
|---|---|---|---|---|
| **1. Uses smell:** apples per life, SMELL - SMELL-SHAM | +0.065 [-0.046, +0.178] | 19 / 12 | 0.28 | INCONCLUSIVE |
| **2. Uses the joint sense:** self-collisions per 1,000 steps, SMELL - NO-JOINT | -0.38 [-0.96, +0.18] | 12 / 20 | 0.21 | INCONCLUSIVE |

| arm | apples per life (41-120) | steps per life (all) | deaths, all lives: wall / own body / hunger | steps next to the edge |
|---|---|---|---|---|
| SMELL | 0.90 | 109 | 2,440 / 563 / 837 | 10.0% |
| SMELL-SHAM | 0.83 | 106 | 2,487 / 541 / 812 | 11.5% |
| NO-SMELL | 0.82 | 105 | 2,548 / 493 / 799 | 10.8% |
| NO-JOINT | 1.05 | 94 | 2,708 / 686 / 446 | 8.7% |
| *random moves, same boards (added after the data)* | *0.33* | *21* | *3,759 / 81 / 0* | |

**In plain words**
- **It is not shown that Bob used smell to find food,** and not shown that he did not. If there is a gain, it is small:
  at most about 0.18 apples per life on this interval.
- **It is not shown that the joint sense helps.** Bob without it ate slightly more, +0.15 [-0.11, +0.42]; this contrast
  was not in the plan.
- **He did learn something without eyes.** Every arm eats 2.5 to 3.2 times as many apples as random moves, and
  lives about five times as long (each arm minus random is above 0; post-hoc). NO-SMELL does so too, so this does not
  come from smell. What it does come from was not tested.
- **All four arms improved from the first 20 lives to the last 20,** SMELL from 0.50 to 0.98 apples.

## Secondaries
- **The worm's way.** After the smell fell, Bob turned more often than after it rose: +0.049 [+0.040, +0.059] in SMELL,
  32 of 32 seeds. **But the sham does the same** (+0.054 [+0.041, +0.067]), where the smell comes from ghosts. So it is
  not evidence of finding food by smell. Turning also changes with the smell's geometry, and the plan set no reading
  rule for it.
- SMELL - NO-SMELL: +0.080 [-0.046, +0.207]. SMELL-SHAM - NO-SMELL: +0.015 [-0.090, +0.124].
- **Nobody lived the full 600 steps** in any arm (longest 538). Two thirds of the deaths are the wall.
- Self-collisions by body length can only be approximated: the log keeps the length at the end of a life, not at each
  step (named by the blind recompute). They rise with length in every arm.

## Limits (beyond those frozen in the plan)
- NO-JOINT differs a lot between seeds (0.06 to 3.03 apples), which is why primary 2 is wide. Because its bodies grow
  longer, primary 2 also mixes the joint sense with body length.
- The random row was measured after the data with `SnakeWorld`'s own boards (life seeds `s * 100 + k`), one stream per
  seed. No random arm was in the plan. Later studies should have one.
- For scale only (other seeds and lives): with eyes, the same brain ate 7.83 apples per life in Snake.

## Reading (after the data; not tested)
One smell number says how strong the smell is, not where it comes from. To use it, Bob must compare smells over time
and link the change to his last turn. The heat of the wall is the same kind of number. 120 short lives give about 13,000
steps, and the SMELL curve was still rising slowly at the end. So "too little practice" and "this brain cannot do it" are both open.
