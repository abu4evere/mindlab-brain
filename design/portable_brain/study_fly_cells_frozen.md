# LOCKED: the fly's cells. Can Bob tie a rule to a place, and does he then forget less?

**Locked 24 Dec 2026, 03:58, before any new Bob was born.** The creator gave me full say over the work for this night; I locked it. The cells are the creator's idea of 23 Dec ("look at animals, the fly's brain cells"). Before this: `wrong_rule_looks_v1.md` (nine looks and prior work), `fly_cells_draft_v1.md`, the council (`roundtable_fly_cells_v1_2026-12-24.md`). All numbers in the looks come from old Bobs, so they are hints.

## The question in one line
Behind these walls food X is good, behind those walls food Y. Today's Bob sees which house he is in and which food is in front of him, but he cannot put the two together. **Do 200 small cells with fixed random wiring give him that, and does he then forget his old home less when he moves?**

## FLY
200 cells behind his 24 inner numbers. Each cell listens to 7 of the 24, with weights by dice at birth. They never learn. The 20th strongest is the line; the 19 above it speak, each says how far it is above the line. His predictor and his need head read the 24 numbers and the cells. Nothing else changes: same senses part, scorer, reliving, curiosity. Nothing about foods, walls, houses or moves is written in.

## The world
The two-houses world as it is. No change.

## The test: 96 new Bobs (4192 to 4287), every arm the same 96 numbers, two lives each
**Life A, both houses in turn:** from birth, one life here, one there (each up to 600 steps), opposite rules, 10,000 steps. Exams in both houses (learning off) after 3,000, 6,000 and 10,000.
**Life B, he moves:** 3,000 steps at home, then 3,000 steps in the other house with the other rule. Exams in both houses after 0, 300, 1,000, 2,000 and 3,000 steps there; when grown up also behind other walls with his rule.
An exam: 20 rooms, each also with the foods exchanged, the same for all arms. *Balance* = good minus bad first bites per 100 rooms. *Right in both* = share of rooms where his first bite is good in both houses (in both the room is the same but for walls and rule).

| arm | what | learned numbers |
|---|---|---|
| TODAY | the Bob we have | 9,292 |
| BIG | no cells; the middle layer of predictor and scorer is wider (169 cells, today 32); his senses part is the same | 20,663 |
| ALL SPEAK | 200 random mixtures (tanh), fixed, all speak all the time | 20,692 |
| LEARNED | 139 mixtures (tanh), learned like every other weight | 20,690 |
| FLY | | 20,692 |
| ONE RULE | TODAY, life A only, the same rule in both houses. A mark: what a Bob can reach | 9,292 |
| RANDOM | random moves, in life and exams | |

## What counts
Middle and 95% interval over the 96 Bobs (bootstrap over Bobs, 10,000 draws, seed 0); differences Bob by Bob.
1. **Today's Bob cannot do it.** Life A, right in both after 10,000: the upper end of TODAY below 30 (dice about 25).
2. **Main A. FLY can.** Same number: FLY's whole interval above 25, and FLY minus BIG: whole interval above 0, middle +15 or more.
3. **It is not just any mixing.** Same number: FLY minus ALL SPEAK and FLY minus LEARNED: whole interval above 0, both.
4. **Main B. He forgets less.** Life B, balance at home after 3,000 steps away: FLY minus TODAY whole interval above 0 and middle +15 or more; FLY minus BIG whole interval above 0 and middle +10 or more; FLY minus LEARNED whole interval above 0.
5. **The new house does not pay for it.** Balance there after 3,000: FLY minus TODAY, whole interval above 0.
6. **No price at home.** Balance at home when grown up: FLY minus TODAY, lower end above -8.
7. **The known price, only told:** other walls with his rule, grown up: FLY minus TODAY (cells that tell places apart carry less over).

**2 to 6 all yes: FLY goes into Bob's toolbox** (a switch, off by default). Part of the standard Bob only after a look in our other worlds and the creator's own yes. The locked plan of the big forgetting test is not touched in any case.
If 2 and 4 are yes but 3 is no: "cells that mix help; the fly's way is not special".
Also told: hunger, deaths, all exams, how much each arm loses at home (grown up minus after), rooms without a bite.

## Hints so far (24 old Bobs each)
Right in both, life A: TODAY 21.6 (48 other lives: 16.4), BIG 14.7, ALL SPEAK 28.1, LEARNED 34.1, FLY 43.4, ONE RULE 74. Life B at home after 3,000: -13, -25, 8, 1, 19; there: 27, 49, 41, 37, 59; at home grown up: 81, 80, 71, 80, 77.

## My guesses
1: 95%. 2: 90%. 3: 75% (LEARNED is close). 4: 75%. 5: 95%. 6: 75%. All of 2 to 6: 40%.

## What it cannot tell
- One small world where every thing has its own wire; two houses, two foods.
- FLY still forgets a lot. This is not a cure, and we will not call it one.
- The cells listen to a senses part that goes on learning; how much a cell's meaning drifts is a later look.
- LEARNED was tried with two starts only, the better one is the arm. Somebody could tune it further. FLY was not tuned either (200 cells, 7 wires, a tenth: the first values).
- Whether it helps in other worlds and bodies.

## Prior work
In `wrong_rule_looks_v1.md` and the round table. Closest: Liu et al. 2024 (arXiv 2401.13034; fixed sparse random mixtures under an online world model, forgets less), Kappel & Cheng 2025 (10.3389/fncom.2024.1462110) and Walther et al. 2021 (PMC7851139; an agent learns a rule in one place, unlearns it in another, shows it again on return), Shen et al. (2107.07617; the fly), Rigotti et al. 2013, Barak et al. 2013, Komorowski et al. 2009. Abstracts and search summaries only. **We do not say that sparse random cells are new, or that they are new against forgetting.** We may say what they do in Bob.

## Order
Lock, checks (`portable/studies/wrong_rule/check_cells.py`, and `run_cells.py spare`), the analysis script saved before the first new Bob, run (about an hour and a half on the PC), the first 6 Bobs once more (every number the same), result, a fresh recompute from the raw files by someone who has not seen my results, findings. No arm, limit or number is changed after the lock.
