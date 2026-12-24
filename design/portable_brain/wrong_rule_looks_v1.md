# When what he knows is wrong: looks (24 Dec 2026, night)

**Correction (24 Dec, 05:20, after the test on 96 new Bobs, `findings_fly_cells.md`): where this file says today's Bob *cannot* tie a rule to a place, read *does it only weakly*.** The blind recompute showed that he does it a little.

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
