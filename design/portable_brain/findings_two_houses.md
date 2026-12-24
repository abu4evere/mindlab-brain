# Findings: two houses, step 1 (first try, 23 Dec 2026)

Plan: `study_two_houses_frozen.md` (frozen c44bd5b9; runner and analysis 777b024c, both before the first of the 48 Bobs). Results: `portable/studies/two_houses/results_try1.txt`. Blind recompute: `portable/studies/two_houses/blind/`.
**Status:** the answer for today's Bob is final. NEW did not pass rule 1 and has its one second try (seeds 4048-4095, 30,000 steps) still to come.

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

**NEW: not learned, so nothing is read about forgetting.** 96.2% in A, but 70.6% [65.7, 75.2] in B, and his good food there is not clearly above random (+2.2 [-0.0, 4.9]). By the plan: one more try with 48 new Bobs and 30,000 steps in each house. His numbers in A after the trip are in the results file; they may not be used before that.

## Said openly
- **Rooms without a bite.** In house A they rose from 7.8% to 24.1%, close to the limit of 25%. The plan says that after a rise of 10 points "he remembers" may not be said, "the answer is then 'he eats less, unclear'". The analysis, written before the data, uses this only against "he remembers". Read word for word it could be meant for every answer. It does not explain the loss: with only the rooms where he bit in both exams it is -59.5 [-64.3, -54.5]; if every empty room after the trip counted as right and every one before as wrong, still -38.0 [-43.3, -32.5]. (These two checks were not in the plan; the blind recompute made them.)
- **What he does in a house he has never seen** is not read: in 31.8% of those rooms he does not bite. (Among his bites 16.9% are right.)
- **Which part forgot?** With his old predictor, need head and scorer put back he had 85.6% right in A, with his old senses part 44.7%. But in both of these exams more than a quarter of the rooms had no bite (26.1% and 29.8%), so by the plan's rule these shares are not read. I told the creator the 86% as a hint before I had seen this, and corrected it.
- **Two rules in one head?** No sign: 14.6% [12.2, 17.0] of the rooms right in both houses, chance alone 25%. One of 48 Bobs had 75% or more in both houses after the trip.
- NEWBORN is the same Bob for both versions, so one control and not two.

## Only described
When he comes home, 1,161 of his 5,000 saved moments are still from house A, 603 of them in unbroken runs of 8 or more. So a part of the old days is still in his memory although his choices follow house B. In his first ten normal lives at home 43% of his first bites are right (in his very first ten lives as a newborn 81%).
Knowing nothing gives 50%: newborns 49.7%, random moves 49.5%.

## Checks
All 336 runs replay from their moves alone. 8 Bobs drawn by lot (56 runs) lived again: every move and the last weights the same. The blind recompute, made from the raw bites without seeing the analysis or its numbers, gives the same verdicts and the same numbers.

## Guesses against what came
"Learns both in the first try": yes for TODAY, no for NEW. "TODAY forgets" was the likeliest answer for everybody (me 50%, ChatGPT 55%, DeepSeek 50%, Gemini 60%). Nobody guessed how much.

## What may be said
Not new in kind: that a small network overwrites an old rule with a new one is well known, and Walther et al. 2021 saw the old habit come back when the memory was large enough. Here a memory with 1,161 old moments in it was not enough. By the plan the next step is a draft for step 2, the photo.
