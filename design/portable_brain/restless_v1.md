# How restless should a mind be? (written 29 Dec 2026, 05:47, before the first life; looks, no test)

**Status: both parts done and counted twice (29 Dec), see the end.** Stumbling brings the first lesson; over generations neither the calm nor the restless win.

**Why.** `earth_smell_v1.md` and `new_acl_v1.md` end at the same place: Bob learns from what happens to him, but the first time hardly ever comes. Asked how a mind gets its first lesson if nobody gives it, the creator answered: through the consequences of its own actions; "Knowledge can start empty. The ability to learn cannot." My addition: it also has to stumble, to do now and then something that makes no sense yet. Nobody should write when; children could be a little more or less restless than their parent, and life and death decide. The creator, 29 Dec, about 05:42: "Yes i like it".

**This is a copy.** The growing land keeps its laws, the main Bob is not changed.

**A correction first.** I told the creator that every Bob has the same urge to try. That holds for the main Bob. In the growth test (`long_look_v1.md`, still running, no build read) children already differ in one half of it: how strongly **curiosity** pulls them. What is the same for all is the other half, moves without any reason. Today's Bob makes none. That half is what is asked here.

## What restlessness is
One number: of 100 moves, how many are thrown by dice, each of the four as likely as the others. The rest he chooses as always. It says nothing about food, places, others, or about when.
**What we write in, said openly:** that a stumble is one single move by dice; the range; how far a child may differ.

## 1. One life: does it bring the first lesson, and what does it cost? (`restless.py run`)
24 new lands (820 to 843), 8,000 steps, 48 first ones, all built like the first parent; in every land 12 each with 0, 2, 6 and 18 stumbles of 100 moves, places by dice. Children get their parent's number unchanged. Read are the first ones only, always inside the same land, 99 of 100 over lands, each group against 0.
A *first lesson* = he digs up good food that has lain there 3 steps or more. A *chance* = he stands on such food with an empty pouch.
- **"Stumbling brings the first lesson":** more Bobs had one, clear, in at least one group.
- **"He uses it":** and in that group, of the chances after his first lesson, he digs more often **by his own choice**, clear.
- **"It pays":** he lives longer or more of them have a child, clear, and neither is clear the other way. **"It costs him":** the other way round.
- Not readable: fewer than 20 lands, or the computer's limit of bodies reached in more than 3.

**Counted beforehand, against my own idea:** a Bob without a lesson has about 9 chances in his life and digs at 7 of 100. With 18 stumbles of 100 it would be about 10 of 100: a first lesson for about 60 of 100 Bobs instead of 46. So dice alone help little, and 18 senseless moves of 100 are dear.

## 2. Many generations: what do the lives choose? (`restless.py people`)
32 new lands (850 to 881), 120,000 steps (about 27 generations), 48 first ones built like the first parent, each with a restlessness thrown by dice between 0.5 and 20 of 100 moves (as many between 0.5 and 1 as between 10 and 20). A child gets its parent's number, moved a little by dice (15%, as in the long look), between 0.1 and 50. Everything else is passed on unchanged. No price, no score.
**Luck** is told apart as in the long look: the same family tree, the first ones' numbers dealt again among them and every change thrown again, 2,000 times. Beside it a number "nothing", thrown and passed on in the same way and never read.
Read: the restlessness of the bodies of the last tenth of the time, in doublings, the mean over the lands that live on, beside the middle 99 of 100 of the dice.
- **"The restless left more children"** or **"the calm left more children":** outside the dice, above or below.
- Nothing clear: "we cannot say". Not: "it does not matter".
- Not readable: "nothing" is clear; fewer than 12 lands live on; the limit of bodies reached in more than 4.

Part 2 runs whatever part 1 says. Both start when the growth test is done.

## My guesses, before
| | |
|---|---|
| Stumbling brings the first lesson: at 18 of 100 | 65% |
| the same at 2 of 100 | 5% |
| He uses it, in any group | 15% |
| It pays, in any group | 8% |
| It costs him: at 18 of 100 / at 6 / at 2 | 75% / 30% / 6% |
| The calm left more children | 60% |
| The restless left more children | 8% |

## What comes after
If the calm win, moves without a reason are not how a mind finds its first lesson in this land. Then the trying has to come from Bob himself, from where he is curious, and the growth test tells which way the lives moved that. If the restless win, how a stumble looks could differ from child to child too. Either way it is talked over with the creator first.

## Prior work
Nothing here is claimed as new. Learning agents that move by dice now and then: the oldest way of exploring there is (textbook, from memory). Learning rules evolved in simulated bees, which gave different levels of trying: Niv, Joel, Meilijson & Ruppin 2002 [search summary]. Animals: persistence and trying different movements go with finding new ways to food (`acl/docs/research/first_lesson_2026-12-29.md`).

## Part 1, what came out (29 Dec, 13:28)
24 lands, 1,152 first ones, the limit of bodies never reached. `portable/studies/growing/restless_life_out.txt`; counted a second time with code written before any result (`restless_second.py`): the same numbers, the same words.

| Stumbles of 100 moves | 0 | 2 | 6 | 18 | 18 against 0 |
|---|---|---|---|---|---|
| had a first lesson, of 100 Bobs | 35 | 36 | 42 | **54** | +19 [+8, +30] **clear** |
| his age at it, steps | 1,413 | 1,294 | 1,293 | 1,017 | -396 [-722, -91] clear |
| of 100 chances after the lesson, digs by his own choice | 11.6 | 11.8 | 12.8 | 16.1 | +4.5 [-1.0, +10.5] |
| meals from the ground in a life | 0.9 | 0.9 | 1.2 | 1.7 | +0.8 [+0.3, +1.2] clear |
| steps lived | 2,050 | 2,139 | 2,202 | 2,145 | +95 [-363, +544] |
| had a child, of 100 | 9.7 | 8.0 | 8.3 | 6.3 | -3.5 [-9.7, +2.1] |

- **"Stumbling brings the first lesson": yes,** with 18 stumbles of 100 moves. With 2 and 6 nothing is clear.
- **"He uses it": no, open.** After his first lesson he digs a little more often by his own choice, but it is not clear.
- **"It pays": no. "It costs him": no.** Nothing is clear in steps lived or in children. That surprised me: nearly one move in five thrown by dice, and he does not live clearly shorter. A loss or gain of about a fifth could hide here.

**In plain words:** stumbling opens the door, sooner and for more of them. Hardly anybody walks through it. The first lesson was never the only thing missing: one good meal from the ground does not make digging a habit. (A meal must be found again at the right moment, with an empty pouch, on the right cell; he has about eleven such chances in a life.)

**Guesses:** brings the first lesson at 18: 65% (yes), at 2: 5% (no). Uses it 15% (no). Pays 8% (no). Costs him at 18 / 6 / 2: 75, 30, 6% (no, no, no: wrong on the first).

## Part 2, what came out (29 Dec, 16:47)
32 lands, 29 live on, 23 to 30 generations, the limit of bodies never reached: readable. `restless_people_out.txt`, counted a second time by `restless_second.py` with its own dice (`restless_people_second_out.txt`): the same.

| In doublings, mean over 29 lands | what came | by luck alone, 99 of 100 | lands above the middle of their luck |
|---|---|---|---|
| **restlessness** | -0.12 (2.9 of 100 moves; they began at 3.2) | -0.80 to +0.73 | 15 of 29 |
| "nothing" (never read by anybody) | +0.19 | -0.79 to +0.76 | 16 of 29 |

- **Neither word. "We cannot say".** It went no further than a number that nobody reads.
- **How small a pull could hide here:** one that moves the mean by less than about 0.8 doublings (1.7 times as restless, or as calm) in 27 generations. A strong pull would have been seen. This is not "it does not matter".
- It fits part 1: there too nothing was clear in steps lived or in children.
- In single lands it went far both ways (from 11 times calmer to 4.6 times more restless). That is what luck does in a small people of about 19: one land alone would have told a story, and a false one.

**Guesses:** the calm left more children 60%: no. The restless 8%: no. I had been fairly sure that senseless moves are dear. In this land they are not clearly so.

**What the two parts say together:** dice bring the first good meal from the ground sooner. It becomes no habit, so it brings no children, so life has nothing to choose by. What is missing is not the first lesson. It is that one good meal stays and grows into something he can do. The hunting Bobs (`bob_hunts_v1.md`) ask that next. As said before: what comes after is talked over with the creator first.
