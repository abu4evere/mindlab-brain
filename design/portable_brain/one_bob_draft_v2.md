# One Bob from the best parts (DRAFT v2, 26 Dec 2026)

**Status:** second sketch, after the council (`roundtable_one_bob_v1_2026-12-26.md`) and the coin check below. Nothing built, nothing locked, `portable/core` not changed. Nothing is built before the test on the 720 new Bobs is read. (Read on 26 Dec, 18:04: HERE passed and is Bob since then, `findings_who_lives_best.md`.)
**The creator's order, 26 Dec, about 03:00:** "ok so we should try on new Bob and then put all best Bobs in one brain and try it together." The first half runs now (`study_who_lives_best_frozen.md`). This is for the second half.

## The parts on the table
| part | what it is good for | how sure | whose work |
|---|---|---|---|
| **Curiosity that wakes up** | does not go to sleep when the world changes | 23 Dec, passed its locked test; already in him | we wrote the drive, he uses it |
| **Own know-how for each body, refreshed memories** | away in another *body* and back | 960 new Bobs, final | we wrote it |
| **HERE** (half of the reliving even, half by surprise, surprise only for the body he is in) | the same journey, and living well at home | old Bobs; the test on 720 new ones runs | we wrote the rule |
| **The fly's cells** (200 silent cells wired by dice) | another *house* with the same body: two opposite rules in two places | 96 new Bobs, final. Price: starts 11 points lower when an old rule holds behind new walls. In Snake and Button World no clear help | the creator's idea; the wires are dice, what he writes on them is his |
| **Keeping rules** (a second rule, knowing a place at first glance, a fair bar, senses that settle, a cleared head) | another house: he keeps three quarters of home after 20,000 steps | old Bobs, mostly 48 at a time | **we wrote it, with about ten numbers in it**; what is in the rules is his |

**What does not come in:** an even memory of his whole life (KEEP) and half and half (BOTH): looks 33 and 34. More room alone. Fading wires. The photo.

## The point
These parts were made for **two different journeys**: another body (HERE), another house with the same body (fly's cells, keeping rules). No Bob has made both journeys in one life. HERE does not know the houses home again: with one body he is the same as HALF, and HALF comes home with 39 right of 100.
And good parts can spoil each other. KEEP looked sensible and made HALF worse at home. So **one part at a time**, and after each one both journeys are checked again.

## The steps
1. **Take coin 1 out of the rule part** (below) and make its places belong *to* a body.
2. **Lock its numbers. Then worlds it was not made for** (new Bobs): more than two rules; houses that look different but have the same rule; a rule that changes while nothing looks different; a body with other senses. Against a Bob with as much room but without the part. Where two places look exactly the same nobody can tell them apart by looking, so he gets time to find out by trying. **If it fails here, it stays out.**
3. **Side by side on the same new Bobs:** HERE; HERE + fly's cells; HERE + rule part; HERE + both. In the journey between bodies not clearly worse than HERE, in the journey between houses not clearly worse than the fly Bob.
4. **One life with both journeys** (new Bobs): house A, house B, another body, home. Against HERE alone, today's Bob, a newborn, lying hunger and random moves. Counted too: does he learn a *new* house faster than a newborn? Keeping is not yet understanding.
5. Then the worm exam, also with a Bob who never travels.

A part that does not help in the whole is left out, even if it won its own test.

**An idea of mine, for after step 3:** HERE says "surprise only for the body I am in". The same sentence could be said about the *house*: surprise for the place I am in, evenness for the others. He would need to know places for it, and for that he has only what we wrote (the rule part). Not tried.

## Born with it or grown? The creator's answer, 26 Dec, about 13:35
"Ok I like it i just want to check against our own hard rules we cannot give coin for him so if you saying its general not specific one that would be fine". So: **born with it, on one condition: general, no coin in his pocket.** All three of the council and I are for "born" too.
Animals bring a rough form of it along: according to PubMed (abstracts read), when rat pups leave the nest for the first time a rudimentary map is already there; cells for direction work like a grown rat's at once, cells for places get better with age (Langston et al. 2010, [10.1126/science.1188210](https://doi.org/10.1126/science.1188210); Wills et al. 2010, [10.1126/science.1188224](https://doi.org/10.1126/science.1188224)).
We say openly: this part is ours.

## The coin check (26 Dec, 13:36, the code read against our hard rules)
Read: `build_core.py` of `keep_rule`, `glance`, `settle`, `head`, and the made `core.cpp`.

| hard rule | the rule part |
|---|---|
| no meaning written in | **holds.** It works with "a need moved much more than usual" and "it went the way the rule expected". Nothing about foods, walls, houses, or good and bad |
| no payment for the thing we want to see | **holds.** Nothing rewards him for keeping rules apart |
| nobody tells him that his world changed | **holds.** (A told Bob exists only as a check) |
| no names in the code | the word `food` is there six times: an old switch from the study `come_home`, off, it knows nothing about food. Only a name, but it goes when the code is rebuilt |
| nothing tied to one world or one body | **does not hold yet** |

**Coin 1: how different a view must be to count as a new place (1.2).** `scale_look.py` measured how alike two moments are at home and how far the other house is from home, and the number was put about there. So we looked at our two houses and gave him the line between them. It is also a sum over his 32 senses: with more or fewer senses the same number means something else. (Look 35, 26 Dec 20:15: true, in three other bodies the number fails; two ways of measuring it himself were tried and are not good enough either, `new_place_looks_v1.md`.) **Repair:** he measures it himself, against how much his own view usually changes (as it already is for "a need moved much more than usual").
**Coin 2, smaller: the numbers for trust** (how many of the last bites count, 3 of 5, 4 of 5, doubt at 4 or 2, 30 and 100 moments). They say nothing about foods or houses, but they were chosen on old Bobs in this one little world (`tune_look.py`). They cannot be made to vanish; they are locked and must hold in step 2.
**A belief we wrote, to be said openly:** that a rule belongs to a place, and a place is known by its look. In a world where rules do not go with places it may help nothing. Partly tried: when the rule turned inside the same house he still managed (look 26: 35 against -17 after 1,000 steps, 48 old Bobs).

**So today the honest words are: the idea is general, the numbers are not yet.**

## Prior work
- The pieces: `PRIOR_WORK.md`, sections 3 and 10, and the prior-work parts of the plans named above.
- One paper asks for just this: *Continual Reinforcement Learning Is an Integration Problem* (Meinert et al. 2026, arXiv 2610.41809): ten demands on a lifelong learner, and the claim that no published agent is shown to meet them all. [introduction only]
- Two quick searches (26 Dec) for silent expansion cells + own modules + reliving in one learning agent found no paper with all three. Near: SSDE 2025 (arXiv 2503.05246; frozen and task-own parts, parts taken out one by one), the fly's circuit as a module for continual learning, not in an acting agent (arXiv 2502.01427), and FlyGCL (arXiv 2609.25146; dice-wired cells that choose among experts). SANE (arXiv 2301.00141) reports that joining modules helps when they fit together and hurts when they contradict each other. [search summaries only; "not found" is not "new"]

## What it cannot say
Everything so far happened in tiny worlds. A Bob from all the best parts of *these* worlds can still be helpless in the next one.
