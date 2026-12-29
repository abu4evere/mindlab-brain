# What lies in the ground smells of earth (v1, 28 Dec 2026)

**Status: written before the first Bob of these lands. A look, no test.** A copy of the growing land with one law more; the growing land itself, the big run in it and Bob are as they were. The creator, 28 Dec, asked whether to test this in a copy: "Yea why not".

## The question
A fruit in the ground under Bob smells the same to the last digit as a ripe fruit right ahead of him (`roundtable_place_2026-12-28.md`). In the first case digging feeds him, in the second a step. On buried good food he uses the pouch move 10 to 12 of 100 moments, elsewhere 25. **If the two smell different, does he find out by himself to dig, and does he then use what he hid?**

## The law (`portable/studies/reach/earth.py`)
Whatever lies in the ground smells half of what it is and half of earth, as strong as before. It is the same rule by which a body smells half of bodies and half of itself. What earth smells like is thrown by dice for every land, over the same six receptors, and it is the same for good and bad fruits. Nobody is told what it means.
**What it does not mend, said openly:** a fruit in the ground right ahead still smells like one under him (0.71 cells from each side of his nose, both). So "earth and fruit" can mean dig or first one step. He can find out by trying.

## The lands
24 lands (700 to 723), 12,000 steps, each lived three times: as it is, with earth, and by bodies that move by dice. 48 first ones each, all today's Bob ("told small", 16 steps), newborn, the same ones in the first two. Bobs' dice: 5,000,000 + 10,000 x land + name.

## What is read (`earth.py show 700 724`), differences inside each land, 99 of 100 intervals over lands
1. Pouch empty, a good fruit under him that has lain there 3 steps or more: of 100 such moments, how often the pouch move. Beside it the same where nothing lies under him, and where a bad one lies.
2. Of 100 of his own hiding places still there after 100 steps: how many he digs up himself. Beside it random moves in the same land.
3. How often he comes back to them, beside places on his way and where he ate.
4. Steps lived, children.

**The words that go with it:**
- **"He finds out what the earth smell means"** only if 1 is clearly more with earth than as it is, and with earth clearly more on good food than on nothing. If the pouch move goes up everywhere, it is no finding out.
- **"He uses what he hid"** only if 2 is clearly more than as it is and clearly more than random moves.
- **"He comes back for it"** only if 3 is clearly more than as it is.
- **"It pays"** only if steps lived or children are clearly more.
- 1 not clear: "the smell was not what kept him from digging, or he meets it too seldom to learn it" (he stands on buried good food about once in 500 steps).

**When nothing may be read:** fewer than 20 of the 24 lands done; the computer's limit of bodies reached in more than 3. About 20 rows, so one can look clear by luck; only the four above are used for the words.

## Guesses (18:36, before the first Bob; the first three were told to the creator before their yes)
Finds out what it means 60%. Uses what he hid 35%. Comes back for it 5%. It pays 10%.
Against me: he meets it seldom. For me: whoever buries a fruit smells earth and fruit under him at once, and digging then feeds him; that lesson comes often.

## Checks before the start
Without the law the land is the old one: counting changes nothing (land 77, 150 steps, the same lives). With it, a ripe fruit smells as before and a buried one differently (`earth.py check`).

## What comes after
If he finds out: the creator decides whether the growing land gets this law for the next big run. If not: what he expects from the dig when he stands there is looked at next, nothing is changed.

## What came out (29 Dec, 00:14)
`portable/studies/reach/earth_out.txt`; all 24 lands, the limit of bodies never reached; counted a second time from the stored lives with separate code: the same.

| Mean over 24 lands | as it is | **with earth** | random moves | earth minus as it is |
|---|---|---|---|---|
| pouch move of 100 moments, good food under him | 9.0 | **11.4** | 24.1 | +2.4 [+0.4, +4.4] |
| the same, bad food under him | 12.0 | 11.7 | 24.5 | -0.3 [-2.2, +1.6] |
| the same, nothing under him | 22.6 | 22.5 | 25.0 | -0.1 [-1.1, +0.9] |
| of 100 old hiding places, dug up by himself | 8.3 | 8.4 | 7.5 | +0.1 [-1.5, +1.6] |
| comes back there, of 1,000 steps | 0.74 | 0.72 | 1.31 | -0.02 [-0.11, +0.06] |
| steps lived, first ones | 2,260 | 2,266 | 1,117 | +5 [-107, +123] |
| children of a first one | 0.19 | 0.16 | 0.00 | -0.02 [-0.07, +0.03] |

- **"He finds out what the earth smell means": no.** He digs a little more on good food than without the smell, clear by the line, but still only half as often as where nothing lies under him (-11.1 [-12.5, -9.8]). The line asked for more, not less.
- **"He uses what he hid": no. "He comes back for it": no. "It pays": no.**
- Something small did reach him: without the smell he digs less on good food than on bad (-3.0); with it no longer (-0.4; the difference +2.7 [+1.0, +4.6]).
- **Guesses:** finds out 60%: did not come, and it was my surest one. Uses it 35%, comes back 5%, pays 10%: did not come.
- So "the smell was the same" was at most a small part of what keeps him from digging. In a whole land all Bobs together stand on buried good food 580 times and dig there about 65 times: about one lesson in a life. Next, as written above: what he expects from the dig when he stands there. Nothing is changed.
- For the creator to decide: whether the growing land gets this law. My advice after this: no, it buys nothing yet.

## What he expects from the dig (29 Dec, 00:37; `portable/studies/reach/expect.py`, `expect_out.txt`; check lands 77 and 78, with the earth smell; only looking)
His own guess, read out just before he moves: how much hunger each move takes away in this very step (hundredths of a whole hunger), after his first 1,000 steps.
| Pouch empty, and | moments | he digs, of 100 | he expects from the dig | the dig really gives | he expects from walking on |
|---|---|---|---|---|---|
| good food under him, 3 steps or longer | 860 | 10.5 | **1.9** | **26.2** | 6.0 |
| something put there less than 3 steps ago | 429 | 51.0 | 4.7 | 3.9 | 3.6 |
| bad food under him | 753 | 7.7 | -6.9 | -13.4 | -3.7 |
| nothing under him, a ripe good fruit right ahead | 442 | 10.9 | 4.8 | -0.5 | 13.7 |
| nothing | 4,196 | 19.7 | -1.3 | -0.4 | -1.1 |

- **He does not know that there is a meal under him.** He expects a fourteenth of what the dig gives.
- He expects more from walking on, as if the food lay ahead. The earth smell did not pull the two apart in his head.
- Of bad food in the ground he does know something: he expects the dig there to hurt.
- Curiosity plays no part in it: with and without its pull his order of the moves is nearly the same.
- Two lands, no intervals, no word tied to it. Next: where the lesson gets lost (`stick.py`): never went in, faded, or not recognised the next time.

## Where the lesson gets lost (29 Dec, 01:24; `portable/studies/reach/stick.py`, `stick_out.txt`; check lands 77 and 78; only looking)
The creator, 00:3x, asked what makes one moment stick for a human: "A hot stove creates a sudden, unexpected, important consequence, and the brain connects it to what just happened." So: each time he digs up good food that has lain there 3 steps or more, that very moment is kept and he is asked again later what the dig takes away there. Counted twice.
| | before | 1 step later | 100 | 1,000 steps later | the dig really gave |
|---|---|---|---|---|---|
| his first such meal (28 Bobs who lived on for 1,000 steps) | 2.6 | **12.7** | 13.7 | **17.0** | 27.1 |
| the dig far from any food in the ground, asked at the same times | -0.9 | 3.1 | 1.6 | 1.2 | |

- **It goes in,** about half of it at once. **It does not fade.** And **he ties it to the smell**, not to digging as such: far from food in the ground his guess hardly moves (all 49 first meals: +12.0 there, +4.6 far away, difference +7.4 [4.9, 10.3]).
- **He knows it again elsewhere, partly:** standing on other buried good food he expects -2.7 before any such meal, 6.5 after one, 7.7 after two or three, 16.2 after four or more (7 Bobs); far from such food always about -2. Those who dug may differ from the others from the start; this is no test.
- **Most never get the first lesson.** 748 of the 1,135 moments on such food belong to Bobs who never had such a meal; they dig there 7 of 100 times. After the lessons it is 18 to 24.
- **Two thoughts of mine were wrong:** that he would not know it again on the next place (my bet to the creator), and that he had learned "digging is good". The second came from a poor comparison (the cell beside the food smells of it too); mended before anything was written here. Also mended before writing: asked again, today's Bob must first take his senses apart as he does himself.
- With four meals he expects 16 of 27 and digs only 24 of 100. **What beats the dig then (01:35, same lands):** a step to one of the cells beside him. In the currency he chooses by, for this very step: dig +0.45, his best other move +0.39; and he thinks the place after the step is worth more (0.74 against 0.50). Those without any such meal expect +0.83 from a step and -0.13 from the dig.
- **He takes the food under him for food ahead of him (02:56, same lands).** In almost all of these moments no good fruit stood on any of the three cells beside him (723 of 748; 160 of 164; 118 of 125; 95 of 98). Still, those without any such meal expect +0.83 from a step to one of them, and -0.11 from the dig. After one meal 1.35 against 0.71, after two or three 0.76 against 0.62, after four or more 0.38 against 0.43. Food in the ground smells just like fruit on a tree, and all his life that smell has meant "walk there". He does learn the difference, but slowly, and only those who dug.
