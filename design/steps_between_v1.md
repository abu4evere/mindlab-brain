# The steps in between (1 January 2027)
**Why.** With four foods (`turning_rules_v1.md`) we know three points: nothing of the rule turns over, half, or all of it. One wider brain is best at none and half, separate brains at all. A reader of the paper will ask what happens between, and whether the change comes slowly or at once. Here are five points.

**The world.** As in `turning_rules_v1.md`, but eight foods, one of each, in a room of side 10 (the first room has four foods on 49 cells, this one eight on 100: about as many plants for each cell). Four of the eight are good. Two rules in turn, six parts of 1,500 to 2,500 steps: 1 2 1 2 1 2. Nothing tells which rule holds. Rule 1: foods 0 1 2 3. Rule 2 turns over

| level | good foods of rule 2 | of the eight foods, how many change |
|---|---|---|
| none | 0 1 2 3 | 0 |
| a quarter | 0 1 2 4 | 2 |
| half | 0 1 4 5 | 4 |
| three quarters | 0 4 5 6 | 6 |
| all | 4 5 6 7 | 8 |

Tried first with three Bobs who are never counted (71,900,030 to 032), only today's Bob and only where nothing changes: he lives 75, 63 and 95 in a hundred steps of the last parts here, and 56, 63 and 95 in the small room. So the room is about as hard.

**The lives.** 24 new Bobs, 71,000,216 to 239. Every level is a life of its own from the same newborn, with the same dice; until the first change the five are one life (checked with 71,900,033). Arms: **today**; **wide** (every layer twice as wide, the same amount of reliving: what the paper calls Wide); **bank** (the memory as first tested); **told** (a brain for each rule, and he is told which one holds). 480 lives.

**Lines** (survive, 24 Bobs, 99 in 100, the same bootstrap as before; `count_steps.py`, locked with this text). The gap is bank minus wide.
- **S1, the main one:** the gap grows with the turning: the slope of the gap over the five levels (0, .25, .5, .75, 1), worked out for every Bob, is above 0.
- **S2:** at all, bank above wide.
- **S3:** at a quarter, wide above bank.

S1 and S2 and S3 yes: the three points of the first test were not chance, and they hold with other foods and another room. S1 no: then it was the four-food room, and the paper must say so. Beside, without a line: how many bites of each kind (always good; good under one rule, eaten in its time or in the wrong time; always bad); where the gap crosses zero; whether the last step is bigger than the others (all minus three quarters against the mean of the other steps); how often bank kept a second brain at each level; told; coming back.

**What it does not say.** Where part of the rule stays, a Bob can live from the foods that never change. So the levels differ in how much safe food is left and not only in what has to be kept in the head. That belongs to the question (a single brain keeps the safe foods at once, separate brains have to learn them anew), but a slope must not be called pure forgetting. The bites of each kind are shown for this.

**Guesses** S1, S2, S3: mine 75, 75, 55; ChatGPT 85, 80, 75; Gemini 80, 75, 70; DeepSeek 70, 60, 55; Grok no answer (its free limit).

**The council before the run (17:19, opinions, not sign-off).** All three: living from the foods that never change is not a flaw of the question but forbids to call it memory alone; write down the bites for each kind of food (done: the room notes which food was eaten). Gemini: look at the last step against the others (it was in the plan). ChatGPT: mix which food is which for each Bob; not done, because every food is one input of its own and the first numbers of every Bob's brain are thrown anew, so no food is special. DeepSeek: a level without change but with as little safe food; not done, it would be another question (fewer good foods). A yes to S1 speaks of a trend, not of a step by step growth.

Signed off by the assistant under the creator's word on the paper (1 January 2027, about 16:55: "we should continue like that"): chance that it is valid and answers its question, 80 in 100.

## What came out (1 January 2027, 20:15; 480 lives)
**S1 yes, S2 yes, S3 yes.** Counted twice: `count_steps.py` (`count_steps_out.txt`) and a blind count from the raw files by a fresh session with a script of its own (`steps_blind/`). Every mean is the same, every interval within .3, every yes and no the same.

| survive | none | a quarter | half | three quarters | all |
|---|---|---|---|---|---|
| today | 60 | 44 | 27 | 15 | 7 |
| wide | 80 | 68 | 45 | 20 | 6 |
| bank | 53 | 32 | 18 | 22 | 21 |
| told | 46 | 41 | 46 | 40 | 41 |
| bank minus wide, 99 in 100 | −28 [−39, −16] | −37 [−47, −25] | −27 [−34, −20] | +2 [−6, +10] | +15 [+9, +21] |

- S1: the slope of the gap is +49 [+39, +59]; above 0 in all 24 Bobs.
- The gap crosses zero between half and three quarters. The last step is not bigger than the others (+3 [−8, +13]): no sign of a jump, but this test could only have seen a large one.

**Seen beside, without a line.**
- **Told lives about the same at every level (40 to 46), while one network falls from 80 to 6.** So here the price of keeping apart looks constant, and the price of sharing grows with how much is contradicted. Told crosses wide at about half, the bank later. In the four-food room told did fall (74, 66, 55), so "constant" is said of this room only.
- The bank is worst at half (18, told 46). It lives below told everywhere but where nothing changes. What it loses against told is the price of noticing for itself. At half it had a second brain in 17 of 24 Bobs, at three quarters in 23, at all in 24.
- The second counter's odd find: the twelve longest stretches without a bite are all in the bank; the longest 1,530 steps, one Bob starving life after life. It is the old trouble of this memory (`mended_memory_v1.md`), and it is counted as it is.

**What it says.** The crossing of the four-food room was not chance: it is there with other foods, another room, other Bobs and five steps. It stays one kind of agent; the next test (`plain_learner_v1.md`) asks another.
