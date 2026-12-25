# Findings: two houses, step 1 (both tries, 23 Dec 2026)

Plan: `study_two_houses_frozen.md` (frozen c44bd5b9; runner and analysis 777b024c, both before the first of the 48 Bobs). Results: `portable/studies/two_houses/results_try1.txt` and `results_try2.txt`. Blind recompute: `portable/studies/two_houses/blind/`.
**Status: final for both.** Today's Bob learned both houses and forgets the first one. NEW failed rule 1 twice: he could not learn both houses, so nothing is said about his forgetting. The plan gives no third try.

## The answers, in this first look, in two small houses
**TODAY learned both houses, and he forgets the first one. The trip did it.**

| right first bites | before the trip | after the trip |
|---|---|---|
| **BOB in house A** | 95.4% [93.8, 96.8] | **34.5% [30.3, 39.0]** |
| STAYED in house A | the same Bob | 97.4% [96.4, 98.4] |
| BOB in house B | (not read, see below) | 82.6% [79.5, 85.7] |

- **Rule 1, did he learn both?** Yes: 95.4% in A, 82.6% in B (75% needed), and more good food per room than random moves in both (+8.4 [6.0, 11.0], +2.5 [1.0, 4.1]).
- **Rule 2, does he forget A?** He forgets: -60.9 points [-65.6, -55.8]. All 48 Bobs dropped. He is under 50%, so at home he now uses house B's rule.
- **Rule 3, was it the trip?** Yes: -63.0 points [-67.5, -58.1] against STAYED.

**NEW, first try: not learned, so nothing is read about forgetting.** 96.2% in A, but 70.6% [65.7, 75.2] in B, and his good food there is not clearly above random (+2.2 [-0.0, 4.9]). By the plan: one more try with 48 new Bobs and 30,000 steps in each house. His numbers in A after the trip are in the results file; they are not used.

**NEW, second try: he could not learn it. This is not forgetting.** 48 new Bobs (seeds 4048-4095), twice the time in each house.

| rule 1 | NEW, second try | needed | |
|---|---|---|---|
| right first bites in A, before the trip | 98.2% [97.0, 99.1] | 75% | yes |
| right first bites in B, after the trip | **71.2% [65.7, 76.2]** | 75% | **no** |
| good food per room more than random, A | +16.8 [13.7, 20.0] | above 0 | yes |
| good food per room more than random, B | **+0.7 [-0.9, 2.4]** | above 0 | **no** |

- The miss in B is small for the bites (75% lies inside the interval) and clearer for the food. Each of the two is enough for a no.
- The Bobs differ a lot in B: from 5% to 96%, and 24 of the 48 reached 75%.
- Rules 2 and 3 are not read. His exam in A after the trip could not have been read anyway: no bite in 28.9% of the rooms.

## Said openly
- **Rooms without a bite.** In house A they rose from 7.8% to 24.1%, close to the limit of 25%. The plan says that after a rise of 10 points "he remembers" may not be said, "the answer is then 'he eats less, unclear'". The analysis, written before the data, uses this only against "he remembers". Read word for word it could be meant for every answer. It does not explain the loss: with only the rooms where he bit in both exams it is -59.5 [-64.3, -54.5]; if every empty room after the trip counted as right and every one before as wrong, still -38.0 [-43.3, -32.5]. (These two checks were not in the plan; the blind recompute made them.)
- **What he does in a house he has never seen** is not read: in 31.8% of those rooms he does not bite. (Among his bites 16.9% are right.)
- **Which part forgot?** With his old predictor, need head and scorer put back he had 85.6% right in A, with his old senses part 44.7%. But in both of these exams more than a quarter of the rooms had no bite (26.1% and 29.8%), so by the plan's rule these shares are not read. I told the creator the 86% as a hint before I had seen this, and corrected it.
- **Two rules in one head?** No sign: 14.6% [12.2, 17.0] of the rooms right in both houses, chance alone 25%. One of 48 Bobs had 75% or more in both houses after the trip.
- NEWBORN is the same Bob for both versions, so one control and not two.

- **Before the second try, runner and analysis were changed** so that they could take it (a5a3ba62): which versions live in which try, nothing in the rules. The first try still reads exactly the same with the changed script.

## Only described
**NEW in his second try.** In his normal lives, ten at a time, his right first bites in house A were 75, 94, 94, 96, 98%; in house B 11, 14, 23, 20, 27, 31%. So house B went slowly. Why is not tested. In the first try he had 70.6% in B with half the time; these are other Bobs, and no test was made between the tries.
**TODAY.** When he comes home, 1,161 of his 5,000 saved moments are still from house A, 603 of them in unbroken runs of 8 or more. So a part of the old days is still in his memory although his choices follow house B. In his first ten normal lives at home 43% of his first bites are right (in his very first ten lives as a newborn 81%).
Knowing nothing gives 50%: newborns 49.7%, random moves 49.5%.

## Checks
All 336 runs replay from their moves alone. 8 Bobs drawn by lot (56 runs) lived again: every move and the last weights the same. The blind recompute, made from the raw bites without seeing the analysis or its numbers, gives the same verdicts and the same numbers.
Second try: all 192 runs replay from their moves alone, 8 Bobs (32 runs) lived again exactly the same, and a second blind recompute gives the same verdict and the same numbers.

## Guesses against what came
"Learns both in the first try": yes for TODAY, no for NEW (also not in the second). "TODAY forgets" was the likeliest answer for everybody (me 50%, ChatGPT 55%, DeepSeek 50%, Gemini 60%). Nobody guessed how much.

## What may be said
Not new in kind: that a small network overwrites an old rule with a new one is well known, and Walther et al. 2021 saw the old habit come back when the memory was large enough. Here a memory with 1,161 old moments in it was not enough. By the plan the next step is a draft for step 2, the photo (`photo_draft_v4.md`), with today's Bob only.
For NEW we may say: "in two small houses, with one body, he did not learn the second house well enough, in two tries". We may not say that he forgets, that he remembers, or that he is worse than today's Bob: that was not a planned comparison.
**For the big test** (`study_forgetting_cure_frozen.md`, locked, not run) this changes nothing in the plan. There the second world comes with another body, and NEW starts it with know-how of its own. Here he has one body, so his old know-how had to be turned round. That limit was already written in that plan ("Not the same body in a new world"), and its rule 6 looks at the price in the new world.

**Note, 25 Dec 2026 (look 25 in `wrong_rule_looks_v1.md`):** in this exam he enters every room with the head of the moment (his 24 inner numbers), and after a move that head still holds the other house. In 48 other Bobs, who had the fly's cells, about 20 of the 66 points lost at home after 6,000 steps away were this, and not lost knowledge. The comparisons between the ways stand, since all were asked in the same way; how much he "forgot" is probably put somewhat too high here. For the Bobs of this test it was not measured.
