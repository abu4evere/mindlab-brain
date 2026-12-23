# Eyes and a nose together (DRAFT v1, 23 Dec 2026)

**Status:** a report on three first looks and a proposal, for the creator. Not locked, no test Bob used, `portable/core` not changed, the council has not seen it.
By the rules I wrote before the looks, **I do not propose a big test of "eyes + nose" now.** I propose a smaller one, see below.

## In one paragraph
Bob can use a nose. Without eyes he follows it to the food: 1.95 apples per life, 0.50 when the nose smells ghosts instead of food, 32 of 32 Bobs. **But as soon as he has eyes too, the nose adds nothing.**
The nose would be worth a lot there: a simple follower written by hand goes from 13.1 to 19.5 apples with it in fog. Bob gets about 6.4 with or without.

## The body
Snake with the same rules, 10 x 10, 2 apples, 600 steps (`worlds/eyes_nose_snake.py`, tests in `tests/test_eyes_nose.py`). Nothing is labelled and nothing tells him what an apple is.
- **Eyes:** the same 8 rays. They reach the wall ("far"), 2 cells ("fog"), or nothing ("dark").
- **Nose:** the smell of the apples, stronger when nearer. One number, or two: the left and right tip of a forked tongue.
- **Ghost nose (the sham):** the same kind of smell, but from invisible ghost apples that feed nobody. A nose counts as used only if it beats this one.

## What the looks said (32 spare Bobs, seeds 1800-1831, 120 lives, apples per life, 95% intervals over Bobs)
**0. Is the nose worth anything? (`script_nose.py`, no brain, nothing learned)**

| | eyes only | eyes + nose | eyes + ghost nose |
|---|---|---|---|
| fog | 13.1 | **19.5** | 11.9 |
| far | 21.8 | 20.7 | |

Nose alone 16.8, ghost nose alone 4.2, random safe moves 4.1. **So fog is the fair body for the question. With far eyes a nose has nothing to add.**

**1. First look (`pilot.py`, 12 bodies, lives 41-120).** Nose minus ghost nose: fog, two tips +0.12 [-0.98, +1.15]; fog, one tip +0.01 [-1.01, +1.05]; far, two tips +1.30 [-0.36, +3.06]; far, one tip +0.10 [-1.25, +1.45].
No clear sign anywhere. Bob in fog does as well as with far eyes (6.52 and 6.48).

**Why? (`why_nose.py`, 8 Bobs, described only)** "Which side smells stronger" is the quietest thing his body tells him: it moves ten times less than what the wall rays say (variance 0.005 and 0.054). His senses part learns by
guessing the next raw numbers, all with the same weight, so a quiet number hardly counts. After 100 lives his inner state carries less of it (35% can be read out) than that of a Bob who never learned (49%).

**2. Second look (`pilot2.py`, rule committed first): turn quiet senses up.** General, for every number of every body, told nothing about noses. *Gain*: each number is measured against its own usual spread. *White*: the same, and what
several numbers say together is said only once.

| | nose | ghost nose | nose minus ghost |
|---|---|---|---|
| **no eyes**, as today | 1.06 | 0.52 | +0.54 [+0.39, +0.69], 28 of 32 up |
| **no eyes**, gain | **1.95** | 0.50 | **+1.45 [+1.31, +1.59], 32 of 32 up** |
| **no eyes**, white | 2.11 | 0.46 | +1.65 [+1.53, +1.78], 32 of 32 up |
| fog, as today | 6.37 | 6.25 | +0.12 [-0.98, +1.15] |
| fog, gain | 6.02 | 6.01 | +0.01 [-1.08, +1.15] |
| fog, white | 3.10 | 3.20 | -0.11 [-0.80, +0.63] |

Turning quiet senses up nearly doubles what a Bob without eyes gets from his nose. Beside eyes it does nothing, and "white" costs him half his apples. The rule says: neither goes on.

**3. Third look (`pilot3.py`, rule committed first): eyes that open later.** My guess was that the eyes teach him faster, so he never learns the nose. Puppies are born with closed eyes. So: eyes closed for 40 lives, then open.
**My guess was wrong, or this is not the way to use it.** With gain he had learned his nose (1.58 apples in lives 21-40, ghost 0.51). When the eyes opened he lost that (0.88 in lives 41-60, ghost 0.91), and after 40 lives with open eyes
the nose was no help: -1.46 [-2.93, -0.09] (97.5%) with gain, -0.14 [-1.76, +1.48] as today. He also ate less than Bobs whose eyes were always open. **New eyes made him forget his nose.** That looks like the forgetting we already know, inside one body.

## How I read it
- Known: he can learn a nose, and quiet senses are hard for him.
- Known: beside eyes he does not use it, in five ways of trying (one tip, two tips, gain, white, eyes later). 
- **Not known: why.** It fits what others saw in big networks: they lean on the sense they learn fastest from. But I have not shown that this is the reason here.
- With 32 Bobs I can only see a difference of about one apple. A small use of the nose could hide below that.

## What I propose
**A small real test first: "Can Bob live by his nose?"** The smell study of 22 Dec ended without an answer (one tip, today's hearing: 0.90 apples, sham about the same). Now there is a body and a way of hearing where the look is very clear.
- Arms: no eyes, two tips, gain: **nose, ghost nose, no nose**; the same nose as he hears today; random.
- 96 new Bobs (seeds 2200-2295). Rules: nose minus ghost nose above 0, and nose minus random above 0 (95%, paired bootstrap). Second question: is gain better than today's hearing?
- "Gain" must also not hurt a Bob with eyes before it may become part of him. In the look: -0.81 [-2.20, +0.56] in fog, so that is open and needs its own arm.

**Then the real riddle: why does he leave the nose when he has eyes?** Ideas, none tried, for the council:
1. *Own way in for each sense.* Eyes and nose each get their own small senses part, and only then come together (as in snakes, where eyes and heat sense meet in one place).
2. *Nights.* In some lives it is dark. Then the nose is needed again and again and cannot fade. This changes the world, so it needs care.
3. *First cure the forgetting* (draft v3), then try "eyes later" again. If new eyes erase the nose, the cure may be the real answer.

I would take 3 first: it costs nothing extra, because the cure comes next anyway.

## Prior work
In brackets: how much I read.
- **Animals** (from PubMed; abstracts). Newman & Hartline 1981 ([10.1126/science.7256281](https://doi.org/10.1126/science.7256281)): rattlesnakes have nerve cells that join eyes and heat sense. Schwenk 1994
  ([10.1126/science.263.5153.1573](https://doi.org/10.1126/science.263.5153.1573)): a forked tongue smells two places at once and so tells the side. Meredith & Stein 1983 ([10.1126/science.6867718](https://doi.org/10.1126/science.6867718)) and 1986
  ([10.1152/jn.1986.56.3.640](https://doi.org/10.1152/jn.1986.56.3.640)): joining senses helps most when each alone is weak. Ernst & Banks 2002 ([10.1038/415429a](https://doi.org/10.1038/415429a)): people weigh each sense by how sure it is.
  Collett et al. 2025 ([10.1016/j.cub.2024.12.034](https://doi.org/10.1016/j.cub.2024.12.034)): ants use smell and sight together.
- **Turning quiet signals up** (PubMed; abstracts). Srinivasan, Laughlin & Dubs 1982 ([10.1098/rspb.1982.0085](https://doi.org/10.1098/rspb.1982.0085)): the eye subtracts what it can predict, so that small details get the whole range. Carandini & Heeger 2011
  ([10.1038/nrn3136](https://doi.org/10.1038/nrn3136)): nerves everywhere divide by what is usual. In machines: Andrychowicz et al. 2020 ([arXiv 2006.05990](https://arxiv.org/abs/2006.05990)): always normalize what the agent senses [search summary].
  **So "gain" is not new; most learning agents have it. Bob did not.**
- **One sense at a time.** Turkewitz & Kenny 1982 ([10.1002/dev.420150408](https://doi.org/10.1002/dev.420150408)) [abstract]: senses that start one after another compete less. That is look 3; it did not work here.
  Vogelsang et al. 2026 ([10.1111/desc.70099](https://doi.org/10.1111/desc.70099)) [abstract]: networks that start with blurred sight do better later.
- **More senses can be worse in machines** [search summaries]. Wang, Tran & Feiszli 2020 ([arXiv 1905.12681](https://arxiv.org/abs/1905.12681)): networks with more senses often lose to the best single one. Wu et al. 2022
  ([arXiv 2202.05306](https://arxiv.org/abs/2202.05306)): learning is greedy and leans on the easier sense. Kim et al. 2024 ([arXiv 2410.09972](https://arxiv.org/abs/2410.09972)): learning to redraw everything misses what is small but matters.
- **Agents that smell** [search summaries]. Singh et al. 2023 (*Nature Machine Intelligence*, [10.1038/s42256-022-00599-w](https://doi.org/10.1038/s42256-022-00599-w)): learning agents follow a smell in the wind.
- I found no study that maps when a nose helps a learning agent that can already see. That may only mean I did not search well enough.

## Limits
One world, one kind of smell (no wind, it goes through walls), 32 Bobs that were used three times. The bodies and the two ways of hearing were picked by me. All of this is a look, not a finding.

## My guesses
| | chance |
|---|---|
| the small test passes (nose beats ghost nose, no eyes) | 97% |
| gain costs a Bob with eyes something real | 40% |
| after the cure, "eyes later" keeps the nose | 25% |
| own way in for each sense makes him use both | 35% |

## Questions for the creator
1. Do you want the small nose test, or straight to the cure?
2. May the council see this draft?
