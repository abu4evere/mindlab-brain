# The long look: a people of Bobs over many generations (v1, 28 Dec 2026)

**Status: written before its first Bob. A look is a hint, no test. The 64 lands are done and counted twice (29 Dec, 11:38), the newborns too (12:58), see the end. The late ones in Snake and Button World too (13:21). All done.**
The creator, 28 Dec, about 14:03: "i want you to fully lock in with putting our brain in world and grow it through generational evolution just like we discussed yesterday bro".
It is the step that `growing_brains_v1.md` names for the answer look 71 gave ("cells or memory pay"). Look 71 also said: only just, and not through more children. So this look can well end in a no.

## The question
When children are built like their parents, moved a little by dice, and nobody chooses who lives: **does the brain of a people grow, more than luck alone would make it, and is a late Bob then better at living than the first parent was?**

## The world and the Bobs
- The growing land of looks 70 and 71, unchanged: 62 x 62 cells, 48 first ones, summers and winters, old age, buried food, smells of others. No law is changed.
- **All first ones are built like the first parent.** Every body has a brain of its own that starts knowing nothing.
- A child gets the four numbers of its parent's build (cells, memory, speed, curious), each moved by dice, as often up as down (spread 15%, not the 10% of look 71's children: with so few bodies small changes drown in luck). What the parent knows is not passed on.
- Nobody scores a Bob. Who has a child is decided by food alone.
- **Price of a brain,** as in look 71, three side by side: 0, 0.05, 0.2 (at 0.2 a brain twice as big makes him hungry 20% faster). Size is half wires, half memory, against the first parent's.
- Beside them lands called **same**: every child is built exactly like the first parent.
- 16 lands each (200-215, the same lands for all), 400,000 steps, that is about 90 generations if one takes about 4,400 steps as in look 70.

**What we write in, said plainly:** which four numbers can change, the dice, the limits (4 to 96 cells, 600 to 40,000 moments, speed and curious up to 20 times), the price, and the land's laws. The land has no reward for being smart. But whether a better brain gets more food is for the land to say.

## Luck
A small people changes by luck alone, much and in one direction for a long time. Two ways of telling luck apart:
1. **The same family tree, new dice.** For every land we know who was whose child. On that tree the builds are thrown again 2,000 times by the same rule. There no build ever did anything, so this is exactly what luck can do in this family.
   The earlier plan had lands where a child gets the build of somebody taken by lot. This replaces them: it answers the same question, for the same family and not for another one, and costs no lives. What it cannot tell is how a people lives when nothing is selected. For that there are the lands "same" and the last part below.
2. **A fifth number, "nothing",** passed on in the lands like the other four and never read by anybody.

## What is read
`long.py show 200 216`. Lands that still have bodies at the end. How the bodies of the last tenth of the time were built, in doublings against the first parent, the middle over lands, beside the middle 99 of 100 of the dice. **First of all the SIZE of the brain, at each price.** Then the four numbers. How many bodies there are, by tenths of the time, also in the lands "same".

**Then the newborns** (`long.py newborns 10 400 496 8000`, `long.py compare 400 496`): 96 new lands (400-495) at each price. In each, 48 first ones: 16 built like late Bobs taken by lot, 16 like the first parent, 16 thrown by dice on the same places of the same trees. All newborn, all knowing nothing, side by side in the same land. Steps lived, and how many had a child; differences inside each land, 99 of 100 intervals over lands.

**The words that go with it:**
- "**The brain grew because it paid**" only if at a price SIZE is above what dice do *and* the late ones live longer there than the first parent, both clear.
- SIZE above the dice, newborns not better: "brains became bigger, more than by luck, and we cannot say what for".
- Newborns better, SIZE not above: "late Bobs are built better, not bigger".
- SIZE below the dice: "in this land small brains win at this price".
- Nothing clear: "we saw no growth". Not: "there is none". Then this land does not ask for it strongly enough to be seen in 90 generations.

**When nothing may be read:** "nothing" is clear at a price (then the count is broken); fewer than 6 of the 16 lands live on (no answer for that price); the computer's limit of 240 bodies was reached in more than 2 lands of a price (no answer for that price). A land lost by a power cut is begun again with the same dice. No build is read before all lands are done; until then only the steps and the bodies are looked at.

## Worlds they never lived in (added 28 Dec, 15:26, while the lands still ran and before any build was read)
The creator, about 15:20, asked for it with a yes: test the late Bobs in Button World and Snake. Behind it stands the thought they had found: evolution in a computer likes shortcuts, tricks that work only in that one world. A trick should fail in a world the family never lived in.

`elsewhere.py run 10 96`, `elsewhere.py show 96`. For each price 96 threes of newborns (dice from 6,000,000): built like a late Bob taken by lot, like the first parent, and by dice alone on the same place of the same tree. Each lives alone in the same worlds as the other two: 40 lives of Snake, a Snake exam, 6,000 steps of Button World, the Snake exam again. It is the life of looks 63 to 66, unchanged (checked, seed 4120, the same numbers). A brain has no price there.

**Read first: late minus dice, in apples a life in Snake after school, and in hunger in Button World.** 99 of 100 intervals over the threes. The first parent stands beside it, but he is no fair judge here: we chose him by looks in these very worlds, so any change may well harm him there.

**The words:**
- Late ones live longer than dice in the land *and* are clearly better than dice in one of the two worlds, clearly worse in none: "**built better, not only for their own land**".
- Longer in the land, and clearly worse in one of the two worlds: "built for their own land, and it costs them elsewhere".
- Longer in the land, nothing clear elsewhere: "we cannot say whether it helps anywhere else". Not: "it is a trick".
- Not longer in the land: then this part only tells what luck and the land did to them elsewhere.

What is passed on is only how a brain is built, so no trick of behaviour can be handed down here. What can happen is a build that suits this land alone.

**Guesses (15:26):** late clearly better than dice in Snake: 12% at price 0, 6% at 0.2; clearly worse in Snake: 5% and 25%. In Button World clearly better: 10% and 8%; clearly worse: 5% and 12%. "Built better, not only for their own land" at any price: 6%. Late clearly worse than the first parent in Snake at price 0.2: 60%.

## Guesses (28 Dec, 14:18, before the first Bob)
| | price 0 | 0.05 | 0.2 |
|---|---|---|---|
| SIZE clear upwards | 25% | 8% | 1% |
| SIZE clear downwards | 8% | 30% | 80% |
| speed clear upwards | 35% | 35% | 45% |
| late newborns live longer than the first parent, clear | 20% | 20% | 45% |
| "the brain grew because it paid" | 10% | 3% | under 1% |

At least 12 of 16 lands live on at price 0: 65%. "nothing" clear somewhere: 3%. More bodies at the end than in the lands "same", at price 0.2: 60%; at price 0: 30%.

## What comes after
- **It grew because it paid:** the same land, and which part is connected to which may change too from parent to child (the order the creator agreed to on 27 Dec).
- **Anything else:** no more generations of the same, and Bob is not changed to get another answer. Then it is the world that has to ask more of him, out of its own dynamics, and that is talked over with the creator first. The open question from 27 Dec stands there: if a garden feeds everybody, why would the gardener have more children than a lazy one?

## The machine
The land's nose is computed faster than before (`Quick` in `long.py`); a land of look 71 comes out the same, move for move, on this PC and on the second one (Windows, Ryzen 5 5600). So lands may run on either. The checks: `long.py check 1` to `4`.

## Prior work
Nothing here is claimed as new. A world without a score where only births and deaths choose: Polyworld (Yaeger 1994). Selection switched off to see luck: Yaeger, Griffith & Sporns 2008, and the "neutral shadows" of Bedau, Snyder and Packard, made general by Rechtsteiner & Bedau 1999 [search summary]. Throwing dice again down a known family tree is "gene dropping" (MacCluer, VandeBerg, Read & Ryder 1986, Zoo Biology) [search summary]. Networks that change size with and without a price: Heesom-Green, Shock & Nitschke 2025; there strong seasons kept brains small. The same group in 2026 (arXiv 2609.15569) [read for me in full]: changing worlds did not make brains bigger; a written score, no check against luck. Offspring that inherit how they learn, with a learning life of their own: Kozielska & Weissing. How much of each was read: `growing_bobs_sketch_v1.md`, and here where it says so.

## What came out, first half: the lands (29 Dec, 11:38)
All 64 lands done; no build was read before. `portable/studies/growing/long_out.txt`. Counted a second time with code written and committed before any build was read (`long_second.py`, 6ea33811f; `long_second_out.txt`): the same middles, the same words; the ends of the dice differ a little, because the draws are others. 58 lands lived on the second PC, 6 here; price 0.2 land 213 lived on both by chance: all 2,672 lives the same.
**May it be read?** Yes: 14, 15 and 12 of 16 lands live on at prices 0, 0.05 and 0.2 (6 needed); "nothing" is clear nowhere; the limit of 240 bodies was never reached. 77 to 97 generations.

At the end against the first parent, in doublings (+1 = twice, -1 = half); in brackets 99 of 100 of the dice on the same family trees:

| | price 0 | price 0.05 | price 0.2 |
|---|---|---|---|
| **SIZE** | **+1.37** [-0.28, +1.14] **clear** | +0.25 [-0.34, +1.11] | **-0.65** [-0.43, +1.22] **clear** |
| cells | +0.79 [-0.89, +0.63] clear | +0.06 [-0.84, +0.63] | -0.34 [-0.93, +0.76] |
| memory | +1.29 [-0.99, +0.96] clear | +0.21 [-0.96, +0.94] | -1.19 [-1.10, +0.98] clear |
| speed | +0.07 [-1.22, +1.13] | +0.25 [-1.13, +1.22] | +0.20 [-1.32, +1.26] |
| curious | -1.29 [-1.18, +1.07] clear | -2.06 [-1.20, +1.12] clear | -1.47 [-1.37, +1.28] clear |
| nothing | -0.29 [-1.18, +1.28] | +0.06 [-1.13, +1.19] | -0.34 [-1.28, +1.25] |

**In plain words**
- **When a bigger brain costs nothing, brains became about 2.6 times as big, more than luck alone makes them.** They are bigger than the first parent's in all 14 lands. Both parts grew, the cells and the memory.
- **At the small price nothing clear happened to the size.**
- **At the high price brains became smaller, to about two thirds,** in all 12 lands. By the words above: "in this land small brains win at this price".
- **At every price the pull to try things became weaker,** to between a quarter and two fifths of the first parent's. Not asked for in the plan's first line, and no guess was written for it.
- As many bodies live in the lands as where nothing may change (29.3, 27.8 and 30.7 against 28.4 at the end). So bigger brains did not make a bigger people.

**What may not be said yet:** that the brain grew *because it paid*. For that the late ones must live longer as newborns than the first parent. The newborns started at 11:39 on the second PC.

**Guesses against it:** SIZE up at price 0 (25%): yes. SIZE down at 0.05 (30%): no. SIZE down at 0.2 (80%): yes. Speed up (35, 35, 45%): nowhere. At least 12 of 16 lands live on at price 0 (65%): yes, 14. "nothing" clear somewhere (3%): no. More bodies than in "same", at price 0.2 (60%) and 0 (30%): 30.7 and 29.3 against 28.4, no interval was planned for this, so it stays a look.

## What came out, second half: the newborns (29 Dec, 12:58)
288 new lands, 96 at each price; in each 16 built like late Bobs, 16 like the first parent, 16 by dice alone on the same places of the same trees; all newborn, side by side. `portable/studies/growing/newborns_out.txt`; counted a second time with the code written before (`long_second.py`, `newborns_second_out.txt`): the same middles, the same words.

| Steps lived (99 of 100 over lands) | late | first parent | dice | late minus first | late minus dice |
|---|---|---|---|---|---|
| price 0 | 2,437 | 2,313 | 1,631 | +124 [-46, +298] | +806 [+644, +973] **clear** |
| price 0.05 | 2,221 | 2,411 | 1,610 | -189 [-390, +18] | +611 [+461, +755] **clear** |
| price 0.2 | 2,624 | 2,436 | 1,398 | +188 [-48, +410] | +1,225 [+1,043, +1,403] **clear** |

Had a child, of 100: late 11, 10, 11; first parent 11, 13, 14; dice 4, 3, 3. Late against dice clear at every price; late against the first parent open at 0 and 0.2, **clearly fewer at 0.05** (-3.3 [-6.0, -0.5]).

**By the words written before**
- Price 0: "**brains became bigger, more than by luck, and we cannot say what for**". Not: "the brain grew because it paid".
- Price 0.05: "we saw no growth". Not: "there is none".
- Price 0.2: "**in this land small brains win at this price**". The smaller ones did not live clearly longer as newborns either.

**In plain words**
- **After about 90 generations nobody is seen to be better than the first parent.** A gain of about 1 in 10 could have been missed; a large one is not there.
- **But the land did choose, and strongly.** Where the same family trees are thrown by dice, the newborns live a quarter to nearly a half shorter, and only a quarter to a third as many have a child. So nearly every change harms, and the land throws the harmful ones out. It kept a good brain good. That it made it better cannot be seen.
- That fits the bodies too: as many live there as where nothing may change.

**Guesses:** late newborns live longer than the first parent, clear (20, 20, 45%): no at all three. "Grew because it paid" (10, 3, under 1%): no.

**What comes after** was written before: no more generations of the same, and Bob is not changed to get another answer. The world has to ask more of him, out of its own dynamics, and that is talked over with the creator first. (The land with animals, `hunting_sketch_v1.md`, is one such thought: there somebody who thinks ahead catches twice as much.)

## What came out, third part: worlds they never lived in (29 Dec, 13:21)
672 newborns, alone, in worlds without a price; `portable/studies/growing/elsewhere_out.txt`, counted a second time with code written before reading (`elsewhere_second.py`): the same numbers, the same words. One life was lived on both PCs: the same to the last digit.

| | late | dice | first parent | late minus dice | late minus first |
|---|---|---|---|---|---|
| **Snake, apples a life:** price 0 | 7.2 | 4.8 | 5.9 | +2.4 [+0.3, +4.5] **clearly better** | +1.3 [-0.7, +3.3] |
| price 0.05 | 6.2 | 3.6 | | +2.6 [+0.8, +4.5] **clearly better** | +0.3 [-1.8, +2.5] |
| price 0.2 | 3.7 | 4.1 | | -0.4 [-1.8, +1.1] | -2.2 [-3.6, -0.8] **clearly worse** |
| **Button World, hunger (less is better):** price 0 | 11.1 | 12.3 | 11.2 | -1.2 [-2.8, +0.3] | -0.1 [-1.3, +1.2] |
| price 0.05 | 11.0 | 12.1 | | -1.1 [-3.1, +0.9] | -0.1 [-1.3, +1.0] |
| price 0.2 | 10.3 | 12.4 | | -2.1 [-4.0, -0.3] **clearly better** | -0.9 [-2.1, +0.6] |

**By the words written before, at all three prices: "built better, not only for their own land".** They live longer than dice in the land, are clearly better than dice in one of the two other worlds and clearly worse in none. My guess for this was 6%: far off.

**What it means and what not**
- **"Better" is against luck, not against the first parent.** Against him nothing is clearly better anywhere, and at the high price they are clearly worse in Snake (that I had guessed, 60%): there the land made brains small, and the small brain is dear elsewhere.
- **It answers the worry about lazy shortcuts.** What the land kept in 90 generations is not a trick for that land. It is a brain that is good for learning, and that shows in worlds no ancestor ever saw.
- Put together with the newborns: the land works like a guard, not like a teacher. It keeps general good brains from falling apart.
- Two worlds, both of which helped us choose the first parent once. So it says "not only for its own land", not "for any world".

**Guesses:** late clearly better than dice in Snake 12% at price 0 (yes), 6% at 0.2 (no); Button World clearly better 10% at 0 (no), 8% at 0.2 (yes); clearly worse nowhere (I had given 5 to 25%); worse than the first parent in Snake at 0.2, 60% (yes).
