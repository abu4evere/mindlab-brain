# The growing land: children and food in the ground (v1, 27 Dec 2026)

**Status: built, tried with walkers written by us; the first Bobs (look 69) have not lived yet.** Old rules hold: a look is a hint, no test.
The creator's yes, 27 Dec, about 22:31: "yes go ahead build children and buried food". The question behind it: `growing_bobs_sketch_v1.md`.

## In plain words
Many Bobs live in one land with the seeds of `seeds_world_v1.md`. Food is limited. Whoever eats more than he needs gets fat; whoever is fat enough has a child, and the child takes a part of the fat with it. Everybody dies, of hunger or of old age, and his brain dies with him. A child knows nothing. It learns everything itself.
Food can be put into the ground. There it hardly smells, so only somebody who remembers the place can come back for it.

## The laws (`portable/worlds/growing.py`)
- **Fat.** Half of what is eaten beyond being full becomes fat, the other half is lost. When hunger is at its worst, fat burns instead. No fat left: he starves.
- **Children.** With 6 of fat (one = from full to starving, 200 steps) a child is born within two cells of him. It gets 3, one is lost. Nobody chooses it, no sense tells it, nobody is paid for it.
- **Age.** A body lives 6,000 to 10,000 steps at the most.
- **The pouch and the ground.** One new move, the same one for all of it: with a fruit in the pouch it goes into the ground under him; with an empty pouch he digs under himself and eats what lies there; if nothing lies there, he takes the ripe fruit right ahead into the pouch. One new sense: the pouch is full. In the ground food keeps 3,000 steps, then it may sprout.
- **What lies in the ground smells only within one cell.** (To the creator I had said "it does not smell". From right beside it, it does a little: so a memory that is only roughly right already helps.)
- **Four stones** that never move, each with its own smell, so that places can be told apart by nose at all. Today's Bob has no sense of where he is.
- **Winter:** half of each year of 4,000 steps fruits ripen more slowly. No sense tells the season.
- **Bodies smell** (added about 23:04, before the first Bob, after the creator's yes: "yes let the child smell other Bobs"). By the same law as fruits, as strong as one ripe fruit. Half of it is what every body smells like, half is his own, by dice. A child does not smell like its parent, nobody smells himself, and nothing tells a child whose smell it is or that a parent is worth following.
- **The twin land "rots":** everything the same, also the pouch and the move, but what is buried is lost as food.

**What nobody writes:** that storing is good, where he put it, that a child is his, that winter comes.
**What we do write, openly:** all the numbers, the move, the stones, the smell within one cell, and that bodies smell.

## How the numbers were chosen
Only with walkers written by us (`studies/growing/people.py`, `people_out.txt`), before any Bob. The hoarder remembers perfectly and for free where his food lies: he shows the most that storing can be worth, not what a Bob can do. His child is a hoarder too.
1. Without a winter storing did not pay, not even for him: hoarders fell from half to 14% of the people in 18,000 steps (4 lands). My guess (60%) was wrong.
2. The first winter had a mistake of mine: nothing got ripe at all. I saw it because two different winters gave the same lives. Those runs are void.
3. The aim, written before the repaired winter ran: the mildest winter with which (1) a people of wanderers alone lives on in both lands, and (2) hoarders are more than 60% in the end in "hides" and fewer than half in "rots".

4. **Chosen: in winter fruits ripen four times more slowly.** 12 lands of 12,000 steps, half hoarders and half wanderers at the beginning:

| winter | hoarders in the end, "hides" | "rots" | wanderers alone live on |
|---|---|---|---|
| ripening at 0.25 | 65% | 36% | 6 of 6 lands, both |
| ripening at 0.35 | 49% | 2% | 6 of 6 lands, both |

So the milder one misses the aim. **Said openly:** the shares jump by 10 to 20 points from one count to the next (0.25: 75, 68, 69, 53, 65), so storing pays only a little here, and only for somebody who remembers perfectly. About 5 to 13 bodies live in a land, few in winter. I tried four speeds after the repair (0.1, 0.25, 0.35, 0.5) and took this one by the aim.

## Look 69: can a people of Bobs live on at all?
`studies/growing/survive.py`. 6 lands, 12 newborn first ones in each, 48,000 steps (12 years, about ten generations) or until the last one is dead. Everybody is "told small" (`one_bob/repair.py`), the one Bob as far as he is found; all are built the same, **nothing changes from parent to child yet**. So this look cannot say anything about growing brains, only whether there is a people in which they could grow.
Their dice are numbers of their own (1,000,000 and up): none of the new Bobs kept for tests is used.

| arm | |
|---|---|
| hides | as told |
| rots | the twin land |
| no scent | as hides, but bodies do not smell: nobody can notice another except by running into him |
| no learning | as hides, but nobody ever learns |
| lying | as hides, but whether a bite helps or harms is by dice |
| random | as hides, random moves |

**What counts as "a people lives on":** alive at step 48,000 in at least 4 of 6 lands.
**Void** if "no learning", "lying" or random moves live on in any land: then the land feeds everybody and learning is worth nothing there.

**Guesses, before the first life:**
- hides lives on in at least 4 of 6: 45%. rots: 45%. My worry: the newborn starves before he has learned which smell is good, and here others eat beside him.
- no learning, lying and random die out in all lands before step 12,000: 90%.
- He uses the ground: in "hides" he digs up more in 1,000 steps than random moves do: 30%.
- More bodies in "hides" than in "rots" at the end: 50%, I don't know.
- Smelling others (hides against no scent), counted on children born at least 1,000 steps before the end: fewer of them starve in their first 1,000 steps: 35%. They stay nearer to the parent than to somebody taken by lot, more so than without scent: 40%.
  Why I doubt it: where another Bob is, the fruit is often already eaten, and one more smell makes the air harder to read. A child finds out that others are worth following only if it lives long enough.
  With 6 lands this can only be a hint, whichever way it comes out.

**What comes after:**
- Lives on: the child gets the parent's build (sizes, length of memory, speed of learning, strength of curiosity) with small changes by dice, a bigger brain costs hunger, and the two lands are compared. Beside it, as promised in the sketch: smells that mean nothing (dice), parents by lot, brains that cannot change, several prices with zero among them. That is a plan of its own.
- Dies out: first look at who died, how old and of what; then one change at a time, each told. Nothing that a Bob would have to learn may be given to him.

## Prior work
Nothing here is claimed as new. Life in a grid with energy, children and inherited brains is old: Polyworld (Yaeger 1994), Echo (Holland), Avida and many more; learning within a life beside evolution: Hinton & Nowlan 1987, Ackley & Littman 1991 [known by name, not read again for this page]. Young animals that find food by going where others are, and rats that take over a food from the smell of another rat's breath (Galef and others, since the 1980s) [known by name, not read for this page; to read before anything is claimed]. Storing food: `seeds_world_v1.md`, last part. Prices for brains: `growing_bobs_sketch_v1.md`.
