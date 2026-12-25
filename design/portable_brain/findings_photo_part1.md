# Findings: the photo, part 1 (23 Dec 2026)

Plan: `study_photo_frozen.md` (frozen b2a50ca2; runner, analysis and checks 6ed766dc, both before any of the 48 old Bobs tried a way). Results: `portable/studies/photo/results_part1.txt`. Blind recompute: `portable/studies/photo/blind/`.
**Status: final. The door to part 2 stays closed, so part 2 is not run.** Part 1 used the 48 Bobs of step 1 (seeds 4000-4047). By the plan it decides three things and proves nothing.

## The answer
**The photo helped a little, but not enough.** With 16,000 relived moments per look, the balance at home rose by 13.7 points [6.1, 21.2]. The plan asked for 22.

| at home (house A) | balance | good / bad / no bite |
|---|---|---|
| before the trip | +83.6 | |
| back home, nothing done (NONE) | -24.2 [-30.3, -18.1] | 26 / 50 / 24 |
| **PHOTO**, 16,000 moments | **-10.5 [-15.4, -5.7]** | 31 / 42 / 27 |
| TOLD, 16,000 moments (we cheat: only days from home) | +2.6 [-3.0, 8.1] | 38 / 36 / 26 |
| random moves | -0.9 [-5.8, 4.0] | 49 / 50 / 1 |

## The three decisions
1. **Amounts** (highest average balance of both houses): ANY 1,000; OLDEST 4,000; EVEN 1,000, in two halves; PHOTO 16,000, so SHUFFLED too; TOLD 16,000.
2. **Do we go on? No.** PHOTO against NONE at home: balance +13.7 [6.1, 21.2], 22 needed: **no**. Good first bites +5.4 [1.1, 9.7], interval above 0 needed: yes. Both were needed.
   - **The plan's reason:** TOLD passes the same two conditions (+26.8 [18.4, 35.0]; good first bites +12.6 [7.1, 17.9]), "so his photo is too blurred". 64% of the days his photo picked at home were really from home.
   - EVEN does not pass (-3.8 [-10.0, 2.4]), so it is no study of its own.
3. **How many new Bobs?** It would have been 48 (largest standard deviation 13.8, 20 allowed). Not needed now.

## Said openly
- **"TOLD works" is true by the rule, but it is a weak kind of working.** Its mean is above 22, its interval starts at 18.4. Even with only days from home he comes up to about zero, not to +84. Of his first bites 52% are right, and 50% is what somebody has who knows nothing. So he mostly lost house B's wrong rule at home. He did not get his home back.
- **So blur is not the whole story** (looked at afterwards, no rule, `after_look.py`): in the 601 rooms at home where 90% or more of the picked days were from home, the balance was +1.2. Clear photos also bring him only to about zero.
- **More was still better for PHOTO and TOLD** at the largest amount we allowed. 16,000 moments is already more than he ever lived at home (15,000), and he would need it before every room. Whether more helps further is open.
- **Both houses together, he is not better off than without looking:** PHOTO minus NONE is +1.1 [-3.0, 5.2]. What he wins at home he loses in B.
- **There is a price in B.** With PHOTO he drops there from +56.1 to +44.5, and the same copy that looked at a photo of home does much worse in B (-37.0 [-44.4, -29.9]).
- **At home alone a blind mix did almost as well.** Half old, half new days, with 16,000 moments too, gave +12.7 [5.8, 19.6] at home, PHOTO +13.7. The difference is in B: the mix falls there to +16.9, PHOTO only to +44.5. So what the picture did here was mostly to spare B.
- **The blind mixes pay for it in B.** OLDEST with 16,000 gives +2.7 at home and -0.9 in B: he then knows neither.

## Only told, no rule, and not tested on new Bobs
- **The picture did better than other old days:** on the average of both houses PHOTO is above ANY by 7.2, OLDEST by 10.8, EVEN by 6.7 and SHUFFLED by 11.5 (all intervals above 0). At home alone it is above SHUFFLED by 5.4 [1.7, 9.4]. These are the same Bobs on whom the amounts were chosen, so it is a hint and no answer. And ANY, OLDEST, EVEN and SHUFFLED all end below NONE on both houses together: the photo wins over ways that do harm.
- **OLD SELF was the best at home: +20.6 [15.0, 26.4]**, 31 points above PHOTO, with no reliving at all. But in B he falls to +13.8 (NONE +56.1). The picture opened a copy from the right house in 75% of the rooms at home and in 99% of the rooms in B. In 44.5% of the rooms at home it opened the copy from his very first 1,000 steps, when he still knew little (+17.3 there). Later copies from home gave +35.8.
- Rooms right in both houses: PHOTO 16.4%, NONE 14.6%, chance alone 25%. No sign of two rules in one head.

## What may be said
"In two small houses, a Bob who had forgotten his home did a little better when he relived old days that look like the room. It was less than we had asked for, and he did not know his home again."
We may **not** say: the photo brings his home back; the picture matters (that needed part 2); photos do not work (one way of looking, one way of reliving, three amounts).
Not new in kind, see "Prior work" in the plan.

## Checks
In every one of the 48: NONE bites as in step 1, room by room, and after all trials the Bob himself lived his 10 lives at home exactly as in step 1 (every move, last weights). Every exam room replays from its moves alone. 4 Bobs drawn by lot (4003, 4008, 4011, 4036) did everything a second time: no difference. The blind recompute, made from the plan and the raw rooms without seeing the analysis or its numbers, gives the same three decisions and the same numbers. Three told numbers above (both houses against NONE, the age of the opened copies) are its own looks.
One small thing it found: in the last column of the results file ("Bobs better than NONE at home") I counted some Bobs who were exactly equal as better. Right are ANY 16, PHOTO 32, SHUFFLED 34 of 48. No rule uses that column.
Two Bobs had fewer than 100 runs from home (4031: 97, 4046: 56); TOLD took all there were, as planned.

## Guesses against what came
"We go on after part 1": me 55%, ChatGPT 80%, DeepSeek 60%, Gemini 65% (the three guessed for an easier door). It was no. "OLD SELF better at home than PHOTO": me 60%, Gemini 70%; it was so in these Bobs. "The same copy gets clearly worse in the other house": me 80%; it was so for the photo of home played in B; for the photo of B played at home there was no clear change (-1.9 [-8.1, 4.1]).

## What this means for the next step (my reading)
Once his home is overwritten, reliving old days hardly builds it up again, even when we hand him the right days. That speaks for not losing it in the first place, which is the question of the big test (`study_forgetting_cure_frozen.md`, locked, not run). The other open door is OLD SELF: keep old copies and let a picture open the right one. That would need its own draft and new Bobs.

**Note, 25 Dec 2026 (look 25 in `wrong_rule_looks_v1.md`):** in this exam he enters every room with the head of the moment (his 24 inner numbers), and after a move that head still holds the other house. In 48 other Bobs, who had the fly's cells, about 20 of the 66 points lost at home after 6,000 steps away were this, and not lost knowledge. The comparisons between the ways stand, since all were asked in the same way; how much he "forgot" is probably put somewhat too high here. For the Bobs of this test it was not measured.
