# Newborn Bobs in the hunting land (written 29 Dec 2026, 16:14, before the first life; looks, no test)

**Status: done and counted twice (29 Dec, 17:06), see the end.** He becomes better at it, clearly, by meeting animals, and very little: 2 of 100 chases instead of half a one. He does not hunt.

**The creator, 29 Dec, about 16:08,** asked whether to put newborn Bobs into the separate hunting land and see if they learn: "Yes i want new Bob there". The wish behind it, 12:13: "something difficult at first, but learnable, where repeated attempts gradually turn failure into success."

**This is a copy.** The growing land keeps its laws, the main Bob is not changed. Land and animals are those tried with walkers this morning (`hunting_sketch_v1.md`): 31 x 31 cells, 12 first ones, an animal walks in about every 50 steps, runs away from whoever comes within 2 cells, answers one step late, and is a meal nearly three times a fruit. New is only that an animal **smells**, by the same law as a ripe fruit, of a smell thrown by dice for each land. Nobody tells Bob that it can be eaten, that it flees, or that it is one and the same animal that moved. Nothing new is put into Bob.

## The question
Does he, after many failures, become better at catching than he was as a newborn? And if so: because he met animals, and because he found out how they run?

## How it is asked (`portable/studies/new_acl/bob_hunts.py`)
48 new lands (900 to 947), 8,000 steps. The same lands and the same newborn brains, all built like the first parent, seven times:
| | |
|---|---|
| **law** | as told |
| dice | a frightened animal runs any way, by dice: nothing to learn about how it runs |
| none | no animals |
| still | law, a Bob without curiosity |
| liar | law, but he feels the hunger of another body |
| newborn | law, a Bob who never learns |
| random | law, moves by dice |

**The chase.** At birth and at the ages 500, 1,000, 2,000 and 4,000 a copy of him stands in a copy of his land as it is then, alone and hungry (.6), with one animal 4 to 6 steps away that runs by the law, and no ripe fruit within 8 cells. 25 steps; 20 such chases, the same 20 at every age and in every arm. If he starves in a chase (two bad fruits on the way), it is over and lost. (Added 16:18: the first program fell over exactly that and was stopped after two minutes; four finished lives, in which it did not happen, stay; no result was read.) He does not learn in them and curiosity is silent there: what is asked is what he can do, not what he tries. Then his own life goes on. For scale the hunters written by us run in the same chases.

## The words (99 of 100, whole lands thrown again)
"Grown" = 2,000 steps old, about a middle life.
- **"He becomes better at hunting":** grown, he catches clearly more of 100 than the same Bobs did at birth, and clearly more than moves by dice.
- **"By meeting animals":** and clearly more than the grown ones of the land without animals.
- **"He knows how they run":** and clearly more than the grown ones whose animals ran by dice.
- **"It pays in his life":** after his first 1,000 steps he catches clearly more animals in 1,000 steps than those who never learn and those who move by dice.
- Not readable: fewer than 100 grown ones in "law", or the computer's limit of bodies reached in more than 5 of its lands.

Read beside it, no line: the other ages; still and liar; how near he comes; steps lived and children.

**Said openly:** only who lives 2,000 steps is asked as a grown one. Against his own birth that is fair, the same Bobs are compared. Against the other arms it is not quite: there others may have lived so long. An animal is rare: a body meets one now and then and steps on about one in 1,000 steps by accident. So most Bobs have only a few successes to learn from.

## Guesses (16:14)
| | |
|---|---|
| he becomes better at hunting | 35% |
| by meeting animals | 25% |
| he knows how they run | 7% |
| it pays in his life | 30% |
| grown, he catches fewer than the hunter who only runs straight at the smell | 80% |

If he fails, three reasons are to be told apart: he does not know that it is food (he does not go for it at all), he goes for it but loses it (he does not know how it runs, or forgets where it was), or he met too few.

---

# What came out (29 Dec, 17:07)
48 lands in each of the seven arms, the limit of bodies never reached, 448 grown ones in "law": readable. `bob_hunts_out.txt`; the second program, written before any result, gives the same numbers and the same four words (`bob_hunts_second_out.txt`).

| Caught, of 100 chases | law | animals ran by dice | no animals | no curiosity | liar | never learns | moves by dice |
|---|---|---|---|---|---|---|---|
| at birth | 0.5 | 0.6 | 0.5 | 0.5 | 0.5 | 0.5 | 1.8 |
| 1,000 steps old | 2.3 | 2.3 | 1.5 | 2.1 | 0.8 | 1.0 | 1.5 |
| **2,000 (grown)** | **2.3** | 3.0 | 1.2 | 3.1 | 1.6 | 2.0 (28 Bobs) | 1.5 |
| 4,000 | 3.8 | 3.9 | 2.0 | 3.8 | 1.9 | 2.9 (7 Bobs) | 1.0 |

Hunters written by us: straight at the smell 6.8, remembering it 11.5; straight with eyes 8.6 and 15.4.

| The word | | |
|---|---|---|
| **he becomes better at hunting** | **yes** | +1.8 [+1.3, +2.3] against his own birth, +0.6 [+0.1, +1.1] against moves by dice |
| **by meeting animals** | **yes** | +1.1 [+0.5, +1.7] against grown ones of the land without animals |
| **he knows how they run** | **no** | -0.6 [-1.3, -0.03]: those whose animals ran by dice are even a little better |
| **it pays in his life** | **no** | after the first 1,000 steps 1.58 animals in 1,000 steps, who never learns 1.51 (+0.07 [-0.39, +0.62]) |

"Moves by dice" is taken from all its Bobs at birth (1.75), because dice do not grow older; both programs do so. Against the dice of the same age the gap would be larger.

**The yes is small.** He wins 2 of 100 chases, dice nearly 2, the simplest hunter 7. If he were a cat, nobody would call it hunting.

**Which of the three reasons?** (`bob_hunts_near.py`, asked after the count, no line)
- **He does not go for it.** The nearest he comes in a chase is 3.5 steps on average, no nearer than dice (3.4); the simplest hunter 2.7. Within one step or caught: grown 4.8 of 100, dice 5.9.
- **What he has learned is the last step.** Of the chases in which he came within one step he won 49 of 100; at birth 19, dice 30. (Few cases, no line.)
- **Not too few meetings:** half of those who lived 2,000 steps caught five animals or more in their life, only 5 of 100 none.

So a caught animal teaches him: when it is under my nose, take it. It does not teach him: that smell over there is worth walking to. That is the same as with the food in the ground (`restless_v1.md`): one good meal does not grow backwards into the way that led to it.

**Seen beside, hints only.** Without curiosity he is as good, at 2,000 steps a little better (+0.7, just clear, one of many comparisons). Animals feed the people: with them 44 of 48 lands live on, without 28. Never learning is deadly: 983 steps of life instead of 3,243.

**Guesses:** better 35% (yes), by meeting animals 25% (yes), knows how they run 7% (no), pays 30% (no), fewer than the straight runner 80% (yes).

**Added after `reach_v1.md` (29 Dec):** if the animal stands still, grown Bobs do go to it: 29 of 100 from 3 steps (9 with nothing there), 9 of 100 from 5 (3). So "that smell over there is worth walking to" is not wholly missing, as I wrote above; it is weak and grows thin just where a running animal stays.
