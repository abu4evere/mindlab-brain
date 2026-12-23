# Can Bob live in a new world and still know the old one? (DRAFT v3 of part 2, 23 Dec 2026)

**Status:** a draft for the creator. Not locked. No test Bob was used, and Bob himself (`portable/core`) is not changed. The council has not seen v3.
v3 = v2 after step 1 (`forgetting_cure_draft_v2.md`), a look inside, two repairs, and a repeat on 96 Bobs that nobody had looked at.

## In one paragraph
Give each body its own know-how (its own predictor and scorer), and let every relived day be updated a little while he relives it. On 96 new spare Bobs he then keeps **60% [49, 73]** of his school apples
after Button World; today's Bob keeps 28% [21, 36]. That is a real step, and it is **less forgetting, not a cure**: he still loses about two apples of every five.

## What happened after v2
**1. The first tries (48 spare Bobs, from birth).** The rule from v2: go on only with at least half of the school apples.

| | walls per 1,000 chances: after school -> after Button World | apples: after school -> after | kept |
|---|---|---|---|
| today | 20.8 -> 75.1 | 4.35 -> 1.04 | 24% [17, 33] |
| EVEN (his predictor relives evenly) | 10.5 -> 53.2 | 5.13 -> 1.68 | 33% [25, 44] |
| BIG (shared, but as many numbers as OWN) | 18.0 -> 39.7 | 3.64 -> 1.43 | 39% [30, 52] |
| OWN (own know-how per body, + EVEN) | 10.5 -> 27.6 | 5.13 -> 2.16 | **42% [30, 59]: missed the rule** |
| COPY (OWN, but the new one starts as a copy) | 10.5 -> 38.5 | 5.13 -> 1.77 | 35% [25, 48] |

**2. A look inside OWN (`why_own.py`, 16 Bobs, described only).** Snake's own predictor still guesses well on relived days (error 0.0018 after school, 0.0019 after Button World), but on the days he really lives
its error grows from 0.0018 to 0.0031. A relived day starts from the inner state that was written down back then, and his senses part has changed since. **He practises in a head he no longer has.**

**3. Two repairs of that.** FRESH: whenever he relives a moment, the inner state he ends in is written into the next stored moment. No extra memory, no extra work. RUN: he walks through the 16 moments before it first; it needs a
diary of his whole life, so it only shows what a perfect repair could give.

| | apples: after school -> after | kept |
|---|---|---|
| EVEN + FRESH | 4.17 -> 1.37 | 33% [24, 47] |
| **OWN + FRESH** | 4.17 -> 2.37 | **57% [39, 83]** |
| EVEN + RUN | 3.53 -> 1.25 | 36% [27, 46] |
| OWN + RUN | 3.53 -> 2.24 | 63% [48, 86] |

RUN "keeps" more only because its school was worse. The apples after Button World are nearly the same for all three OWN versions there (2.2 to 2.4). So a share alone can fool us, and the rule got a second half.

**4. The repeat (`try_again.py`, 96 new spare Bobs, seeds 1900-1995).** Nine versions had been tried on the same 48 Bobs, so the best one looked better than it is. The rule was committed before any of these Bobs was born:
keep at least half of his own school apples **and** eat at least half of what *today's* Bob eats after school.

| 96 new Bobs | walls | apples | kept | of today's school apples | Button World survived |
|---|---|---|---|---|---|
| today | 23.1 -> 84.8 | 4.13 -> 1.15 | 28% [21, 36] | 28% | 87.7% |
| EVEN | 18.0 -> 53.6 | 3.74 -> 1.35 | 36% [29, 45] | 33% | 86.6% |
| OWN | 18.0 -> 23.6 | 3.74 -> 1.81 | 48% [39, 59] | 44% | 86.6% |
| **OWN + FRESH** | 14.5 -> 33.5 | 3.70 -> 2.21 | **60% [49, 73]** | **53%** | 89.7% |

- **OWN + FRESH passes. OWN alone does not**, by a hair. The second half of the rule was passed by a hair too (53%, needed 50%).
- After Button World OWN + FRESH eats +1.06 [+0.62, +1.48] more than today's Bob, and its wall risk is 51 lower [28, 78].
- **Is FRESH itself worth it?** Not sure: +0.40 [-0.06, +0.89] apples over OWN, but walls +9.9 [-6.9, +25.0], and he bites himself more often (78 per 1,000 chances, OWN 53). In both sets of Bobs the apples point the same way.
- **Does it cost him in school?** Not sure either: -0.43 [-1.50, +0.63] apples. This is the weak spot of the real test, see below.

## The real test (needs its own freeze and its own yes)
As in v2: school (40 lives of Snake) -> exam -> 15,000 steps of Button World -> the same exam -> 10 normal lives at home.

| arm | what it answers |
|---|---|
| **TODAY** | the Bob we have |
| **NEW** | OWN + EVEN + FRESH |
| **OWN** | NEW without FRESH: does FRESH do anything? |
| **BIG** | everything shared, with EVEN and FRESH, and as many numbers as NEW: or is it only a bigger brain? |
| NEWBORN in Button World | does an old brain help or hurt him in a new world? |
| RANDOM | random moves in both worlds |

**Rules** (paired by seed, 10,000-draw bootstrap, `default_rng(0)`, 95%; one candidate now, so no split)
1. **It helps:** apples after Button World, NEW minus TODAY: interval above 0.
2. **Not bought with danger:** wall risk after Button World: average not above TODAY's, upper end below +14.
3. **It costs little in school:** apples after school: lower end above -25%.
4. **It costs little in the new world:** Button World lives survived: lower end above -5 points.

Adopted only if all four hold. NEW must also beat BIG on rule 1's number, or we may only say "a bigger brain forgets less". If NEW does not beat OWN there, we may not say that FRESH helps; whether to keep it is then the creator's choice, with both sets of numbers shown.
Words as in v2: "he remembers the game" needs 75% kept with the lower end above 50%. **I do not expect him to reach that.**

**Size: 576 new Bobs (seeds 3000-3575), not 288.** `again_power.py` played the test 400 times with the Bobs we have. Rules 1, 2 and 4 hold practically always. Rule 3 is about a coin flip with 288 Bobs (42-54%), and holds in 78-89% with 576.
Two reasons: Bobs differ very much from each other, and the average itself is a little lower (-0.43 apples, not sure). If the school cost is real, more Bobs will show it, and then he should fail. Four brains x 576 Bobs is about three hours on this PC, going by the speed of the repeat.

## Prior work, added to v1's list
In brackets: how much I read.
- **Kapturowski et al. 2019**, R2D2: stored inner states go stale ("recurrent state staleness"); walking through some moments first ("burn-in") helps in part. [search summary] That is RUN.
- **Hafner et al. 2023**, DreamerV3 (arXiv 2301.04104): evenly drawn replay; inner states are stored while the agent acts, replay starts from them, and the fresh ones are written back into the store. [the replay section, read for me] **So FRESH is not new; it is
  their way, in a much smaller brain.** They do not test it alone there, as far as that section says.
- **Kessler et al. 2022**, OWL (AAAI, arXiv 2106.02940): shared senses, a separate head for every task, because one head cannot serve tasks that want different things. [search summary] Close to OWN.
- **Wolczyk et al. 2021**, Continual World (arXiv 2105.10919): separate heads alone still forget a lot when the shared part is simply trained on. [search summary] Fits our look 2.
- What would be ours: the parts together in one very small brain that moves between bodies, tested from birth, and the look inside that says why.

## What it does not show
Two worlds, one order. Not the same body in a new world (there OWN changes nothing). "One brain for every body" becomes "one pair of eyes for every body, and its own know-how for each": 3,393 more numbers per body.

## My guesses
| | chance |
|---|---|
| NEW passes rule 1 | 95% |
| NEW passes all four | 65% |
| NEW beats BIG | 85% |
| NEW beats OWN | 60% |
| "he remembers the game" | 5% |

## Questions for the creator
1. May the council see v3?
2. Is "one pair of eyes, own know-how for each body" still the Bob you want?
