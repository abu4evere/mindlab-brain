# Findings: the fly's cells (24 Dec 2026)

Plan: `study_fly_cells_frozen.md` (locked 03:59 with checks, run and analysis scripts, commit d35f558b, before any new Bob was born). Results: `portable/studies/fly_cells/results.txt`. Blind recompute: `portable/studies/fly_cells_blind/`.
**Status: final.** 96 new Bobs (4192-4287), seven arms, two lives each. The blind recompute gives the same seven verdicts and the same numbers, and it corrected some of my sentences (see "Said openly"). The first six Bobs lived everything a second time: 78 files, no difference.

The idea to look at the fly is the creator's (23 Dec: look at how animals keep what they learned).

## The answer
**Yes, by all the rules we fixed before. With 200 small cells wired by dice, as in the brain of a fly, Bob ties a rule to a place much better. And 3,000 steps after moving to a house where the other food is good, he knows the new house better *and* keeps more of the old one.** It is the first thing we tried where, in the end, one house does not pay for the other. He still loses three quarters of what he knew at home.

| rule, fixed before | result (middle and 95% interval, 96 Bobs) | |
|---|---|---|
| 1. Today's Bob does not hold two rules (rooms right in both houses; random moves 22%) | 18.5% [16.1, 21.1] | **yes** |
| 2. MAIN A: FLY can; at least +15 on a Bob with as many learned numbers | 46.4% [43.8, 48.9]; +28.1 [24.7, 31.4] | **yes** |
| 3. Not just any mixing: better than mixtures that all speak, and than mixtures he learns | +16.2 [12.4, 20.1]; +13.4 [9.2, 17.4] | **yes** |
| 4. MAIN B: he forgets less: at home after 3,000 steps away | against today +34.3 [28.5, 39.9]; against the bigger Bob +35.1 [28.7, 41.6]; against learned mixtures +25.6 [18.9, 32.2] | **yes** |
| 5. The new house does not pay for it | he is better there too: +23.7 [17.8, 29.7] | **yes** |
| 6. No price at home before he moves | -1.2 [-5.0, 2.7] | **yes** |
| 7. The known price, only told: the same rule behind walls he never saw | **-10.9 [-16.5, -5.0]** | a real price |

2 to 6 are all yes, so by the plan **FLY goes into Bob's toolbox: a switch, off by default.** It is not a part of the standard Bob. The code stays in the study's own engine (`portable/studies/wrong_rule/`) until the big forgetting test has run, because the build of that locked test uses `portable/core`.

**Life A, both houses from birth, one life here, one there (10,000 steps, opposite rules)**

| | today | bigger | all speak | learned | **FLY** | one rule (mark) | random |
|---|---|---|---|---|---|---|---|
| right in both houses, % | 18.5 | 18.3 | 30.1 | 33.0 | **46.4** | 71.0 | 22.1 |
| hunger, last 4,000 steps | 25.5 | 25.9 | 23.6 | 22.3 | **19.7** | 15.6 | 41.6 |
| deaths, last 4,000 steps | 7.3 | 7.0 | 4.0 | 4.2 | **2.2** | 1.5 | 18.2 |

**Life B, 3,000 steps at home, then 3,000 steps in the other house (balance: 100 always right, 0 knows nothing, -100 always wrong)**

| | today | bigger | all speak | learned | **FLY** | random |
|---|---|---|---|---|---|---|
| at home, before he moves | 78.2 | 81.8 | 68.1 | 77.0 | 77.1 | 0.2 |
| **at home, after 3,000 steps away** | -15.5 | -16.2 | 0.5 | -6.7 | **+18.9** | -2.1 |
| there, after 3,000 steps | 37.6 | 42.7 | 41.7 | 47.8 | **61.4** | -4.2 |
| right in both, % | 14.0 | 14.2 | 21.5 | 18.5 | **37.6** | 21.1 |
| hunger there, first 1,000 | 55.9 | 54.3 | 47.4 | 51.5 | 45.1 | 41.2 |
| hunger there, 1,000 to 3,000 | 39.1 | 36.9 | 31.7 | 33.2 | **25.9** | 40.9 |
| deaths there | 14.3 | 13.3 | 10.9 | 12.1 | **7.4** | 13.1 |

## What we learned
1. **A part of what we called forgetting was probably something else.** Today's Bob sees which house he is in (99 of 100) and which food is in front of him (97 of 100; both from looks inside old Bobs), but his predictor only weighs these numbers, and weighing alone cannot give "this food *in this place*". So he holds two opposite rules badly even when he lives in both houses from birth. That is how we built him, and we had not seen it. A bigger Bob of the same kind does no better.
2. **Mixing helps, and the fly's way of mixing helps more.** Mixtures that all speak and mixtures he learns bring him from 18% to 30-33%, FLY to 46%. FLY differs from them in several things at once (few wires for each cell, few cells speaking, only the strongest are heard), so this test does not say which of these does it. (A look afterwards on old Bobs, look 11: the silence does it, not the few wires.)
3. **The price is what the theory says** (Barak, Rigotti & Fusi 2013): cells that tell places apart carry less over from one place to another. With the same rule behind new walls FLY starts 11 points lower than today's Bob. The other side of the same thing: when the rule is turned, he starts 11 points less wrong.
4. **Other walls plus the other rule is still hard.** In the first 1,000 steps there FLY is still hungrier (45) than one who moves at random (41), and dies a little more often. His old days still hold him (look 1 in `wrong_rule_looks_v1.md`), only shorter.

## Said openly
- He still loses 58 of his 77 points at home. **This is less forgetting, not a cure.**
- **Not from the first day.** After 300 steps away FLY is 7.5 points *worse* at home than today's Bob [-12.9, -2.1]. He is ahead from 1,000 steps on.
- **Today's Bob is not blind to the place.** Below 25% sounds like "he knows nothing about it", but a Bob who likes one food is below 25% too. On a cleaner mark (the two balances together; 0 = he does the same in both houses) today's Bob has 18.9 [16.1, 21.8], FLY 48.7, one rule 75.8. So: he ties the rule to the place, but weakly. In my looks I wrote "cannot"; that was too strong. On this mark FLY still leads (+29.9 on today, +14.4 on all speak, +9.1 on learned).
- **"No price at home" is the weakest yes.** Up to 5 points of loss are not ruled out. It fails when the 10 Bobs who helped it most are left out, and in the second half of the Bobs alone. Against the bigger Bob, FLY is 4.8 points worse at home before moving [-8.2, -1.4].
- Rules 2 to 5 hold in every other way of counting we tried (medians, halves, without the 10 best Bobs, only rooms with a bite). The tightest is FLY against LEARNED.
- Part of rule 5 is a head start (he begins there 11 points less wrong). He also gains more there: 97 points against 84.
- Rule 7 is not a second experiment: "his rule behind other walls" and "the turned rule, first day" are the same rooms, counted the other way round.
- 46% is far from the 71% of a Bob who has only one rule to learn.
- One small world: two houses, two foods, every thing has its own wire. A look afterwards in Snake and Button World (look 10, 24 practice Bobs) shows no clear help there.
- FLY was not tuned (200 cells, 7 wires, a tenth speaking: the first numbers I tried). LEARNED was tried with two starts on old Bobs and the better one taken. Somebody could tune LEARNED further.
- The plan and its limits were written by the same one who had seen the looks. The new Bobs gave almost the same numbers as the old ones (+28 against +29, +34 against +32), so this time nothing shrank.

## What may be said
"In one small world, a Bob with 200 fixed random cells of which only the strongest tenth speaks, as in the fly's brain, holds two opposite rules in two places better, and 3,000 steps after moving he knows more of both places than today's Bob, a bigger Bob, and a Bob who learns his mixtures."
We may **not** say: a cure; he does not forget; a new method. **Not new in kind:** Liu et al. 2024 (arXiv 2401.13034) put fixed sparse random mixtures under a world model and it forgot less; Shen, Dasgupta & Navlakha (2107.07617) took the idea from the fly; Rigotti et al. 2013 and Barak et al. 2013 showed why random mixing cells help to tie a rule to a situation; Kappel & Cheng 2025 and Walther et al. 2021 had agents who learn a rule in one place, unlearn it in another and show it again on return. What is ours: the finding in Bob, who lives by his own hunger, that his "forgetting" was probably in part a rule he could hardly tie to a place, and both questions asked of the same Bob with these controls.

## Guesses against what came
1: 95%, yes. 2: 90%, yes. 3: 75%, yes. 4: 75%, yes. 5: 95%, yes. 6: 75%, yes. All of 2 to 6: 40%, **yes**.

## What this means for the next step (my reading; the creator decides)
1. **In Snake and Button World it does not clearly help** (look 10). There the two worlds have other senses and moves, and "own know-how for each body" (NEW, the locked plan) is still the best. So the fly's cells do not replace the big forgetting test, they answer another question: *the same body, two places, opposite rules*.
2. What still costs him most after moving are the old days that hold him (look 1). The next question could be: fly's cells **and** noticing by his own surprise that the rule has changed.
3. Then the same in a richer place: a tiny Cradle with more things and more rules than two.

**Note, 25 Dec 2026 (look 25 in `wrong_rule_looks_v1.md`):** in this exam he enters every room with the head of the moment (his 24 inner numbers), and after a move that head still holds the other house. In 48 other Bobs, who had the fly's cells, about 20 of the 66 points lost at home after 6,000 steps away were this, and not lost knowledge. The comparisons between the ways stand, since all were asked in the same way; how much he "forgot" is probably put somewhat too high here. For the Bobs of this test it was not measured.
