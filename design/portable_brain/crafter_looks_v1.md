# Our Bobs in Crafter, look 64 (27 Dec 2026)

**Asked by the creator, 27 Dec, about 18:04:** "i want to test inside crafter our Bob versions to see which one will do the best". A look on old Bobs; nobody becomes the main Bob by it.

**Crafter** (Hafner 2021) is a small Minecraft-like game nobody of us wrote: a map of 64 x 64, water, cows, trees, night, zombies, tools. Bob's older brothers were there before through a translator written by us, and did about as badly as random moves (`exam_crafter/CX1` to `CX3`, Nov and Dec 2026). **This is the first time without a translator:** the portable Bob gets a body and has to find out everything himself.

## The body (`portable/studies/crafter_bob/crafter_body.py`), with care
- The game is not changed; only its picture is not drawn, and its worlds are made once by its own code and kept (400 of them).
- **He feels 150 numbers without names:** eight lines of sight as far as the game shows, each says what it hits first and how near (as in Snake); the ground in front of him; which way he looks; health and what he carries; daylight; asleep or not.
- **He needs what the game's body needs:** food, drink, energy. Dead = all three at their worst, the same law as a crash in Snake. Health is only a number to him (that being hurt feels bad would be pain; not added).
- **17 moves without names.** The game's points are counted for us, he never gets them.
- What is ours: the lines of sight instead of the game's picture. Checked against the game's own map on 60 random lives.

## Who
old main Bob (until 26 Dec), main Bob, worm Bob, one Bob (look 63, "told"), random moves. The same settings as everywhere, nothing fitted to Crafter. 24 old Bobs of every kind, 4120-4143, **30,000 steps each**. All meet the same worlds in the same order.

**Told before:** 30,000 steps are few. The published learners for this game live 1,000,000 steps and are paid for every point. And with 17 moves our Bob thinks less far ahead than elsewhere (his 60 thoughts a step are used up after one to two moves).

## What "best" means, written before the first of these lives
**The Bob who lives longest:** steps lived for every death in the last 10,000 steps. A difference between two of them counts only if its whole 95% interval is on one side of 0; if none is clear, I say "no winner". Beside it: hunger, thirst, tiredness; what he found out; Crafter's own score (random moves: published 1.6%, 1.54% in our CX1).

## Guesses (18:14, one practice Bob of every kind seen for 2,000 steps)
- Steps for every death at the end: random 170, old main 180, main 190, worm 185, one Bob 190. No clear winner among the four Bobs: 70%.
- At least one Bob clearly longer than random moves: 50%.
- They are less thirsty than random moves at the end: 80%.
- Crafter's score: random moves highest (60%), because it pays for doing many different things once.

Prior work: the older entries in `exam_crafter/CX1/questions.md`; the game's paper and its published scores are named there. Nothing new is claimed.

## Result of look 64 (27 Dec, 19:30; `look64_out.txt`, `why64_out.txt`, `deaths_out.txt`; 24 old Bobs of every kind, 30,000 steps each)
| | worm Bob | one Bob | old main Bob | main Bob | random moves |
|---|---|---|---|---|---|
| **steps for every death, last third** | **176** | 173 | 171 | 170 | 166 |
| minus random moves | +10 [+5, +15] | +7 [+4, +10] | +5 [+2, +9] | +4 [+1, +7] | |
| hunger / thirst / tiredness, last third | 34 / 40 / 15 | 33 / 39 / 13 | 33 / 40 / 17 | 33 / 39 / 14 | 30 / 37 / 6 |
| Crafter's score (he never sees it) | 1.38% | 1.36% | 1.26% | 1.32% | **1.53%** |

- **By the rule written before: the worm Bob lives longest.** Clearly longer than the main Bob (+6 [+1, +11]), the old main Bob and random moves; **not clearly longer than the one Bob** (+3 [-2, +8]). The one Bob, too, is clearly longer than the main Bob (+3 [+0, +5], just so).
- **All four live clearly longer than random moves, but only by 3 to 6%.** Nobody has learned to survive in Crafter. They are hungrier, thirstier and more tired than random moves. Part of that may come from living longer (needs grow with every step of a life); it was not taken apart.
- Lives with a drink, for 1,000 steps: worm Bob 0.68, one Bob 0.61, random 0.52; the first is clearly more (+0.16 [+0.04, +0.29]), the second just so. Small signs, no more.
- They sleep less often than random moves and do fewer different things, so the game's score is lower than random's.
- **What kills in Crafter is not hunger.** 100 lives of random moves in the same worlds, looked at afterwards: 88 ended by a zombie (34 of them asleep), 10 by an arrow, 2 by thirst or hunger. A zombie takes health bit by bit when he is awake. Health is only one of his 150 numbers, and nothing tells him that losing it is bad until he is dead. That was for random moves; how the Bobs die was not counted.
- Guesses: one Bob clearly longer than random moves (50%): yes. No clear winner among the four (70%): the worm Bob is clear against two of the three others. Less thirsty than random moves (80%): **wrong, thirstier.** Random moves best in the game's score (60%): right.
- Not yet known: whether a longer life would teach them (steps for a life by thirds, worm Bob 169, 173, 175; main Bob 169, 173, 170).

## Is he afraid? A quick look inside (27 Dec, 20:13; `fear_out.txt`, `no_zombies.py`)
**The creator, 27 Dec:** "So i think only problem with crafter is zoombies they cannot defend themselves i guess because it should feel pain so he can feel what is death feel like i guess"

- **Zombies are the first problem, not the only one.** 40 lives of random moves in which zombies do no harm last 329 steps instead of about 170; then he is out of water or food at the end in 80%.
- **He already expects the danger, without any pain.** Three practice Bobs (1900-1902, main Bob, 5,000 to 9,700 steps, second half looked at). What his own scorer expects from here on: no zombie -5.3, -5.0, -4.6; a zombie beside him -10.9, -8.4, -10.2; the last 5 steps of a life -11.3, -9.7, -9.7; low health (1-3) -10.4, -10.0, -9.2. He got this from dying (30 to 59 deaths), nothing else.
- **He does not act on it.** Beside a zombie he does about the same moves as elsewhere: walks 36, 30, 27% (elsewhere 29, 24, 26), hits 7, 1, 5% (6, 3, 5).
- One reason we know of: with 17 moves his 60 thoughts a step do not even reach to the end of his second move (17 + 3 x 17 = 68); in his other worlds with 3 to 5 moves they reach all three. And a zombie has 5 health, a hit without a sword takes 1.
- Three Bobs and one look: a hint, no result.

## Look 67: is it pain that he lacks, or thinking far enough? (the creator's "yes", 27 Dec; written 20:18, before the first of these lives)
`portable/studies/crafter_bob/think.py`. 48 old Bobs, 4120-4167, 30,000 steps each, the worlds of look 64 in the same order. Nothing else is changed in the game or in Bob.

| | |
|---|---|
| now | the main Bob |
| far | the main Bob with 120 thoughts a step, not 60: with 17 moves that is just enough for all three moves ahead. In his other worlds he never uses more than 60, so there he is the same Bob, move for move (checked in Snake and Button World) |
| pain | the main Bob in a body where lost health is a need like hunger. **Only to compare; the creator does not want pain put into Bob, and he will not be made from this one** |
| random | random moves |

Known beside it: the game itself pays its usual learners for health (0.1 for every point won or lost) and for each of the 22 things done the first time (Hafner 2021, and `env.py` line 97). Our Bob gets neither.

**What counts, as in look 64:** steps lived for every death in the last 10,000 steps. Clear = the whole 95% interval on one side of 0.
- far clearly longer than now: thinking further helps.
- pain clearly longer than now: feeling the loss helps.
- far against pain: only if one is clearly longer do I say which helps more; "he does not need pain" only if far is clearly longer than now and not clearly shorter than pain.
- Neither: then it is something else (too few steps, or he cannot find out what helps against a zombie), and I say so.
Beside it, told only: how they die, zombies beaten, what he does beside a zombie, drinks, hunger, thirst.

**Guesses.** Steps at the end: now 170, far 174, pain 177, random 166. far clearly longer than now: 40%. pain clearly longer than now: 50%. far longer than pain on average: 45% (I told the creator my bet is on thinking further; written down in numbers I am less sure). Somebody reaches 200: 7%.

## Result of look 67 (27 Dec, 22:06; `look67_out.txt`; 48 old Bobs of every kind, 30,000 steps each)
| | main Bob | 120 thoughts | with pain | random moves |
|---|---|---|---|---|
| **steps for every death, last third** | 173 | **176** | 174 | 165 |
| minus main Bob | | +3.0 [+0.3, +5.7] | +1.2 [-1.7, +4.2] | -7.8 [-10.5, -5.0] |

**By the rules written before:**
- **Thinking further helps: clear, but only just, and very little** (3 steps of 173, under 2%).
- **Feeling the loss of health: not clearly longer.** That does not show it cannot help.
- Which of the two helps more: not said, the difference is not clear (+1.9 [-0.8, +4.7]).
- The sentence "he does not need pain" is allowed by the rule (far is clearly longer than the main Bob and not clearly shorter than pain). It means only this: here, pain gave nothing we could see.
- **Neither solves Crafter.** Zombies are still behind 80% of late deaths with every kind of Bob (random moves 84%). Beside a zombie nobody walks away or hits clearly more than the main Bob does. So the few steps more do not visibly come from fighting or fleeing; where they come from is not known.
- Told beside it: the one who thinks further is a little thirstier and hungrier and dies of it more often (3.9% against 2.7% of late deaths, clear). The one with pain is a little thirstier too, and dies of thirst or hunger more often (3.8%, clear).
- 13 lines were compared three or four times each; a few of the small clear ones may be chance. The main line was named before.

**Guesses:** now 170 (173), far 174 (176), pain 177 (174), random 166 (165). far clear 40%: yes. pain clear 50%: **no.** far longer than pain on average 45%: yes, not clear. Somebody reaches 200, 7%: no.

**What it leaves open:** he expects the danger (see above) and does nothing about it, also when he thinks three moves ahead. Too few steps, or he never finds out what helps against a zombie. Old Bobs: a hint.
