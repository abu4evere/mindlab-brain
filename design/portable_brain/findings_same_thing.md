# Findings: the same food behind other walls (24 Dec 2026)

Plan: `study_same_thing_frozen.md` (locked 02:11; run and analysis scripts in the same commit, 5fdd0d3d, before any new Bob was born). Results: `portable/studies/same_thing/results.txt`. Blind recompute: `portable/studies/same_thing/blind/`: all five verdicts and every number the same.
**Status: final.** 96 new Bobs (4096-4191), eight arms. The first six Bobs lived everything a second time: 48 files, no difference.

## The answer
**Bob does know his food behind walls he has never seen, but he loses about half of what he knew. Letting his never-used wires fade helps him there a little, less than we had asked for, and it hurts him when the rule is turned. So it does not go into his toolbox.**

| rule, fixed before | result | |
|---|---|---|
| 1a. He knows the foods there on the first day | balance +46.3 [41.9, 50.6] (100 always right, 0 knows nothing) | **yes** |
| 1b. He loses by moving | 82.0 at home, 35.7 [31.2, 40.1] less there | **yes** |
| 2. MAIN: fading wires feed him (hunger, first 300 steps; -5 needed) | -4.4 [-8.3, -0.6]; deaths -0.14 [-0.26, -0.01] | **no** ("yes, but small") |
| 3. No price at home | -2.0 [-5.2, 1.2] | yes |
| 4. More than the simple ways | against decay -5.7 [-9.3, -2.1], against small -6.0 [-9.3, -2.6] | yes |
| 5. No price when the rule is turned (hunger, 1,000 steps; upper end under +5 needed) | +3.6 [1.6, 5.6] | **no** ("not shown to be safe") |

All of 2 to 5 were needed. Two failed, so the answer is no.

| mean hunger (0 full, 100 dead) | same rule, first 300 | same rule, 1,000 | turned rule, first 300 | turned rule, 1,000 |
|---|---|---|---|---|
| today | 30.1 | 26.1 | 61.7 | 56.6 |
| **fades** | 25.7 | 23.3 | 63.0 | **60.2** |
| decay | 31.4 | 26.4 | 61.4 | 56.7 |
| small | 31.7 | 28.7 | 58.2 | 56.7 |
| surgery (we do it for him) | 22.3 | 21.4 | 63.7 | 58.2 |
| grew up behind both walls | **19.3** | **17.8** | 61.0 | 56.7 |
| newborn | 43.7 | 34.9 | 44.8 | **36.0** |
| random moves | 40.3 | 41.5 | 41.5 | 41.5 |

## What we learned
1. **What carries his knowledge into a new place also carries his mistakes.** Fades brought his first-day balance behind the other walls from 46 to 69. When the other food is the good one, the same Bob starts at -69 instead of -46, and stays hungrier. We did not make him wiser, we made him surer.
2. **The biggest number was not our question.** When the rule is turned, *every* grown-up Bob lives worse than one who knows nothing: hunger 57 to 60, a newborn 36, random moves 41.5. Today's Bob dies 8 times in these 1,000 steps, a newborn 2.3 times. All 96 died at least once in the first 300 steps, in every grown-up arm. **Knowing something wrong is worse for him than knowing nothing, and he takes very long to see it.** That is a much bigger hole than the one we tried to close.
3. **To grow up in two houses beats every trick of ours** when the rule stays (17.8 against 26.1), and it costs him some points in the exam at home (72.8 against 82.0). It does not help him when the rule is turned.
4. The simple ways (all wires shrink a little; small wires at birth) do nothing for him there; small wires cost him at home (72.1).

## Said openly
- **Rule 2 failed by little, rule 5 too.** Without the five most unusual Bobs, rule 2 stands at -4.998 (needed: -5), rule 5 would pass (upper end 4.9). With the median rule 5 passes and rule 2 fails more clearly. We take the result as the plan says it, on the mean of all 96.
- **The help is uneven:** 57 Bobs less hungry, 39 hungrier; first 48 Bobs -6.3, last 48 only -2.6. It is there in the first 100 steps (-9.5) and almost gone after 200. Over 1,000 steps he eats the same amount of good food and less bad food (-2.8 bites).
- **The old Bobs had promised more** (-9.2 in the looks). We had seen that number first and then built a test on it; new Bobs gave half. That is why tests are done on new Bobs.
- **The exam flatters.** +23 points in the exam became 4 points of hunger in life. A part of the exam gain is only that he bites at all (rooms without a bite 34% to 19%).
- **One thing the plan did not say clearly:** for the exam after 300 steps we end his life there and he begins a new one with hunger at 30; and in this world every life ends after 600 steps. It is the same in all arms and cannot touch rules 1 to 4, but it is inside the 1,000-step numbers. A rough replay without the restarts gives rule 5 as +3.0 [1.0, 5.01]: still no, by a hair.
- Deaths also start hunger again at 30, so the arm that dies more looks better than it is. In the turned rule fades dies more (+1.26 [0.58, 1.91]), so its price is rather larger than +3.6.

## What may be said
"In one small world, a Bob who moves to a house with other walls keeps about half of what he knows about his food." "Letting wires that were never used fade by themselves helped him a little in the first steps there, less than we had asked for, and cost him when the rule was turned." "A grown-up Bob whose knowledge has become wrong lives worse than a newborn, for at least 1,000 steps."
We may **not** say: fading does nothing; fading is harmful in general; he has an idea of "food" (every thing has its own wire in this world); a new method. Not new in kind, see "Prior work" in the plan.

## Guesses against what came
1: 97%, yes. 2: 65%, **no**. 3: 85%, yes. 4: 75%, yes. 5: 65%, **no**. All of 2 to 5: 40%, no.

## What this means for the next step (my reading)
The question is no longer how he carries his knowledge along. It is: **how does he notice that what he knows is wrong?** Looks on old Bobs start in `portable/studies/wrong_rule/`.
