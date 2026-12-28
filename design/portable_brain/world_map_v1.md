# A map of all the rooms the cards allow (27 Dec 2026)

**Asked by the creator, 27 Dec:** "is it possible to test all combinations", and, when the three cards were in, "you can go azure also". The three cards were written down and committed (17:17) before this map was begun, so the map cannot help the exam and the exam cannot help the map. Rule 6 runs on the PC at the same time; nothing here counts for it.

**What:** every room the cards allow: size 5 to 11, good foods 1 to 4, bad foods 1 to 4, smells short, normal or far = 336 rooms. Times away in whole thousands, 3,000 to 12,000 = 10. Together **3,360 worlds**. (Counting every single step: about 3 million; 6,000 and 6,001 steps are not two worlds.)
**How it gets cheap:** one life goes through all ten times away: home 6,000 steps, exam, then the other place, with the exam at home after 3,000, 4,000 ... 12,000 steps there. An exam leaves nothing in him but one step at which he learns nothing (shown on 27 Dec, `exam_leaves.py`).
**Who:** the Bob of the exam, "soft big long", nothing changed; every life a new Bob, numbers from 20,000 on. As many rounds of 336 as one night allows, whole rounds only; a round = one Bob in every room.
**Where:** Azure (another kind of processor: the lives are not move for move those of the PC, so nothing is compared between the two, Bob by Bob).

**It is a map, not a test: no pass, no fail.** With few Bobs in a room, the ten "hardest" and "easiest" rooms are partly luck; the lines for size, foods, smell and time away rest on hundreds of Bobs and can be trusted.
Not in it: his twin who never leaves (so what he loses by the other place is not split from what he would lose at home), newborns and lying hunger (both done in the exam).

## Guesses (before the first life of the map)
- All rooms together: before 72, after 3,000 steps 66, after 12,000 steps 58.
- Hardest: one good food and big rooms (few bites to learn from), about 40. Easiest: small rooms with 3 or 4 good foods, above 80.
- How far smells carry matters little (less than 10 points between short and far).
- Worlds where the average of his Bobs is 0 or less: under 3%.

What was read: the worm exam's Prior work (`worm_exam_draft_v2.md`) and `PRIOR_WORK.md`; testing one agent over a whole grid of worlds is common practice, nothing new is claimed.

## Notes
- 17:24: the map began on Azure, 4 lives at a time, 8 rounds (2,688 Bobs). Before it, four Bobs of the exam (5056-5059) lived again there: every answer in every exam room the same as on the PC. So the line above about the processor is too careful for this Bob, as far as four Bobs can show it.

## What came out (28 Dec 2026, 07:50)
All 2,688 lives finished (17:24 to 07:49, 14.4 hours on Azure); copied here, every file the same by checksum; Azure switched off (07:52). Counted twice: `world_map.py show 8`, and `more.py`, which reads the files by itself; the means are the same. 100 = always the good food, 0 = guessing; 8 new Bobs in each room.

- **All rooms together:** before he leaves 74.9; back home after 3,000 steps 65.6, after 12,000 steps 61.0. The loss: 9.3 +- 0.9 after 3,000 steps, 13.9 +- 1.0 after 12,000. So most of the loss comes in the first 3,000 steps, and four times the time away adds only a little.
- **No world in which he fails:** of 3,360 worlds none has an average of 0 or less (the lowest is 18), five have 25 or less, all with four of one food and one of the other; in 85% it is 50 or more, both before and after. (Corrected some minutes after the first writing, which said that none was at 25 or less: `show` had rounded five worlds to 0%.) Single Bobs do fail: 0.1% are at 0 or less before, 1.7% after 12,000 steps away.
- **What matters most is how uneven the foods are.** Before / after (mean of all times away):

| good foods | 1 bad | 2 bad | 3 bad | 4 bad |
|---|---|---|---|---|
| 1 | 81 / 66 | 78 / 63 | 71 / 53 | 65 / 47 |
| 2 | 74 / 65 | 84 / 75 | 81 / 71 | 74 / 62 |
| 3 | 65 / 55 | 78 / 69 | 83 / 72 | 78 / 69 |
| 4 | 54 / 46 | 73 / 61 | 79 / 73 | 81 / 70 |

  As many good as bad: easy. Four of one and one of the other: hard, both ways round. A likely reason, not tested: he meets the rare food too seldom to learn it well.
- **Smell:** the farther the smells carry, the worse he does: after 3,000 steps away short 69, normal 67, far 61.
- **Size:** little. Size 5 is the hardest before he leaves (68; all sizes from 7 on 76 to 78).
- **The lists of the ten hardest and ten easiest rooms are partly luck,** as said before: a room's mark by four of its Bobs agrees with its mark by the other four only in part (correlation 0.58 before, 0.62 after).

**The guesses:** all rooms before 72 (came 74.9), after 3,000 steps 66 (65.6), after 12,000 steps 58 (61.0): close. Smell less than 10 points between short and far: right (8 after 3,000 and 7,000 steps, 6 after 12,000). Worlds at 0 or less under 3%: right (none). Hardest = one good food in big rooms: wrong, it is uneven foods with far smells, small rooms among them. Easiest = small rooms with 3 or 4 good foods: wrong, it is even numbers of good and bad.

The table of good against bad foods, the check on luck and the single Bobs were thought of after the map had been read; they are descriptions, not tests. Not in the map, as said above: a twin who never leaves, so the loss is not split into "the other place" and "time".
