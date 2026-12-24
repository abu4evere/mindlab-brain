# Draft 1: does Bob know the same food behind other walls, and do fading wires help him live there?

24 Dec 2026, 01:57. **Not locked. No new Bob was run.** Written on the creator's yes; the creator is asleep and gave me full say over the work until the morning.
Before this: `same_thing_looks_v1.md` (literature, looks 1 to 3) and looks 4 and 5 below. All numbers here come from old Bobs (4000-4047), so they are hints.

## The question in one line
Bob grew up in one house. The same foods, with the same rule, now stand behind walls he has never seen. **Does what he knows still feed him, and does it feed him better when wires he never used have faded?**

## Why he loses so much (looks 1 to 3)
The new walls light senses that never spoke in his life. Their wires still have the weights they got by dice at birth. So a new wall is noise to him, not "something unknown".
**Fades:** the weights of a sense that has never spoken in his life shrink by 1 in 1,000 each step. When the sense speaks for the first time the fading stops, and it learns from almost nothing. One rule for every sense, no meaning in it. Nothing acts for him.

## What looks 4 and 5 added tonight
**Look 4** (`same_test.py pilot`, 24 old Bobs). Balance = good minus bad first bites per 100 rooms.

| | today | fades | decay 0.0001 | decay 0.0003 | grew up behind both walls |
|---|---|---|---|---|---|
| at home | 78 | 79 | 75 | 71 | 69 |
| other walls, first day | 45 | **66** | 44 | 46 | 72 |
| after 300 steps there | 57 | **71** | 60 | 50 | 72 |
| after 1,000 steps there | 72 | 77 | 70 | 63 | 80 |

"Decay" is the old known way: *all* weights from the senses shrink a bit, always. Weak, it does nothing; strong, it hurts him at home (0.001: 15 at home).

**But then I counted bites, and fades ate no more good food than today's Bob** (32 against 39 in 1,000 steps). A better exam mark is not a better life. So:

**Look 5** (`life_look.py`, 48 old Bobs): how hungry is he while he lives there and learns? 0 = full, 100 = dead.

| mean hunger | first 300 steps | first 1,000 steps | stood still at a wall (first 300) |
|---|---|---|---|
| today's Bob, stays at home | 15 [13, 17] | 15 [13, 17] | 18 in 100 steps |
| grew up behind both walls | 21 [18, 24] | 19 [17, 21] | 30 |
| **fades** | **27 [23, 30]** | 26 [23, 28] | 39 |
| **today** | **36 [31, 41]** | 29 [26, 33] | 47 |
| random moves | 41 [38, 44] | 41 [38, 43] | 23 |
| newborn | 46 [42, 50] | 39 [36, 42] | 32 |
| fades minus today | **-9 [-15, -4]** | -4 [-8, 0] | -7 [-18, 3] |

- He does live better with fades: fewer bad bites, less hunger, mostly in the first 300 steps.
- **Today's Bob, moved to a house with the same foods, is hardly better off than random moves** (36 against 41), though he knows the foods. Nearly half the time he stands at a wall. *Knowing the food is not enough: he does not know the walls.*
- To have grown up in two houses is better than any trick of mine. The babies again (Jones et al. 2010).

## The test
**96 new Bobs, numbers 4096 to 4191**, never used. World, body, foods, rule: the two-houses world as it is; only his walls and his rule are put together in a new way. **No change to the world.**

| arm | what |
|---|---|
| TODAY | the Bob we have |
| FADES | the rule above, 1 in 1,000 |
| DECAY | the old known way, all sense weights, 1 in 10,000 each step (the strongest in the pilot that did not clearly cost him at home) |
| BOTH | today's Bob, grew up behind both kinds of walls, a room of each in turn. Not a rival: the mark for what is possible |
| NEWBORN | born behind the other walls |
| RANDOM | random moves |

Everyone grows up 3,000 steps at home. Then two roads, each from the same grown Bob: **same rule** and **turned rule** (the other food is good), 1,000 steps, learning on. Exams (learning off, 40 rooms, the same for all): at home when grown up; there on the first day, after 300 and after 1,000 steps.

## What counts (fixed before any new Bob is born)
Middle and 95% interval over the 96 Bobs, pairs with the same number compared. Hunger in hundredths.

1. **Does he know the foods there?** TODAY, first day, same rule, balance: whole interval above 0. And does he lose by moving: TODAY at home minus there, whole interval above 0.
2. **Main question. Do fading wires feed him?** FADES minus TODAY, mean hunger in the first 300 steps, same rule: whole interval below 0 **and** the middle at -5 or lower. Interval below 0 but the middle above -5: "yes, but small", and nothing is changed in Bob.
3. **The price at home:** FADES minus TODAY, balance at home when grown up: the lower end above -8.
4. **More than the old known way?** FADES minus DECAY, as in 2: whole interval below 0.
5. **The price when the rule is turned:** FADES minus TODAY, mean hunger in the first 1,000 steps, turned rule. Too high when the whole interval is above 0 and the middle is 5 or more.

**Fades goes into Bob's toolbox (a switch, off by default) only if 2, 3 and 4 say yes and 5 does not say "too high".** Making it a part of the standard Bob needs a second look in our other worlds and the creator's own yes. The locked plan of the big forgetting test is not touched in any case.
Also told, without a verdict: hunger over 1,000 steps, deaths, bites, steps at a wall, all exams, BOTH, NEWBORN, RANDOM.

## My guesses
1: 97% yes. 2: 75% yes (60% with the -5). 3: 85%. 4: 75%. 5 "too high": 20%.

## What it cannot tell
- Every thing has its own wire in this world. With a camera, new walls come in through *old* wires, and fades does nothing. The harder half stays open.
- One small world, one kind of other walls, one age, one speed of fading (never tuned: the first value I tried).
- It repairs a fault Bob always had. Weights that are never trained stay as they were at birth: known. New senses starting at zero, by hand: known (Dota 2 team). We may say "in Bob, letting them fade by themselves did ...", not "we discovered".

## Prior work (abstracts and search summaries only, unless said otherwise)
Closest: OpenAI et al. 2019 (arXiv 1912.06680) and Raiman & Zhang 2019 (1912.06719): new senses for a grown player start with weights of zero. Advani, Saxe & Sompolinsky 2020 (1710.03667): weights that get no training stay frozen at their birth values; small starting weights are better. Song et al. 2020 (1912.02975) and Lee et al. 2020 (1910.05396): agents lean on looks that do not matter; shaking the looks helps. Kirk et al. (2111.09794): overview. Babies: Jones et al. 2010, Hayne et al. 1991. Rats: Piterkin et al. 2008. Brains: Vardalaki et al. 2022 (10.1038/s41586-022-05483-6). Our own: look 9 of `come_home_draft_v1.md` (help that is gone after 1,000 steps). The exact rule "a sense that never spoke fades by itself, in an agent that goes on living" was **not found** in three searches, which says little.

## Cost
96 Bobs, about 15 minutes on the PC. Same script again on the same numbers must give the same file; then a fresh recompute by someone who has not seen my results.
