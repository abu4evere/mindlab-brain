# Can Bob live in a new world and still know the old one? (DRAFT v2 of part 2, 23 Dec 2026)

**Status:** a draft for the creator. Not locked. Bob himself is not changed, and no test Bob was used. v2 = v1 after council round 1 (`roundtable_forgetting_cure_2026-12-23.md`) and one more look that the council asked for.
The first looks, the gift check and the full prior work are in `forgetting_cure_draft_v1.md`.

## What the council changed
1. **Apples are now the main number, walls the guard.** All three said it: a Bob who hides from walls and forgets how to eat could have passed my old rules.
2. **"Settle the senses part first"** was the advice of all three. I tried it on spare Bobs the same night, before writing this.
3. A control of equal size for OWN. Stricter words. More Bobs.

## The look the council asked for (`try_settle.py`, 32 spare Bobs, changes on from birth)
- **SLOW:** the shared senses part learns more slowly as he gets older (full speed for his first 1,000 steps, then speed x 1,000 / age). No world is named. The input layer of each body still learns at full speed.
- **HELD:** the senses part stops at the end of school. Not a real cure, because somebody has to tell him that school is over. It shows the most that settling can give.

| from birth | walls after school | walls after Button World | apples after school | apples after Button World | school apples kept | Button World lives survived |
|---|---|---|---|---|---|---|
| today | 26.1 | 80.5 | 4.22 | 1.00 | 24% [16, 35] | 88.4% |
| EVEN | 13.1 | 48.4 | 4.75 | 1.56 | 33% [25, 45] | 82.9% |
| EVEN + SLOW | 9.8 | **99.1** | 4.59 | 1.30 | 28% [21, 39] | 85.9% |
| EVEN + HELD | 13.1 | 50.4 | 4.75 | **2.17** | **46% [34, 60]** | 84.2% |

- **SLOW did not help.** Against EVEN alone he hits more walls (+50.8 [+13.9, +86.2]) and eats no more (-0.25 [-0.62, +0.12]). I tried one speed only; another might do better, but I do not want to hunt for a lucky one.
- **HELD helps with apples** (against today +1.17 [+0.38, +2.03]; against EVEN +0.61 [-0.04, +1.37], not sure). **But even a senses part that never moves leaves him with less than half of his game.**
  ChatGPT gave EVEN + HELD a 45% chance to keep three quarters. Here it kept 46%, and the interval ends at 60%.

## So the predictor itself must be protected
Look 2 of v1 said it already: with the senses still **and** the school's own predictor back, he kept 3.85 of his 4.35 apples. Reliving better, or holding the senses still, each does a part. Neither stops Button World from writing over the predictor.

**OWN** (each body keeps its own predictor and scorer; the senses part stays shared) is the one idea left on the table that protects it. **The council is right about the price:** half of the shared brain becomes private, and
"one brain for every body" becomes "one pair of eyes for every body, and its own know-how for each". If OWN wins, that is what we must say.

## Step 1: build OWN and try it on spare Bobs (needs a yes; nothing is locked)
Two brains, 48 spare Bobs (seeds 1400-1447), from birth: **OWN + EVEN**, and **BIG + EVEN** (everything shared as today, but predictor and scorer about twice as large, so that it has as many numbers as OWN).

**The rule, set now:** OWN + EVEN goes on to the real test only if he keeps **at least half** of his school apples after Button World. That is more than HELD gave.
If not, OWN is dropped, we say so, and the creator decides whether EVEN alone is worth a test as "he forgets less".

## Step 2: the test (its own freeze and its own yes)
School (40 lives of Snake) -> exam -> at least 15,000 steps of Button World -> the same exam -> 10 normal lives at home.

| arm | what it is |
|---|---|
| **TODAY** | his brain as it is |
| **EVEN** | the older half of what his predictor relives is picked evenly, not by surprise and pain |
| **OWN** | OWN + EVEN, if it came through step 1 |
| **BIG** | BIG + EVEN: as many numbers, but shared |
| NEWBORN in Button World | does a shared brain help him at all in a new world? |
| RANDOM | random moves in both worlds |

**Size:** 288 new Bobs, seeds 1500-1787; every Bob goes through every arm. About two hours on this PC. With 144, a harmless cure would fail the Button World rule by bad luck about one time in four; with 288 about one time in twenty.

**Rules** (paired by seed; 10,000-draw bootstrap, `default_rng(0)`; EVEN and OWN each against TODAY)
1. **It helps:** apples per life after Button World: 97.5% interval above 0.
2. **It is not bought with danger:** wall crashes per 1,000 chances after Button World: average not above TODAY's, and upper end below +14.
3. **It costs little in school:** apples after school: lower end above -25%.
4. **It costs little in the new world:** Button World lives survived: lower end above -5 points.

**Adopted only if all four hold.** If both pass, the one with more apples after Button World; within 0.3 apples the simpler one (EVEN).
**OWN must also beat BIG on rule 1's number** (95% interval above 0). If not, we may only say that a bigger brain forgets less.

**The words, separate from adoption** (each Bob against his own school exam)
- **"He remembers the game":** at least 75% of his school apples kept, lower end above 50%.
- **"He remembers danger":** wall risk after minus before: upper end below 14 (v1 said 28; ChatGPT was right that this is more than double).
- Otherwise: "he forgets less".

**Reported beside:** how many wall chances he met, how long he lives, starving, his own body as a danger, how much each part moved, and how much he learned in Button World (a Bob who learns less there also forgets less).

## Not taken from the council
- **Settling as the cure.** Tried, see above. HELD stays as the mark to beat.
- **A sham for EVEN** (DeepSeek). TODAY relives exactly as many moments, and the test uses Bobs that no choice was made on.
- **EWC**, protecting single weights (a later way for all three). It needs one more setting and a moment when somebody says "now protect". If OWN fails, this is next.
- **A third body.** Right for later; it is what the smell body and the robot are for.

## My guesses before step 1
| | chance |
|---|---|
| OWN + EVEN keeps at least half of his apples in step 1 | 40% |
| BIG + EVEN does | 10% |
| EVEN passes all four rules in step 2 | 40% |
| OWN passes all four, if it gets there | 50% |
| anybody "remembers the game" (75%) | 15% |

My worry for OWN: Snake's own predictor learns only from what he relives, while the senses part keeps moving. In v1, everything back except the senses part gave 1.07 apples.

## What it cannot show
Two worlds, one order. Not whether he forgets Button World after Snake, not ten worlds, and not the same body in a new world, where OWN changes nothing.
