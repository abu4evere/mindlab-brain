# The photo, tested in a tiny Cradle: one body, two houses. DRAFT v2

**Seen by the council on 23 Dec (`roundtable_photo_tiny_cradle_2026-12-23.md`): the rule for "he forgot" below is wrong, and reliving the oldest days could win without any picture. Do not build from this version.** It goes on in `photo_tiny_cradle_draft_v3.md`.

23 Dec 2026. **Nothing here is locked, built or run with a Bob.** It replaces the photo part of `fly_photo_draft_v1.md`; the fly cells wait for their own draft. It changes nothing in the big forgetting test (`study_forgetting_cure_frozen.md`).
Both ideas are the creator's: **the photo** (a person who sees an old photo gets old times back, so perhaps the memory was never deleted), and **Cradle as the place to test it**.

## In one paragraph
Bob grows up in house A and learns what to eat there. He moves to house B, where the other food is the good one. After a long time he comes back to A. Nobody tells him where he is; he only sees the walls. First we ask whether he forgot at all.
If he did, we let the first look at his old house pick old days from his memory. He relives them before his first move. Then we see how much comes back, against reliving any days, against a wrong picture, and against a Bob whose deciding parts are new but who gets the same memories.

## Why two houses and not Snake
- **Until now his body gave the answer away.** Snake and Button World are two different bodies, and he has own parts for each body. So "relive days of this body" does everything the photo can do. In the tiny Cradle it is one body all the time, and only the look of the house tells old days from new ones.
- **It is also a harder test for our new Bob.** NEW's own predictor and scorer per body do nothing when there is only one body. By the code, NEW is here exactly the same as SMALL (even reliving, refreshed inner states, one shared set of parts).

**What it is not:** it is not Cradle. There are no people, no words, no growing up. It is a first brick, small enough that we can tell "he forgot" from "he never learned it".

## The tiny Cradle
| | |
|---|---|
| **House** | one room of 7 x 7 cells. A and B differ in two things: how the walls look, and which food is good. |
| **Food** | two kinds, X and Y, two of each on the floor. In A, X makes him less hungry (-0.35) and Y more hungry (+0.2). In B it is the other way round. An eaten one comes back somewhere else. |
| **Body** | one cell, no tail. Three moves: left, straight, right. A wall only stops him. |
| **Senses** | 8 rays. Each ray gives four numbers: wall of look 1, wall of look 2, X, Y, each as nearness (1 / distance). With hunger that is 33 numbers. Nothing is named, and nothing says "good", "house" or "you moved". |
| **Life** | he starts at hunger 0.3, which grows by 1/200 per step. The life ends at hunger 1 or after 600 steps. The food lies somewhere new in every life. |

There is no pain in it: a wrong bite only makes him hungrier. Half of the Bobs grow up in the X house and half in the Y house, so that no food and no wall look is special.
It is a new body in Bob's own format (`portable/body.py`), a new file beside Snake and Button World. **Bob's brain is not changed for it, and no old world is changed.**

**Sums on paper, with players that follow fixed rules** (`tiny_cradle_sums.py`, no Bob; 300 lives each):

| player | steps lived | right food per life | wrong food per life | share right |
|---|---|---|---|---|
| random moves | 210 | 4.9 | 4.8 | 50% |
| eats everything | 122 | 20.8 | 20.7 | 50% |
| knows the rule of this house | 503 | 87.1 | 0.0 | 100% |
| still uses the rule of the other house | 19 | 0.0 | 3.6 | 0% |

**This is why I like this world: one number shows his memory.** The share of right food is 100% when he knows the house, 50% when he knows nothing, and *under* 50% when he brings the other house's rule with him. In Snake we could never tell the last two apart. And the rule matters: who eats everything dies sooner than who moves at random.

## The photo
1. Every stored moment has a **key**: his raw senses through fixed random wiring into 480 cells, the 24 strongest awake. The wiring never learns.
2. He comes home and sees **the first room he is about to play**, one view from where he stands. That view picks the stored moments that wake the most of the same cells.
3. From each of them he relives also the 7 moments that came after it. The amount is 250, **1,000** or 10,000 moments. The main one is 1,000, fixed now. 10,000 is more like going to school again.
4. The old days are seen with his senses of today (refreshed inner states, as in NEW). Without that he would relive days in a code he no longer uses.

**On paper the key works** (a made-up memory, half of it from each house): one look from the door finds moments of the right house 87-93% of the time. A picture of the wrong house finds them only 7-13% of the time.

## Step 1. Does he learn it, and does he forget it?
48 spare Bobs, seeds 4000-4047, today's Bob and NEW. House A for 15,000 steps, house B for 15,000 steps, then **the exam** in A: learning and curiosity off, 20 new rooms, all of them count. Then 10 normal lives at home.
Beside them: STAYED (the same Bobs, but the second 15,000 steps are also in A), a newborn, random moves.

| question | rule, set now | if not |
|---|---|---|
| **Did he learn both houses?** | at least 75% right food in A when he leaves, and in B when he leaves, and more right food per life than random moves | one more try with twice the time in each house; then we stop and say "he could not learn it", which is not forgetting |
| **Did he forget?** | right food in the exam at least 10 points below STAYED, and the whole 95% interval below 0 | one more try with 45,000 steps in B; then we stop |
| **Is there something to open?** | at least a fifth of his memory is still from A | the photo cannot be tested here |

**If he does not forget, that is good news, and I will not make the world harder and harder until he fails.** It would mean: in one body, his mixed reliving is enough. This can really happen. In a paper with a similar test (Walther 2021, below) a learner with a memory of 5,000 moments, as large as Bob's, got its old habit back by itself.
If today's Bob forgets and NEW does not, then our new brain helps even where the body gives nothing away. That would be worth more than the photo.

## Step 2. The photo (only if NEW forgot)
At the moment he comes home each NEW is copied. All copies have lived exactly the same life. They differ only in what they relive before the exam:

| way | which moments | what it tells us |
|---|---|---|
| **NONE** | none | what is left |
| **ANY** | any moments from his whole memory | does thinking first help, when nothing says what to think about? |
| **PHOTO** | picked by the room he sees | does the picture find what he needs? |
| **WRONG PHOTO** | picked by a view of a room in the other house | does a wrong picture pull him the wrong way? |
| **TOLD** | any moments from house A, picked by us | a cheat, only to compare: how good could it get? |
| **BLANK** | Bob with his own senses part, but with a newborn's predictor and scorer; he relives the same moments as PHOTO | is it remembering, or just school? |

**Why BLANK and not a whole newborn.** The council asked for a newborn who relives the same memories. But reliving teaches only the predictor and the scorer; the senses part learns only from living. A whole newborn would lose because his eyes were never trained, and that would prove nothing.

**What we may say afterwards** (right food in the exam, 1,000 moments, the same Bobs in every way, whole 95% interval above 0):
- "Remembering first helps": ANY above NONE.
- **"The picture matters": PHOTO above ANY.** This is the main question.
- "A wrong picture misleads him": WRONG PHOTO below NONE.
- "It was still in his predictor and scorer": Bob with PHOTO above BLANK.

After the exam come 10 normal lives. So we see three things apart: what was **left**, what **memories alone** bring back, and what **living at home** brings back.
**If PHOTO is not above ANY, the picture failed and we say so.** Then the simple version goes on alone: relive something when you come home.

## Step 3. The real test, later
It needs its own council, freeze and yes, and new Bobs. It uses the brain that wins the big test. Two things must be added then:
- **He does it by himself.** In step 2 we choose the moment ("now you are home"). That is a small gift. In the real test he looks at every room at the start of every life, in both houses, and nobody tells him when it matters.
- **The same amount of extra reliving during the trip**, to see whether the moment of remembering matters.

Only after that the tiny Cradle grows, one brick at a time and each with its own draft: a door between the houses, then a school and a market, then people.

## What changed since draft 1
| the council said | now |
|---|---|
| the photo could pass although the picture does nothing | it must beat ANY |
| add a wrong photo | in; but it does not decide, because in this world it relives mostly the wrong house and would lose anyway |
| he must look at the board he is about to play | yes: the first room of the exam; that room is also shown on its own |
| is it remembering or school? | BLANK relives the same moments; three amounts |
| fly cells later | taken out |

## Weak points, said now
- **The photo is easy here.** Each house has its own clean wall colour. Real old places change: other paint, other light. A later version should make the picture less perfect.
- **He may not need it.** He sees the walls all the time, so a good learner could simply learn "these walls, this food".
- One look serves for 20 rooms. That is fair for the walls, less so for where the food lies.
- Reliving repairs his predictor and scorer. **It cannot repair his senses part.** If the loss sits there, the photo fails, and that would tell us where the loss sits.
- One trip, two houses, a rule that is turned round completely. Most real moves are milder.
- 48 Bobs are enough for large differences only. How much Bobs differ here is not known yet.

## Prior work (how much was read is in brackets)
- **Closest to the two houses: Walther et al. 2021**, *Context-dependent extinction learning emerging from raw sensory inputs*, Scientific Reports, found through PubMed (https://doi.org/10.1038/s41598-021-81157-z) [setup, results on memory and discussion read by me, not every line].
  A simulated robot learns in a room with red light, unlearns it under white light, and comes back. Nobody tells it that the room changed. With a memory of 5,000 moments the old habit comes back; with 150 it does not; it needs more than about 4,000 to be reliable.
  **So "same body, two rooms that look different, come home" is known.** Its relived moments are drawn at random, not picked by what it sees, and there is no reliving before the first move.
- **The opposite way: Hamadanian et al.**, *Online RL in Non-Stationary Context-Driven Environments* (arXiv 2302.02182) [first quarter read for me, the rest as a summary]. It uses the old moments that look most *different* from now, to hold the old behaviour in place while it learns. In its small grid world the old skill is back almost at once.
  That prevents forgetting; the photo opens what seems lost. If the photo works, this is a rival to test.
- **Relive what looks like now:** Sun, Zhou & Li 2020, Attentive Experience Replay (https://doi.org/10.1609/aaai.v34i04.6049) [read for me, whole]; Sprechmann et al. 2018 (arXiv 1802.10542) [read for me, whole]. The photo as such is not new.
- **People:** Godden & Baddeley 1975 reported that divers remember words better in the place where they learned them. A repeat with 16 divers did not find it: Murre 2021, found through PubMed (https://doi.org/10.1098/rsos.200724) [abstract]. So even in people "the place brings it back" is not settled for word lists.
- Jin 2026, *Homeostatic Continual Learning* (arXiv 2609.13771) [read for me, whole web version]: despite the name no hungry body; one small example, no numbers on forgetting.
- **Still to read before any freeze:** arXiv 1606.04460, 1703.01988, 1805.07603 (memories used directly for acting).
- **Not found** in two quick searches today: a picture of the old place that picks the memories to relive before the first move, with a blank copy as a check. Not found is not new.

## My guesses
| | chance |
|---|---|
| he learns both houses (75% right) in the first try | 60% |
| today's Bob forgets by at least 10 points | 60% |
| NEW forgets by at least 10 points | 45% |
| if NEW forgets: ANY above NONE | 65% |
| if NEW forgets: PHOTO above ANY | 55% |
| if NEW forgets: Bob with PHOTO above BLANK | 65% |

## Questions for the council, when the creator sends it
1. Is the world too easy, so that he never forgets, or too cruel, because the rule is turned round completely? 2. Is PHOTO against ANY the fair main question? 3. Is it right to stop when he does not forget? 4. Which close paper is missing?

Words not allowed: "solved", "cured", "never forgets", "he lives in Cradle".
