# The fifth number: do children who trust the new part take over? (v1, 29 Dec 2026)

**Status: written before the first counted life. A look in a copy, no test.** Main Bob is unchanged, the land's laws are unchanged. The creator, 29 Dec, about 21:50: "yes build that copy, ask council first".

## Why
In 90 generations (`long_look`) nobody became clearly better than the first parent. A child could differ from its parent in four numbers only: cells, memory, speed of learning, curiosity. What has helped Bob since is none of them: learning straight from experience what each move adds (`worlds_v1.md`). Perhaps the land was pushing and there was no door.

## The copy (`portable/studies/growing/trust.py`)
**One new inherited number, trust.** choice = what his imagination says of a move + trust x what the move adds.
- The first 48 have trust 0. Checked: they live the life of the first parent, step for step. With trust 1 he is the "both" of `worlds_v1.md`, move for move.
- A child gets its parent's trust plus a throw, middle 0, spread 0.1, as often down as up. Below 0 is mistrust. There is no wall that pushes it up.
- The four old numbers are held still. What is learned is never inherited. Nobody is paid. A child costs what it always cost.
- **sham:** the same, but the gains he learns from are those of other moments of his life. Trust is inherited and used; there is nothing in it.
- **luck:** a number passed on by the same throws and never read, and each family tree thrown again 2,000 times.

**Part 1.** Lands 1100 to 1115, both arms, 160,000 steps (about 35 generations).
**Part 2.** Lands 1150 to 1197, 8,000 steps. Four neighbourhoods on every land: 12 ordinary (trust 0) or 12 late ones, among 36 ordinary or 36 late ones. Late = the trust of one who lived in the last tenth of part 1, drawn by lot, the same number from every land. Only the trust is taken over; all are newborn.

## The council (round 1; `roundtable_fifth_2026-12-29.md`)
ChatGPT, Gemini and DeepSeek: fair if we say that the door is ours; below 0 and 0.1 are good; hold the other four still. Grok was at its limit. **Changed because of them:**
- **Children come first in part 2** (ChatGPT: who has more children may die younger and still win). Steps lived and meals beside it.
- **The words.** I had planned "the first stair the Bobs built for each other". DeepSeek and Gemini: too much. It is struck.
- Gemini: ordinary ones may fare worse only because the late ones eat more. True, and it is the point: that is how the bar goes up here. It will be called **competition for food**, not a test of minds.
- Bodies alive are written down in both parts.

## Lines (99 of 100, over lands)
1. **"The land took the door"** only if trust at the end of part 1 (last tenth, by body-steps, mean over lands that live on) is above what the thrown trees give, and in the sham it is not.
2. **"The bar went up by itself"** only if line 1 holds and an ordinary newborn has clearly fewer children among late ones than among ordinary ones.
3. **"They climbed it"** only if line 2 holds and a late newborn has clearly more children than an ordinary one, both among late ones.
4. Told in any case: late among late against ordinary among ordinary. If it is not better, all run faster to stay in the same place.
A line that comes out clearly the other way is said just as loudly. If fewer than 8 lands live on in an arm, line 1 is open.

**What we may say if all comes:** "Given a way to inherit it, the land chose Bobs who trust what they learn from their moves, and that made life harder for the ones who do not." **Never:** that the Bobs invented it, that this is growth without end, or that a better mind was discovered. We wrote the part and we opened the door.

**Dice:** brains 8,000,000 + 10,000 x (land - 1100) + name; checks used 9,000,000 and above on lands 77 to 81, 80, 81 and 999. None of the counted lands was looked at.
**Two counts:** `trust.py show / compare`, and `trust_second.py`, written before any counted life, sharing no code. On made-up lives and on two tiny trial lands they say the same. Dice alone are called clear 0.9 times in 100.

## What others have (29 Dec, 21:59; search summaries only, not read in full)
- **Known and close:** the Cyber Rodents of Elfwing, Uchibe and Doya: robots and simulated ones that learn by reward, and whose way of learning (how fast, how much they try) is passed on and changed over generations, once with no other measure than who reproduces (Elfwing's thesis 2007; Doya's review 2019, OIST). So "the way of learning is inherited and the land chooses" is **not new.**
- **How much to trust planning and how much habit:** much studied in people and robots, there set within one life by how reliable each is (Lee, Shimojo & O'Doherty 2014 for people [from memory]). Passed on from parent to child with nothing but children as the measure: not found in one search. That is no proof.
- **Ancestors against descendants:** Wilke 2003 (physics/0302046; digital creatures, the Red Queen: running to stay in place) and the "time shift" tests of biologists. Our four neighbourhoods are a small test of that old kind.
- **Ours is only** the two together in Bob's land, with a sham and thrown trees.

## Practice (check lands 77 to 81, 12 newborns on each, all with the same trust, nothing changes at birth; 22:03)
| trust | steps lived | meals, first 2,000 steps | children of 100 |
|---|---|---|---|
| -0.5 | 1,436 | 16.7 | 0 |
| **0 (ordinary)** | 4,302 | 42.6 | 68 |
| 0.1 | 4,423 | 50.0 | 102 |
| 0.25 | 4,754 | 51.2 | 148 |
| 0.5 | 4,675 | 58.1 | 183 |
| 1 | 5,120 | 58.5 | 218 |
| 2 | 4,642 | 54.4 | 202 |
| 4 | 4,423 | 54.3 | 218 |
| sham 0.5 | 3,926 | 39.4 | 72 |
| sham 1 | 3,694 | 35.8 | 40 |

So there is a slope, and it begins with the smallest step: a stair, not a wall. These are 12 on an empty land, among their like; in a full land it may be flatter. Nothing in the plan was changed after seeing it.

## Guesses (written 22:04, practice seen, no counted life begun)
| | |
|---|---|
| 1. the land took the door | 88% |
| trust at the end, mean of the lands | about +0.7 |
| sham: trust at the end inside what dice give | 85% |
| 2. the bar went up by itself (children) | 65% |
| 3. they climbed it (children) | 80% |
| all three | 55% |
| late among late clearly better than ordinary among ordinary, in children | 45% |
| ... and in steps lived | 15% |

Weakest: line 2. In the lives already looked at, ordinary ones lived shorter beside better ones, but there the better ones had full trust.
