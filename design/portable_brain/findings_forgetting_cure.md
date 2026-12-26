# Findings: can Bob live in a new world and still know the old one? (25 Dec 2026)

Plan: `study_forgetting_cure_frozen.md` (locked 23 Dec, 6052c19b), one change before the first test Bob was born: `study_forgetting_cure_change1.md` (38668bf7, where it runs). Analysis committed before any test Bob was born (d8552e05) and not touched since. What it printed: `portable/studies/forgetting_cure/analyse_cure_out.txt`.
**Status: final.** A blind second count (`portable/studies/forgetting_cure/blind/`: another counter, own code, own draws, who had not seen these numbers; the brief was written before any result, e1834a1a) gives the same values for all six rules, both candidates, every sentence and who becomes Bob. The interval ends of the six rules differ by at most 0.4, because the draws are others.
960 new Bobs (3000-3959), eight arms, 7,680 whole life stories. **The record is sound:** every saved move played again gives the same lives; 24 Bobs drawn by lot lived a second time (192 runs), no difference; NEW and SMALL had the same school.

## The answer
**Both new brains forget less, and both pass all six rules. NEW beats BIG, so by the plan NEW becomes Bob. He keeps 62% of his Snake apples after the long stay in Button World; today's Bob keeps 29%. It is not free: he learns Snake more slowly, and today's Bob overtakes him after a few lives back home.**

| rule, fixed before | NEW minus TODAY | | BIG minus TODAY | |
|---|---|---|---|---|
| 1. He eats more after the trip (apples per life) | +1.01 [0.86, 1.17] | **yes** | +0.38 [0.25, 0.50] | **yes** |
| 2. He forgets less (points of the share kept) | +32.9 [28.0, 38.0] | **yes** | +15.3 [11.4, 19.3] | **yes** |
| 3. Not bought with walls (per 1,000 chances) | -20.4 [-27.5, -13.1] | **yes** | -5.9 [-14.5, 2.9] | **yes** |
| 4. Not bought with bites (per 1,000 chances) | -30.5 [-45.8, -16.8] | **yes** | -27.1 [-43.0, -12.0] | **yes** |
| 5. A limited price in school (lower end above -25%) | -14.4% [-20.5, -7.6] | **yes** | -14.3% [-20.9, -7.3] | **yes** |
| 6. A small price in the new world (lower end above -5 points) | +1.2 [-0.1, 2.5] | **yes** | +3.4 [2.2, 4.6] | **yes** |

| | TODAY | **NEW** | BIG | SMALL | OWN | RANDOM |
|---|---|---|---|---|---|---|
| apples per life, after school | 4.21 | 3.60 | 3.61 | 3.60 | 3.88 | 0.34 |
| apples per life, after the trip | 1.23 | **2.24** | 1.61 | 1.41 | 1.83 | 0.33 |
| share kept | 29% [27, 32] | **62% [58, 67]** | 45% [42, 48] | 39% [36, 42] | 47% [43, 51] | |
| walls per 1,000 chances, after the trip | 48.6 | 28.2 | 42.7 | 59.9 | 24.9 | 351 |
| bites per 1,000 chances, after the trip | 107 | 77 | 80 | 88 | 73 | 328 |
| Button World, lives survived | 86.3% | 87.5% | 89.7% | 88.1% | 87.1% | 100% |

## What each piece does (apples after the trip, NEW minus the other)
- **Minus BIG +0.63 [0.47, 0.80]:** NEW is more than a bigger brain (this bigger brain, two bodies).
- **Minus SMALL +0.83 [0.70, 0.98]:** an own predictor and scorer for each body help him keep Snake, beside refreshed memories.
- **Minus OWN +0.41 [0.22, 0.59]:** refreshing helps, when each body has its own know-how.
- He does **not** keep three quarters: 62% [58, 67].

## Said openly
- **Back home, today's Bob overtakes him** (`beside.py`, asked after the result was seen, so it decides nothing). NEW minus TODAY, apples per life: +0.28 [0.07, 0.49] in lives 1 to 3, then -0.41 [-0.66, -0.17] in lives 4 to 7 and -0.85 [-1.14, -0.57] in lives 8 to 10. **Over all ten lives at home he eats less: -0.33 [-0.55, -0.12].** BIG is behind today's Bob from the second life on.
- **The likely reason is slower learning, not the trip.** Already at the end of school NEW eats 3.6 apples a life and today's Bob 5.3. SMALL has the same school as NEW, OWN is close (3.7). What these four share against today's Bob is that they relive their old moments evenly instead of by surprise. No arm changes that alone, so this is a guess and not a result. **Corrected 25 Dec, 19:15: that sentence is wrong for school.** There he has one body, so OWN differs from today's Bob in the even reliving only: -1.42 apples a life [-1.65, -1.18] in school lives 31 to 40, -0.33 [-0.63, -0.04] in the exam with learning off (960 Bobs, asked afterwards, `portable/studies/split_size/school_even.py`). So reliving evenly does make him learn Snake more slowly. For the lives back home no arm shows it alone; that part stays a guess.
- **So: he forgets less, and he learns less quickly.** The plan asked about the first and put a limit on the price in the school exam (25%). The price there is 14%. It asked no rule about the ten lives at home; they were "told beside". We should have asked one.
- **Part of the share comes from his lower start:** NEW has 3.60 apples to lose, today's Bob 4.21. Rule 1, the apples themselves, does not have this weakness. And random moves already eat 0.33 apples a life: counted above that, the shares are NEW 58%, BIG 39%, today 23% (blind count).
- **It helps most Bobs, not all:** 72% ate more after the trip than their own copy of today, 27% ate less. Nearly nothing left (under half an apple a life): 7% of the NEW Bobs, 29% of today's.
- **Not shown:** that BIG hits fewer walls than today's Bob, and that NEW lives better in Button World than today's Bob. Both only passed their limit.
- **An old brain is a burden in a new world.** Newborns survive Button World better than any grown-up: NEW 6.1 points behind his newborn [5.0, 7.2], BIG 4.1 [3.1, 5.2]. And random presses survive always, so Button World measures no skill, only what it does to him.
- **Bob is no good Snake player.** After the trip he finds 1.7 apples in 100 steps, random moves the same (1.7) and today's Bob 1.2. What he knows shows in how long he lives: for every chance to crash he hits a wall twelve times less often than random, and himself four times less often.
- His wiring knows which body he is in (each body has its own in-and-out part). Nobody tells him that he moved, but he does not have to find it out either. This is a different problem from the two houses, where the body stays the same; there an own part per body changes nothing.

## Where it ran, and the stop
- The whole test ran on one rented machine (change 1). Its processor rounds the last digits differently from this PC. Whoever repeats it on another processor gets the same Bobs with here and there another life, and so slightly other numbers.
- On 24 Dec at 10:58 the run stood still after 160 runs and nobody noticed for four hours: a fault in how Python's pool hires new workers. Only the pool was changed (b117c9db), one Bob lived again in all eight arms and was the same. No result had been looked at.

## Guesses against what came
| | me | ChatGPT | DeepSeek | Gemini | came |
|---|---|---|---|---|---|
| NEW passes all six | 65% | 75% | 55-60% | 55% | **yes** |
| NEW beats BIG | 65% | 70% | 55-60% | 58% | **yes** |
| NEW beats OWN | 75% | 85% | 70-75% | 72% | **yes** |
| BIG passes all six | 85% | | | | **yes** |
| three quarters kept, by either | 3% | | | | no |

The practice Bobs had said 28%, 60% and 43%; the new ones 29%, 62% and 45%. This time the old numbers held.

## What may be said
"In one test with two worlds, one order and one trip, a Bob with an own predictor and scorer for each body, who relives his memories evenly and refreshes them, kept 62% of his Snake apples; today's Bob kept 29%." "It costs him about 14% of his apples in school, and he learns more slowly." "Part of it is more than a bigger brain." "Every piece is known; the test is ours."
Not: "cured", "he never forgets", "he remembers the game", "one universal mind", "nothing tells him that his body changed".

## What this means for the next step (my reading)
By the plan NEW becomes Bob. The code of Bob himself (`portable/core`) is not changed yet: that waits for the creator, because of the price above.
