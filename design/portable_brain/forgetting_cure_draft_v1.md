# Can Bob live in a new world and still know the old one? (DRAFT v1 of part 2, 23 Dec 2026)

**Status:** a draft for the creator. Not locked. Bob himself is not changed. No test Bob was used: all the looks below ran on spare Bobs (seeds 1190-1197 and 1400-1447).
Part 1 (`portable/studies/bad_memory/findings_forget_danger.md`) showed the problem: after a long time in Button World he hits walls three times as often and eats a quarter of the apples.

## The question
What is the smallest change in his brain that lets him live in another world for a long time and come home still knowing home?

## What I looked at first (23 Dec, 02:05 to 02:42)
**1. My first guess was wrong.** I thought Button World pushes his ordinary Snake days out of memory. It does not. He still has **56%** of them. After the same time at home he keeps only 33%, and at home he forgets nothing
(`count_memory.py`, 8 Bobs).

**2. The part that predicts forgot the most, and the part that senses moved under it.** I put parts of his school brain back, one group at a time (`which_part.py`, `which_part2.py`, 48 Bobs).

| his brain in the exam | wall crashes per 1,000 chances | apples per life |
|---|---|---|
| after school | 20.8 | 4.35 |
| after Button World | 75.1 | 1.04 |
| his senses part held still while away | 62.7 | 1.88 |
| held still, and the school's scorer put back | 44.0 | 2.35 |
| **held still, and the school's predictor put back** | **25.4** | **3.85** |
| everything put back except the senses part | 41.6 | 1.07 |
| everything put back (check: must equal "after school") | 20.8 | 4.35 |

So holding the senses alone does not save him, and saving everything but the senses does not bring the apples back. Both have to be kept.
Holding the senses still did not hurt him in Button World (87.3% of lives survived, against 86.6%).

**3. He relives his accidents, not his days.** In part 1 his 36 school crashes were under 1% of his memory, but **24%** of everything his predictor relived in Button World. That comes from today's rule: what surprised or hurt
him most is relived most. In a sense he already has the "bad memory" we asked about, and it is too strong.

**4. Four simple cures, tried only while he was away** (`try_cures.py`; the ones with 15-16 Bobs were stopped early, because the run was slow and they looked weak)

| while away | Bobs | walls | minus today | apples | minus today |
|---|---|---|---|---|---|
| more old moments, picked by surprise and pain | 16 | 51.3 | -13.7 [-60.9, +29.2] | 0.97 | +0.18 [-0.28, +0.64] |
| his senses part relives old days too (SENSES) | 15 | 41.3 | -23.0 [-72.6, +36.1] | 1.40 | +0.58 [-0.12, +1.42] |
| **the old moments are picked evenly (EVEN)** | 48 | **28.2** | **-47.0 [-79.4, -15.5]** | 1.74 | +0.70 [+0.17, +1.28] |
| EVEN and SENSES | 48 | 20.6 | -54.5 [-83.9, -25.4] | 1.86 | +0.82 [+0.32, +1.37] |

(More old moments *and* SENSES, 15 Bobs: 31.0 walls, 1.56 apples.)

**5. The same two, switched on from birth, as they would really be** (`try_from_birth.py`, 32 Bobs). **This is weaker, and it is the honest number.**

| | walls after school | walls after Button World | apples after school | apples after Button World | Button World lives survived |
|---|---|---|---|---|---|
| today | 26.1 | 80.5 | 4.22 | 1.00 (24% kept) | 88.4% |
| EVEN | 13.1 | 48.4 (minus today -32.1 [-70.4, +6.9]) | 4.75 | 1.56 (33% kept) | 82.9% (-5.5 [-13.6, +2.7]) |
| EVEN and SENSES | 14.7 | 35.7 (minus today -44.8 [-84.1, +5.1]) | 3.71 | 1.04 (28% kept) | **76.1% (-12.3 [-21.0, -4.2])** |

**What I take from it**
- EVEN probably helps with danger, costs nothing extra, and does not seem to hurt school. **It does not bring the game back.** Even with it he still forgets (+35.3 [+14.4, +66.9] walls against his own school exam).
- SENSES makes him worse at the new world. **I drop it.**
- Choosing better memories is not enough. One small shared brain gets written over. That is what look 2 says too.

## The two changes I propose to test
**EVEN: relive ordinary days too.** Today half of what his predictor relives comes from the last 500 steps and half is picked by surprise and pain. Under EVEN that second half is picked evenly from everything he remembers.
The number of relived moments stays the same. Nothing is added; one lean is taken away. What he *stores* still follows today's rule.

**OWN: each body keeps its own predictor and scorer.** Today 6,777 numbers are shared by all bodies. The senses part (3,384) stays shared and keeps learning. The predictor (2,560) and the scorer (833) become part of the body, like the
small parts each body has today. A relived Snake moment then teaches Snake's own predictor, so it can follow the senses part as that changes. **I have not tried this one.** It needs work in the engine and its own pilot first.

**Is it a gift?** Neither says what a wall, an apple or a button is. Bob's brain already gets a separate small part for each body, so OWN tells him nothing new. But OWN has a price for the bigger idea: **half of the brain that was
"one brain for every body" would no longer be shared.** If OWN wins, we must say that. The table below also asks what the sharing is good for.

## The test
School (40 lives of Snake) **-> exam -> at least 15,000 steps of Button World -> the same exam.** Learning and curiosity off in the exam, the same 22 boards, the first 2 not counted, as in part 1. Every change is on from birth.

| arm | what it is |
|---|---|
| **TODAY** | his brain as it is |
| **EVEN** | relives ordinary days too |
| **OWN** | own predictor and scorer per body |
| **OWN + EVEN** | both |
| SPLIT (the ceiling) | nothing shared at all. In Snake it forgets nothing by construction; what we learn is how a newborn does in Button World, so **whether a shared brain helps in a new world** |
| RANDOM | random moves in both worlds |

EVEN needs no sham: it relives exactly as much as TODAY. OWN has more numbers than TODAY; the council should say whether it needs a control of equal size.

**Size:** 144 new Bobs, seeds 1500-1643. By the pilot, 96 would leave EVEN's result too open (about +/-27), 144 gives about +/-22. About an hour on this PC.

**Rules** (paired by seed; crashes and chances summed over Bobs; 10,000-draw bootstrap, `default_rng(0)`)
1. **It helps:** wall risk after Button World, minus TODAY: 98.33% interval below 0 (three versions get a try).
2. **It costs little:** apples after school, minus TODAY: lower end above -25%. Button World lives survived, minus TODAY: lower end above -5 points (95% intervals).

**Adopted only if both hold.** If several pass, the one that keeps the most apples; within 0.3 apples per life of the best counts as equal, and then the simplest wins (EVEN, OWN, OWN + EVEN).

**The words are decided separately, so that a small gain is not called a cure:**
- **"He remembers danger":** his own wall risk after Button World minus after school: upper end below 28 (the limit of part 1).
- **"He remembers the game":** he keeps at least 75% of his school apples, lower end above 50%. Today he keeps 24%.
- If neither holds: "he forgets less".

**Reported beside:** his own body as a danger, how long he lives, starving, the first 10 normal lives at home, and what each part relived.

## My guesses before the data
| | helps (rule 1) | costs little (rule 2) | remembers danger | remembers the game |
|---|---|---|---|---|
| EVEN | 65% | 50% | 15% | 3% |
| OWN | 55% | 65% | 35% | 25% |
| OWN + EVEN | 70% | 50% | 45% | 30% |

SPLIT does as well as TODAY in Button World (sharing gives nothing there): 60%.

## What can go wrong
- **I picked EVEN after trying several.** The best of several tries always looks better than it is. From birth it was already weaker than in the first look.
- **EVEN may cost him Button World.** 5.5 points in the pilot, too uncertain to say. Rule 2 decides.
- **He relives fewer accidents.** In school that did not make him careless (13.1 against 26.1 walls), but a rarer and deadlier danger could be different.
- **OWN may not follow.** Snake's own predictor learns only from what he relives. If that is too little, the senses part runs away from it, as in the row "everything put back except the senses part".
- Replay alone has failed us before: in V2-10 home replay kept 0.11 of his 0.99, while freezing the shared planner kept all of it (V2-11).

## What it cannot show
Two worlds, two bodies, one order. Not whether he forgets Button World after Snake, not three worlds or ten, not the same body in a new world (the wide board of part 1, where OWN changes nothing).

## Prior work
In brackets: how much I read.
- **Isele & Cosgun 2018**, *Selective Experience Replay for Lifelong Learning* (arXiv 1802.10269) [abstract and the result passages]: **the closest to look 3.** They kept memories by surprise, by reward, by coverage, or evenly like life itself.
  Surprise and reward still forgot in most of their tests; even keeping was best. Bob's rule is surprise plus pain. The difference: theirs is about what is *stored*, EVEN is about what is *relived*.
- **Rolnick et al. 2019**, CLEAR (arXiv 1811.11682) [abstract]: replay of all past life strongly reduces forgetting without being told which task it is; throwing memories away at random works almost as well as keeping all.
- **World models that relive:** Kessler et al. 2022 (arXiv 2211.15944) [abstract]; Yang et al. 2024, WMAR (arXiv 2401.16650) [abstract]; Alyahya et al. 2026, ARROW (arXiv 2603.11395) [abstract, parts on memory]. ARROW is the nearest neighbour of
  EVEN: half recent, half an even sample of the whole past, given to the part that predicts. **So EVEN is not a new idea.** What would be ours is the test in a small brain with a body, and look 2.
- **Kapturowski et al. 2019**, R2D2 [search summary only]: stored inner states go stale when the senses part changes. That is the trouble in look 2.
- **Kirkpatrick et al. 2017**, EWC (10.1073/pnas.1611835114) [from our list]: hold the weights that matter. A possible later way.
- **Brains** (from PubMed; abstracts): McClelland, McNaughton & O'Reilly 1995 ([10.1037/0033-295X.102.3.419](https://doi.org/10.1037/0033-295X.102.3.419)): new memories are mixed in slowly among old ones, so that they do not destroy them.
  Wilson & McNaughton 1994 ([10.1126/science.8036517](https://doi.org/10.1126/science.8036517)): rats' place cells that fired together in the day fire together again in sleep.
  Rasch & Born 2013 ([10.1152/physrev.00032.2012](https://doi.org/10.1152/physrev.00032.2012)): a review of sleep and memory. van de Ven et al. 2020 ([10.1038/s41467-020-17866-2](https://doi.org/10.1038/s41467-020-17866-2)): replay inside a network, made by the network itself.
- **Rusu et al. 2016**, *Progressive Neural Networks* (arXiv 1606.04671) [search summary only]: a new network for every task, the old ones frozen, with side connections. No forgetting, but it grows with every task. OWN is a small cousin:
  only two parts are separate, and nothing is frozen. More work on separate parts per task must be read before anything is locked.

## How it would run
OWN is built and piloted on spare seeds first. If Snake's own predictor cannot follow there, OWN is dropped and we say so. Then: analysis committed before the runs, tried on made-up data, and a fresh blind recompute before the findings are final.
