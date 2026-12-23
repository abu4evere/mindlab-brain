# A bad memory: does Bob forget danger, and should his brain keep it better? (DRAFT v1, 23 Dec 2026)

**Status:** a draft for the creator to read. Not locked, nothing built, no Bob was run. All numbers below come from runs that were
already saved (`portable/studies/bad_memory/`, read-only). Order: the creator reads it, then the council, then his yes, then it is locked.

## The question
Bob learned by himself that walls are bad, with no pain sense. **After a long good time, does he still know it?** If not, can his own
brain keep it, without anyone telling him what is dangerous?

## My pushback first: we do not know yet that he forgets
I went looking for the problem in the saved runs, and **I did not find it.** So I propose two parts: **Part 1 asks whether he forgets.
Part 2, the bad memory itself, is built only if he does.** Building the cure first is how we would fool ourselves.

What the saved runs say (today's Bob, 144 Bobs, 40 lives each in Snake with eyes):

1. **Danger does not fade while he keeps living there.** His risk of hitting a wall is about the same however long ago the last crash
   was (against his own average: 1.03 in the first 250 steps after a crash, 1.07 [0.84, 1.35] after 1,000-2,000 steps). After more than 2,000 crash-free
   steps there is too little data to say (7 crashes in all). That is the gap Part 1 fills.
2. **He keeps getting better at both dangers.** Per 1,000 chances to crash with a safe move left:

   | | lives 1-5 | 11-20 | 31-40 |
   |---|---|---|---|
   | into a wall | 127 | 51 | **27** |
   | into his own body | 278 | 86 | **55** |

3. **Part of him already works like a bad memory.** He keeps 5,000 moments and throws out the least striking old ones first. A crash
   counts about 10 there, a meal 0.3, an ordinary step 0.03. So crashes are nearly always kept, and the part of him that **predicts** what a move does
   relives striking moments more often. The part that **scores** how good a place is does not: it relives all kept moments evenly. We made it so on purpose
   (Candidate B, 21 Dec), because reliving crashes too often had bent his scores.
4. **"Does he take it into a new body?" has a first answer: no sign of it.** In the saved 3D Snake study (48 Bobs), a Bob who had lived in flat
   Snake hit walls as often in his first 5 lives as a newborn: 23.3 against 22.5 per 1,000 steps (difference +0.8 [-4.2, +6.1]). That fits how he is built: a new body's senses are
   new numbers, and nobody tells him which one means "wall". It also fits the creator's view that he should learn a new body himself. So the
   new body is **not** part of this test.

**Something else I found:** his own body is now his biggest killer (51% of his deaths in lives 21-40, walls 44%), and in at least 94% of those crashes a safe move was
left. That is probably not forgetting, since he is still improving. A bad memory may do nothing for it. Part 1 logs why it happens, at no extra cost.

## Part 1: does he forget? (nothing about Bob changes)
**School:** Snake with eyes, 10 x 10 board, 40 lives, as always. **Then a long good time** of at least 15,000 steps, more than 3 times his
whole school (about 4,300 steps) and 3 times the size of his memory. **Then an exam.**

| arm | the good time | why |
|---|---|---|
| **TWIN** | none: straight to the exam | the same Bob, same school, same exam boards |
| **AWAY** | Button World, where there is nothing to crash into | another body, then home again (our open A -> B -> A test) |
| **OPEN** | the same Snake body on a very wide board, walls far away, as many apples per cell | the same body in a good time |
| NEWBORN | never lived | what "knows nothing" looks like |
| RANDOM | random moves | the floor every study needs |

- **The exam:** 20 new boards, the same for all arms, **with learning and curiosity switched off**, so we measure what is left and not how fast he learns it again.
- **After the exam** learning goes back on, and TWIN, AWAY and OPEN live 10 more normal lives. That shows what forgetting costs in real life.
- **Size:** 96 Bobs, new seeds 1200-1295. Luck alone moves the difference by about 2 per 1,000 chances (10 test lives, saved runs); the limit
  below is about 29. About half an hour on this PC with the C++ engine.
- **The world is not rebuilt:** board size and number of apples are settings the Snake world already has.

**Main number:** crashes (wall or own body) per 1,000 chances, where a chance is a step on which one move would crash him and another is safe.
Counting chances matters: a Bob who stays away from walls, or has a shorter body, would otherwise look wiser than he is.

**Rules** (AWAY minus TWIN, OPEN minus TWIN; paired by seed, 10,000-draw bootstrap, `default_rng(0)`; 97.5% intervals because there are two tries). "What school
taught" = his risk in school lives 1-3 minus TWIN's risk in the exam (about 143 in the saved runs):
- **He forgets:** the interval is above 0 **and** he lost at least 20% of what school taught.
- **He remembers:** the whole interval is below that 20%.
- **Anything else: unclear.** Then we say so and build nothing.
- **More afraid?** A long good time could also push the other way: the crash is kept while the quiet moments beside a wall are thrown out. Sign: fewer
  crashes, but also fewer apples or more starving than TWIN (95% intervals). This is reported, and it would speak **against** a stronger bad memory.

**Reported beside:** walls and own body apart; apples, starving, steps; the 10 lives after; and two looks inside:
- **Which part forgot?** The made-up walk toward a wall from `look_inside`, after school and after the good time: does he still *predict* the crash, and
  does the place still *score* badly?
- **Why does he crash with a safe move left?** At every such crash in the exam: how big a hunger jump did he expect from that move? Under a quarter of the
  true one = he did not see it coming. Over three quarters = he saw it and chose it anyway.

**A small pilot first** (seeds 1190-1197), looking only at the good time and never at the exam: OPEN must have at most a quarter of the wall crashes per step he had in
school lives 21-40, or it was not a good time. The board is the smallest of 40, 60 and 80 cells wide that manages it.

## Part 2: the bad memory (only if Part 1 says "he forgets")
| way | what it does | my view |
|---|---|---|
| A. Nothing | today's Bob | right, if Part 1 says he remembers |
| B. A second score just for bad | learns fast from bad, forgets slowly | my pick on 22 Dec; **I changed my mind** |
| **C. Relive the worst moments** | he keeps the moments that hurt his needs most, and his scorer relives them now and then, for life | **my pick now** |
| D. A fear alarm | a small network that warns "this came before a death" | no: it writes that death is special, and how far back to look |
| E. A pain signal | the body says "ouch" | the creator says no |

**Why C and not B:** his senses part keeps changing as he learns. A stored score can end up pointing at a picture that no longer looks the same to him. A
relived moment is seen again with today's eyes. C also needs no new network.

**C exactly:** he keeps the 200 moments, over all his bodies, in which his felt need got worse the most in one step. At every step his scorer relives one of them, beside the 16
it relives now. Two settings (200 and 1), the same in every body.

**Gift check.** It never names a wall, a sense, a move or a body. "Bad" is only his own need getting worse, which he already has. It does not act for him. What we would add is
a rule about memory: *"what hurt you most, you relive longest."* That is a real addition, and we should say so openly.

**The test** (new seeds; final sizes after Part 1): TODAY, BAD MEMORY, SHAM, RANDOM.
- **SHAM** relives just as many moments, picked by luck. In the curiosity test our sham was not an equal dose, and that made the result harder to read. This one is.
- **Adopted only if** (1) after the good time where he forgot, his crash risk is below today's Bob's, and (2) he does not become timid: apples in Snake, meals and survival in
  Button World hold, with the limits of the curiosity test (-25%, -15%, -5 points).
- **The sham decides the claim:** if BAD MEMORY does not beat it, we may only say "reliving more helps", and nothing is switched on without the creator.

## My guesses before the data
| | chance |
|---|---|
| He forgets after AWAY (another body) | 40% |
| He forgets after OPEN (same body) | 20% |
| He is more afraid after one of them | 15% |
| Part 2 is needed at all | 45% |
| If it is built, it passes its rules | 35% |
| ... and also beats its sham | 25% |

So my honest bet is slightly **against** needing a bad memory. "He remembers" would be a good result: Bob keeps what he learned through a whole life elsewhere, with nothing added.

## What can go wrong
- **Fear can grow too big.** Reliving only the crash and not the many safe turns beside the same wall makes the place look worse than it is. That is why Candidate B relives evenly, and why rule 2 exists.
- **Fear against his new curiosity.** Since tonight old tests go stale and pull him again. That pull changed only 1% of the crashes in the saved runs, but after a long good time
  everything is stale. The 10 lives after the exam would show it.
- **An exam without learning is not real life.** He may walk in circles and starve. That is why the 10 normal lives are there.
- **"He forgot" could mean "he sees differently".** After Button World his senses part has changed. The look inside helps to tell these apart, but does not prove it.

## What this cannot show
One need (hunger), one kind of danger (sudden and deadly), one body with eyes. Nothing about slow harm such as poison, or about whether he feels anything.

## Questions for the council
1. Is 20% of what he learned the right size for "he forgets"?
2. Is there a fairer good time than a wide board?
3. If he forgets, would you still choose B over C?
4. Is one relived moment per step too much? He now relives 16 evenly, and roughly 1 in 100 of those is a crash.

## Prior work
In brackets: how much I have read so far. The fuller list on pain is in ACL's `docs/research/pain_brain_or_body_2026-12-22.md`.
- **Lipton et al. 2016-18**, *Combating Reinforcement Learning's Sisyphean Curse with Intrinsic Fear* (arXiv 1611.01211) [abstract, search summary]: the closest work. Their agents avoid
  a disaster, stop meeting it, forget it and repeat it. Their cure is way D. **They found the problem we are only guessing at**; Bob differs in keeping striking moments.
- **Mahajan, Tong, Lee & Seymour 2025** (eLife, 10.7554/eLife.101371) [abstract, half the text through a summary]: a separate fear system weighted by how unsure the agent is; safer at little cost, while a fixed
  strong fear costs reward. A reviewer noted that one system more sensitive to punishment could behave alike.
- **Elfwing & Seymour 2017**, *MaxPain* (10.1109/DEVLRN.2017.8329799) [abstract, search summary]: separate reward and punishment scores. This is way B.
- **Schaul et al. 2016**, *Prioritized Experience Replay* (arXiv 1511.05952) [search summary]: reliving striking moments more often speeds learning but bends it, and needs a correction. The risk in C.
- **Rolnick et al. 2019**, *CLEAR* (NeurIPS; arXiv 1811.11682) [search summary]: mixing old moments with new ones protects old skills, even with a small memory.
- **Bouton 2002** (Biological Psychiatry, 10.1016/S0006-3223(02)01546-9) [search summary]: in animals, fear that fades is mostly covered by new learning, not erased, and can come back in another place or with time.
- **Gale et al. 2004** (J Neurosci, PMC6729345) [title and search summary only]: fear memory in rats tested 16 months later. To read before the lock.
- **Wu, Haggerty, Kemere & Ji 2017** (Nature Neuroscience, 10.1038/nn.4507) [search summary]: rats' brains replay the path to a place where they were shocked, just when they avoid it. The animal cousin of C.
- **Denrell & March 2001**, *the hot stove effect* (Organization Science 12:523-538) [abstract]: whoever avoids a thing after one bad try never finds out it became safe. A bad memory makes this worse; his new curiosity works against it.
- **Our own:** `look_inside`, Candidate B, `snake3d_transfer`, `curiosity_wake`; V2-30, where the first Bob's blame for poison grew into a general "don't bite".

## How it would run
On this PC with the C++ engine. Analysis written and committed before the runs and tried on made-up data with known answers; school must be the same step for step in all arms of a seed; a fresh recompute from the raw files before the findings are final.
