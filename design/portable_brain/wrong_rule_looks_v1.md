# When what he knows is wrong: looks (24 Dec 2026, night)

**Correction (24 Dec, 05:20, after the test on 96 new Bobs, `findings_fly_cells.md`): where this file says today's Bob *cannot* tie a rule to a place, read *does it only weakly*.** The blind recompute showed that he does it a little.

**What is ours in these looks (25 Dec, noon, after the creator asked to check that nothing is given; `AUDIT_own_work_2026-12-25.md`).** From look 22 on the new Bob has a part that WE wrote: it notices that a rule keeps failing, sets a second one beside it, and picks a rule by the look of the place. What is in the rules he learned himself; that he can keep them apart is our work. So where this file says "by himself" or "on his own", read *nobody tells him that he moved*, not *he found out how to do it*.

**No test, no rule.** Old Bobs only (4000-4047), so every number here is a hint. Scripts and outputs: `portable/studies/wrong_rule/`. Done on the creator's word "you can decide big things till morning".

## Where it comes from
The test of the same night (`findings_same_thing.md`): a grown-up Bob moves behind other walls and now the *other* food is good. He lives worse than a newborn and worse than random moves for at least 1,000 steps. Why does he take so long to see it?

## What others know (abstracts and search summaries only)
- **Old memories slow an agent down after a change.** Rahimi-Kalahroudi et al. 2023 (arXiv 2303.08690): old data in the memory keeps a planning agent from adapting; they throw away old moments that lie near the new ones.
- **To notice the change by one's own surprise and then throw the old memory away exists:** Yang 2026, *Changepoint-Aware World Models* (arXiv 2609.18950): a running count of the agent's own prediction error, then the old memory is emptied (DreamerV3, two changes, three seeds).
- **Whether forgetting helps depends on whether the old world comes back:** Yang, Thompson & Konidaris 2026 (arXiv 2609.18167): after a big change that stays, forgetting helps; when the old world returns, it hurts.
- First lessons sit deepest: Nikishin et al. 2022, *primacy bias* (arXiv 2205.07802).
- People learn faster when they notice that the world has changed, and not when something was only an accident (a line of studies around Nassar; seen in search summaries only).
So neither the hole nor the obvious cure is new. What we can add is small: a Bob from birth, in a body, who may have to go home again.

## Look 1: what holds him in the wrong rule? (`why_slow_look.py`, 48 old Bobs)
On moving day **we** change one thing in him, to find the cause. 1,000 steps, the other food is good.

| | hunger, 1,000 steps | deaths | exam there: first day | after 100 | after 300 | after 1,000 |
|---|---|---|---|---|---|---|
| today | 56.5 | 7.6 | -43 | -44 | -36 | -18 |
| **he relives only the days since he moved** | **43.1** | 3.2 | -43 | -28 | +5 | **+53** |
| his scorer relives more of the newest 500 moments | 57.9 | 8.1 | -43 | -45 | -41 | -15 |
| scorer as in a newborn | 56.1 | 7.7 | -41 | -47 | -45 | -14 |
| predictor (and need head) as in a newborn | 50.5 | 6.0 | **0** | **-19** | -20 | -7 |
| both as in a newborn | 51.1 | 6.5 | -1 | -15 | -23 | -5 |
| both as in a newborn, and only the days since he moved | 36.8 | 2.4 | -1 | +2 | +23 | +62 |
| newborn | 37.4 | 2.0 | +2 | +9 | +23 | +60 |

**It is his old days.** He relives them all the time, and they teach him the old rule again and again. The clearest line: we gave him a predictor that knows nothing (0). After 100 steps his old days had taught it the *wrong* rule again (-19). When the old days rest, he learns the new rule nearly as fast as a newborn.
The same reliving is what keeps him from forgetting. **The medicine against forgetting is the poison when the world has changed.**

## Look 2: what if the old days only rest for a while? (`aside_look.py`, 48 old Bobs)
On moving day **we** let the old days rest, and later let them come back. 3,000 steps behind other walls, the other food is good.

| the old days rest | hunger, steps 1,000-2,000 | exam there: 300 | 500 | 1,000 | 1,500 | 3,000 | exam at home after 3,000 |
|---|---|---|---|---|---|---|---|
| never (today) | 44.3 | -40 | -34 | -19 | +1 | +29 | -15 |
| 300 steps | 43.6 | +2 | **-25** | -11 | +2 | +37 | -17 |
| 1,000 steps | 36.1 | +2 | +19 | +45 | **+19** | +46 | -24 |
| always | 24.1 | +2 | +19 | +45 | +58 | **+75** | -41 |

**As soon as the old days come back, he falls back.** (300 steps: +2, then -25. 1,000 steps: +45, then +19.) And whatever we do, one house pays for the other: nobody is good in both. Mean of both houses after 3,000 steps: 7 to 17 out of 100.

## Look 3: could he notice it himself? (`surprise_look.py`, 48 old Bobs)
His surprise: what his hunger did, minus what he expected. In hundredths, first 300 steps.

| | a good bite | a bad bite | no bite |
|---|---|---|---|
| stays at home | 11.5 | 13.5 | 4.3 |
| other walls, his rule | 13.8 | 18.7 | 5.5 |
| other walls, the other rule | **38.1** | **31.3** | 5.7 |

Yes. When the rule is turned, each bite surprises him about three times as much; only new walls hardly do. The sign is there, in him, with no meaning written in. But bites are rare (about 3 in 100 steps), and look 2 says that noticing alone would not be enough.

## Look 4: can he hold two opposite rules at all? (`two_rules_look.py`, 48 old Bobs)
From birth he lives in both houses, one life here, one life there. Nothing is ever long ago, so there is nothing to forget. The walls tell him which rule holds.

| after 15,000 steps | at home | in the other house | rooms right in both (chance: 25%) |
|---|---|---|---|
| the same rule in both | 75.9 | 77.7 | 73.9% |
| **opposite rules** | 38.1 | 0.1 | **17.7%** |

**No. Not even when both houses are fresh every day.** So a big part of what we called forgetting is something else: **today's Bob cannot tie a rule to a place.** He has room for one rule only, and the two houses pull at it. This also throws light on the old results: in `findings_two_houses.md` and `findings_photo_part1.md` nobody ever had both rules in one head (14.6% and 16.4%), and no photo, no reliving and no longer life could have given it to him.

## Look 5: where does it fail? (`probe_look.py`, 48 old Bobs who lived 10,000 steps in both houses)
We read his inner picture (24 numbers) just before each bite, and try to tell from it:

| what we ask of the picture | right out of 100 (guessing: 50) |
|---|---|
| which house is this? | 99.0 |
| which food will I bite? | 96.8 |
| will this bite be good? (only weighing the numbers, as his predictor does for each move) | **60.7** |
| the same, after 300 random mixtures of the numbers | **78.9** |

**He knows where he is. He knows what is in front of him. He cannot put the two together.** "Good" here means *this food in this place*. Weighing cannot give that: it is the old XOR problem (Minsky & Papert 1969). His predictor multiplies the picture by the move, but never the picture by itself, so for one move it is only a weighing. We built it so; it is not something he learned wrong.

## Look 6: give him cells that mix (`mixing_look.py`, 24 old Bobs, 4000-4023)
This is the creator's thought of 23 Dec: *look at animals, look at the fly's brain cells.* In a fly, 50 or so smell channels go through fixed, random-looking wiring into about 2,000 cells, and only the few strongest speak.
**FLY:** behind his 24 inner numbers stand 200 cells. Each listens to 7 of the 24, by dice at birth, and never learns. Only the 20 strongest speak. His predictor reads the 24 numbers and the cells. That is all; nothing about foods, walls or places is in it.
Controls: **BIG** (no cells, but just as many learned numbers: 20,663 against 20,692), **ALL SPEAK** (200 random mixtures too, but every one speaks all the time, 20,692), and both kinds also feeding his scorer.
From birth in both houses in turn, opposite rules, 10,000 steps:

| | at home | in the other house | rooms right in both (chance 25%) | hunger, steps 6,000-10,000 |
|---|---|---|---|---|
| today | 37.2 | 7.4 | 21.6 [16.6, 27.0] | 25.9 |
| BIG | 30.3 | -0.1 | 14.7 [11.0, 18.5] | 24.8 |
| ALL SPEAK | 42.8 | 20.3 | 28.1 [22.7, 33.5] | 24.7 |
| **FLY** | **49.6** | **44.2** | **43.4 [39.7, 47.8]** | **19.0** |
| FLY, scorer too | 47.7 | 46.4 | 43.9 [38.5, 48.8] | 18.9 |

**The first Bob who holds two opposite rules.** Not perfect (43 of 100 rooms; a Bob with one rule gets 74). A bigger brain does nothing. It is the way of wiring.

## Look 7: and the old question, forgetting? (`fly_forget_look.py`, 24 *other* old Bobs, 4024-4047)
3,000 steps at home, then 3,000 steps in the other house with the other rule.

| | today | BIG | **FLY** | FLY, scorer too |
|---|---|---|---|---|
| exam at home, grown up | 80.6 | 80.1 | 77.4 | 74.9 |
| other walls, his rule (never seen) | 41.4 | 47.8 | 36.4 | 32.1 |
| **at home, after 3,000 steps away** | **-13.3** [-27, 1] | -25.4 [-33, -19] | **+18.8** [12, 26] | +17.0 |
| **there, after 3,000 steps** | 27.1 | 49.2 | **58.6** | 57.1 |
| right in both, % | 10.5 | 13.1 | **35.8** | 34.0 |
| hunger there, first 1,000 | 56.8 | 50.7 | 45.1 | 45.3 |
| hunger there, 1,000 to 3,000 | 43.9 | 34.7 | 27.4 | 26.3 |
| deaths there | 16.1 | 11.5 | 7.9 | 7.1 |

**He learns the new house faster and keeps more of the old one.** Until now every try paid for one with the other. He still forgets a lot (77 to 19). The scorer does not need the cells.

## Look 8: how many cells? (`dose_look.py`, the 24 Bobs of look 6)
Rooms right in both houses after 10,000 steps: 100 cells 39.4 [34.3, 44.3], 200 cells 43.4, 400 cells 46.0 [39.7, 52.0]. More cells help a little and cost time. 200 was the first number I tried and stays.

## What others know about looks 4 to 8
- **"What is good here is bad there" is a known hard case.** Rats learn it: which of two pots holds the food depends on the room, and cells in the hippocampus come to answer to *this thing in this place* (Komorowski et al. 2009, found through PubMed, [10.1523/JNEUROSCI.1378-09.2009](https://doi.org/10.1523/JNEUROSCI.1378-09.2009); abstract). Theory of such "together" cells: O'Reilly & Rudy 2001 (abstract); in people: Ballard et al. 2019 (abstract).
- **Random mixing cells make such rules readable.** Rigotti et al. 2013 (Nature, 10.1038/nature12160), Barak, Rigotti & Fusi 2013 (abstracts and search summaries). They also name the price: cells that tell places apart carry less over from place to place.
- **Few speaking cells against overwriting.** The fly: Shen, Dasgupta & Navlakha (arXiv 2107.07617). In reward learners: Liu et al. 2019 (1811.06626), Rafati & Noelle 2019 (1909.01575), Hernandez-Garcia & Sutton 2019 (1912.04002). Groups of cells switched on per task: Masse, Grant & Freedman 2018 (1802.01569).
- **Closest of all: Liu, Du, Lee & Lin 2024**, *Locality Sensitive Sparse Encoding for Learning World Models Online* (ICLR, arXiv 2401.13034; abstract and search summary only): fixed random mixtures, few of them on, under a world model that is only a weighing; it learns while living and forgets less, without reliving. So **fly-like cells under a world model exist.** What we have not found (three searches, which says little): the finding that a small living agent *cannot tie a rule to a place at all* and that part of its "forgetting" is this; both questions asked of the same agent; one that lives by its own hunger.

## Look 9: is it the fly, or would mixtures he LEARNS do the same? (`learned_look.py`, asked by the whole council)
LEARNED: 139 mixtures, learned like every other weight of the predictor (20,690 learned numbers, as many as FLY). "Quiet start": the usual small weights at birth. Same Bobs as looks 6 and 7.

| | LEARNED | LEARNED, quiet start | ALL SPEAK | **FLY** |
|---|---|---|---|---|
| both houses in turn, 10,000 steps: right in both, % | 34.1 [27, 41] | 16.4 [12, 22] | 28.1 [23, 34] | **43.4 [40, 48]** |
| moved, after 3,000 steps: at home | 0.9 [-7, 8] | -13.6 | 8.1 [0, 16] | **18.8 [12, 26]** |
| moved, after 3,000 steps: there | 37.3 | 28.1 | 40.6 | **58.6** |

Learning the mixtures helps too, but later and less, and it hardly protects the old home. **A mistake on the way:** in the first run of this look the copy who takes the exams had the cells of the day of birth, so LEARNED looked terrible (10%). His hunger did not fit to that, so I looked, found it, and repaired it (`check_cells.py`: also the slope checked by hand). The wrong output is kept: `learned_out_first.txt`.

## Look 10: does it help in the bigger worlds? (`snake_look.py`, after the test, 24 practice Bobs, 1908-1931)
The life of the big forgetting test: 40 lives of Snake, an exam, at least 15,000 steps of Button World, the same exam, 10 lives at home. Practice Bobs only; the locked plan of that test is not changed. Without cells the engine gives the practice life of 23 Dec again, number for number.

| | today | today + fly | small | small + fly | big | **new** (own know-how for each body) |
|---|---|---|---|---|---|---|
| apples, exam after school | 5.9 | 3.6 | 4.0 | 4.1 | 4.4 | 4.0 |
| apples, exam after the trip | 1.2 | 1.0 | 1.4 | 2.1 | 1.3 | **2.8** |
| share he keeps | 20% [11, 34] | 29% [17, 48] | 34% [22, 53] | 51% [34, 81] | 30% [22, 43] | **71% [55, 96]** |

**No clear help.** On today's Bob the fly's cells bring no more apples after the trip (-0.14 [-0.92, +0.54]); his share is higher only because he had fewer apples before. On SMALL (who also refreshes his old memories) it looks better, +0.72 [-0.06, +1.57], but that can still be chance. This fits: Snake and Button World have other senses and other moves, so there is no "same food, other place" to keep apart. There the best is still NEW, as in the locked plan (+1.45 apples [0.91, 2.10] on SMALL).

## Look 11: what in the fly's way does it? (`parts_look.py`, after the test; the Bobs of looks 6 and 7)
FLY differs from ALL SPEAK in two things: each cell hears only 7 of the 24 numbers, and only the strongest tenth speaks. One thing at a time:

| | ALL SPEAK (hears 24) | hears 7, all speak | hears 7, half speak | **hears 24, tenth speaks** | **FLY** (hears 7, tenth speaks) |
|---|---|---|---|---|---|
| both houses in turn: right in both, % | 28.1 [23, 34] | 28.9 [23, 35] | 39.7 [34, 46] | **50.1 [45, 55]** | **43.4 [40, 48]** |
| moved, after 3,000 steps: at home | 8.1 [0, 16] | -1.7 [-8, 5] | 9.1 [2, 16] | **14.8 [6, 24]** | **18.8 [12, 26]** |
| moved, after 3,000 steps: there | 40.6 | 42.8 | 52.9 | **62.6** | **58.6** |

**It is the silence, not the few wires.** Cells that hear only 7 numbers but all speak are no better than ALL SPEAK. Cells that hear everything, but of which only the strongest tenth speaks, are as good as FLY. ("Half speak" and "tenth speaks" also have another output than "all speak": zero under the line, not a curve. So the step from all to half is not only the number of speakers.) Old Bobs, a hint.

## Looks 12 to 14: the fly's cells and old days at rest (24 Dec, afternoon, for `fly_surprise_draft_v1.md`)
Bobs 4024-4047, as in look 7. Outputs: `rest_out.txt`, `notice_out.txt`, `rest_same_out.txt`.
- **Look 12 (`rest_look.py`), told the moving day, the old days rest 1,000 steps.** With the fly's cells: deaths there 8.1 -> 4.8 (-3.3 [-5.2, -1.6]), hunger in the first 1,000 steps 44.5 -> 37.7; at the end home 15.4 -> 20.9 (+5.5 [-3.5, 14.5]) and there 61.0 -> 63.3. When the old days come back he falls back a little (there 54.7 -> 39.0 after 500 steps) and climbs again; his home comes back from -22.5 to 20.9. Today's Bob with the same rest: home -19.8 at the end, never rested -12.9. A rest of 300 steps does nothing for FLY. Resting for ever: best there (3.7 deaths), home -33.
- **Look 13 (`notice_look.py`), does he notice by himself?** Rule turned: 100%, middle step 97. Only new walls: 62%. Stays at home: 12% in 1,000 steps, 0% while growing up. Coming home: 8%.
- **Look 14 (`rest_same_look.py`), a false alarm:** new walls, his rule, old days rest 1,000 steps: hunger +0.4 [-3.4, 4.2], deaths -0.3 [-0.8, 0.3], but home after 1,000 steps 58.2 -> 31.0.
- **Not a better memory, a safer move.**

## Looks 15 to 17: only the lessons that fail rest (24 Dec, 15:47 to 16:30, asked by the council on `fly_surprise_draft_v1.md`)
Folder `portable/studies/failing_lessons/` (its own copy of the engine; `check_rest.py`: all ok). Bobs with the fly's cells, old numbers only.
**The idea:** he notices as in look 13. Then he holds every old big moment (his need moved a lot) against his new big moments: *which new one is most like it, and did that one go the other way?* If yes, the old one rests. No word about food, walls, good or bad.
- **Look 15 (`who_look.py`), which old moments would rest?** 24 Bobs, nothing rests here, 300 steps after he noticed. Five ways to say "like" were tried; the best is *what his senses said, same move*:

| old food lessons that would rest | the rule is turned (all are wrong) | same walls, rule turned (all are wrong) | only new walls (all are true) |
|---|---|---|---|
| old good bites | 70% | 92% | **6%** |
| old bad bites | 67% | 57% | **22%** |

  The council's way (the fly's cells they share): 62% and 43% against 22% and 59%. Worse. **A mistake on the way:** my first run cut his life into rooms of 10 steps; the noticing did not fit to look 13 (63 steps instead of 97), so I looked, found it and ran it again.
- **Look 16 and 17 (`lives_look.py`), does he live better?** 48 Bobs. He notices by himself, except TOLD.

| against a Bob whose days never rest | every old day rests (draft 1) | only the failing ones | told the day, every old day |
|---|---|---|---|
| deaths there, 3,000 steps (never: 7.1) | -1.3 [-2.2, -0.3] | **-0.3 [-1.2, 0.6]** | -2.4 [-3.4, -1.6] |
| hunger there, first 1,000 steps | -4.9 [-7.6, -2.1] | -0.6 [-3.3, 2.0] | -6.9 |
| exam there after 1,000 steps | +27 [19, 35] | **+20 [13, 27]** | +24 |
| home at the end | +1.7 [-6.4, 10.2] | -3.2 [-11.7, 4.9] | -0.6 |
| **false alarm (only new walls): home after 1,000** | **-20.4 [-28.6, -12.9]** | **-1.8 [-6.4, 2.4]** | -29.1 |
| home again, hunger | +3.8 [1.3, 6.3] | +0.9 [-1.5, 3.2] | +1.8 |

  Thrown away for ever (24 Bobs): deaths -1.8 [-3.2, -0.3], home at the end -36, hungry when he is home again +17. One more way, *no noticing, always hold the old against the last 20*: home at the end -40, dropped.
- **So:** choosing takes the price away, but most of the gain too. He learns the new rule faster, he does not die less. And draft 1 as it was would probably have failed its own main rule (at least 1.5 deaths fewer): noticing by himself brings half of what being told brings.

## Look 18: new days and old days take turns (24 Dec, 16:30 to 16:59; the creator's question: "Is it possible to give this sleep phase without sleeping")
In sleeping mice new and old memories come back at different moments (Chang et al. 2025). Bob relives them mixed, awake, at every step. Here they take turns, awake too, with **just as much reliving** (checked: 48,000 + 48,000 moments in 3,000 steps in every way). `turns_look.py`, 48 old Bobs with the fly's cells. HALF is the fair twin of the turns: the same diet, half new and half old, but mixed.

| road A: the other rule | MIXED (the Bob we have) | HALF | turns of 10 steps | turns of 100 steps |
|---|---|---|---|---|
| home after 1,000 away | 26.4 | 35.6 | 40.0 | 35.2 |
| home after 3,000 away | 11.6 | 15.0 | 16.4 | 17.6 |
| there after 3,000 | 57.5 | 55.7 | 56.9 | 61.0 |
| deaths there, 3,000 steps | 7.1 | 6.2 | 7.4 | 7.4 |
| hunger, home again | 20.4 | 23.3 | 24.4 | 22.8 |

- **Turns against HALF, Bob by Bob:** home after 1,000: +4.4 [-3.1, 11.7] and -0.4 [-9.3, 8.2]; home after 3,000: +1.4 [-6.2, 8.9] and +2.6 [-4.6, 10.1]; deaths +1.2 [0.0, 2.3] and +1.2 [-0.2, 2.5] (more, if anything).
- **Against MIXED** the turns of 10 know more of home after 1,000 steps (+13.6 [4.8, 22.2]), but HALF does that too (+9.3 [0.1, 18.5]). At the end it is no longer clear (+4.8 [-2.7, 12.0]), and home again he is hungrier (+4.1 [1.4, 6.7]).
- **So:** taking turns does nothing here that the same diet, mixed, does not do. What this does not say: turns *in a real sleep*, when nothing new comes in, were not tried.

## Look 19: a house where only half of what he knows is wrong (24 Dec, 16:36 to 17:07; `half_look.py`)
**Why:** in looks 15 to 17 all his old food lessons were wrong, or none was. There "how many rest" can do as well as "which ones rest". Here X and Y are turned in the other house, V and W are the same everywhere (the little world of `studies/come_home/four_foods.py`). 48 old Bobs, fly's cells. DICE = as many old big moments rest as the choosing way would pick, but dice say which.
- **He chooses right:** 73% [65, 80] of the turned lessons rest, 13% [10, 17] of the true ones (dice: 43% and 44%). The 40 of 48 Bobs who noticed.
- **What he put to rest he forgets, the rest he keeps:** home after 1,000 steps, turned foods -21.2 [-28.6, -14.0], same foods +6.0 [0.5, 11.4] (every old day at rest: -29.8 and -9.2).
- **But he lives no better.** Against dice: the turned foods there after 1,000: +2.7 [-5.2, 10.6]; hunger -1.0 [-3.0, 1.0]; deaths +0.4 [-0.3, 1.1]. Every old day at rest: +21.9 [14.8, 29.3] on the turned foods there, deaths -0.6 [-1.5, 0.3].
- **A guess, not tested:** what helps after the move is not that the wrong lesson is silent, but that all his reliving goes to the new place. Written up in `fly_surprise_draft_v2.md`, with the advice not to lock that test.

## Look 20: the more a wire is practised, the harder it gets to change (24 Dec, 22:25 to 22:57; the creator's idea: "saved by itself by practicing")
Folder `portable/studies/practice/` (its own copy of the engine; `check_practice.py`: the learning rule against numpy, switched off = the old life, all ok). Fly's cells, 48 old Bobs. Every change of a wire is divided by 1 + practice / K; practice = how much learning has pushed this wire in his whole life. Nobody says when. **EVEN** = the twin: the same amount of change in every step and array, but no wire knows how much *it* was practised. 3,000 steps at home, 6,000 away, 1,000 at home again. Guesses were written before the first run (`practice_look.py`). A first run was lost: I rebuilt the engine while it ran; nothing had been saved or read.
- **Step 1, how strong (Bobs 4000-4023, home and there after 3,000 steps away):** soft 13 and 61; K 10,000: 24 and 55; K 2,000: 25 and 44; K 400: 35 and 26; K 80: 28 and -12 (he hardly learns at home either). Deaths there 6.7, 7.9, 11.1, 13.7, 19.3. The harder, the more of home and the less of the new house. By the rule set before (best mean of both) the gentlest, 10,000, was taken. It is the edge of what I tried; softer ones were not tried.
- **Step 2, the chosen one:**

| | soft (today) | HARD 10,000 | EVEN (twin) | HARD - soft, all 48 | HARD - soft, only 4024-4047 | HARD - EVEN, all 48 |
|---|---|---|---|---|---|---|
| home, 3,000 away | 11.6 | 24.4 | 19.4 | **+12.8 [4.7, 20.6]** | +14.2 [3.9, 23.8] | +4.9 [-2.4, 12.5] |
| home, 6,000 away | 7.4 | 12.7 | 6.9 | +5.3 [-2.2, 13.0] | +15.2 [3.5, 26.9] | +5.8 [-2.1, 13.5] |
| there, 3,000 | 57.5 | 56.7 | 57.4 | -0.8 [-7.9, 6.0] | +4.5 [-5.1, 14.0] | -0.8 [-7.0, 5.5] |
| deaths there, first 3,000 | 7.1 | 8.2 | 8.3 | +1.1 [-0.3, 2.5] | +1.0 [-0.7, 2.5] | -0.1 [-1.2, 1.0] |
| hunger, home again | 23.3 | 28.1 | 27.8 | **+4.9 [2.0, 7.7]** (worse) | +6.5 [2.6, 10.3] | +0.3 [-2.9, 3.6] |
| deaths, home again | 1.0 | 1.5 | 1.4 | **+0.5 [0.1, 0.9]** (worse) | +0.5 [-0.2, 1.1] | +0.1 [-0.5, 0.6] |

- **So:** he keeps about twice as much of home after 3,000 steps, at no clear price in the new house. But after 6,000 steps most of it is gone (the two halves of the Bobs disagree there), and **back at home he is hungrier, not better off**: he is stiff and gets his old rule back slowly. The exam looks better, the life does not.
- **Is it the practice of each wire?** Not shown. The twin, who is only slower, does nearly as well. The same as in V2-3 (November).
- **Longer away (asked by the creator):** today's Bob falls on, slower: home 75 at the start, 26 after 1,000 steps, 12 after 3,000, 7 after 6,000.
- Guesses: home +20 (came +13), there -10 (came -1), deaths +1 (came +1.1), not clearly better than the twin (yes), soft falls further but less (yes).

## Look 21: is the old knowledge wrong, or does it simply not apply here? (24 Dec, 23:39, to 25 Dec, 01:27; the creator's question and the creator's rule, beside mine)
Folder `portable/studies/context/` (its own copy of the engine; `check_context.py`: the learning rule by hand, everything switched off = the old life, all ok). Plan, settings and guesses were committed before the first exam (aabac87a). Fly's cells, 48 old Bobs, 3,000 steps at home, then two lives of the same grown Bob: **MOVES** (other walls and the other rule: home is not wrong, it does not apply) and **TURNED** (his own walls, the rule itself turned: home is wrong now).
- **SOFTENS (the creator's rule):** a wire gets harder while the pushes on it cancel each other, and softer when experience keeps pushing it one way.
- **GROWS (mine):** a wire only gets harder; when he is strongly surprised and the wires that spoke are hard, a silent spare cell takes this picture and learns the new thing.
- Controls: **hard** (only harder, no spare cells) and **spare** (spare cells, nothing hard).
- **Step 1, how strong (Bobs 4000-4023; mean of three exams after 3,000 steps: home when moved, the new house, the turned rule):** soft 37.4; SOFTENS 10,000 / 2,000 / 400: 42.2 / 35.8 / 35.1; GROWS: 35.3 / 35.3 / 23.6. The gentlest was taken for both; for GROWS 10,000 and 2,000 were level (to one decimal). Again it is the edge of what I tried.
- **Step 2, Bobs 4024-4047, who were not used for choosing (exams: 100 = always the good food first):**

| | soft (today) | SOFTENS | GROWS | hard | SOFTENS - soft | GROWS - soft |
|---|---|---|---|---|---|---|
| home, 1,000 away | 33.1 | 33.3 | 42.3 | 42.3 | +0.2 [-9.2, 9.9] | +9.2 [-1.7, 20.0] |
| home, 3,000 away | 10.2 | 20.7 | 20.2 | 23.6 | +10.5 [-4.0, 25.5] | +10.0 [-4.4, 23.5] |
| home, 6,000 away | 3.5 | 0.8 | 15.3 | 16.7 | -2.7 [-15.6, 10.6] | +11.8 [-2.5, 26.4] |
| new house, 3,000 | 54.3 | 59.8 | 54.1 | 57.6 | +5.5 [-4.4, 16.1] | -0.2 [-10.4, 10.0] |
| turned rule, after 1,000 | -10.9 | -16.2 | -20.1 | -16.9 | -5.3 [-20.1, 9.9] | -9.2 [-21.7, 2.9] |
| turned rule, after 3,000 | 36.9 | 42.7 | 23.0 | 26.4 | +5.8 [-4.1, 15.9] | **-13.9 [-24.8, -4.0]** (worse) |
| **mean of the three at 3,000** | 33.8 | 41.1 | 32.4 | 35.9 | **+7.3 [1.0, 13.6]** | -1.4 [-7.3, 4.3] |
| hunger, home again | 21.9 | 28.0 | 24.6 | 25.9 | **+6.0 [3.0, 9.3]** (worse) | +2.7 [-1.3, 6.5] |
| deaths, home again | 0.8 | 1.6 | 1.2 | 1.4 | **+0.8 [0.2, 1.3]** (worse) | +0.4 [-0.2, 1.0] |

All 48 (half of them chose the strength): mean of the three SOFTENS - soft +6.0 [1.5, 10.6], GROWS - soft -1.7 [-6.5, 2.8]; home after 6,000 away 7.4 / 5.6 / 13.1 / 13.2 (soft, SOFTENS, GROWS, hard).
- **So, the creator's rule is the better one, a little.** It is above today's Bob on the mean of the three, and no single exam is clear alone. What softening does is seen beside "hard": with a turned rule he learns the new one much better (+16.4 [4.8, 28.6] after 3,000 steps). But it does not protect home: after 6,000 steps away nothing is left, and back at home he is hungrier and dies more often.
- **Mine did not work.** It is the same as "hard": the spare cells add nothing (GROWS - hard: home -3.4, new house -3.5, turned rule -3.3, none clear). At this strength the wires need so long to get hard that no spare cell wakes in the first 1,000 steps, and only about 6 after 3,000. At the stronger settings 44 to 49 wake, and he is still not better than today's Bob on the mean. "hard 2,000" and "hard 400" were not run, so at those strengths the part of the spare cells alone is not known.
- **The creator's question stays open.** Neither rule tells the two cases apart. When he moves, the wires of the creator's rule go soft (need head 106% to 78%, seen before the exams), nearly as when the rule is turned (87%): for a wire both look like "I was wrong".
- **Guesses:** GROWS home +20 (came +10, on all 48 +5: wrong), new house -5 (came -0), turned rule after 1,000 -10 (came -9), after 3,000 -3 (came -14: wrong). SOFTENS home +8 (came +10), new house 0 (came +5, not clear), turned rule 0 (came -5 and +6, not clear). GROWS keeps more of home than SOFTENS, 75%: wrong after 3,000 steps (20 and 21), right after 6,000. SOFTENS better when the rule is turned, 65%: right after 3,000. Spare cells help in the new house, 70%: wrong.
- A look, not a test: old Bobs, no rule for pass or fail, many exams side by side. Both rules are known ideas (see `PRIOR_WORK.md`).

## Look 22: when his rule fails, revise it, or learn a separate one? (25 Dec, 03:25 to 03:53; the creator's way beside mine)
The creator: "Keep the old rule, but reduce confidence in using it here. One bad outcome is evidence, not proof. Repeated experience should tell Bob whether to revise the rule or learn a separate one." And when to revise: "when the old rule repeatedly fails even under conditions where it previously worked".
Folder `portable/studies/keep_rule/` (own copy of the engine; `check_keep.py`: everything switched off = the lives of looks 12 and 21, a second rule that is an exact copy = today's Bob, all ok). Settings were set on Bobs 4000-4005 without an exam. Plan and guesses: 3e97d66d. (The run was started 15 seconds before that commit went through, because a command had to be repeated; the first exam file is from after it, the committed files are the ones that ran, and nothing was read.)
**What is new in him.** A *rule* = his predictor, need head and scorer. He can have several; the senses part is shared. He sorts what he sees into places by himself. At every bite each rule says what it had expected; "right" = his need went the way it said. Wrong bites add doubt, right bites take it away. When the doubt is full (4; 2 in a place where this rule never held), he acts:
- **REVISE (the creator's way):** where the rule had held before, he changes the rule itself and its old days are not relived any more; where it had not, he learns a separate one.
- **SEPARATE (mine):** never change the old one, always learn a separate one beside it.
- In both the new rule starts as a copy of the old. If another rule he has fits, he takes that one. Nobody tells him that he moved or that a rule changed.
- Marks: **told** (we tell him which of two rules holds) and random moves.

**48 old Bobs (4000-4047), fly's cells. Exams: 100 = always the good food first, -100 = always the bad.**

| MOVES (other walls, other rule; then home again) | today | REVISE | SEPARATE | told |
|---|---|---|---|---|
| new house, after 1,000 | 25 | 37 | 37 | 39 |
| new house, after 3,000 | 57 | 65 | 64 | 70 |
| **home, after 3,000 away** | 12 | 5 | 6 | **53** |
| **home, after 6,000 away** | 7 | 0 | 4 | **50** |
| home, when he has lived there again for 1,000 | 52 | 69 | 71 | 69 |

| TURNED (his own walls, the rule turned; then turned back) | today | REVISE | SEPARATE | told |
|---|---|---|---|---|
| after 300 | -54 | **-3** | -22 | -22 |
| after 1,000 | -12 | **48** | 35 | 33 |
| after 3,000 | 38 | 70 | 69 | 72 |
| hunger, first 1,000 (random 41.7) | 53.1 | **40.8** | 46.7 | 47.8 |
| deaths, 3,000 steps (random 13.6) | 16.8 | **5.7** | 7.6 | 7.5 |
| turned back, after 300 | -28 | 12 | **66** | 70 |
| turned back, after 1,000 | 0 | 44 | **73** | 72 |
| hunger, 1,000 steps after it turned back (random 40.1) | 44.3 | 39.2 | **22.5** | 16.6 |
| deaths, the same (random 4.0) | 6.6 | 4.1 | **1.6** | 0.5 |

- **When a rule changes in his own house, both ways are far better than today's Bob,** in the exams and in how he lives: turned rule after 1,000 steps +60 [53, 67] and +47 [38, 55], deaths -11.1 [-12.5, -9.7] and -9.2 [-10.6, -7.9]. This is the largest gain of all these looks. He found out by himself, from his own hunger, in the middle after 64 steps.
- **The creator's way is better when the change stays, mine when it comes back.** SEPARATE - REVISE: turned, after 300 steps -19 [-29, -10], after 1,000 -13 [-21, -6], after 3,000 no difference; deaths +1.9 [0.6, 3.0]. Turned back, after 300 steps **+54 [46, 63]**, hunger -16.6 [-21.2, -12.0], deaths -2.5 [-3.3, -1.7]. The second difference is the bigger one, because a rule that was revised is gone and must be learned anew.
- **When he moves, the way does not matter, and home is still lost in the exam** (4 and 0 against today's 7). Told he has 50, so the old rule is still in him. He does not take it out in time. Two reasons, seen in his notes: (1) he needs 3 to 9 steps to see that he is at home, and the first bite, the only one that counts in the exam, often comes earlier; (2) about a third of the Bobs do not take it out by the look of the place at all but only when their new rule fails at home, most likely because they had stopped trusting the old rule *everywhere* after it failed in the new house. That second one would be a fault in how I built it (look 23 changes it).
- After 1,000 steps at home he is better than today's Bob (+16 and +18), but he is not clearly less hungry in those steps (+0.4 and -2.0).
- **And told is not perfect either:** 75 before he moved, 50 after 6,000 steps away, with the old rule laid aside and its old days relived. So about 25 points go another way, probably through the senses part, which all rules share (not looked at).
- **Guesses** (REVISE / SEPARATE minus today): home after 3,000 away +30 / +35, came -6 / -5: **wrong**. After 6,000 +30 / +33, came -8 / -3: **wrong**. New house +10 / +10, came +8 / +7. Turned after 1,000 +45 / +35, came +60 / +47; after 3,000 +30 / +25, came +32 / +32. Turned back after 300 +10 / +45, came +40 / +94; after 1,000 +15 / +25, came +44 / +73. SEPARATE better when turned back (85%): right. REVISE better when it stays turned, after 3,000 (60%): no difference then, but right earlier. Alike when he moves (70%): right. Less hunger while turned (80%): right; when home again (75%): wrong.
- A look, not a test: old Bobs, one small world, settings chosen by me. Many rules and picking one by how well it fits are known ideas (`PRIOR_WORK.md`).

## Look 23: he knows a place again at first glance (25 Dec, 04:46 to 05:36; my repair of look 22)
Folder `portable/studies/glance/` (own copy of the engine; `check_glance.py`: switched off = look 22's lives, number for number; all ok). Plan, settings and guesses: e998065d, 04:28, before the first exam. **48 other old Bobs, 4048-4095,** who were in neither look 21 nor look 22. The main numbers were counted a second time with separate code and agree.
**What is changed.** In look 22 he judged where he is by an average of the last moments, so at home he needed 3 to 9 steps, and the first bite often came earlier. Now he founds places as before, but *which* of them this is he judges by what he sees in this one moment. And where a rule fails he stops trusting it there and in the places he saw in the last 100 moments, no longer everywhere. (A first try, "only there", made some Bobs jump between two rules step by step: `first_out_v1.txt`.)
**A new mark, "told, still":** we tell him which rule holds, and from the day he moves his senses part stops learning.

| MOVES | today | REVISE | SEPARATE | REVISE + glance | SEPARATE + glance | told | told, still |
|---|---|---|---|---|---|---|---|
| new house, after 1,000 | 24 | 38 | 32 | 29 | 24 | 45 | 44 |
| new house, after 6,000 | 74 | 76 | 75 | 78 | 77 | 78 | 84 |
| home, before he moved | 76 | 77 | 76 | 77 | 76 | 76 | 76 |
| home, after 1,000 away | 29 | 17 | 18 | 35 | **43** | 54 | 65 |
| **home, after 3,000 away** | 12 | 3 | 2 | 25 | **36** | 52 | 64 |
| **home, after 6,000 away** | 0 | -5 | -5 | 16 | **26** | 51 | **64** |
| hunger, first 1,000 steps home again (random 40.7) | 27.0 | 26.9 | 23.3 | 24.0 | **20.6** | 18.1 | 14.4 |
| deaths, the same (random 4.1) | 1.4 | 1.9 | 1.2 | 1.4 | **0.8** | 0.4 | 0.2 |

- **The glance brings a part of home back.** Glance minus without, home after 6,000 steps away: SEPARATE +31 [20, 42], REVISE +21 [11, 31]. SEPARATE with the glance against today's Bob: **+26 [16, 36]**, hunger home again -6.4 [-8.8, -3.8], deaths -0.6 [-1.0, -0.1]. Nobody tells him anything: he notices by his own hunger and his own eyes. It is the first of these looks in which a Bob on his own keeps something of home after 6,000 steps and also lives better there.
- **It is far from all of home** (26 of 76). Two leaks are left:
  1. **15 of 48 Bobs do not take the old rule out reliably.** The 33 who do so in every exam room have 40 at home (told: 50), the 15 others -5 (told: 54). (Sorted by what they did, so not a clean comparison.) One reason is my bar: he takes an old rule only if it was right in 4 of the last 5 bites there, and a good rule misses that by bad luck now and then.
  2. **His senses part keeps changing while he is away.** Told which rule holds, he has 51; if his senses also stay as they were, 64: +12.6 [6.7, 18.5]. The old rule is unchanged, but the picture it gets is no longer the one it learned with.
- **Standing still cost nothing here:** in the new house he was even better, +6.0 [2.2, 9.9] after 6,000 steps. But the new house has the same foods. What happens when something looks new was not tried.
- **The price of the glance:** a bit more hunger in the new house in the first 3,000 steps (+2.0 [0.1, 4.1], +2.3 [0.2, 4.5] for SEPARATE), 0.6 [0.2, 1.1] more deaths in the first 1,000; and after 1,000 steps at home again 7 [1, 15] lower in the exam than without.
- **TURNED: look 22 came again with other Bobs.** While the change stays REVISE (the creator's way) is better: after 1,000 steps 51 against 40 (-11 [-19, -4]), deaths 6.4 against 8.2 (today 16.5). When it turns back SEPARATE (mine) is better: after 300 steps 64 against -1 (+65 [54, 76]), deaths 1.4 against 4.5 (today 7.1). The glance changes nothing here.
- **And for coming home SEPARATE is the better one now:** after 3,000 steps away +12 [4, 20] over REVISE, both with the glance (after 6,000 +10 [-1, 21], not clear).
- **Guesses:** glance at home +30 after 3,000 and +28 after 6,000: came +34 / +31 for SEPARATE, +22 / +21 for REVISE; right. "So 35 to 40": 36 and 26; right once. New house no difference: right for the exams, a little worse in hunger. TURNED no difference: right. Look 22 again: both right. Told, still +12 at home: right (+12.6). "The new house 5 lower": wrong, it was not lower.
- A look, not a test: old Bobs, one small world. Known ideas (`PRIOR_WORK.md`).

## Look 24: a fairer bar for old rules, and senses that settle (25 Dec, 06:06 to 07:19; my repair of look 23)
Folder `portable/studies/settle/` (own copy of the engine; `check_settle.py`: switched off = look 23's lives, number for number; all ok). Plan, settings and guesses: 0b02dbcb, 06:06, before the first exam. **48 other old Bobs, 4096-4143,** who were in none of looks 21 to 23. All numbers were counted a second time with separate code and agree. SEPARATE + glance is the ground for everything here.
**What is changed.**
1. **"Fair": a fairer bar.** The records showed why 15 Bobs of look 23 left a good old rule in the drawer: the first bites after moving still count as "at home", so the good rule got a bad record there. Now he judges by the last 20 bites in a place (before: 5), and if he does not know how the rule in use does there, 3 right of 5 are enough (before: 4 of 5). Set on the Bobs of look 23 (home after 6,000 away: 27 before, 45 after), who are not used here.
2. **"Settle": his senses settle.** They learn until he makes his first own second rule, then they stay as they are. Nobody tells him when.
3. In every exam room he begins with the records of that day. (In looks 22 and 23 trust lost in one exam room stayed lost in the next ones; that touched only the copy that sits the exam.)

| MOVES | today | glance (look 23) | fair | fair + settle | told | told + settle |
|---|---|---|---|---|---|---|
| new house, after 1,000 | 23 | 31 | 38 | 26 | 42 | 41 |
| new house, after 6,000 | 68 | 71 | 77 | 77 | 79 | 79 |
| home, before he moved | 74 | 72 | 72 | 74 | 74 | 74 |
| home, after 1,000 away | 33 | 34 | 53 | 58 | 56 | 66 |
| home, after 3,000 away | 13 | 25 | 50 | 53 | 48 | 63 |
| **home, after 6,000 away** | 4 | 20 | **44** | **49** | 47 | 63 |
| old rule spoke at home, % of rooms (6,000 away) | - | 65 | 92 | 94 | 100 | 100 |
| hunger, first 1,000 steps home again (random 42.5) | 27.0 | 21.6 | 20.7 | **18.5** | 18.4 | 14.5 |
| deaths, the same (random 4.3) | 1.4 | 0.7 | 0.7 | **0.5** | 0.4 | 0.1 |

- **On his own he now keeps about two thirds of home** after 6,000 steps away: 49 [42, 56] of 74, today's Bob 4 [-3, 11]; the difference is **+45 [36, 54]**. That is as good as a Bob whom we tell which rule holds (+2 [-4, 9] over "told").
- **Most of it comes from the fairer bar:** +24 [13, 35] over look 23's Bob. The first leak is nearly closed: 4 of 48 Bobs still leave the old rule in the drawer now and then (before: 21 of these 48).
- **Settled senses help clearly when we tell him** (+16 [12, 21]), **and not clearly when he decides himself** (+5 [-3, 13]). On the STRANGE road just clear: +8 [0, 15].
- **A price for settling, once:** in the new house after 1,000 steps 12 [2, 21] lower than without; after 3,000 steps gone.

| STRANGE (two foods he has never seen) | today | glance | fair | fair + settle | told | told + settle |
|---|---|---|---|---|---|---|
| strange house, after 1,000 | 49 | 46 | 45 | 48 | 49 | 51 |
| strange house, after 3,000 | 70 | 67 | 68 | 71 | 75 | 76 |
| strange house, after 6,000 | 75 | 73 | 77 | 79 | 77 | 81 |
| home, before he moved | 76 | 77 | 78 | 78 | 76 | 76 |
| **home, after 6,000 away** | 43 | 50 | 53 | **61** | 54 | 62 |

- **Settled senses did not stop him from learning strange foods.** Settle against without: +3 [-4, 9], +3 [-2, 8], +3 [-2, 7]. I expected a price of about 10 and was wrong. What his senses learned at home was good enough for two new looks. A limit: the new foods are new numbers on the same rays, not a new kind of world.
- **Strange foods hurt home much less than the other rule on the same foods** (today's Bob 43 against 4). It is the opposite answer to the same picture that wipes home out, not new things as such.
- **TURNED:** the old picture holds. After 1,000 turned steps 33 / 35 (fair / fair + settle) against -8 today; turned back after 1,000 steps 66 / 73 against 2. In the first 100 to 300 steps after it turns back he is still far behind a told Bob (-37 [-53, -22] and -21 [-33, -10]): he needs time to notice. Deaths in the 3,000 turned steps 8.3 / 7.6, today 16.9, random 13.6.
- **What is still lost (looked at afterwards, not planned):** 36 of the 48 Bobs settled only after moving and took the old rule out in at least 95% of the home rooms. They too have 50 at home where the told Bob has 62. So neither the bar nor the senses explain the rest. The next suspect is **the old rule itself: it goes on changing while he is away.** Every step he relives 16 old moments, and each one teaches the rule it belongs to. And in the steps between moving and noticing (middle 66) the old rule is still in use and learns from the new house; only when he notices are those moments handed to the new rule. How much each of the two costs was not measured in this look.
- **Guesses:** home after 6,000: today 3, glance 25, fair 42, fair + settle 54, told 51, told + settle 64; came 4, 20, 44, 49, 47, 63: right. Fair above glance: right. Settle adds to fair: not shown (+5, not clear). Below told + settle: right. New house all alike after 6,000: no, today's Bob is lower (68 against 77). Settled senses about 10 lower in the strange house: **wrong**. Home on the STRANGE road for today's Bob 25: wrong, 43. TURNED, fair like glance: right. Settle no difference there: right but for one (+7 [1, 14] after 1,000 steps back).
- A look, not a test: old Bobs, one small world, known ideas (`PRIOR_WORK.md`, "Senses that settle").

## Look 25: does he come home as good as he left? (25 Dec, 08:02 to 08:32)
Folder `portable/studies/head/` (own copy of the engine; `check_head.py`: switched off = the lives before, number for number; all ok). Plan, settings and guesses: d8e59eb7, 08:02, before the first life. **48 other old Bobs, 4144-4191,** in none of looks 21 to 24. All numbers were counted a second time with separate code and agree.
**What came before it (24 setting Bobs, 4048-4071, not results; `portable/studies/rest/`).**
- *Does it help when an old rule rests while he does not use it?* (`where_look.py`) Not clearly: +0 [-11, 11] at home after 6,000 steps away for a Bob on his own; for told Bobs with settled senses +7 [2, 13], with senses that go on learning -7 [-15, 1]. Not taken.
- *But it showed something else.* A told Bob whose old rule and senses had not changed at all scored 15 lower at home 100 steps after moving. The only thing different was the state of the moment: his 24 inner numbers, which hold what he just saw and did. In the exam he is put into a room at home **with his head still in the other house**.
- *Getting the old head back* (the creator's photo idea in its smallest form) failed in its first form: the head stored for the old rule had been overwritten in the first steps in the new house in 21 of 24 Bobs (`why_old.py`). Second form: every place he knows keeps, beside its look, the middle of the heads he had there.

**So look 25 asks his life, not only the exam,** and gives him a twin who never left.
"Alone" = look 24's best Bob (nobody tells him anything). "Clear" = his 24 inner numbers begin at zero when another rule takes over. "Place head" = he gets the head of the place he sees. What he has learned is touched by neither.

| | today | alone | alone, clear | alone, place head | told | today's twin | alone's twin | random |
|---|---|---|---|---|---|---|---|---|
| hunger, last 1,000 steps before he moved | 16.2 | 16.1 | 15.6 | 16.3 | 16.2 | 16.2 | 16.1 | 41.3 |
| **hunger, first 200 steps home again** | 28.7 | 21.3 | **17.2** | 21.4 | 16.2 | 13.7 | 13.3 | 37.9 |
| **hunger, first 1,000 steps home again** | 26.6 | **16.5** | **15.4** | 17.0 | 15.3 | 12.3 | 11.6 | 42.1 |
| bad bites, %, first 200 steps home again | 36 | 26 | **20** | 28 | 19 | 14 | 13 | 47 |
| deaths, first 1,000 steps home again | 1.3 | 0.2 | 0.3 | 0.4 | 0.2 | 0.1 | 0.1 | 4.9 |
| exam at home, before he moved | 74 | 74 | 73 | 74 | 74 | 74 | 74 | - |
| exam at home, 1,000 away | 26 | 51 | **60** | 57 | 61 | 78 | 77 | - |
| exam at home, 3,000 away | 14 | 50 | **62** | 59 | 63 | 77 | 79 | - |
| **exam at home, 6,000 away** | 8 | 51 | **59** | 57 | 59 | 80 | 80 | - |
| the same with his head from home | 28 | 57 | - | - | 70 | - | - | - |
| exam in the other house, after 6,000 | 68 | 77 | 74 | 78 | 78 | - | - | - |

- **Look 24 came again with other Bobs:** alone 51 [42, 58] at home after 6,000 steps away, today's Bob 8 [2, 14]; +43 [33, 52].
- **In his life he comes home about as well fed as he left:** hunger 16.5 against 16.1 in his last 1,000 steps before (+0.4 [-1.6, 2.6]). Today's Bob is much hungrier than when he left (+10.4 [7.9, 13.0]).
- **But not as good as his twin.** The twin who stayed went on getting better in the meantime (11.6): +4.9 [2.7, 7.3]. By the line written before the first life (the whole interval below +4) he is **not** "as good as he left". In the first 200 steps he is hungrier and eats twice as many bad bites as his twin (26% against 13%).
- **A cleared head helps.** Exam at home +8 [3, 14], +11 [5, 17] and +8 [2, 14] after 1,000, 3,000 and 6,000 steps; in the first 200 steps home again less hunger (-4.2 [-8.2, -0.2]) and fewer bad bites (-6 [-10, -1]). Over the first 1,000 steps the difference is gone: by then his head is at home by itself. No price was seen in the other house. The two life numbers are only just clear, and I looked at many numbers.
- **Getting the head of the place back is not better than an empty head.** In the exam the two are alike (place head minus alone +6 [-1, 13] after 6,000), in the first 200 steps of his life the empty head is better (hunger -4.2 [-8.6, 0.0], bad bites -8 [-13, -3]).
- **How much of "forgetting" is his head?** With his head from home today's Bob scores 28 instead of 8, alone 57 instead of 51, told 70 instead of 59. So of the 66 points today's Bob loses in the exam, about 20 are his head and about 46 are really gone. **This touches all our exams so far** (two houses, photo, fly's cells, looks 1 to 24): he always entered the room with the head of the moment. (Measured only here, in Bobs with the fly's cells.) The comparisons between Bobs stand, since all were asked in the same way; the sentence "he forgot this much" was somewhat too hard on him.
- **What I had said too early:** on the 24 setting Bobs the home head gave 71 of 76, "nearly all of home is still in him". On these 48 it gave 57 of 74. It is not nearly all.
- **What is still lost for "alone, clear":** 59 of 73. Told Bobs with the head from home reach 70. In 5 of 48 Bobs the old rule does not speak in all home rooms; the rest is not explained.
- **Guesses:** hunger home again today 27, alone 17, told 15, random 42, twins 13 and 14; came 26.6, 16.5, 15.3, 42.1, 12.3 and 11.6: right. "Just not reached": right. Bad bites 45 / 20 / 12: came 36 / 26 / 13, wrong for the first two. Exams 4, 52, 57, 58, 62: came 8, 51, 59, 57, 59: right. Home head +8 and +20: came +6 and +20: right. Clear and place head make no difference in his life: **wrong** for the cleared head in the first 200 steps.
- A look, not a test: old Bobs, one small world, known ideas (`PRIOR_WORK.md`, "What is in his head when he comes through the door").

## Look 26: does the new Bob break in other worlds? (25 Dec, 08:36 to 08:57)
Folder `portable/studies/head/worlds_look.py`, plan and guesses a935eadc, 08:36:09, before the first life of these Bobs (one practice Bob, 1900, was run first to see that it works). Everything he got in looks 22 to 25 was set in one little world with two houses. Here the same settings, nothing changed for the new worlds. Counted a second time with separate code: the same.

| | today | alone | alone, clear | random |
|---|---|---|---|---|
| **Snake** (24 practice Bobs, 1908-1931): apples a life, exam after 40 lives | 5.2 | 5.4 | 5.0 | 0.3 |
| Snake: apples a life, last 10 lives of school | 4.0 | 4.0 | 3.8 | 0.4 |
| **Button World** (the same Bobs, 15,000 steps): lives survived, % | 97 | 96 | 96 | 100 |
| **Rule at home turned** (48 other old Bobs, 4192-4239): exam after 1,000 / 3,000 steps | -17 / 31 | 35 / 72 | 36 / 70 | - |
| turned back: exam after 100 / 300 / 1,000 steps | -32 / -17 / -2 | 26 / 58 / 73 | 29 / 52 / 69 | - |
| turned back: hunger, first 1,000 steps | 46.1 | 22.3 | 23.6 | - |

- **He does not break there.** Snake exam: alone minus today +0.3 [-0.1, 0.7] apples, with the cleared head -0.2 [-0.7, 0.1]. Button World: -0.7 points [-2.8, 1.4] for both.
- **But the reason in Snake is simple: he almost never uses the new parts.** Only 4 of 24 Bobs made a second rule there; the other 20 lived today's life number for number. So this says "it does no harm", not "it helps".
- The cleared head may cost a little in Snake: in the last 10 lives of school 14 steps a life fewer than today's Bob [-36, -1], apples -0.2 [-0.5, 0.0]. This comes from the four Bobs only.
- In Button World 19 of 24 made a second rule, some very early (from step 135). The world is too easy to show harm: random moves survive every life there (known since 22 December).
- **When the rule at home turns, the cleared head makes no difference** (+1 [-7, 9] after 1,000 steps, -4 [-13, 5] a thousand steps after it turned back). The gain of the new Bob over today's Bob came again in 48 other Bobs: +52 [42, 61] after 1,000 turned steps, +75 [65, 86] a thousand steps after it turned back; deaths in the 3,000 turned steps 8.0 instead of 19.2.
- **Guesses:** all right (Snake no clear difference, fewer than half make a second rule; Button World most do, not clearly worse; cleared head no difference when the rule turns). My first thought, before the practice Bob, was "a third fewer apples in Snake": that was wrong.
- **Not looked at:** trips from one body to another. In this engine the places he knows belong to one body. No Bob here went from Snake to Button World and back.

## Look 28: a very long time away (25 Dec, 09:10 to 09:41)
Folder `portable/studies/head/long_look.py`, plan and guesses 59c0df5e, 09:10:56, before the first life. 48 other old Bobs, 4240-4287 (in none of looks 21 to 27). 3,000 steps at home, **20,000** in the other house (look 25: 6,000), 1,000 at home again. Counted a second time with separate code: the same.

| | today | alone, clear | his twin, who never left | random |
|---|---|---|---|---|
| exam at home, before he moved | 80 | 80 | 80 | - |
| 2,000 away | 23 | 61 | 79 | - |
| 6,000 away | 12 | 57 | 79 | - |
| 12,000 away | 3 | 54 | 86 | - |
| **20,000 away** | **1 [-4, 7]** | **50 [42, 57]** | 86 | - |
| exam in the other house, after 20,000 | 80 | 85 | - | - |
| hunger, last 1,000 steps before he moved | 15.9 | 16.1 | 16.1 | 40.9 |
| **hunger, first 1,000 steps home again** | 31.4 | **17.8** | 10.9 | 40.0 |
| bad bites, %, first 200 steps home again | 41 | 23 | 11 | 50 |
| deaths, first 1,000 steps home again | 1.8 | 0.4 | 0.1 | 4.2 |

- **He does not stop forgetting, he forgets slowly.** From 6,000 to 20,000 steps away he loses 7 more points (-6.7 [-11.6, -1.8]). In look 25 it had looked flat from 1,000 to 6,000; that was too short to see it.
- **Still, after 20,000 steps he has 50 of 80 and today's Bob nothing** (+49 [39, 58]). His memory holds 5,000 moments, so he was away four memories long.
- **In his life** he comes home about as well fed as he left (+1.7 [-0.6, 4.1]); today's Bob is twice as hungry as before (+15.5 [12.9, 18.0]). His twin is better by far (10.9): staying pays.
- He is no worse in the new house for keeping home: 85 against 80 (+5.5 [0.5, 10.1]).
- **Where it sinks (looked at afterwards):** in 43 of 48 Bobs the home rule speaks in 95% or more of the home rooms at all four times. In them it sinks too: 67, 62, 59, 56. So he picks the right rule, and the rule itself gets worse. The other five Bobs have lost home from the start (12 or less).
- **Guesses:** exam today 20 / 6 / 0 / 0 (came 23 / 12 / 3 / 1), alone 60 / 58 / 56 / 55 (61 / 57 / 54 / 50): near. Loses less than 10 points from 6,000 on: right. "The interval holds 0" (55%): **wrong**, the loss is clear. Hunger 30, 16, 11, 42 (31.4, 17.8, 10.9, 40.0): right.

**Look 28b: is it because old days run out? (09:42 to 09:51, `long_rest_look.py`, plan 89437959, the same 48 Bobs; added after look 28 was read.)** My idea: he goes on reliving old days, they teach the home rule, and the longer he is away the fewer are left. So here the home rule rests while he does not use it.

| exam at home | before | 2,000 away | 6,000 | 12,000 | 20,000 | sinks from 6,000 to 20,000 |
|---|---|---|---|---|---|---|
| alone, clear | 80 | 61 | 57 | 54 | 50 | -6.7 [-11.6, -1.8] |
| the same, home rule rests | 81 | 57 | 57 | 54 | 53 | -4.2 [-7.6, -0.9] |

- **My idea is not shown.** Resting gives +2.6 [-4.6, 10.0] after 20,000 steps, and he still sinks. The two sinkings do not clearly differ (+2.5 [-2.7, 7.9]). His life at home again is the same (hunger -1.1 [-3.7, 1.3]).
- **What the table does show: most of the loss comes at once.** 80 before, about 57 to 61 after 2,000 steps, also when nothing may touch the home rule later. The slow sinking is the small part.
- **Correction (25 Dec, 12:21, look 29b below): "most of the loss comes at once" is partly our exam.** Before he moves he takes it with a head full of home, later with an emptied one. With an empty head he has 74 at the door, not 80.
- **Next suspect, not measured:** the steps between moving and noticing. In them the home rule is still in use and learns from the new house; the moments are handed over when he notices, but what they did to the rule is not undone.
- **Guesses:** 58 / 58 with rest (came 57 / 53), "+8 and clearly above 0" (50%): **wrong**. "No longer sinks" (60%): **wrong**.
- Looks, not tests: old Bobs, one small world, known ideas.

## Look 29: is home spoiled before he notices? (25 Dec, 12:04 to 12:16)
Folder `portable/studies/before_notice/`, plan, rule and guesses 940125f6, before the first life. **48 NEW Bobs, 4288-4335**, used nowhere before; the creator's yes of 25 Dec, after the check that nothing is given (`AUDIT_own_work_2026-12-25.md`). 3,000 steps at home, 2,000 in the other house, 1,000 at home again. "Put back" is help from outside: in the moment he notices, WE put the wires of his home rule back as they were at the door. Counted a second time with separate code: the same.

| exam at home | before | 2,000 away | against "as he is" |
|---|---|---|---|
| as he is | 78 [74, 81] | 58 [50, 65] | |
| **home rule put back** | the same | **55 [46, 62]** | **-3.3 [-8.8, 1.6]** |
| home rule and senses put back | the same | 61 [52, 68] | +2.8 [-3.3, 8.9] |
| his twin, who never left | the same | 81 [78, 84] | +22.9 [14.8, 32.2] |

- **The rule says: NOT SHOWN.** Putting the home rule back gives nothing back. My suspect was wrong, at least as the thing that decides how he stands after 2,000 steps.
- He notices after 74 steps (the middle Bob; a quarter before 33, a quarter after 164, the last 1,164); one never did. When he notices, the exam is already down by 13.9 [8.8, 19.1]; after that 4.0 more [-3.1, 12.1], not clear. Bobs who notice late do not lose more (rank correlation -0.01).
- In his life at home again nothing differs: hunger 16.4 as he is, 17.1 and 17.2 with help, twin 13.1, random 39.4.
- **Guesses:** notices after 75 steps, 1 to 4 never: right. Before 80, noticed 62, 2,000 away 61: near (78, 63, 58). Home rule put back 70 (came 55), with senses 74 (61), home rule of the door 75 in both exams (64 and 65): **wrong**. I had given YES 50%.

## Look 29b: what does he lose at once? (25 Dec, 12:18 to 12:21)
Written after look 29 was read, because one thing in it did not fit: with the rule, the senses and the head of the door all lent to him, he still did not reach his exam of the door. The reason is ours. When he sees home, the home rule takes over and **our own look 25 empties his head in that moment**; the exam before he moved was taken with a head full of home. The two were never the same exam. `left_look.py`, plan e719068c, on the 48 old Bobs of look 28 (same lives, checked), 46 of whom noticed. Counted a second time with separate code: the same.

| exam at home, 46 old Bobs | at the door | when he noticed | 2,000 away |
|---|---|---|---|
| as he is | 80 [78, 83] | 63 [57, 68] | 63 [55, 70] |
| with an empty head | 74 [70, 77] | - | - |
| his own wires, but begun with home rule and head of the door | the same as the door | 71 [67, 76] | 74 [68, 79] |
| wires, home rule and head of the door | the same as the door | 80 | 79 |

- **The control holds:** with everything of the door given back, the exam is the one at the door, room by room, in 46 of 46 (noticed) and 44 of 46 (2,000 away). So no part of him was missed.
- **Of the 17.5 points he loses in 2,000 steps, the wires (what he knows) cost 6.5 [1.6, 11.9]. The other 11.0 [4.3, 17.6] are how he begins:** with an empty head and not yet with the home rule. The empty head alone costs 6.7 [2.7, 10.9] at the door, before anything is forgotten.
- **The harm to the wires is there when he notices (9.1 [4.0, 14.2]) and does not grow in the next 2,000 steps** (-2.6, 95% interval -9 to 4). That speaks for my old suspect, and look 29 speaks against it: putting the wires back did not leave him better off after 2,000 steps. I cannot join the two yet.
- **So the numbers before this one must be read with care:** for the newest Bob, 80 "before" and 61 / 57 / 54 / 50 "after" are not the same exam; the fair "before" is about 74. Today's Bob is not touched by this (his head is never emptied).
- **Guesses:** door 80 and empty head 73: right (80, 74). Everything given back is the door in 40 or more: right. Wires cost 3 when he notices, not clear: **wrong** (9, clear). 8 after 2,000, clear: right (6.5).
- Look 29 had new Bobs and a rule; 29b is a look on old Bobs, made after the result was seen. Both in one small world.

## Look 29c: how can both be true? (25 Dec, 12:41 to 12:50)
29b: the wires of the home rule are harmed when he notices. 29: putting them back then does not help later. **My idea:** he relives old days at home while he is away; they repair the harm and wear down what we put back. Then the difference must stay when the home rule rests (old days do not teach it while he is away). `repair_look.py`, plan, guesses and what would count cd5c534c, before the first life. 48 other OLD Bobs, 4192-4239. Exam at home, always the fair one: he begins with the home rule and the head of the door, so only what the wires know is measured. Counted a second time with separate code: the same.

| exam at home (door 80) | as he is | put back (rule and senses) | difference | the same two, home rule rests | difference |
|---|---|---|---|---|---|
| when he noticed | 73 | 80 | +6.6 [1.4, 11.8] | 73 / 80 | +6.5 [1.5, 11.6] |
| 100 steps later | 75 | 78 | +2.7 [-1.2, 6.7] | 75 / 79 | +4.8 [0.1, 9.7] |
| 1,000 later | 75 | 74 | -0.9 [-5.2, 3.3] | 72 / 73 | +0.7 [-5.3, 6.8] |
| 2,000 later | 74 | 76 | +1.6 [-2.2, 5.5] | 71 / 72 | +1.7 [-3.4, 6.9] |

- **My idea is NOT SHOWN.** Two of my three marks failed: the difference seems to shrink with reliving, but not clearly (-4.9 [-10.3, 0.7]), and at rest it shrinks just as much (-4.7 [-9.6, 0.0]). So reliving is not what wears it down.
- **What held, now in other Bobs too:** when he notices, the home rule is already harmed (6.6 of 100 here, 9.1 in 29b).
- **Looked at afterwards, and this is a clue, not a test:** in about half of the Bobs the home rule comes back into use while he is still in the other house, about 200 of the 2,000 steps on average. In "put back, rests" nothing but use can change the home rule. The 23 Bobs who never took it again lost exactly nothing (the same exam, room by room). The 25 who took it again lost 14.2 points [7.5, 20.9]. So there **all of the wear comes from putting on the home rule in the wrong house: in those steps it learns the wrong house.** Before he notices it is the same thing, only the first time.
- This also explains look 29: we mended the rule once, and half of the Bobs harmed it again.
- **Guesses:** 71 / 80 when he notices: near (73 / 80). 74 / 74 at the end: near (74 / 76). At rest 71 / 78 at the end: **wrong** for the one put back (72). "All three hold" (45%): **wrong**.
- **How does the home rule come back? (12:53, counted from the saved files of look 29, no new life; `back_to_home.py`.)** By a look: in 51 of 52 returns he took the other house for a place where the home rule holds. Mostly it is short (the middle return lasts 13 steps), but a few last hundreds, and the ten longest hold 79% of all these steps. In those 48 Bobs it was rarer than here: 17 of 47 Bobs, 73 steps on average.
- **The problem that is left:** what may a rule learn while he is not sure where he is?

## Look 28c: how much of home does he still KNOW? (25 Dec, 12:54 to 13:13)
Look 28 measured again with the fair exam of look 29b: he begins every room with the home rule and with the head he had at the door; only the wires are his own of that day. The head of the door is lent to the copy who takes the exam, nothing in his life is changed. The same lives of the same 48 old Bobs (4240-4287), checked step by step against the files of look 28. `fair_long_look.py`, plan and guesses 8c33ebf8. Counted a second time with separate code: the same.

| steps away | newest Bob, look 28 | newest Bob, **what he knows** | today's Bob, look 28 | today's Bob, **what he knows** |
|---|---|---|---|---|
| 0 (the door) | 80 | 80 [78, 83] | 81 | 81 [78, 83] |
| 2,000 | 61 | 73 [68, 78] | 23 | 47 [41, 52] |
| 6,000 | 57 | 68 [62, 74] | 12 | 35 [28, 41] |
| 12,000 | 54 | 67 [61, 72] | 3 | 25 [19, 30] |
| **20,000** | 50 | **61 [55, 66]** | 1 | **13 [7, 20]** |

- **Both Bobs know more of home than look 28 said.** After 20,000 steps the newest Bob still knows three quarters of what he knew at the door, today's Bob about a sixth. The rest of the old number was how they begin: the newest with an empty head and sometimes the wrong rule (10.6 [4.5, 17.6]), today's with a head full of the other house (12.2 [6.3, 18.1]).
- **The newest Bob still forgets, slowly:** from 6,000 to 20,000 steps 7.6 more points [2.7, 12.3]. Today's Bob loses 21 in the same time.
- **Look 28's numbers stay true for what they measure:** how he does when he suddenly stands in a room at home. The new ones say what is left in the wires. They need our help (a lent head and rule), so they are never "how good he is".
- **Guesses:** newest 73 / 71 / 69 / 66: near, the last one too high (61). Still sinks, clear (55%): right. Today's Bob 35 / 18 / 10 / 5 and "not clearly above 0 at the end" (60%): **wrong**, he knows more than I thought.
- One small world, old Bobs. Not measured: how much a head of the door alone could tell him.

## Look 28d: the control for 28c, the same exam with an EMPTY head (25 Dec, 13:15 to 13:35)
In 28c he was lent the head of the door, full of home, and a head could carry a little of the answer. Here he begins every room with the home rule and an empty head, which carries nothing; the door is measured the same way. The same lives of the same 48 old Bobs. `empty_head_look.py`, plan and guesses 0b60eda8 (time corrected in 9a6975d5, before the run). Counted a second time with separate code: the same.

| steps away | newest Bob, empty head | today's Bob, empty head |
|---|---|---|
| 0 (the door) | 74 [71, 77] | 74 [71, 77] |
| 2,000 | 66 [60, 71] | 42 [36, 48] |
| 6,000 | 63 [57, 68] | 28 [22, 35] |
| 12,000 | 62 [56, 67] | 19 [15, 24] |
| **20,000** | **55 [49, 60]** | **12 [6, 18]** |

- **What is left is in his wires.** With nothing in his head the newest Bob keeps 74% of his score at the door after 20,000 steps, today's Bob 16%. With the lent head it was 75% and 17%: the same shares.
- **The lent head did help a little**, about 5 to 8 points at every mark for the newest Bob, and already at the door (6.4 [2.4, 10.4]). So 61 and 13 are with that help, 55 and 12 without it. Say which one is meant; the share, about three quarters and about a sixth, does not depend on it.
- **He still forgets, slowly:** from 6,000 to 20,000 steps 8.3 points [4.1, 12.6]; today's Bob 16.5 [8.3, 24.6].
- **Guesses:** newest 68 / 63 / 61 / 55: near. Today's Bob 40 / 28 / 18 / 8: near, but "not clearly above 0 at the end" (55%) was **wrong**.
- Still lent by us in this exam: WHICH rule is the home rule. That he finds it by himself is not measured here (look 28 measures that together with the rest).
