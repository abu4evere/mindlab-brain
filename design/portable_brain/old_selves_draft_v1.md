# Old selves: can a photo open the Bob he was at home? DRAFT v1

23 Dec 2026, night. **Nothing here is locked, and no new Bob was run.** The council has seen it (`roundtable_old_selves_v1_2026-12-23.md`): almost this test exists already (Erden et al. 2025, arXiv 2505.09003), and the draft has a mistake in how copies are put away. This version stays as it was sent. Three looks with old Bobs are in it; they are hints and prove nothing.
Where it comes from: the creator's photo idea (`study_photo_frozen.md`), and what part 1 of it showed (`findings_photo_part1.md`). It changes nothing in the big forgetting test (`study_forgetting_cure_frozen.md`).

## In one paragraph
In part 1 the photo picked old days and Bob relived them. That brought back little: even the right days could not rebuild what was overwritten. The best at home was something else: an old copy of his know-how, put away earlier and opened by the photo. So now the photo does not open old *days*. It opens an old *Bob*. He puts himself away now and then, together with a small album of what he saw. When he wakes up he looks around once. If the place looks like an old album, he wakes up as the Bob who lived there, and lives on as him.

## What the three looks say (old Bobs, 23 Dec)
The score is the balance: good minus bad first bites out of 100 rooms. +100 is all right, 0 is knowing nothing, below 0 is the other house's rule.

**Look 1, how much of him must be kept?** (12 Bobs, `copies_look.py`) We opened the last copy from home ourselves:

| at home | balance |
|---|---|
| himself now | -27 [-40, -16] |
| old know-how, but the senses of now | +47 [37, 56] |
| **all of him, with his old senses** | **+82 [75, 87]** |

His senses go on changing while he is away, and his old know-how no longer fits them. So a copy must be **all of him: 9,292 numbers**, not only the know-how (3,457).

**Look 2, thirty copies by the calendar** (24 Bobs, `album_look.py`). A copy every 1,000 steps, and the photo must find the right one. My rule for this, written down before the run, did not work well: at home it opened a copy from home in about half of the rooms. With another rule he found the right house in 94-97% (look 1), but often a copy that was too young and knew little.

**Look 3, one old self per place** (24 other Bobs, `selves_look.py`). Every copy gets an album: 100 views of its own days.
- *Is this a place I know?* Two albums from the same house are alike (0.55 to 0.99, middle 0.93). Two from different houses are not (0.01 to 0.12). There is a wide gap between them.
- *Who am I here?* One look, two selves to choose from: the right one in **99% of the rooms**, in both houses.

| | at home | in B |
|---|---|---|
| himself now | -22 [-32, -12] | +58 [50, 66] |
| **the self that one look opens** | **+78 [73, 83]** | **+57 [49, 65]** |
| always the old self | +79 [74, 84] | **-47 [-54, -40]** |

The last line matters: the wrong self costs a lot.

## Before we get excited
1. **This is nearly sure to work here, and that makes it a weak question.** Whoever keeps all of himself and opens it again *is* the old Bob. "He remembers his home" is then no wonder.
2. **It is not one Bob who knows two houses. It is two Bobs who take turns.** What he learns in B never reaches the Bob at home. A hundred places would need a hundred Bobs.
3. **Our two houses are easy to tell apart.** Their walls light up different numbers in his senses. 99% says little about a harder world.
4. **A photo can lie.** If home changed while he was away, it opens a Bob who is sure and wrong.

So the test must not ask "does it work?" but: **does he do it all by himself, in a normal life, while he goes on learning? What does it cost? And where does it break?**

## The idea, exactly
- **Putting away.** Every 1,000 steps he makes a copy of all of himself, with an album: 100 views from these 1,000 steps, drawn by dice.
- **Do I know this place?** He compares the new album with the ones he has. Likeness above 0.3 (in the middle of the gap): the same place, the new copy takes the place of the old one, because he has grown. Below for all: one more self.
- **Waking up.** At the start of every life he looks once and becomes the self whose album looks most like it. Himself as he is now is one of them. No limit is needed.
- **Living on.** He goes on learning as that self. His memory stays the same size, 5,000 moments; each moment knows which self lived it, and a self relives only his own.
- Nobody tells him what a house is, how many there are, or when he moved. **We do choose when he looks** (at waking up) and how often he puts himself away.

**What it costs:** two selves are 18,584 numbers and their albums 6,600. Together that is 2.7 times one Bob. So the fair rival is one brain of that size.

## The test, first proposal
Same two houses, new Bobs from seed 4096 (they were kept for part 2 of the photo and are untouched). Normal lives, learning on: **house A, house B, house A again, house B again,** 15,000 steps each. Exams as before (40 rooms per house, learning off) before every move.

| arm | what it answers |
|---|---|
| **TODAY** | the Bob we have |
| **SELVES** | the idea |
| **TOLD** | the same, but we open the right self: the best that is possible |
| **DICE** | the same, but dice choose the self: is it the picture? |
| **BIG** | one brain with as many numbers as two selves and their albums: is it only more brain? |
| **RANDOM** | random moves in the same rooms |

**And the photo that lies: CHANGED HOME.** For a copy of TODAY and of SELVES the good food at home was swapped while he was away. How many lives until his first bites are more right than wrong again? Here TODAY should win, because he comes back with the rule that is now right.

| we may say | only if (95% intervals, whole Bobs) |
|---|---|
| **1. "He comes home and knows it"** | right after the return, at home: SELVES above TODAY, **and** less than 10 points below his own score before the trip |
| **2. "He finds the right self himself"** | on the average of both houses: SELVES above DICE, **and** less than 10 points below TOLD |
| **3. "It is more than a bigger brain"** | on the average of both houses: SELVES above BIG |
| **4. "The other house does not pay for it"** | in B: SELVES less than 10 points below TODAY |
| **5. "A changed home costs him more"** | CHANGED HOME: SELVES needs more lives than TODAY. We say it in the same place as the good news |

Only told: how many selves he ends up with (two is right), how often he wakes up as the wrong one, whether both selves are still good after the fourth stay, how fast he learns B the first time, rooms right in both houses.

**Checks before new Bobs:** with only one self he is today's Bob, move by move; a self that is put away and opened again is the same, bit by bit; the runner on throwaway Bobs 1180-1183; the analysis on made-up Bobs, written before the data; blind recompute after it. How long it takes we measure on the throwaway Bobs.

## My guesses, before anything
| | me |
|---|---|
| 1. comes home and knows it | 85% |
| 2. finds the right self himself | 80% |
| 3. more than a bigger brain | 75% |
| 4. the other house does not pay | 65% |
| 5. a changed home costs him more | 85% |
| exactly two selves in at least 9 of 10 Bobs | 75% |

## Prior work (how much was read is in brackets)
**This is not new in kind.** Keeping one know-how per place and choosing by what one meets is an old idea, in machines and in brain research.
- **da Silva et al. 2006, RL-CD** [**not read**: the page did not open; only what others write about it]: several models, the one that predicts best is used, a new one is made when none is good enough. Probably the closest ancestor. **To read before a lock.**
- **Doya et al. 2002, Multiple Model-Based Reinforcement Learning** [search summary]: several pairs of predictor and chooser; who predicts well gets the say.
- **Zhang et al. 2022, DaCoRL** ([arXiv 2209.00347](https://arxiv.org/abs/2209.00347)) [first third of the text, the rest as a summary, read for me]: walks at random first, takes the average of what it sees, and decides whether this is a known kind of task or a new one; shared senses, one output part each, no labels. Close to our "do I know this place?". An ordinary reward task; as far as read, coming back is not reported on its own, and no wrong or random one is opened as a control.
- **Kessler et al. 2022, OWL** ([arXiv 2106.02940](https://arxiv.org/abs/2106.02940)) [most of it read for me]: same view, opposite rule; shared senses, one output part per task, found by which one predicts well.
- **Libraries of old policies:** Rosman et al., Bayesian Policy Reuse ([1505.00284](https://arxiv.org/abs/1505.00284)) and its deep version ([2204.07729](https://arxiv.org/abs/2204.07729)); Lifetime policy reuse ([2106.01741](https://arxiv.org/abs/2106.01741)); Hierarchical Orchestra of Policies ([2411.03008](https://arxiv.org/abs/2411.03008)), which mixes saved copies; Ctrl-Z ([1910.03732](https://arxiv.org/abs/1910.03732)), which goes back to an older copy when things get worse; Evolutionary Neuroplastic Agent ([2611.21598](https://arxiv.org/abs/2611.21598)) [all search summaries].
- **In brains:** Sanders, Wilson & Gershman 2020 ([eLife 51140](https://elifesciences.org/articles/51140)): the map in the hippocampus changes when the animal believes it is somewhere else, and a new memory begins when the place seems new. Heald, Lengyel & Wolpert 2021, Nature ([PMC8809113](https://pmc.ncbi.nlm.nih.gov/articles/PMC8809113)): people keep several movement memories and choose by what fits the situation. [search summaries]

**What might be left for us:** a small Bob with hunger, in one life without a teacher, whose *senses* also change, so that know-how alone is not enough; a wrong self and a changed home as honest tests. I did not find that. Not found is not new.

## What I would like the council to attack
1. Is this still memory, or only two brains with a switch? What would make it a fair question?
2. Is BIG the right rival, and is it big enough?
3. He only looks when he wakes up. Is that a gift from us?
4. Which test would break it soonest?

## My own opinion
As a test of *forgetting* this is too easy. As a test of *knowing where he is, by himself* it is fair, and CHANGED HOME is the part I would trust most.
The harder and better question comes after it: **what should all his selves share?** The creator's idea of two memories, a slow one that lasts and a fast one for the life of now, points there. The old selves would be the fast part, and what is true in every house would go into the slow one. That is not in this draft.
One hint for later: with his old know-how but new senses he got only +47 of +82. In the big test NEW keeps an own know-how for each body but shares the senses. That plan is locked and stays as it is. We should only remember this when we read its result.
