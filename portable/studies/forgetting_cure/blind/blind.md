# Blind second count of "the cure for forgetting": what came out
25 Dec 2026. Own code (`blind.py`), written from `BRIEF.md`, the locked plan and the raw files only. The first analysis was not opened. Full print: `blind_out.txt`.
10,000 draws of whole Bobs, own seed 20261225, the same Bobs in every arm.

## The six rules, against TODAY
| rule | NEW | | BIG | |
|---|---|---|---|---|
| 1. apples per life after the trip (above 0) | +1.009 [+0.854, +1.163] | passed | +0.377 [+0.251, +0.502] | passed |
| 2. share kept, points (above 0) | +32.92 [+27.97, +38.16] | passed | +15.33 [+11.46, +19.32] | passed |
| 3. wall crashes per 1,000 chances (average not above 0, upper end below +14) | -20.40 [-27.59, -13.26] | passed | -5.94 [-14.22, +2.90] | passed |
| 4. bites per 1,000 chances (the same) | -30.53 [-45.73, -16.41] | passed | -27.10 [-43.09, -11.65] | passed |
| 5. apples after school, % (lower end above -25) | -14.40 [-20.67, -7.62] | passed | -14.31 [-20.94, -7.08] | passed |
| ... in apples | -0.606 [-0.903, -0.308] | | -0.602 [-0.917, -0.287] | |
| 6. Button World lives survived, points (lower end above -5) | +1.20 [-0.07, +2.47] | passed | +3.40 [+2.19, +4.62] | passed |

## Who becomes Bob
Both pass all six. NEW minus BIG, apples after the trip: +0.632 [+0.468, +0.797], whole interval above 0. By the table: **NEW**.

## What we may say
| sentence | interval | |
|---|---|---|
| NEW is more than a bigger brain | NEW - BIG +0.632 [+0.468, +0.797] | allowed |
| Own predictor and scorer help, beside refreshed memories (told together with the line above) | NEW - SMALL +0.831 [+0.692, +0.975] | allowed |
| Refreshing helps, when each body has its own know-how | NEW - OWN +0.407 [+0.223, +0.595] | allowed |
| A bigger shared brain with refreshed memories forgets less | BIG passes rules 1 and 2 | allowed |
| He keeps at least three quarters of his school apples | NEW 62.13% [57.60, 66.91], BIG 44.54% [41.49, 47.78] | **not allowed** |

## The numbers per arm
| arm | apples after school | apples after the trip | share kept % | wall per 1,000 chances, exam 2 | bite per 1,000 chances, exam 2 | Button World lives survived % |
|---|---|---|---|---|---|---|
| today | 4.208 [3.969, 4.449] | 1.229 [1.145, 1.319] | 29.21 [26.99, 31.66] | 48.59 [43.33, 54.71] | 107.13 [94.91, 121.37] | 86.34 [85.44, 87.24] |
| new | 3.602 [3.401, 3.813] | 2.238 [2.104, 2.380] | 62.13 [57.60, 66.91] | 28.19 [24.18, 32.84] | 76.60 [69.66, 84.46] | 87.54 [86.67, 88.41] |
| big | 3.606 [3.410, 3.806] | 1.606 [1.516, 1.696] | 44.54 [41.49, 47.78] | 42.65 [36.59, 49.75] | 80.03 [71.85, 89.41] | 89.73 [88.92, 90.58] |
| small | 3.602 [3.401, 3.813] | 1.407 [1.331, 1.487] | 39.05 [36.26, 42.01] | 59.89 [53.72, 66.64] | 88.37 [79.27, 98.59] | 88.10 [87.17, 89.02] |
| own | 3.876 [3.668, 4.090] | 1.831 [1.701, 1.968] | 47.23 [43.41, 51.35] | 24.89 [21.07, 29.65] | 72.50 [65.19, 81.17] | 87.05 [86.20, 87.92] |
| newborn_new | - | - | - | - | - | 93.62 [92.95, 94.28] |
| newborn_big | - | - | - | - | - | 93.87 [93.22, 94.52] |
| random | 0.337 [0.329, 0.346] | 0.331 [0.323, 0.339] | 98.13 [94.88, 101.40] | 351.41 [347.58, 355.30] | 327.53 [303.08, 352.05] | 100.00 [100.00, 100.00] |

## The files
- All 7,680 there, none too many; seed and arm inside each file fit its name; no fault found.
- Rows, moves, fates and hunger have the same length; 40 / 22 / 22 / 10 lives (random no school, newborns only Button World), numbered from 0.
- Every last move fits the way the life ended, and no deadly move stands in the middle of a life. The apples fit the falls of the hunger.
- Button World: every Bob in every arm 15,000 to 17,987 steps, and never a life more than needed.
- NEW and SMALL: school and first exam the same for 960 of 960 Bobs (lives, moves, fates, hunger); their whole records are never the same.
- Both exams of a Bob start with the same hunger and the same fates. No two Bobs of an arm have the same record.
- Not checked: whether the moves, played again in the worlds, give these lives (plan, point 7a and 7b). From the raw files alone that cannot be done.

## My choices where the plan left room
1. **Crash at a chance.** Counted are only crashes on a step that was a chance (one move crashes that way, another is safe). With all crashes over the same chances nothing changes: NEW wall -20.38, bite -30.70; BIG wall -5.92, bite -27.81.
2. "Another move is safe" = at least one of the three moves has fate 0. A step with a wall and his body around him and one safe move is a chance of both kinds.
3. **Counted exam lives** (number 2 to 21) are used for apples and also for the wall and bite risk. The plan says it for apples only.
4. Rules 3 and 4 need both parts: average not above TODAY's and upper end below +14.
5. Rule 2 is a difference in points of share, not a ratio.
6. "Three quarters" is tested for each candidate on its own.
7. Interval ends: `np.percentile`, straight line between draws. One set of draws for everything. With five other seeds no end moves enough to change a rule or a sentence.

## Odd, or to be told with the result
1. **Random moves survive every life in Button World** (4,800 of 4,800). All Bobs do worse: TODAY 13.7, NEW 12.5, BIG 10.3 points under random. So rule 6 says "not worse than TODAY", not "good in the new world".
2. **An old brain does worse in the new world than a newborn:** NEW -6.08 points [-7.15, -5.00], BIG -4.14 [-5.15, -3.10].
3. **At home, where he learns again, NEW eats less than TODAY:** 3.183 against 3.517 apples per life, -0.334 [-0.545, -0.125]; BIG -0.813 [-1.033, -0.599]. No rule hangs on it, but it belongs beside "NEW becomes Bob".
4. Random moves eat about 0.33 apples per life in the exam. Counted above random, the kept shares are lower: NEW 58.4%, BIG 39.0%, TODAY 23.2%.
5. NEW's gain in points of share is partly a lower start (3.60 against 4.21 apples after school). The apples after the trip (rule 1) do not have this problem.
6. For BIG "fewer walls" is not shown (upper end +2.90); it only passes the rule. For NEW "better in Button World" is not shown either (lower end -0.07).
7. Button World survival: about 4,797 lives are survived in every arm, because the trip ends after 15,000 steps. The share differs only through the number of deaths. Deaths per 100,000 steps: TODAY 5.18, NEW 4.66, BIG 3.76, newborns 2.25 and 2.15.

## What I knew before
The locked plan holds the numbers of the 96 practice Bobs, so I had read those. I saw no result of this test before my own. I opened no file but the brief, the plan and the raw files; the folder list showed me the name `sound.json`, not its content.
The code was tried first on a hand-made record, on 18 real files against a slow second count, and on pretend tests with a known answer (interval held the truth in 95.0, 95.2 and 96.8% of 400).
