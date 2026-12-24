# LOCKED: does Bob know the same food behind other walls, and do fading wires help him live there?

**Locked 24 Dec 2026, 02:11, before any new Bob was born.** The creator gave me full say over the work for this night; I locked it. Text of draft 2, changed after the council (`roundtable_same_thing_v1_2026-12-24.md`). Written on the creator's yes; the creator is asleep and gave me full say over the work until the morning.
Before this: `same_thing_looks_v1.md` (literature, looks 1 to 3) and looks 4 to 6 below. All numbers here come from old Bobs (4000-4047), so they are hints.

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

## The council's controls (look 6, `small_look.py`, 48 old Bobs)
All three advisers asked the same: is it not enough to let the weights **start small**? Or to set the unused wires to zero by hand?

| | hunger, first 300 steps there | hunger, first 1,000 | balance at home |
|---|---|---|---|
| today | 36.0 | 28.2 | 79 |
| fades | **26.8** | 26.5 | 79 |
| surgery on moving day (we do it) | 29.8 | 26.2 | 79 |
| all sense weights start at 0.3 of their size | 35.6 | 30.4 | 75 |
| at 0.1 | 32.8 | 34.0 | **47** |
| at 0.03 | 36.3 | 35.6 | **31** |

Starting small is no way out: he needs strong first weights to learn at all (starting at zero: look 1, 32 at home). **Strong wires at birth, and the unused ones fade: that is the point of the idea.** Surgery does about the same as fades, so fades is most likely nothing more than "silence what was never used". That is fine, but it happens without us.
Turned rule, first 1,000 steps: today 56.1, fades 57.7 (+1.6 [-2.3, 5.5]).

## The test
**96 new Bobs, numbers 4096 to 4191**, never used. World, body, foods, rule: the two-houses world as it is; only his walls and his rule are put together in a new way. **No change to the world.**

| arm | what |
|---|---|
| TODAY | the Bob we have |
| FADES | the weights of a sense that has never spoken in his life shrink by 1 in 1,000 each step |
| DECAY | the old known way: the weights of all senses shrink by 1 in 10,000 each step, always (stronger ones cost him his home in look 4) |
| SMALL | the other simple way: all sense weights start at 0.3 of their size (smaller ones cost him his home in look 6) |
| SURGERY | today's Bob; on moving day *we* set the wires of the senses that never spoke to zero. Help from outside: a mark, not a rival |
| BOTH | today's Bob, grew up behind both kinds of walls, a room of each in turn. A mark for what is possible |
| NEWBORN | born behind the other walls |
| RANDOM | random moves |

Everyone (but NEWBORN and RANDOM) grows up 3,000 steps at home. Then two roads, each from the same grown Bob: **same rule** and **turned rule** (the other food is good), 1,000 steps, learning on. Exams (learning off, 20 rooms, each with the foods exchanged as well, the same for all arms): at home when grown up; there on the first day, after 300 and after 1,000 steps; at home again.

**About hunger.** It rises by the same amount every step, whether he moves or stands; only food lowers it. So standing still cannot make him look good (two advisers read "stayed at home: 15" as "never moved"; my words were bad). When he dies of hunger a new life starts at 30: dying makes the mean look *better*, which is why deaths are told next to it and have a say in 2.

## What counts (fixed before any new Bob is born)
Middle and 95% interval (bootstrap over Bobs, 10,000 draws, seed 0) over the 96 Bobs, the same numbers compared as pairs. Hunger in hundredths, mean over the steps.

1. **Does he know the foods there?** TODAY, first day there, same rule, balance: whole interval above 0. **Does he lose by moving?** TODAY at home minus there: whole interval above 0.
2. **Main question. Do fading wires feed him?** FADES minus TODAY, hunger in the first 300 steps, same rule: whole interval below 0 **and** the middle at -5 or lower, **and** FADES did not die more often in these 300 steps (middle of the difference at 0 or lower). Interval below 0 but the middle above -5: "yes, but small".
3. **No price at home:** FADES minus TODAY, balance at home when grown up: the lower end above -6.
4. **More than the simple ways:** FADES minus DECAY and FADES minus SMALL, hunger as in 2: whole interval below 0, both.
5. **No price when the rule is turned:** FADES minus TODAY, hunger in the first 1,000 steps, turned rule: the *upper* end below +5. Otherwise "not shown to be safe"; whole interval above 0 and middle at 5 or more: "harm".

**All of 2 to 5 yes: FADES goes into Bob's toolbox (a switch, off by default).** Making it a part of the standard Bob needs a look in our other worlds and the creator's own yes. The locked plan of the big forgetting test is not touched in any case.
Also told, without a verdict: hunger over 1,000 steps, deaths, bites, steps at a wall, all exams, FADES minus SURGERY, and BOTH, NEWBORN, RANDOM.

## My guesses
1: 97%. 2: 75% (interval) and 65% (with the -5). 3: 85%. 4: 75%. 5: 65%. All of 2 to 5: 40%.

## What it cannot tell
- Every thing has its own wire in this world. With a camera, new walls come in through *old* wires, and fades does nothing. The harder half stays open.
- One small world, one kind of other walls, one age, one speed of fading (never tuned: the first value I tried). The gain is mostly in the first 300 steps; over 1,000 it was small in the looks.
- It repairs a fault Bob always had. Weights that are never trained stay as they were at birth: known. New senses starting at zero, by hand: known (Dota 2 team). We may say "in Bob, letting them fade by themselves did ...", not "we discovered".

## Prior work (abstracts and search summaries only, unless said otherwise)
Closest: OpenAI et al. (Berner et al.) 2019 (arXiv 1912.06680) and Raiman & Zhang 2019 (1912.06719): new senses for a grown player start with weights of zero. Advani, Saxe & Sompolinsky 2020 (1710.03667): weights that get no training stay frozen at their birth values; small starting weights are better. Song et al. 2020 (1912.02975) and Lee et al. 2020 (1910.05396): agents lean on looks that do not matter; shaking the looks helps. Kirk et al. (2111.09794): overview. Named by the council, known to me but not read tonight: Net2Net (Chen et al. 2016), Progressive Neural Networks (Rusu et al. 2016, 1606.04671): grow a network without breaking what it can do. Babies: Jones et al. 2010, Hayne et al. 1991. Rats: Piterkin et al. 2008. Brains: Vardalaki et al. 2022 (10.1038/s41586-022-05483-6). Our own: look 9 of `come_home_draft_v1.md` (help that is gone after 1,000 steps). The exact rule "a sense that never spoke fades by itself, in an agent that goes on living" was **not found** in three searches, which says little.

## Order
Lock, build, checks, analysis script written and saved before the first new Bob, run (about 45 minutes on the PC), the first 6 Bobs once more (every number must be the same), result, a fresh recompute from the raw files by someone who has not seen my results, findings. No arm, limit or number is changed after the lock.
