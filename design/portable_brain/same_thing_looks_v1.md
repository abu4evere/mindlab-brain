# Does Bob know the same thing in another place? What others know, and three looks

24 Dec 2026, 01:25 to 01:43. **Nothing here is locked, no new Bob was run, there is no draft of a test yet.** Old numbers only (4000-4047, used many times before). Hints, no proof. Scripts and outputs: `portable/studies/same_thing/`.

## The question
Bob grows up at home. Then the **same foods with the same rule** stand behind walls he has never seen. Does he still know them?
Balance = good minus bad first bites per 100 rooms (100 = always right, 0 = knows nothing). 20 rooms, each seen twice, learning off in every exam.

## First a correction
In `come_home_draft_v1.md` I wrote that Bob does not know X again behind another wall. **That was too strong.** There, five small helpers were asked, not Bob, and even they knew a little. Bob himself keeps more than half:

| | at home | same foods, other walls, first day |
|---|---|---|
| 24 Bobs, 3,000 steps old (4024-4047) | 80 [75, 86] | 45 [38, 51] |
| 24 other Bobs (4000-4023) | 73 [68, 79] | 47 [40, 55] |
| the 48 of the two-houses study, 30,000 steps old | 84 [80, 87] | 45 [39, 52] |
| the same 48 as newborns | 0 [-5, 4] | -2 [-7, 2] |

(Third and fourth row: worked out now from the study's old files. In that study the rule in B was the other way round; before he has bitten there, his choices show what he brings along.)

## Why does he lose the rest? (look 1, `walls_look.py`)
The new walls light senses that never spoke in his life. Their wires into him still have the weights they got **by dice at birth**; nothing ever corrected them. So a new wall is not "unknown" to him, it is **noise**. Switch those senses off in the exam and most of the loss is gone: 45 → **73 [68, 78]**, and 47 → **61 [55, 67]**.
- Born with all wires at zero ("quiet"): bad. He hardly learns, at home 32 and 30 after 3,000 steps.
- A third of his senses covered by dice while he grows up ("covered"): no better on the first day behind other walls (44 and 38), and 4 to 10 points worse at home.

## A sense that opens slowly (look 2, `opens_look.py`)
What he gets from a sense grows with how often it has spoken in his life (fully open after 30 moments). First day behind other walls: **+29 [19, 38]** and **+13 [2, 24]** against today's Bob. After 300 steps there: nothing left (-5, -2). Opening after 100 moments, or opening plus covering: the same picture.
My explanation: when the sense opens, its weights are still dice. The same noise comes, only later.

## Wires that are never used fade (look 3, `fades_look.py`)
If that is right, this should help: the weights of a sense that has **never spoken in his life** shrink by 1 in 1,000 each step. After 3,000 steps a twentieth is left. When the sense speaks for the first time, the fading stops and it learns from almost nothing. No meaning in it, the same for every sense.

| fades minus today | Bobs 4024-4047 | Bobs 4000-4023 |
|---|---|---|
| at home, 1,000 steps old | -3 [-13, 7] | -3 [-14, 7] |
| at home, 3,000 steps old | -1 [-8, 7] | +4 [-2, 11] |
| **other walls, first day** | **+24 [11, 35]** (45 → 68) | **+32 [23, 40]** (44 → 75) |
| after 100 steps there | +22 [13, 31] | +7 [-2, 15] |
| after 300 steps there | +10 [1, 19] | +10 [0, 19] |
| after 1,000 steps there | +4 [-3, 10] | +11 [3, 19] |
| home again after that | -5 [-13, 4] | +1 [-7, 9] |

The first of the night's ideas that does not turn into nothing after 300 steps. It is still an idea found and tried on the same old numbers, and the third one tried.

## Later the same night: looks 4 and 5
Fades got better exam marks again (24 Bobs, together with the old way "decay"), **but ate no more good food**. So look 5 counted hunger: 36 → 27 of 100 in the first 300 steps behind the other walls (48 Bobs, -9 [-15, -4]), 29 → 26 over 1,000. A Bob who grew up behind both kinds of walls: 21 and 19. Numbers and the plan of a test: `same_thing_draft_v1.md`.

## What speaks against it
1. **It is a repair, not a discovery.** Weights that are never trained stay as they were at birth; that is known (see below). Bob had this fault all the time, and we found it late.
2. **Every thing has its own wire here.** New walls light wires of their own, so "switch the new ones off" is easy. With a camera, new walls come through the *same* wires as old ones, and this does nothing. That is the harder half of the question, and it stays open.
3. **It makes him surer, also when he is wrong.** In a house where the food rule is the other way round he would bite the wrong food *more* on the first day. Not run; it follows, because before the first bite both houses look the same to him.
4. **It has nothing to do with forgetting so far.** Home again: no difference.
5. Only one kind of other walls, only one small world. A sense that speaks once a year, or one that is broken for a while, was not tried.
6. The locked plan of the big forgetting test uses today's Bob. **It must not be changed.**

## What others know (search summaries and abstracts, no paper read in full)
- **Babies have it too.** Jones et al. 2010 (*Developmental Science*): babies of 6 and 9 months knew a picture again in the same room, but showed no sign of it in another room; at 12 and 18 months they did in both. When they had seen the picture on **several backgrounds**, all ages knew it again. Hayne et al. 1991 (*Memory & Cognition*): at 3 months the place is a part of the memory.
- **Rats:** normal rats knew an object again in quite another place; rats with a damaged hippocampus did not (Piterkin et al. 2008, *Learning & Memory*); with small changes near the object it was the other way round. So not simple.
- **Computers that play:** *Observational Overfitting* (Song et al. 2020, arXiv 1912.02975): the agent leans on things in the picture that do not matter. *Network Randomization* (Lee et al. 2020, 1910.05396): shake the look of everything by dice while it learns. Whole overview: Kirk et al. (2111.09794).
- **New wires start at zero:** the Dota 2 team (OpenAI et al. 2019, 1912.06680; Raiman & Zhang 2019, 1912.06719) gave a grown player new senses with weights of zero, so that it first played as before. **Closest to look 3.** They did it by hand; here it happens by itself.
- **Untrained weights stay as born:** Advani, Saxe & Sompolinsky 2020 (*Neural Networks*; 1710.03667): a "frozen" part where nothing is learned; small starting weights are better.
- **Brains:** about a quarter of the connections measured on some cells of the adult mouse's visual cortex were silent and could be woken by use (Vardalaki, Chung & Harnett 2022, *Nature*, 10.1038/s41586-022-05483-6). Alike in spirit, no proof for us.
- **Seeing things, not pictures:** Slot Attention (2006.15055), SOLD (2410.08822); each sense its own small helper: Tang & Ha 2021 (2109.02869). For the harder half.
- *Wires of never-used senses fade by themselves in an agent that goes on living*: **not found** in three searches. That says little; weight decay (every weight always shrinks a bit) is very old and does nearly the same.

## My advice
Write one small draft: first the plain question (does he know the same food behind other walls?), with today's Bob, "fades", weight decay for all wires as the old known way, a Bob who grew up behind both kinds of walls (as the babies with several backgrounds), a newborn and random moves. And the price: the house with the other rule. No change to the world: only the walls and the rule we already have, put together in a new way.
