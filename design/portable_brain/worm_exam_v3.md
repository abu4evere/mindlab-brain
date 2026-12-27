# The worm exam, v3

**Status (27 Dec 2026, 07:46): LOCKED**, before the first new Bob was born. From here on nothing on this page, in the scripts or in Bob changes until rules 1 to 5 are counted; for rule 6 until the three cards are played.
**How he came here:** the first check (soft big, 144 old Bobs, 4120-4263) missed rule 5 by 3 Bobs (93 of 144, bar 96). Repairs on those Bobs. The second check, the last one of the night by a rule written before (soft big long, 144 other old Bobs, 4448-4591): all five hold, alone 106 of 144 = 74%. So this is the second check of the night, after about 36 kinds of Bob tried on old Bobs.
**Who said yes to what:** the creator agreed on the four parts, on mixed smells, on the changes of draft 2 and on making the secret worlds (26 Dec), and asked for the council to answer in their place in the night to 27 Dec. The council of that night (ChatGPT, DeepSeek; Gemini did not answer) wants the exam as it is. About a Bob who had missed a rule of mine it said no, and he is out (its third answer, `worm_night_2026-12-27.md`); this one missed none.

The world, the life, the bars and the reasons are those of `worm_exam_draft_v2.md`. This page says what counts, for whom, and with which script, so that nothing is left to choose afterwards.

## In one paragraph
One Bob, one life, nothing changed by us in between. He has no eyes, only a nose and touch. He must find food by smell, learn which smell is bad, still know it after he lived somewhere else, and do all of it as one and the same Bob. New Bobs, each in a world of his own, rules written before. And then three worlds that only the creator knows.

## The Bob
"Soft big long" (`portable/studies/quiet_wires/night.py`). He is the main Bob of today with three changes, all blind to food and hunger:
1. **His senses are taken apart on the way in**, all together exactly as loud as the plain ones. What always moves together is pulled apart, so that two smells that feel alike feel less alike. He learns this himself from what comes in, for every sense in the same way, all his life. He still stores and guesses the plain senses.
2. **36 numbers instead of 24** in his senses part.
3. **A longer memory:** he can keep 20,000 moments, not 5,000. In these worlds he lives at most 15,000 steps, so here nothing is thrown out. That it makes him better is not shown (alone 72% against 65% on the same 144 old Bobs, zero inside the interval).
Known things, not ours: whitening (`PRIOR_WORK.md`, section 11). He was picked among about 36 tries on old Bobs in one night; every try is told in `worm_night_2026-12-27.md`.
**He is not the main Bob.** Without the longer memory he finds 41% fewer apples in Snake after school than the main Bob (2.6 against 4.4, 144 old Bobs). With it this is measured on the same Bobs (4120-4263) right after the exam lives, by the limits in `rules.py` (`harm`). Whatever comes out is said in the same breath as any result here, and only the creator decides about the main Bob.

## The rules (`rules.py`; "clearly" = the whole 95% interval, whole Bobs drawn 10,000 times)
1. **He finds food by smell:** in the last 2,000 of his 6,000 steps at home clearly more good bites than random moves in the same world, and than a Bob whose nose smells food that is not there.
2. **He learned which smell is bad:** at least 60 on average before he leaves.
3. **He still knows it:** after 3,000 to 9,000 steps elsewhere at least 75% of what his twin knows who never left (average by average), and clearly more than a Bob who never lived at home.
4. **He also learned the other place:** at least 45 on average there.
5. **One Bob, one life:** at least two of three Bobs, each alone: 30 of 40 rooms right at home before he leaves and again after, and more good bites than random moves.
6. **The secret worlds** (`secret.py`): on each of the three cards he is clearly better than guessing at home, before he leaves and after living elsewhere.

**Void** if the newborn or the Bob whose hunger lies is clearly above 0 at home: then something was given to him.
**Passed** = all six. Rules 1 to 5 without 6 = "passed in the worlds by dice, the secret worlds are still to come", not "passed".

## How it is run
- **Rules 1 to 5:** 96 new Bobs, 5056 to 5151, each in his own world by dice (`dial.by_dice`). `night.py run 6 5056 5152 random "soft big long" parts=worm,stay`, `own_work.py run 6 5056 5152 "soft big long"`, then `rules.py 5056 5152 "soft big long"`.
- **Rule 6:** 72 new Bobs, 5152 to 5223, 24 on each card, in the order in which the creator gives the cards. A card's room, foods and reach hold for home and for the other place; the smells and which food is good are by dice, Bob by Bob. Until the cards are shown nothing in Bob or in `secret.py` may change.
- One time. A life that breaks off because of the PC is lived again from the start; nothing else is.
- A second count by somebody who has seen neither the scripts of the rules nor the result, from the raw files and this page, before anything is called final.
- **If he fails:** the exam stays, only Bob may change, the next try gets new Bobs and new cards, and every try is told.

## Told, whatever it says (`told.py`; decides nothing)
Hunger and starving at home (no rule looks at them; that is a hole in this exam, found in look 59); bad bites; every Bob one by one; the easy smells; how he lives when he comes home; what he does when the good smell turns bad; and **the turned-around worlds**: worlds where the step from the bad to the good smell of home points against that of the other place (cosine below -0.5; about one world in six). They count like all others. If a card has a surprise, it is run and told, and does not count.

## The marks (SHA-256, first 16 signs)
Files with Windows line ends made plain first. `engine v3_libpbrain.dll` 8c887d7d8231c8b5, `brain.py` da9d7e16b038a783, `night.py` 7395652ff613377a, `own_work.py` be2645d78fc414bb, `rules.py` 4d53ecbc4b2c1b28, `secret.py` 15c2541b8acb3933, `told.py` 007fcbde6186c192, `which_part.py` 8b2ff7d17755ba03, `dial.py` 34100bc6834d13e8, `worm.py` 6aaf30d0581fffc5, `look36.py` 5283ec6d22acc20b, `look37.py` 4c0189717c7c8e8b, `look42.py` 12545a14d30b9c80, `look44.py` a6fd5bba92e361d9.

## What may be said if he passes
"**He can do what a worm does in these four things**", with the harm in Snake beside it. Not "he is a worm", not "he never forgets", not "worm-level AI" without the four things beside it.

## What it cannot say
- Small rooms, four smells, no wind, no noise. The bars, the knobs and the world are ours.
- He was repaired in worlds of the same kind as rules 1 to 5 (other Bobs, other dice). Only the cards go further, and they still speak our language.
- The order in the first lessons, the room and the bars come from the same people who repaired him.
- 36 numbers and taking apart were tried one by one only on 24 old Bobs (home before / home after / other place: size alone 58 / 32 / 41, taking apart alone 78 / 59 / 71, both 82 / 70 / 79).

**Added after the last card was played (27 Dec, 17:38), nothing above changed:** rule 6 passed, so all six passed. `worm_exam_secret_worlds.md`.
