# CX3 draft: today's Bob in Crafter, frozen and learning (DRAFT, not frozen)

**Status:** draft, 5 Dec 2026, for the council and the creator. The creator (5 Dec): "Yes we should do this and compare
current Bob brain with the last time result." Roadmap: Mind Lab -> Crafter -> Craftax -> ACL.

## Why
- The last outside exam (CX2 / CX2-C, 25-26 Nov) used MBb, a frozen brain, with meanings learned in each life by
  tables in its eyes: Crafter score 1.51% / 1.50% (random-move control 1.48% / 1.47%; CX1's told meanings 0.56-0.60%).
- Since then: **BEST** (V2-8) is the main Bob (W3r's recipe in a world of changing colours, with MBb's planner and its
  learned "can I enter" filter; keeps detours and learned meanings, 16/16 seeds), and **V2-9** showed that steady adult
  learning works in a new world without losing old skills (hungry world: survival 0.25 -> 0.70, no home loss).
- Two questions: (1) is today's Bob better in Crafter than last time's, with everything else the same; (2) does Bob get
  better at Crafter by **living in it and learning** (GPT's principle the creator adopted: every new world should make
  Bob learn more, not make us program more), and does he still keep his Mind Lab skills afterwards?

## What stays exactly as CX2 (its frozen code: `cx2.py`, `bridge.py`)
Crafter 1.8.3, the CX2 body and hand (move / face and "do" on food-like cells / bump-and-poke / stay = sleep), the eyes
(per-life tables: blocked, fed-food, fed-drink, reset at every birth), the 5-channel map and the 3 levels (hunger,
tiredness, curiosity) from `bridge.levels`. Crafter's score (geometric mean of the 22 achievement rates over lives),
CX1/CX2's bootstrap over lives (2,000 resamples, seed 0). Lives are not paired across arms (Crafter is not repeatable
within a process; CX2 amendment 2).

## Arms (new Crafter seeds 200001+, so nothing overlaps CX2 / CX2-C)
| arm | the brain | learning | budget |
|---|---|---|---|
| **MBB** | CX2's MBb, kept copies seeds 1-8, rotating by life (life i uses seed (i mod 8) + 1) | none (CX2's LEARN arm) | 1M steps |
| **BEST** | V2-8's BEST, kept copies seeds 1-8, rotating the same way | none | 1M steps |
| **RANDOM-5P** | random moves, the same tables and hand (CX2's control) | none | 1M steps |
| **ADAPT** | BEST seed s (s = 1-8), one brain per run, living Crafter lives one after another | V2-9's FREE rule: BEST's own actor-critic, 64-step segments, the drive reward (10 x the drop in hunger^2 + tiredness^2 from `bridge.levels`, a death penalty, the small curiosity term), credited to the brain's own move choice (the hand may turn it into face / "do") | 250k steps per seed (2M total) |
MBb has 8 kept copies (W3p), so both brains use seeds 1-8. (CX2 itself used MBb seed 1 only; its numbers are cited.)

## Measures (proposed)
- **Primary (today's Bob vs last time's, both frozen): Crafter score BEST − MBB**, bootstrap over lives; a gain if the
  lower end is above 0.
- **Learning in Crafter (key secondary):** ADAPT's score in its last 50k steps (pooled over the 8 seeds) − BEST's score
  over the same seeds (frozen), and ADAPT's first 50k vs last 50k (the learning curve, every 25k).
- **Does he keep his Mind Lab skills?** ADAPT's final brains tested back in Mind Lab: V2-7's R2 (detours, planner) and
  BARE (fresh-land survival, reflexes on and off) against BEST's own (V2-8's), seeds 1-8, paired; no-loss margins as
  V2-9 (survival −0.03; R2 and A5s −0.05).
- Secondaries: achievement rates (drink, eat cow, wood, wake up, zombies), life length, cells visited, per arm; BEST −
  RANDOM-5P; the reachable-achievement table as CX2.

## Expected (the assistant, before data)
BEST > MBB: about 45% (BEST was raised with learned meanings, closer to how CX2's eyes work; but Crafter's score rewards
touching, which neither brain chooses). ADAPT improves on frozen BEST: about 55%. ADAPT keeps its Mind Lab skills:
about 50% (Crafter is very different from home: here old habits may be overwritten, V2-10's question).

## Limits (named now)
The hand and body are CX2's (no crafting verbs), so the score stays near the random agent's (~1.5%); the question is the
difference between brains and the change from learning, not a high score. ADAPT's reward is Bob's own drive, not
Crafter's achievements (we do not teach the score).

## Cost
3 arms x 1M + 8 x 250k = 5M Crafter steps; on Oracle and Google (and the second PC for work we can lose); about a day.
Every result downloaded before the cloud credits end (about 15 Dec).

## Questions for the council
1. Is rotating the 8 kept copies a fair "brain" comparison, and is BEST − MBB the right primary?
2. Is ADAPT's reward and credit (the brain's move choice, even when the hand turns it into "do") sound?
3. Is 250k steps per ADAPT seed enough to see learning, and is the Mind Lab retention test the right check?
