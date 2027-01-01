# Food worlds nobody chose (1 January 2027)
**Why.** The new memory (v27, "bank") beats today's Bob in three food worlds, seen on two sets of new Bobs. But those three worlds were known while it was made. Three of four of the council: new food worlds by a rule nobody tuned, everything else frozen before. ChatGPT's other objection was not answered by any arm: several brains have more numbers than one.

**The worlds.** `portable/studies/fair_memory/unseen.py`, `throw(k)`, worlds 0 to 47. The body, the hunger, the meals, the bad meals and the 600 steps of a life are those of the first four-food world. Thrown for each world: side of the room 5 to 9; 2 to 6 kinds of food, 1 or 2 of each lying about; 2 to 5 rules, a rule being any set of good foods (not none, not all, no two alike); the walls look different for each rule or always the same (half and half); which rule comes next (any other, all alike likely); two parts for every rule and two more; a part lasts 1,000 to 3,000 steps in the mean of its world, each part a quarter more or less. The edges of these dice are mine. Every world stays as it falls: none is thrown away or looked at with a living Bob first (only world 900, never counted, for the clock).

**The lives.** One new Bob in each world, 71,000,048 + k. Six arms, 288 lives: **today** (today's Bob), **today_more** (relives three times as much: as much learning as the memory), **big** (new: today_more with a brain twice as wide everywhere, about 34,000 numbers against 9,800), **forgets**, **bank** (the memory as it was first tested), **mended**. Nothing in them is changed.

**Lines.** One world is one case. Each at 99 in 100 over worlds, `count_unseen.py`, locked with this text. Survive and coming back as in the first tests.
- **N1** bank above today: both. **N2** above today_more: both. **N3** above big: both. **N4** above forgets: both.
- **N5** mended not more than 5 points below bank: both (95 in 100, one side).

If N1, N2 and N3 are all yes, a paper may say: the gain is not only in the worlds it was made in. If one is no, the paper says so in its summary. How it is in worlds whose walls tell the rule, and with 2, 3, 4 or 5 rules, is shown beside without a line. A second count, blind, from the raw files: `blind_brief_unseen.md`.

**My guesses:** N1 85, N2 80, N3 65, N4 55, N5 65.

**The council before the run (about 04:42, opinions, not sign-off).** ChatGPT: two kinds of food allow only two rules, cap it (already so in `throw`), same rule order for every arm (so). DeepSeek: all arms in every world with the same Bob number (so). Gemini: show worlds whose walls tell and do not tell apart (so), and short and long parts (added beside), and a brain twice as wide may learn worse: so big against today and against today_more is shown beside, and **if big is not better than today_more, N3 says only that being bigger did not help him, not that the memory beats the best possible big brain.** Grok: no answer, its free limit was reached.
Guesses N1 to N5: ChatGPT 80, 75, 60, 65, 50; Gemini 85, 80, 70, 65, 55; DeepSeek 95, 88, 55, 85, 70.

Signed off by the assistant under the creator's sleep mode, 1 January 2027: chance that the test is valid and answers its question, 80 in 100.

## What came out (1 January 2027, the run ended about 06:00; written 06:01)
288 lives, none missing. Locked count (`count_unseen_out.txt`) and a blind second count (`unseen_blind/`): every mean is the same, every yes and no too.

| mean of 48 worlds | today | today_more | big | forgets | bank | mended |
|---|---|---|---|---|---|---|
| survive | 21.8 | 24.6 | 30.5 | 21.2 | 26.0 | 29.7 |
| coming back | 7.3 | 6.0 | 9.4 | -3.4 | 21.3 | 21.7 |

| bank above | survive | coming back | line |
|---|---|---|---|
| today | +4.2 [-2.8, 12.0] | +14.0 [4.7, 24.1] | **N1 NO** |
| today_more | +1.5 [-5.2, 8.3] | +15.3 [5.6, 25.8] | **N2 NO** |
| big | -4.5 [-13.0, 4.4] | +11.8 [.5, 24.3] | **N3 NO** |
| forgets | +4.9 [-.7, 11.6] | +24.7 [14.7, 35.5] | **N4 NO** |

**N5 YES:** mended against bank: survive +3.6 [1.5, 5.9], coming back +.4 [-3.2, 4.0] (95, one side).

**In plain words.** In worlds nobody chose, the new memory still remembers an old rule better than every single brain, each time clearly. But that does not make him live longer there: better in 24 worlds, worse in 23 than today's Bob. A single brain twice as wide lives at least as well (30.5 against 26.0, not clear) and clearly better than today's Bob (+8.7). So the big gain in living, seen on two sets of Bobs, belongs to the worlds it was made in. The paper has to say this in its summary.

**A look, no line** (`look_unseen.py`): it helps where the rule turns over completely (every good food becomes bad and every bad one good: 12 worlds, survive 38 against 13 for today's Bob and 16 for big) and not where most foods stay as they were (16 worlds: 32 against 34 and 51). The three first worlds are of the turning kind. A cause that fits: a new whole brain has to learn again what has not changed; a single brain keeps it. But 11 of those 12 worlds had only two foods, so number of foods and turning cannot be told apart here. That needs its own test: `turning_rules_v1.md`.

**My guesses:** 85, 80, 65, 55, 65: four of five wrong. All who guessed were wrong on N1 to N4.
