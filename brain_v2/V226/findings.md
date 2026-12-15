# V2-26 findings: eyes for others (final, 15 December 2026)

Plan `questions.md` (V226-frozen), amendment A1; frozen analysis `analyse_v226.py` (`findings_numbers.md`,
`analysis.json`); blind recompute `recompute_v226_blind.md` (a fresh subagent, blind to the analysis script): **matches
every number**. 5 arms + COPY-CH6-OFF × 16 seeds, 50 test lives each (about 4,780 relocations per arm); childhoods from
C++ step 5; window W = 60 (the pilot: ALONE finds a moved patch in a median 23 steps, all 1,182 within 300).

## Frozen verdict: NOT SHOWN
Meals at the moved patch **after the demonstrator left**: COPY − ALONE **−1.03** [−1.17, −0.90], COPY − COPY-NAIVE
**−1.27** [−1.47, −1.07] (0+/16− each). COPY eats *less* after the knower leaves.

## What the study does show (secondaries and descriptive; recomputed)
| arm | finds the moved patch (median steps) | meals with the demonstrator present | meals after it left | total |
|---|---|---|---|---|
| ALONE | 24.0 | 1.54 | 11.18 | 12.71 |
| SEE (sense, no teaching) | 23.7 | 1.56 | 11.16 | 12.72 |
| **COPY** | **10.9** | **3.46** | 10.14 | **13.60** |
| COPY-NAIVE | 44.4 | 1.04 | 11.41 | 12.46 |
| EXPOSED | 23.6 | 1.57 | 11.21 | 12.79 |
| COPY-CH6-OFF | 22.7 | 1.45 | 10.87 | 12.31 |

1. **Bob learns to use an informed Bob:** with the knower, COPY finds moved food in less than half the time (10.9 vs
   24.0 steps) and eats more than twice as much during its visit; total meals at the moved patch COPY − ALONE
   **+0.89 [+0.74, +1.04]** (descriptive, not pre-registered).
2. **It depends on the other knowing:** copying a naive Bob makes him slower (44.4 steps). Equal food exposure without a
   Bob (EXPOSED) gives nothing.
3. **Seeing alone does nothing** (SEE ≈ ALONE): the sense needs a way to learn from it (Cradle's C2 lesson again).
4. **The gain is live use of the cue, not a lasting store:** with channel 6 off, COPY's brain finds food like ALONE
   (22.7 steps).
5. **No cost elsewhere:** old-land survival COPY − ALONE −0.001 [−0.011, +0.009].

## Why the primary came out negative (the assistant's reading, not tested)
Food regrows slowly after a meal. COPY eats the moved patch earlier, during the knower's visit, so less is left in the
steps right after. The primary counted only "after", so it penalised early eating; and the pilot had warned of little
headroom (Bob finds moved food fast alone). A design fault of the measure, recorded, not repaired after the fact.

## Lessons for the next design
- Measure all meals (or time to food), not only the meals after the demonstrator leaves.
- Use a world where knowledge is hard to get alone (hidden or distant food), so lasting social knowledge can matter.
- Teaching through "go where the knower is" works; a lasting store of what was learned needs more than the map memory.
