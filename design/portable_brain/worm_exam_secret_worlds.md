# Rule 6 of the worm exam: the creator's three secret worlds

**The cards came on 27 Dec 2026, about 17:15**, on paper, as a photo, written by the creator. The exam was locked and Bob frozen at 07:46 the same day (tag `worm-exam-v3-locked`). Looked up before the first life: every file still has its mark, nothing changed since the lock.

| | world 1 | world 2 | world 3 |
|---|---|---|---|
| room | 7 x 7 | 5 x 5 | 11 x 11 |
| good foods | 3 | 3 | 1 |
| bad foods | 3 | 4 | 1 |
| smells carry | normal | short | "strong" |
| steps away from home | 8,500 | 4,000 | 11,500 |

**One word read by me:** the page knows short, normal and far; card 3 says "strong". I read it as **far**: it is the one word left, and in this world a smell that carries far is a stronger smell. Written down before the first life, told to the creator.
Told openly: before the cards the creator asked ChatGPT how many combinations there are; the ranges had been in our talk since 26 Dec.

**The run, once:** `secret.py run 6 5152 "soft big long" 7,3,3,normal,8500 5,3,4,short,4000 11,1,1,far,11500`: 24 new Bobs for each world (5152-5223), their twins who never leave, random moves.
**The rule:** in every world he is clearly better than guessing at home (whole 95% interval above 0), before he leaves and after living elsewhere. All six must hold.

## Guesses (before the first life)
| | before | after | holds |
|---|---|---|---|
| world 1 | 84 | 73 | 98% |
| world 2 | 75 | 66 | 95% |
| world 3 | 45 | 25 | 65% |
All three: about 6 chances in 10. World 3 is the hard one: a big room with one good and one bad food, so he gets few bites to learn from, and it is the longest time away, longer than any practice world (9,000).

## Result (27 Dec, first life 17:17, last 17:34)
**RULE 6: PASS.** All six intervals are above 0. (100 = always the good food first, 0 = guessing; 24 new Bobs in each world.)

| | before he leaves | after living elsewhere | his twin who never left | my guess |
|---|---|---|---|---|
| world 1 | 80 [74, 86] | 77 [71, 83] | 82 [78, 86] | 84 / 73 |
| world 2 | 64 [57, 72] | 58 [47, 68] | 64 [57, 70] | 75 / 66 |
| world 3 | 68 [57, 79] | 68 [56, 79] | 84 [78, 90] | 45 / 25 |

- World 3, which I thought the hardest, was not: my guess for it was wrong by 23 and 43 points. World 2 was harder than I thought.
- **Told, not as good:** each Bob alone (30 of 40 rooms right before and after) 18, 13 and 11 of 24 = 42 of 72 = 58%. The bar of two in three belongs to rule 5 and the worlds by dice, not to these; in these worlds it would have been missed.
- Single Bobs at or under 0 after living elsewhere: 0, 1, 1. In world 3 he loses 16 points against his twin (81% kept), the most of the three.
- In world 3 he bites nothing in a quarter of the exam rooms before he leaves (one good food in 11 x 11).

## Second count and what it found (27 Dec, about 17:37)
A fresh counter who saw no first count worked from the raw files with its own code: **PASS, the same six averages, both kinds of interval.** So rule 6 is **FINAL**, and with rules 1 to 5 (08:47) **the worm exam is passed.** Its worries, and what came of them (`second_count/rule6.py`, `rule6_out.txt`):
1. **World 3: the time away costs him.** Against his twin -15.8 [-28.0, -4.4], clearly. In worlds 1 and 2 the gap points the same way, not clear. So "he still knows home" is shown, "he lost nothing" is not.
2. **The average hides failures.** Three Bobs: 5223 fell from 27 good bites of 40 to 4, 5195 from 27 to 17, 5212 found nothing at all in his last 2,000 steps at home and learned it only elsewhere.
3. **Was something given for these rooms?** The files could not say. Looked at after the count (`newborn_cards.py`): the same 72 Bobs as newborns in the same exam: 1.3 [-2.2, 5.0]. Nothing.
4. **World 2** has 3 good and 4 bad foods, so the exchanged rooms are easier (4 and 3). The harder half alone is also clearly above 0.
5. **Before and after use the same 40 rooms**; that nothing of an exam stays in him was shown in the night (`exam_leaves.py`).
6. **Was he locked before the cards were known?** Lock 07:46 (tag `worm-exam-v3-locked`), cards about 17:15 and committed 17:17, before the first life; both are on GitHub.

## What may be said now (fixed on the exam page before)
"**He can do what a worm does in these four things**": he finds food by smell, he learns which smell is bad, he still knows it after living somewhere else, and one Bob does all of it in one life. In the same breath: he finds 36% fewer apples in Snake than the main Bob, and not every Bob does it alone (78% in the worlds by dice, 58% in the three secret ones). Not "he is a worm", not "he never forgets", not "worm-level AI" without the four things beside it.
