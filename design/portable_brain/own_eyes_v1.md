# The old exact way of learning, through his own eyes (30 December 2026, night; practice)

**In one line:** Bob's inner state holds more than his own way of deciding takes from it; an old, simple, exact way of learning put on top of that state is tried in all three worlds, on practice Bobs only.

**Nothing in the main Bob changes. No number here is a result: only practice Bobs (990,000 to 990,023) and check lands (77 to 81).** A counted test on new Bobs in Snake and Button World, or in a new copy of the land, needs the creator's yes.

## Where it comes from
In `same_life_v1.md` a simple learner looks on while ordinary Bob lives, and learns about twice as much from the very same life. But it sees raw smells, so it was made for the land. Here the same learner gets what every Bob has in every world: **his own inner state** (24 numbers his wires make of what he senses and remembers).

**The learner:** every 50 steps, over his last 5,000 to 10,000 moments: what a move is worth = the relief he felt + .9 x the worth of the best move of the moment after; one straight line for each move, solved at once (least-squares policy iteration, Lagoudakis and Parr 2003). It knows no fruit, wall, lamp or button; it uses only felt relief, his moves and his state. It is a way of learning we give him, like his other ways of learning; it is not a wish and not a meaning. What he forgets of older moments, the step of 50 and the .9 are our choices, taken from the looks before and not tuned here.
**Done before by others, close to this:** [Shallow Updates for Deep Reinforcement Learning](https://arxiv.org/abs/1705.07461) (2017) solved the last layer of a deep agent by least squares now and then and did better in five Atari games (search summary only). A quick learner beside a slow one: [Neural Episodic Control](https://arxiv.org/abs/1703.01988) (search summary only). So the idea is not ours.

## First tries (practice)
- **Check lands, end of life, the same life as ordinary Bob, score (good first minus bad first, of 100):** Bob himself 40; the learner on raw smells 81; on his own inner state 52; on both 71.
- **Six practice Bobs, the learner on his inner state deciding alone, no imagination:**

| | hunger in Button World (less is better) | meals there | food button pressed when it can give / when it cannot, of 100 | Snake, apples a life |
|---|---|---|---|---|
| dice | 4.0 | 427 | 20 / 20 | 0.4 |
| Bob himself | 12.0 | 311 | 15 / 37 | 4.7 |
| the learner, his own eyes | **4.1** | **799** | **33 / 22** | 4.1 |
| the same, reliefs mixed up among his moments | 15.9 | 256 | 12 / 27 | 0.4 |

- **The council (3 of 3; Grok's free limit was reached, `council_exact_r1.txt`) said: probably only dice**, lines that change every 50 steps. **The check they asked for says no:** with mixed-up reliefs he starves more than anybody, and with true ones he eats almost twice as often as dice and presses the food button more when it can give. Six practice Bobs, so a strong hint, not a result. Hunger itself can hardly go below dice there (about 70 meals are enough), so meals are told too.

## The grid of six
What the lines see (**raw**, **eyes**, **both**) x who decides (the lines **alone**, or **with** his imagination, one to one). 24 practice Bobs in Snake and Button World, five check lands where they live by it. `portable/studies/picture/own_eyes.py`; checked: the fast table gives the same worths as the slow one, and with the slow one the first try is relived exactly.

**The rule, written before the grid is run (30 December, 04:05):** the council found the place in a row a bad yardstick, because it throws away how large a difference is. So: in each world, the gain over Bob himself (Snake: apples a life in the exam; Button World: hunger, and being better than dice counts no more than dice; land: the exam's score from 1,008 to 2,016 steps), measured in sizes of the spread between ordinary Bobs. **The form whose smallest gain of the three is largest is taken**; if two are within .1, the one with the larger mean. If the smallest gain of the best one is below zero, none is taken and it is said so.
**Then** what is taken is what would be proposed to the creator for a counted test on new Bobs. It is not put into the main Bob.

**My guesses, before:** "eyes alone" is taken 45 %, "both alone" 40 %, any "with" 15 %. The taken one's smallest gain is above zero: 70 %. Imagination on top helps in Snake (every "with" above its "alone") 70 % and hurts in Button World 90 %.

**What it would not say:** that Bob chooses goals of his own (the council, 3 of 3: "a better eater"), that his imagination is useless, or anything about new Bobs.

---
# THE GRID (30 December, 04:57; practice Bobs and check lands, not a result; `portable/studies/picture/own_eyes_out.txt`)
| 24 practice Bobs, 5 check lands | Snake, apples a life | Snake again, after Button World | Button World, hunger (less is better) | land: good fruit first minus bad first, of 100 | smallest gain over Bob himself (sizes of the spread between ordinary Bobs) |
|---|---|---|---|---|---|
| Bob himself | 6.0 | 3.4 | 11.3 | 26.8 | |
| dice | 0.3 | 0.4 | 4.0 | | |
| raw alone | 2.3 | 2.3 | 3.8 | 69.3 | -0.77 |
| raw with imagination | 9.2 | 8.9 | 9.8 | 57.3 | +0.49 |
| eyes alone | 7.1 | 1.6 | 4.4 | 40.2 | +0.22 |
| eyes with imagination | 11.9 | 3.7 | 10.2 | 34.4 | +0.36 |
| **both alone** | **10.0** | **1.1** | **4.5** | **62.5** | **+0.83** |
| both with imagination | 16.5 | 6.3 | 10.3 | 52.6 | +0.32 |

- **By the rule written before, "both alone" is taken:** the lines see his senses and his own inner state side by side, and they decide without his imagination.
- **His imagination:** laid on top it helps in Snake with every kind of lines (+4.8, +6.8, +6.6 apples) and hurts in Button World with every kind (hunger +5.9, +5.7, +5.8). The best Snake player of all has it (16.5 against 6.0).
- **A hole the rule did not ask for:** what he learned with his own eyes is nearly gone when he comes back to Snake after Button World (10.0, then 1.1). Raw lines keep it to the last digit (2.3, 2.3). So his moments of Snake are still there; it is his eyes that have changed in between, and the old lines no longer fit them. Tried next (practice): back in a body he had, he goes through his own old moments once more with the eyes he has now.
- **Guesses:** "both alone" 40 % (I put "eyes alone" first, 45 %); smallest gain above zero 70 %: came; imagination helps in Snake 70 %: came; hurts in Button World 90 %: came.

---
# NEXT STEP: does he know that he is full? (30 December, 05:05; practice; written before its runs)
**Seen:** the lines do not know how hungry he is, so a full Bob goes on wanting food. And his curiosity changes only 2 to 5 of 100 moves (one check land), because it is small beside the worth of food and pulls only at the move of this very moment.
**Two steps, the council asked for them one at a time (3 of 3, `council_far_curiosity_r1.txt`; reading: `reading_far_curiosity_2026-12-30.md`):**
- **(a) need:** the lines get everything they see twice, once plain and once times his own felt hunger. So what a move is worth may depend on his need. The multiplying is our choice; what fades and what does not is his.
- **(b) far curiosity,** only after (a): his learning progress gets a worth in the long run too. DeepSeek calls that a gift, the other two do not. Checked: Bob himself already counts his learning progress in the long run (`portable/agent.py`, his slow scorer's reward is relief + learning progress); it was the new exact learner that left it out.
Checked for (a): with it switched off nothing in a life changes. First practice Bob with it: Snake 21.0 and 21.1 after coming back, Button World 10.0.
**Rule for (a):** it stays if its smallest gain of the three worlds is not more than .1 below that of the same form without it.
**Guesses:** Snake at least as good as without: 60 %. Land score within 8 of it: 70 %. Button World hunger 6 or less: 55 %. When full he bites good fruit less often than Bob himself does: 75 %. Fewer children than without it (in this land eating while full pays in children): 60 %.

**Back in Snake (05:22, practice, 24 Bobs): the hole is closed.** When he is back in a body he had, he goes through his own old moments there once more, with the eyes he has now: Snake 10.0, then **9.4** after Button World (before 1.1); with imagination on top 16.5, then **13.1** (before 6.3); own eyes only 7.1, then 7.3 (before 1.6). Bob himself 6.0, then 3.4. Nothing else in his life changes. He does not forget Snake; his moments were always there, only his lines no longer fitted his eyes. (He is told nothing new: each body already has moments of its own, as in `worlds_v1.md`.)
**The control of the chosen form:** with the reliefs mixed up among his moments: Snake 0.7, Button World 14.6, land -4.1, 47 of 100 alive. So it is what he felt that teaches it.

**A fault found (05:23) before (a) could be read:** in 4 to 9 of 100 refits the exact worths blow up, to 16 and even 163 times the most that can be felt; it is known of this way of learning when moments are few. Repair by his own measure: no moment can be worth more than his greatest relief at every step for ever; where the lines say more, they are held ten times tighter until it fits ("held"). (a) is therefore run with and without need, both held. The rule and the guesses for (a) stay as they were written.

# STEP (b): curiosity that looks ahead (written 30 December, 05:43, before its runs; practice, check lands 77 to 81; `portable/studies/picture/far.py`)
**Found on the way (practice, five check lands, 60 Bobs, the same lives):** his own forecasts, the ones his curiosity is measured by, are hardly better than "everything stays as it is". Squared error on moments nobody of them lived, over their spread, at 2,016 steps: his own 89, all stays 89, plain lines laid through the very moments he lived **62**. At 480 steps: his own 120, all stays 89, lines 87. So here too he learns far too slowly from his own life: not only what is good, also what his moves do. A learning progress measured by such forecasts is a weak guide.
**Three kinds, all on "both alone again need held":** *near* (curiosity as today), *far* (what it would pull now gets a worth in the long run, worked out anew every 50 steps), *false* (as far, just as strong and steady, but the pulls have changed places by dice at birth: drawn to what does not interest him most).
**The judge, two of them:** how well he foretells moments he never lived, and how well plain lines laid through the moments he lived foretell them (how much his life has to teach, whoever reads it). Never curiosity collected. Told beside: which moves curiosity chose when full and hungry, meals, children, life, the fruit exam.
**Rule:** a look on lands never used is only planned if, at 2,016 steps, the life of *far* has more to teach than that of *near* and than that of *false*, in at least 4 of the 5 lands each.
**Guesses:** curiosity chooses clearly more moves when full in far than in near: 90 %. The rule is met: 25 %. Fewer good fruits in far than in near: 65 %.

# RESULTS OF STEP (a), hunger beside everything he sees (05:50; practice: 24 practice Bobs, 5 check lands)
| "both alone again", held | Snake | Snake again | Button World hunger | land score | alive of 100 | smallest gain |
|---|---|---|---|---|---|---|
| Bob himself | 6.0 | 3.4 | 11.3 | 26.8 | 68 | |
| without need | 9.5 | 7.9 | 4.6 | 58.8 | 70 | +.72 |
| **with need** | **13.7** | **16.7** | 8.0 | 57.3 | 82 | **+.91** |

**By the rule written before, need stays** (+.91 against +.72). It gives in Snake and takes in Button World, where it is still better than Bob himself.
**Guesses against what came:** Snake at least as good (60 %): yes. Land within 8 (70 %): yes. Button World hunger 6 or less (55 %): **no**, 8.0. A full Bob bites good fruit less often than Bob himself (75 %): **no**, 9.0 against 8.9 of 100 full steps. Fewer children (60 %): 2 against 3 for Bob himself, 4 without need; far too few to say.
**Read:** knowing his hunger makes him learn better, it does not make him want something else when he is full. When full he still walks, turns and digs about as before. (Bob himself was lived again on the five lands to see this; everything else in those lives came out the same as in the first grid.)

# RESULTS OF STEP (b), curiosity that looks ahead (06:02; five check lands, 60 Bobs a kind)
| | he foretells unseen moments at 480, 1,008, 2,016 steps (less is better) | plain lines through his life do | late fruit score | good fruits | alive of 60 | curiosity chose the move, of 100: full, a little hungry, hungry |
|---|---|---|---|---|---|---|
| near (as today) | 123, 106, 88 | 80, 67, 61.7 | 60.3 | 23.4 | 50 | 2, 3, 4 |
| far | 124, 103, 92 | 79, 66, 61.9 | 48.5 | 20.4 | 40 | 11, 12, 21 |
| false (pulls changed places) | 147, 117, 101 | 90, 72, 64.0 | 18.2 | 12.8 | 18 | 43, 44, 57 |

"Everything stays as it is" gives 89.
**The rule is not met: dropped.** The life of far has more to teach than that of near in 2 of 5 lands (asked: 4), than that of false in 5 of 5.
**Guesses:** curiosity chooses clearly more moves when full (90 %): yes, 11 against 2 of 100. The rule is met (25 %): no. Fewer good fruits (65 %): yes.
**Read:** a longer view gave his curiosity more to say, but nothing more to learn, and it cost food and lives. The measure under it is the weak part: his curiosity asks "do my forecasts get better?", and his forecasts are hardly better than "everything stays as it is". A curiosity can not be better than the forecasts it listens to.

# THE MATCHED CONTROL (06:10, before its run; council_exact_r2.txt: ChatGPT asked for it)
The chosen copy differs from Bob himself in several things at once: what the lines see, hunger beside, his memory gone through again, his imagination left aside, and that the worths are solved at once ("exact"). So "slow": all the same, only that the lines are learnt by small steps, as his own scorer learns: for each of the last 50 steps the moment itself and 16 from his memory; back in a body he had, once through all he lived there. Three step sizes (.03, .1, .3); the one with the largest smallest gain counts, so that the control gets its best chance.
**What it decides:** may we say that working it out *exactly* does it? Only if the exact one is better than the best slow one in the three worlds taken together (its smallest gain larger, and better in at least two of three). Otherwise the words are: straight lines on what he sees, feels and lived, learnt directly from his relief, do it, however they are learnt.
**Seen before writing this (one practice Bob, 990000):** Snake, Button World, Snake again: slow .03: 15.6, 3.8, 12.6; slow .1: 20.3, 5.9, 20.4; slow .3: 12.8, 8.8, 25.9; exact 21.0, 7.7, 18.8. So the slow one may well be as good.
**Guesses:** the best slow one is as good as the exact one by the rule above: 60 %. The chosen form with mixed-up reliefs is worse than Bob himself in all three worlds: 85 %.

# STEP (c): what should his curiosity listen to? (30 December, 06:39; practice; written before its run)
**Looked first in 53 lives already lived** (five check lands, the chosen copy, curiosity as today; `council_exact_r2.txt`: DeepSeek asked for this cheap step). For each kind of moment (8 situations x 4 moves) and stretch of 300 steps: how much did the stretch teach (lines through his life, every moment left out of its own fit)? Two halves of the same moments agree on it at .49 (rank), so there is something to find. Which sign, known before the stretch, goes with it (+- .03 to .04, 102 stretches):

| his curiosity's pull of today | progress so far, measured with lines | how rarely he tried it there | how wrong he still is | **how unlike all his own tries of that move the moment is** |
|---|---|---|---|---|
| **-.03** | +.11 | +.15 | +.15 | **+.22** |

**So his curiosity of today does not know where there is something to learn.** My proposal (better forecasts under the same progress) is only a weak compass; unlikeness is twice as good, and still weak. It is old: Li, Littman, Mansley 2009 with this very learner; Henaff and others 2022.
**The council (3 of 3; Grok still at its limit): this is a NEW WISH, not the old one with better ears.** From "am I getting better at this?" to "have I lived anything like this?". It names no food, place or thing, but we would be choosing it. **So whatever comes, it goes into no Bob without the creator's own yes.** It is only looked at here, in a copy on the check lands.
**The copy, "new":** his own curiosity stays; beside it unlikeness gets a worth in the long run by the same exact learner, afresh every 50 steps, on the mean of his moments as strong as his own pulls were.
**Its twin, "nothing"** (made anew on the council's word, 3 of 3): the very same numbers of unlikeness, fading as fast, but handed to his moments in the order of a direction thrown by dice at birth.
**The rule (ChatGPT asked for a least size):** a look on new lands is only proposed if at 2,016 steps his life teaches more (lines on moments nobody of them lived) than near and than nothing, by 2 of 100 or more on the mean and in at least 4 of 5 lands each, and at most 5 of 60 more die than near.
**Guesses:** the rule is met: 25 % (ChatGPT 40, Gemini 55 to 65, DeepSeek 15). It teaches more than near at all: 60 %. More than 5 more die: 50 %.

# RESULTS OF THE MATCHED CONTROL (06:47; practice: 24 practice Bobs, 5 check lands; `own_eyes_out.txt`)
| hunger beside, both seen, decides alone | Snake | Snake again | Button World hunger | land score | alive of 100 | gains in sizes of Bob's spread: Snake, buttons, land; the least |
|---|---|---|---|---|---|---|
| Bob himself | 6.0 | 3.4 | 11.3 | 26.8 | 68 | |
| solved at once (the chosen copy) | 13.7 | 16.7 | 8.0 | **57.3** | 82 | +1.6, +0.9, +7.0; **+.91** |
| by small steps, .03 | 16.9 | 17.0 | **4.2** | 28.8 | 58 | +2.3, +2.0, +0.5; +.46 |
| by small steps, .1 | **18.1** | **17.8** | 6.1 | 29.4 | 50 | +2.5, +1.4, +0.6; +.60 |
| by small steps, .3 | 14.3 | 15.4 | 7.5 | 30.6 | 67 | +1.7, +1.1, +0.9; +.87 |
| solved at once, reliefs mixed up | 1.5 | 1.3 | 18.1 | -5.5 | 45 | worse than Bob himself in all three |

**By the rule written before: we may NOT say that solving it exactly does it.** The best slow one (.3) has nearly the same smallest gain (+.87 against +.91) and is better in two of three worlds. The words are: *straight lines on what he sees, on his inner state and on his hunger, learnt directly from his own relief and his own memory, do it, however they are learnt.* The council's control was needed: without it I would have written the wrong reason.
**But the land is different:** there small steps bring hardly anything (29 to 31 against 57). A life there is short and has about twenty meals; there it matters that nothing of them is wasted.
**Guesses:** the best slow one as good by the rule (60 %): yes. Mixed-up reliefs worse than Bob himself everywhere (85 %): yes.
**What it says about Bob himself:** in Snake and in Button World it is not that he learns by small steps. The same small steps on lines that see his senses, his state and his hunger, without his three imagined moves, eat three times as many apples in Snake.

# RESULTS OF STEP (c), drawn to what is unlike anything he tried (06:54; practice, five check lands, 60 Bobs a kind; `far_out.txt`)
| | lines through his life foretell unseen moments at 480, 1,008, 2,016 steps (less is better) | late fruit score | good fruits | alive of 60 | curiosity chose the move, of 100, when full |
|---|---|---|---|---|---|
| near (as today) | 79.5, 66.9, 61.7 | 60.3 | 23.4 | 50 | 2 |
| **new** (drawn to the unlike) | 78.3, 66.5, 61.9 | 57.1 | 22.6 | 45 | 10 |
| nothing (its twin) | 82.1, 67.5, 62.6 | 44.9 | 20.0 | 36 | 9 |

**The rule is not met: dropped.** His life teaches no more than that of near (61.9 against 61.7). It is the least harmful pull so far, and better than its twin in the fruit exam and in lives, but not a gain.
**Guesses:** the rule is met (25 %): no. It teaches more than near at all (60 %): no. More than 5 more die (50 %): no, 5.

**Why three curiosities in a row brought nothing: looked for the ceiling (06:54, `curiosity_look/floor.py`).** Straight lines through ONE life leave 62 of 100 unforetold; through ALL ten or eleven lives of the same land 56. So even ten times as much life teaches such lines only 6 more. Where he goes can hardly matter, he meets most of what there is on his way to food. Lines that may bend (squares) are worse than straight ones after one life (69) and better after ten lives (51).
**Read:** on the paths these Bobs take there is little left for a curiosity to find in one life (ChatGPT: the experiences collected so far tell little; that is not proof that nobody could collect better ones). What is missing is not a better curiosity but (1) a world in which more can be found out, and (2) more life than one: what ten lives know together no single one can know. That is what learning from others is for. Both are the creator's to decide; nothing of it is built.

# A WHOLE LIFE, WITH CHILDREN (written 07:16, before looking; practice, check lands 77 to 81 only)
So far the copy lived 2,016 steps in the land. The land itself judges by children (`fifth_number_v1.md`). So: 8,000 steps, children live too and are of their parent's kind (`whole_life.py`). First 12 newborns of one kind on an empty land: Bob himself; *late*, the ones the land chose (trust 1.43); the copy; small steps. Then, 48 on a land, 12 of one kind among 36 of another: copy among late, late among late, late among copy, copy among copy. Five lands: a hint, no word is tied to it, nothing is chosen by it.
**Not asked of the council:** no new form and no new way of asking; the neighbourhoods are those they saw on 29 December.
**My guesses:** alike: the copy has more children than Bob himself 85 %; more than late 55 %; small steps fewer than late 60 %. Mixed: a copy among late ones has more children than a late one there 55 %; a late one among copies fewer than among his like 55 %.

## What came out, and it is a warning (07:39; five check lands, a hint)
| 12 of one kind on a wide empty land, 8,000 steps | children of 100 | steps lived | good meals, first 2,000 steps |
|---|---|---|---|
| Bob himself | 87 | 4,215 | 42.1 |
| *late*, the ones the land chose | **210** | 4,677 | 58.6 |
| **the copy** | **55** | 4,654 | 36.3 |
| small steps | 73 | 2,995 | 34.4 |

| 48 on a land, 12 of one kind among 36 of another | children of 100 | steps lived | meals |
|---|---|---|---|
| late among late | 51.6 | 2,666 | 25.2 |
| **copy among late** | **1.7** | 1,615 | 14.0 |
| late among copy | 128.3 | 3,505 | 34.6 |
| copy among copy | 10.0 | 2,274 | 19.7 |

**The copy that is so much better in the fruit exam (57 against 27) has fewer children than Bob himself and would be thrown out by the land at once.** He lives as long as any, but eats less. My guesses were wrong in four of five (more children than Bob himself 85 %: no; more than late 55 %: no; a copy among late more than a late one 55 %: no; a late one among copies fewer than among his like 55 %: no; small steps fewer than late 60 %: yes).
**So the line "the land: better" of the draft test would have said yes where the land itself says no.** The exam asks: which fruit does he reach first, when he is asked while hungry. It does not ask: does he live well.

**What may be behind it (written 07:39, before looking).** A child is born of fat, and fat comes only from eating beyond being full (`growing.py`). Nobody tells a Bob how much fat he has; relief is nothing when he is full. The copy sees his hunger beside everything, so he can learn the truth of what he feels: when I am full, a fruit brings me nothing. Bob himself and *late* do not tell the two apart and go on eating. If that is it: (1) the copy bites far less often when full; (2) the same copy without hunger beside has more children than the copy.
**The look:** the same lives again, counting at which hunger he bites and how much fat he puts on; one kind more, *plain* (the copy without hunger beside). `whole_life.py run 10 alike`, `show counted`.
**Guesses:** (1) of his good bites the copy takes less than half as large a share when full (hunger under .05) as late does 75 %. (2) 75 %. Plain has more children than Bob himself 65 %, than late 25 %.

## The look: at which hunger does he bite? (07:48; the same lives, `whole_life_out.txt`)
| 12 of one kind | good bites in 100 steps: full / a little hungry / hungry | of his good bites, when full | fat put on in 1,000 steps | children of 100 | steps lived |
|---|---|---|---|---|---|
| Bob himself | 2.5 / 3.2 / 1.7 | 15 of 100 | 1.5 | 87 | 4,215 |
| late (trust 1.43) | 6.5 / 3.4 / 1.5 | 37 | 2.6 | 210 | 4,677 |
| **the copy, with hunger beside** | **0.8** / 2.6 / 1.9 | **6** | 1.1 | **55** | 4,654 |
| **plain: the same copy without hunger beside** | 6.5 / 3.7 / 1.5 | 38 | 2.9 | **263** | **5,360** |
| small steps, with hunger beside | 3.6 / 3.2 / 1.3 | 22 | 1.6 | 73 | 2,995 |

Full = hunger under .05, hungry = .3 and more. In all five lands plain has more children than late, Bob himself and the copy.
**It is that.** The copy found out something true: when I am full, a fruit brings me nothing. So he leaves it. But his body lays up what he eats beyond being full, lives on it in winter and has its children from it, and **nobody ever told him, and no sense of his says so.** The one who does not tell full from hungry goes on eating and does better at everything the land counts.
**Guesses:** (1) less than half as large a share when full as late, 75 %: yes (6 against 37). (2) Plain more children than the copy, 75 %: yes. Than Bob himself, 65 %: yes. Than late, 25 %: yes, and I did not believe it.
**What it means for us**
- My rule for choosing the form (Snake, Button World, fruit exam) did not ask the land's own question. By it "hunger beside" stayed. It must not be the only judge again.
- A truer picture of what he feels made him do worse, because he feels only half of what his body does. That is no fault of his learning. It is a gap in his body: **he has fat and does not feel it.** Whether he may feel it is a new feeling, so it is the creator's to decide. Without it, the honest form for the land is plain.
- Five practice lands, a hint. The draft of the counted test changes only after the council has spoken.

## Two controls the council asked for (written 07:52, before looking)
ChatGPT, Gemini, DeepSeek (`council_fat_r1.txt`): the reading is likely right, but first rule out that more numbers beside make him learn worse in general, and ask the same Bob in the same moment, full and hungry. DeepSeek's other worry, that one kind eats the food of the other, does not touch the first table: there every kind lived alone among its like.
1. ***wrong*:** the copy with just as many numbers beside, but the hunger in them is that of some other moment of his. If only the number of numbers did it, wrong has as few children as the copy.
2. **The same moment asked:** whenever a good ripe fruit is one step away, his lines are asked, in that very moment, with hunger 0, .3 and .6.
**Guesses:** wrong has more children than the copy, nearer to plain than to the copy 65 %. The copy, full: with hunger 0 his lines take the fruit less than half as often as with .6: 80 %.

## The two controls (08:01; the same 60 lives and 5 more kinds of 12, five check lands; `whole_life_out.txt`)
| 12 of one kind | children of 100 | steps lived | good bites in 100 steps when full |
|---|---|---|---|
| the copy, his own hunger beside | 55 | 4,654 | 0.8 |
| **wrong: as many numbers beside, but the hunger of some other moment** | **278** | 5,609 | 5.9 |
| plain, no hunger beside | 263 | 5,360 | 6.5 |

| a ripe good fruit one step away, he is full (1,861 times for the copy, 6,745 for plain) | his lines take it, had he felt 0 | .3 | .6 |
|---|---|---|---|
| **the copy** | **14 of 100** | 61 | **69** |
| plain | 64 | 64 | 64 |
| wrong | 58 | 62 | 61 |

**So it is not the number of numbers. It is the true hunger in them:** the very same moment, the very same fruit, and he goes or does not go by how hungry he feels. (Asking did not change the lives: the copy's and plain's come out the same as before, body for body.)
**Guesses:** wrong has more children than the copy, nearer to plain, 65 %: yes. With hunger 0 less than half as often as with .6, 80 %: yes (14 against 69).
**In one sentence:** he learned exactly what his hunger could teach him, and what keeps his kind alive is something his hunger does not tell.
Five practice lands, a hint; the counted test must ask it anew.

## Next look, practice: the copy without hunger beside among the ones the land chose (written 08:01, before looking)
12 of one kind among 36 of another, 48 on a land, as before: *plain* among late, *late* among plain, plain among plain; late among late is there (51.6). `whole_life.py run 10 mixed2`.
**Guesses:** a plain one among late ones has more children than a late one there (51.6) 60 %; a late one among plain ones has fewer than among his like 55 %.

**Results (08:15; five check lands, `whole_life_out.txt`):**
| 12 of one kind among 36 of another | children of 100 | in the five lands | steps lived |
|---|---|---|---|
| late among late | 52 | 8, 58, 75, 58, 58 | 2,666 |
| **plain among late** | **85** | 83, 117, 67, 75, 83 | 2,995 |
| late among plain | 38 | 50, 25, 50, 33, 33 | 2,635 |
| plain among plain | 63 | 50, 50, 75, 67, 75 | 2,737 |
| (the copy with hunger beside, among late) | 2 | 0, 0, 8, 0, 0 | 1,615 |

**Guesses:** both came (60 % and 55 %). A few copies without hunger beside, born among the ones the land had chosen over 42 generations, had more children than those did there, in four of five lands. A few chosen ones among copies had fewer than among their like. So where the copy with hunger beside would be thrown out at once, this one would likely be let in. He inherits nothing for it; it is all learned in his own life. A hint from five practice lands; nobody was bred here.

**The picture:** `own_eyes_v1.png` (`whole_life_picture.py`). **Seen beside it:** the ones the land chose over 42 generations take 37 of 100 of their good bites when full, Bob himself 15. So what the land chose looks here like what the copy without hunger beside does in one life: he goes on eating. That may be a part of why the land took the trust; it was not tested.

## What does he do instead? (written 08:42, before looking; only watched, nothing changed)
On 29 December the creator asked to watch what Bob does when he is full (`stays_full_v1.md`: he wanted nothing). The copy that sees his hunger is the first who truly leaves the food then. So he has free time. The same whole lives again (`leisure.py`), every step of every body written down by how hungry he was: does he go to cells he never stood on, does he bury fruit, does he stay near others?
**Guesses:** when full, he steps onto a new cell clearly more often than when hungry (in at least 4 of 5 lands) 50 %. When full, more often than plain when full 55 %. He buries fruit when full more often than plain when full 45 %. Something in his free time that looks like a wish of his own: 7 %.

**What came out (08:49; `leisure_out.txt`, five check lands):**
| in 100 steps while full | Bob himself | plain | the copy that sees his hunger |
|---|---|---|---|
| goes a cell on | 81 | 81 | **60** |
| onto a cell he never stood on | 35 | 40 | **26** |
| buries a fruit | .36 | .48 | .64 |
| eats a good one | 2.4 | 6.0 | .8 |

**He rests.** When he knows that he is full he goes less, sees fewer new places, and in more than a third of his steps presses the fourth move, nearly always where there is nothing to dig, take or bury. He buries a little more, but that comes with pressing it more often. **Guesses:** more new cells when full than when hungry in 4 of 5 lands: no (3 of 5). More than plain: no. Buries more than plain: yes. A wish of his own: no.
**Read with `stays_full_v1.md`:** the better he learns from relief alone, the more he rests when nothing hurts. A creature that is moved only by what it lacks wants nothing when it lacks nothing, and a better learner only makes that plainer. So better learning will not by itself bring a wish of his own. Practice, a hint.
