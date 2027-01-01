# The fair test: the new memory (v27) beside today's Bob
Written 31 December 2026, before the first counted Bob. The creator's wish (31 December, 08:05): "we'll take that memory and we'll try it on our experiments, okay, like to 100% confirm that that memory is working better than ours"; 20:45: "you can take over this too". Nothing of v22 to v27 is changed; Bob himself is not changed.

## Why again
v27 was raced against its own older versions, not against today's Bob; its "second count" averaged the numbers the first program had already made; the bites were not kept. And it was built and tried on the same four worlds.

## Who lives (24 new Bobs each, 71,000,000 to 71,000,023, the same number in every arm)
- **today**: today's Bob (one brain, 5,000 moments). **today_more**: the same, but he relives three times as much after every step, so that he learns as much as the memory does.
- **forgets** (after the council): one brain that keeps only its newest 1,000 moments. **copies** (after the council): the simplest way to keep: today's Bob leaves a still copy of himself every 1,000 steps (the last seven stay); when something he feels surprises him and one of them would have expected it clearly better twice running, he goes on from that copy. Its numbers are v27's own (.08, .10, .25), not tuned. A copy takes the wiring, not the old moments, as in v27.
- **no_keep**: the whole machine of v27 (notices, starts fresh scouts) but never keeps a second brain.
- **bank**: v27 with a whole brain for each situation. **shared**: v27 with one shared part and a small part for each (21 to 24 of 100).
- **told**: a brain for each situation and somebody tells him which one it is (not in the worlds where nothing changes). Only he is told.

## Where (about 12,000 steps; four rules: about 20,000)
- **Food that turns** (the worlds of v27): hidden_two, hidden_four, visual_two. What is good becomes bad, and later it comes back.
- **Worlds the memory was not made on:** Snake and Button World, where nothing turns (does it do harm?); and **Snake with turned hands**: left and right are swapped, later swapped back (a change in what his own moves do, not in the food).

## What is written down
Every bite (step, part, good or bad) and every death. All numbers are counted from that, twice, the second time by somebody who has not seen the first script.
- **survive**: of his lives that end after the first part, how many do not end in hunger. **back**: the first 20 bites after a known rule comes back, good minus bad, divided by 20 and times 100; a bite that never came counts as nothing, no Bob and no part is left out. **new**: the same for a rule he never had. **food**: meals in 1,000 steps (Snake, Button World); for turned hands, in the first 500 steps of the four parts in which the hands are known ones (third to sixth).

## Lines (pairs of the same Bob; 99 of 100 intervals unless said)
A. **Better than today's Bob:** bank above today AND above today_more AND above forgets, in survive AND back, in all three food worlds.
B. **Because he keeps:** bank above no_keep in back, in all three.
C. **The small one does it too:** shared above today_more in survive and back in all three, and not more than 5 below bank in survive (95 of 100, one side).
D. **No harm where nothing turns:** food in Snake and in Button World not more than a tenth below today (95 of 100, one side); bank and shared apart.
E. **Also for a change it was not made for:** turned hands, bank above today_more in food after known hands come back.
F. **Is the machine needed?** bank above copies in back in all three food worlds. If not, we say that a far simpler way does as well.
Told beside, no line: deaths in Snake; new; told; how many brains he keeps; time.
One look, no Bob is added or left out. Partly yes is told as partly yes. A yes does not change the main Bob: that is the creator's word.
Guesses (of 100): A 75, B 75, C 55, D bank 65 and shared 50, E 20, F 60.

## The council (31 December, 20:51; ChatGPT, Gemini, DeepSeek; opinions, not sign-off)
Their numbers: A 70, 75 to 85, 80. B 75, 70 to 80, 70. C 50, 50 to 60, 50. D bank 60, 60, 60; shared 50, 50, 45. E 20, 15 to 25, 20. Taken over: a brain that simply forgets faster (Gemini), simple copies of himself to go back to (ChatGPT, DeepSeek), a rule for bites that never came and exact words for E (ChatGPT), line F. Not taken: one bigger brain (Gemini): shared answers it, with little more wiring than today's Bob in all. A yes in A to C and a no in E would mean: a good switch for rules about food, not a memory for everything (Gemini, ChatGPT).

## Checks before the first counted Bob (`check.py`, Bobs 71,900,000 on, never counted)
today is today's Bob and nothing else, 2,500 steps the same; a life of bank written down bite by bite gives the numbers of v27's own run (whole, survive, bites, brains); no_keep ends with one brain; turned hands is Snake with left and right swapped.

## What it cannot say
Small worlds, 2D, one kind of brain. The food worlds are the ones the memory was tuned on, only the Bobs are new.

## What came out (1 January 2027, counted 02:12; 1,104 lives, no life missing)
Of 100 lives that end after the first part, how many do not end in hunger (survive), and the first 20 bites after a known rule comes back (back):

| | today | today_more | forgets | no_keep | copies | **bank** | shared | told |
|---|---|---|---|---|---|---|---|---|
| two hidden rules, survive | 10 | 14 | 19 | 41 | 26 | **61** | 58 | 66 |
| four hidden rules, survive | 10 | 12 | 24 | 28 | 12 | **31** | 32 | 55 |
| two visible rules, survive | 20 | 21 | 26 | 33 | 26 | **53** | 51 | 67 |
| two hidden rules, back | -27 | -33 | -42 | 14 | 23 | **53** | 55 | 72 |
| four hidden rules, back | -7 | -16 | -8 | 9 | 15 | **26** | 29 | 52 |
| two visible rules, back | 5 | 4 | -11 | 13 | 25 | **50** | 44 | 73 |

- **A. NO by the letter, 17 of 18 hold.** Against today (+51, +21, +33 survive; +81, +33, +45 back) and today_more all hold. The one that fails: four hidden rules, survive, against the brain that simply forgets fast: +6.5 [-0.4, +13.9].
- **B. YES**, 3 of 3: bank above no_keep in back, +39 [+33, +46], +17 [+10, +26], +36 [+27, +46].
- **C. NO.** shared is above today_more 6 of 6, but "not more than 5 below bank in survive" is not shown (-2.6, lower end -5.6; +0.9, -3.2; -2.4, -8.3).
- **D. NO, for both** (no harm is not shown; harm is not shown either): food in Snake bank -5.5 of 100 (lower end -16), shared -3.0 (-13); Button World bank -1.4 (-6.8), shared +3.2 (-2.0).
- **E. NO.** Turned hands: -1.9 [-7.0, +3.3].
- **F. YES**, 3 of 3: bank above copies in back, +30 [+20, +40], +11 [+4, +19], +25 [+15, +36].

**The second count** (somebody who saw neither the count nor this page; `blind_recount.py`, `blind_table.txt`): every mean the same, every line the same answer. The raw files have no missing life and no impossible value.

**Beside, without a line:** in Button World the new memory starves more: 41 of 122 lives after the first part (today 4 of 90; today_more 1 of 86; copies 3 of 89; no_keep 28 of 110; shared 23 of 106); per Bob +1.5 [+.4, +3.4]. 25 of the 41 never ate once in that life, and three Bobs starved 13, 8 and 5 lives in a row.

**A mistake in this plan, found after the count:** it calls Button World a world "where nothing turns". That is wrong: the buttons get new jobs at every birth and never the same again. Only Snake stands still. Line D was about food there and stays as it was written; but what Button World asks is "a new rule each life, and none comes back", and there the new memory does worse at staying alive.

**How we read it** (ours; the council, two rounds, about 02:15 to 02:18, all four, opinions: mostly right): the new memory clearly beats today's Bob at the problem it was made for, in all three food worlds. Noticing and starting fresh already does part of that (no_keep), keeping comes on top (B). A far simpler way of keeping does not do as well (F). It is not a better brain for everything: not with turned hands, not shown harmless in Snake, and worse at staying alive where every life is new. So **it does not become the main Bob**, and a paper must say "better than today's Bob in three food worlds; the full line, with the fast forgetter in it, was missed by one of 18".
What the council wants next: ChatGPT and Gemini (after the correction) new worlds it was never tuned on, the machine unchanged; DeepSeek and Grok first why it starves in Button World; all: look at who is in charge in the starved lives.

## Why it starves in Button World: a look (1 January 2027, 02:30; written after the count, a hint, no Bob added)
`look_starve.py` lives the 24 lives of bank in Button World again (24 of 24 the same deaths) and only watches which brain leads and whether that brain may learn.

| lives after the first part | how many | starved | never ate once |
|---|---|---|---|
| the leading brain may not learn in the first 210 steps | 28 | **28** | 24 |
| partly | 6 | 2 | 0 |
| it may learn | 88 | 11 | 1 |

The cause is in the code of v25 and v27: a kept brain may learn only while its weight is .50 or more, but it leads as soon as all kept brains together have .40. In between it **leads, may not learn and gets no curiosity**. The weights move only when he feels something; he repeats a few moves (2 to 4 of 5 buttons), feels nothing, and so nothing changes any more, not even at the next birth. Three Bobs starved 13, 8 and 5 lives in a row that way.
So most of this harm is a fault in the machine, not the price of keeping. Nothing is repaired here: a repair changes the memory and needs the creator's yes, lines written before, and new Bobs, in the food worlds too.
The same look at no_keep, the machine that never keeps a second brain (02:32, 24 of 24 the same deaths): the leading brain may not learn in 17 lives, 17 starved; where it may learn, 10 of 88. So the fault does not come from keeping: it is in the way the machine hands over the lead.

## The same lock in the food worlds: a look (1 January 2027, `look_starve.py`, 24 of 24 lives the same as before in each world)
Steps led by a kept brain that may not learn: hidden_two 1.2 in 100, visual_two 2.2, hidden_four 9.7. Lives in which the leading brain may hardly learn in the first 210 steps: 6, 12 and 69, and all of them starved. Lives in which it may learn nearly all the time: 201 of 515, 271 of 560 and 660 of 1,003 starved. The mend was tested on new Bobs: `mended_memory_v1.md`.
