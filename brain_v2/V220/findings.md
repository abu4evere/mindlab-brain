# V2-20 findings: does preparing for tomorrow hold up? (13 Dec 2026)

**Plan:** `questions.md` (frozen 12 Dec 2026, tag V220-frozen, the creator's sign-off), round-table
`roundtable_v220_2026-12-12.md`. **Numbers:** `output/analysis.md` (the frozen `analyse_v220.py`, committed before
data). **Machines:** Oracle (54 jobs) and Google (26 jobs), both Linux; 0 failures; 480 files x 50 lives = 24,000 test
lives. **Blind recompute:** `recompute_v220_blind.md`: every primary number matches; findings final.

## The question
V2-17 showed that Bob, with a slow memory of his own hunger that is felt and hurts (ANTIC2R), fills up before a warned
winter and survives it far more often. Does that hold, **untrained**, in worlds he has never met: longer winters
(LONG), three winters (THREE), scarcer food (SPARSE), and (reported separately) a warning half as long (SHORT)? Tests
only, saved brains, no training.

## Answer: yes. It holds in all three new worlds; it does not hold when the warning is much shorter.

**Primary, ANTIC2R (per seed mean over 50 lives, 16 seeds, 95% bootstrap):**
| world | P1 energy at winter onset vs untrained | P2 vs plain learning | P3 alive past the last winter vs untrained | all three |
|---|---|---|---|---|
| LONG (winters 180) | +26.6 [+23.3, +29.5] (16/0) | +16.4 [+14.6, +18.4] (16/0) | +0.159 [+0.134, +0.184] (16/0) | yes |
| THREE (three winters) | +27.9 [+24.9, +30.6] (16/0) | +17.5 [+16.3, +18.9] (16/0) | +0.233 [+0.193, +0.274] (16/0) | yes |
| SPARSE (food regrows 1.5x slower) | +12.6 [+8.2, +16.9] (14/2) | +15.2 [+9.8, +20.4] (15/1) | +0.030 [+0.014, +0.046] (11/1) | yes |
| SHORT (100-step warning; separate) | +10.8 [+8.0, +13.5] (16/0) | +0.0 [-2.7, +2.9] (7/9) | +0.061 [+0.031, +0.092] (12/3) | **no** |

**HOLDS (all three in LONG, THREE and SPARSE): TRUE.** The felt-only memory (ANTIC2) also holds in the three, and fails
all three tests in SHORT.

## Predictions (before data), scored
LONG holds 80% (yes), THREE 75% (yes), SPARSE 60% (yes), **HOLDS overall 40% (yes)**. SHORT: ANTIC2R fills up above
untrained 55% (yes, +10.8); anticipation by the SHORT probes 45% (**no**).

## What else the data show
- **Three winters:** ANTIC2R prepares for every winter, not only the first: onset energy vs untrained +28.9 (winter 1),
  +24.8 (winter 2), +17.6 [+9.4, +26.7] (winter 3, 13 seeds; the frozen script printed "nan" here, see the recompute).
  He reaches 1.81 winters on average vs 1.17 untrained.
- **Better than the written rule in two worlds:** the share of the written "walk to food while warned" rule's gain that
  ANTIC2R closes on onset energy: LONG 1.12, THREE 1.16 (more than the rule), SPARSE 0.76; on survival past the last
  winter: LONG 1.36, THREE 0.92, SPARSE 0.48.
- **Scarce food is the hardest:** in SPARSE everyone survives rarely (ANTIC2R 0.040, untrained 0.010, the rule 0.080);
  the gain is real but small.
- **No chronic overeating:** calm-time energy vs untrained stays within a few units (LONG +3.0, THREE -3.2, SPARSE -3.9,
  SHORT +3.9): Bob fills up when warned, not all the time.
- **The shorter warning breaks it:** with a 100-step warning ANTIC2R ends autumn fuller than untrained (+10.9) but not
  more than with a warning-only world (WO +10.5; AO - WO +0.4 [-2.2, +3.1]), so the extra energy there is not
  anticipation of the warning. The felt hunger h rises in late warning in every world (+0.08 to +0.26, 16/0), but in
  SHORT it rises later and lower (late h about 0.10 vs about 0.22 in LONG): the slow memory needs time to build up.

## What it means for Bob (the assistant's reading)
- The first real "thinking about tomorrow" Bob learned (V2-17) is **not a trick of one world**: it carries over,
  untrained, to longer winters, more winters and scarcer food, and in two of those worlds he does as well as or better
  than a rule we wrote by hand.
- Its limit is **time**: the memory is slow (a time constant of about 100 steps), so a short warning arrives before the
  felt hunger can grow. That is a property of the memory's speed, not of the idea, and it points at the next question
  (a faster or adjustable memory, or a sense of time: option C in `docs/brain_next_options_2026-12-12.md`).

## Limits
Zero-shot transfer of frozen brains (it tests the trained disposition, not the learner's robustness); one family of
perturbations (season length, number, food speed, warning length); 16 seeds; Linux machines (Oracle and Google).
