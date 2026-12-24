# Can he come home better than he left? DRAFT v1

24 Dec 2026, night. **Nothing here is locked, and no new Bob was run.** The council has not seen it. Nine looks with old numbers are in it; they are hints and prove nothing.

> **01:12, look 9: the hole did not close, so there is no test of this idea.** The draft itself said: *does the hole close? If not, there is no test.* He comes home better, and it lasts a few hundred steps. After 1,000 steps at home the old self has learned the new foods alone, and the helper has cost him some of the old ones. See "Part three". What was written before look 9 is left as it was.
Where it comes from: the council on "old selves" (`roundtable_old_selves_v1_2026-12-23.md`). Keeping one whole self per place exists already (Erden et al. 2025). An old self comes home exactly as he left. The question nobody there answered: can he come home **better**?
Files: `portable/studies/come_home/` (every look with its `_out.txt`). With all switches off the engine gives today's Bob, all 30,320 moves of one Bob the same.

## In one paragraph
My first idea was: let both selves share how the world *moves*, and keep apart what is *good to eat*. The quick look says **no**: in our two houses there is nothing to gain from that. So I looked at what he could bring home at all, and the answer is simple: something **new** he met out there. In a little world with two more foods it works in the looks: his old self and the one who came back sit in the same room, and **each speaks only about what he knows**. Then he has his old foods as before, and the new ones too. That is the new idea. It has one big hole (living on), and one big gift (in our world every thing has its own wire).

## The score
Balance = good minus bad first bites out of 100 rooms at home. +100 all right, 0 knows nothing, below 0 the other house's rule. Learning is off in the exams. In brackets: 95%, over whole Bobs.

## Part one: the idea that did not work

**Look 1, how fast does he grow up?** (24 Bobs, `growth_look.py`) Very fast: after 1,000 steps at home +57, after 2,000 +74, after 15,000 +84. A Bob who leaves after 3,000 steps is nearly grown up. So "half grown" means 1,000 steps.

**Look 2, what makes him better while he is away?** (24 other Bobs, `lessons_look.py`) He leaves after 1,000 steps; 5,000 steps pass.

| | at home | against the day he left |
|---|---|---|
| as he left | +61 [54, 68] | |
| today's Bob, back from B | **-42 [-51, -34]** | -103 |
| the old self dreams his own home days again and again | +59 | -1 [-11, 8] |
| the old self *sees* the days in B (how things move, nothing about food) | +51 | **-10 [-17, -1]** |
| the old self *sees* new days at home | +64 | +3 [-4, 10] |
| he stayed at home and lived | +80 [75, 85] | **+19 [11, 28]** |

The fifth line is the important one. Even perfect lessons about how his *own home* moves give him next to nothing. What he lacks is not how the world moves. He lacks bites. So B has nothing to give him, and it even harms a little.

**Look 3, was he too old?** (`younger_look.py`) After only 300 steps he has +23. Seeing days at home then gives +18 [8, 29], days in B +8 [-2, 18], living at home +61. So there is a little to share for a baby, and it is gone soon.

**The door is closed for this world:** two so simple houses, with opposite rules, have nothing in common that is worth carrying home. A test there would have failed.

## Part two: something worth bringing home
For the looks only I made a little world (`four_foods.py`): the same two houses, X and Y the other way round as before, and **two new foods, V and W**: one good, one bad, **the same everywhere**. He meets them first in B. At home there are X and Y (3,000 steps); then he lives in B (6,000 steps); when he comes home V and W are there too.

**Look 4, whole days as lessons** (24 Bobs, `bring_look.py`)

| | old foods | new foods | middle |
|---|---|---|---|
| the old self, as he left | **+82** | -1 | +41 [32, 49] |
| today's Bob, back from B | -26 | **+57** | +15 [10, 21] |
| the old self gets all days of B | -21 | +48 | +13 [8, 19] |
| the same, but **we** hide the bites that contradict home | +34 | +61 | +47 [41, 54] |
| V and W at home, never away | +79 | +66 | +72 [67, 78] |

- The question is alive: each of the two knows a half.
- Giving everything to one brain is no better than today's Bob.
- Even with our cheating he pays: new foods in, old foods from 82 down to 34. **Lessons are the wrong way.** One brain gets mixed up.

**Look 5, does he know what he does not know?** (`tell_look.py`) Five small heads learned what a bite feels like, only from his home days. I hoped they would disagree about new foods. **They cannot tell new from old: 50 of 100, pure dice** (from the plain view: 52). In B *everything* is strange to him, because the walls are different. He did not even know X again. To him X is not a thing; it is a part of one big picture of home.

**Look 6, one small rule:** *a sense that never said anything at home stays silent.* (`silent_look.py`) Then he knows X and Y again behind other walls (he expects -10 and +9; at home -14 and +17), and about new foods he says nothing (+0.6). Old or new: **87 of 100 [84, 91]**.

**Looks 7 and 8, two voices in one room** (`voices_look.py`). His old self hears only the senses that ever spoke at home. The one who came back hears only the others. Both imagine as always, the scores of each move are added, the best sum is done. After look 7 I added a second rule: **who hears nothing says nothing.** Look 8 has it, with 24 other Bobs:

| look 8 | old foods | new foods | middle | all four in one room |
|---|---|---|---|---|
| the old self | +81 [75, 86] | +3 [-12, 17] | +42 [34, 50] | +40 [30, 49] |
| the old self, unknown senses silent | +81 | 0 | +41 [38, 43] | +49 [43, 55] |
| today's Bob, back from B | -32 [-40, -25] | +39 [31, 47] | +4 [-2, 9] | +9 [0, 17] |
| two voices, both hear everything | +52 [43, 61] | +30 [17, 42] | +41 [34, 48] | +36 [29, 42] |
| two voices, the wrong way round | -19 [-27, -10] | +4 [-4, 14] | -7 [-14, -1] | -9 [-15, -2] |
| **two voices, each only what he knows** | **+81 [75, 86]** | **+34 [25, 43]** | **+57 [52, 62]** | **+57 [52, 63]** |
| V and W at home, never away | +76 [71, 81] | +63 [54, 71] | +70 [64, 75] | +68 [61, 74] |
| random moves | -5 | +3 | -1 [-5, 2] | +1 [-5, 6] |

Against the old self: middle +16 [6, 24], all four +17 [6, 29]. Against the harder rival (unknown senses silent): +17 [13, 21] and +8 [3, 14]. In look 7, still without the second rule, the middle was +60 against +41.
**So in these looks he comes home better than he left.** Not as good as if he had never been away.

## Part three: living on (look 9, `living_look.py`, written after the rest)
He is home again, V and W are there, and now he **learns**. The old self learns from everything he meets, but he speaks only about senses he knows; the helper speaks about the others. Three ways for the helper to leave: after a sense has spoken in **100** of the old self's own moments; when the old self **foretells better** than the helper what he will feel; **never**. ("At once" is the old self alone, all weights the same.)
My 1,000 moments from "The idea, exactly" was a mistake: in 3,000 steps at home each sense of X and Y speaks only about 130 to 590 times, so he would not even have "known" X and Y.

Middle of old and new foods, helper minus the old self alone:

| | first day | after 300 steps | after 1,000 | after 3,000 |
|---|---|---|---|---|
| leaves after 100, Bobs 4024-4047 | **+27 [19, 34]** | **+17 [8, 25]** | -2 [-10, 6] | +2 [-6, 10] |
| leaves after 100, Bobs 4000-4023 | **+16 [6, 24]** | **+11 [2, 19]** | -6 [-12, 0] | +5 [-1, 11] |
| foretells better, 4024-4047 | +27 | +17 [8, 25] | -1 [-9, 8] | +2 [-4, 7] |
| foretells better, 4000-4023 | +16 | +9 [2, 17] | -7 [-12, -1] | -5 [-13, 4] |
| never leaves, 4024-4047 | +27 | +18 [9, 26] | +5 [-4, 14] | -3 [-9, 3] |
| never leaves, 4000-4023 | +16 | +10 [1, 18] | -4 [-12, 3] | -7 [-13, 1] |

- **What he brings home is real, and it is soon worth nothing.** Alone he learns V and W by himself: 0, then about 18, 34 and 53 points on the first day, after 300, 1,000 and 3,000 steps.
- **The helper costs him old foods:** after 1,000 steps 9 to 16 points below the old self alone, in all six rows. Why, I do not know. Perhaps because he then learns from moves that were half chosen by another.
- By sentence 4 (after 1,000 steps above OLD SELF) all three ways fail, in both groups of Bobs. A fourth and a fifth way tried on the same Bobs would only be fishing.

**So this door is closed too, for this world.** Again for the same reason: our world is so small that he learns everything in it again faster than any help is worth. The idea could matter where learning a thing takes long or hurts much. We do not have such a world now.

## Before we get excited
1. **Half of it is given by how it is built.** With only X and Y in the room the visitor hears nothing, so the old self plays alone. That he keeps the old foods is no wonder. Only the new foods are earned.
2. **In our world every thing has its own wire.** X has its numbers, V has other numbers. A real eye does not work like that: there a new food is new *colours and shapes* on the same wires. There this rule would do nothing. This is the biggest gift in the whole draft.
3. **We made V and W the same everywhere.** If a new food is good in B and bad at home, he will be sure and wrong.
4. **The hole: living on.** Learning was off. The moment he lives at home with V in view, that sense *has* spoken at home. By the rule the old self now "knows" it, though he has learned nothing about it, and the visitor falls silent. **What he brought home would be gone at once.** This must be solved before there is any test.
5. We opened the two selves ourselves. In a test he must do it by the look, as in `old_selves_draft_v1.md`.
6. It is still two whole brains (20,152 numbers in this body), and 48 times yes or no.
7. Looks 4 to 7 used the same 24 numbers, and the last rule was added after a table was seen. Only look 8 has other Bobs.

## The idea, exactly (version 1)
- **Selves** as in the old draft, with ChatGPT's repair: put away at the end of a life, not by the clock.
- **What do I know?** Each self keeps one number per sense: in how many of his own moments it said something.
- **In a room** the self of this place speaks first, about the senses he knows. The other selves hear only what is left. Who hears nothing says nothing. The scores are added.
- **Living on (my proposal for the hole, not tried):** a sense is "known" only after it has spoken in 1,000 of his own moments at home. (A mistake, see part three.) Until then the visitor goes on speaking about it, while the old self learns from every bite. So the visitor is a teacher who leaves when he is no longer needed. The 1,000 is a gift from us; 300 and 3,000 would be shown beside it.
- Nobody tells him what a food is, which senses belong together, or what is good.

## The test, first proposal
**It needs a small change of the world (two more foods), so it needs the creator's own yes.** New Bobs from seed 4096. Home 3,000 steps, B 6,000, home again 6,000 **with learning on**. Exams when he leaves, when he comes back, and after 1,000, 3,000 and 6,000 steps back home.

| arm | what it answers |
|---|---|
| **TODAY** | the Bob we have |
| **OLD SELF** | comes home as he left and lives on: the known way (Erden et al.) |
| **TWO VOICES** | the idea |
| **ALL EARS** | two voices, but both hear everything: does the rule matter? |
| **BIG** | one brain with as many numbers as two selves |
| **NEVER AWAY** | the most that can be hoped for |
| **RANDOM** | random moves |
| **OTHER AT HOME** | TWO VOICES and OLD SELF, but at home V and W are the other way round: what he brings is wrong |

| we may say | only if (95% intervals, whole Bobs) |
|---|---|
| **1. "He came home better than he left"** | first day back: new foods above OLD SELF, **and** old foods less than 10 points below the day he left |
| **2. "It matters that each speaks only about what he knows"** | first day back, middle of old and new: above ALL EARS |
| **3. "It is more than a bigger brain"** | the same: above BIG |
| **4. "He keeps it while he lives on"** | middle of old and new: after 1,000 steps back home above OLD SELF, **and** after 3,000 less than 5 points below him |
| **5. "Wrong news from abroad costs him"** | OTHER AT HOME: TWO VOICES needs more steps than OLD SELF until his first bites are more right than wrong. Said in the same place as the good news |

Checks as always: one self alone is today's Bob move by move; two voices with one of them deaf is the other one alone, move by move; analysis on made-up Bobs before the data; blind recompute after it. **Before the lock one more look with old numbers: does the hole close?** If not, there is no test.

## My guesses, before anything
| | me |
|---|---|
| 1. came home better | 80% |
| 2. each only what he knows | 75% |
| 3. more than a bigger brain | 65% |
| 4. keeps it while he lives on | 40% |
| 5. wrong news costs him | 80% |

## Prior work (how much was read is in brackets)
**The pieces are known.**
- **One self per place:** Erden, Gasmi & Faltings 2025 ([arXiv 2505.09003](https://arxiv.org/abs/2505.09003)) [whole text read for me]; Alegre, Bazzan & da Silva 2021, MBCD [text read]. Both name learning from one place to another as future work.
- **Getting better at an old task by a new one** ("backward transfer"): Yang et al. 2024, WMAR ([arXiv 2401.16650](https://arxiv.org/abs/2401.16650)) [main part read for me]: one shared world model with kept memories; in a game with the same rules and other colours it came back slightly better than it left; in games that share nothing it did not. No opposite rules, and no control that only dreams its old days. **So "came home better" is not a first.**
- **Sharing how the world moves, own rewards:** Sun et al. 2025, DRAGO ([arXiv 2503.04256](https://arxiv.org/abs/2503.04256)) [first half read for me]: my first idea, in worlds where movement is hard to learn; it knows when the task changes.
- **Adding the scores of several choosers, each seeing a part:** van Seijen et al. 2017, Hybrid Reward Architecture ([arXiv 1706.04208](https://arxiv.org/abs/1706.04208)) [search summary]. There people decide who sees what. Older relatives: Russell & Zimdars 2003, Sprague & Ballard 2003 [from memory, **not checked**].
- **New senses that appear later:** Sun et al. 2022 ([arXiv 2201.00248](https://arxiv.org/abs/2201.00248)) [search summary].
- **A committee that disagrees does not notice what is new:** a paper of Nov 2026 says so for world models too ([arXiv 2611.38748](https://arxiv.org/abs/2611.38748)) [search summary]. Fits look 5.
- **In animals:** in rats, the *second* thing learned about a signal seems to be tied to its place more than the first (Bouton, Todd & Leon 2014, [10.1037/xan0000002](https://doi.org/10.1037/xan0000002), who cite Nelson 2002). But it is disputed: Miller et al. 2015 ([10.3758/s13420-015-0186-x](https://doi.org/10.3758/s13420-015-0186-x)) find that the order does not matter, only what was learned [both half read for me].

**What might be left for us:** the self himself notes what he knows, sense by sense, and that decides who speaks; opposite rules and new things in the same trip; hunger, one life, no teacher. I did not find that. Not found is not new.

## What I would like the council to attack
1. Is "every thing has its own wire" so big a gift that the whole test is empty?
2. The hole: how should the old self take over from the visitor, without a number from us?
3. Is there a simpler rival that does the same?
4. What would make "I know this thing" possible in a world of pictures?

## My own opinion
The best thing we learned tonight is look 5, not look 8. **Bob does not see things. He sees one picture of a place, and the food is a part of it.** (Too strong. Corrected 24 Dec, 01:43: behind other walls he keeps more than half of what he knows about X and Y; see `same_thing_looks_v1.md`.) That is why he does not know X again behind another wall, why nothing can be shared, and maybe a part of why he forgets.
Two voices repair that only because our world is so kind to him. I would do the look for the hole first, it is cheap. But the bigger question for his brain is: **how can he learn by himself that a thing stays the same thing in another place?** That would help him in every body and every world.
