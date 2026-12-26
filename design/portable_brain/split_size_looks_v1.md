# Two looks after the big forgetting test: how he splits his 16, and Bob at several sizes (25 Dec 2026)

**Looks, not tests.** Old Bobs only (3000-3239, all lived in the big test), so whatever comes out is a hint and needs new Bobs, which need the creator's yes. Bob himself (`portable/core`) is not changed.
The creator, tonight: "yes run both on the old Bobs". The second look is the creator's idea, in their words: "new lessons write over same wires maybe because lack of numbers. It does not happen with human because we have 8 billion neurons which is too much space." (It is about 86 billion neurons; 8 billion is the number of people.)
Folder `portable/studies/split_size/`: `core.cpp` (the engine of the big test plus one more way of reliving), `ways.py` (the Bobs and the runner), `check_ways.py` (checks, all ok: `check_ways_out.txt`), `show.py` (the counting; committed before any result is read).

## What the big test already says, and I had missed
In the findings I wrote that no arm changes the reliving alone. **That is wrong for school.** In school there is only one body, so OWN differs from TODAY in one thing only: the older half of what his predictor relives is picked evenly and not by surprise. 960 Bobs, counted tonight, after the result was known:
- school, lives 31 to 40: OWN minus TODAY **-1.42 apples a life [-1.65, -1.18]** (3.5 against 5.0);
- the exam after school (learning off): only -0.33 [-0.63, -0.04].
So reliving evenly **does** make him learn more slowly. And most of the gap is there only while he is learning; with learning off it is small. Refreshing alone (SMALL minus OWN) costs -0.08 [-0.20, 0.05] in school and -0.27 [-0.54, -0.02] in the exam.

## What his 16 really are
At every step his predictor relives 16 moments. Each is, by a coin, from his last 500 steps (about 8) or from everything he remembers (about 8). Only the second half differs between the Bobs: by surprise (today's Bob) or evenly (NEW). So "all by surprise" and "all even" mean that half. His scorer relives another 16, evenly, in every Bob; that is not touched.

## Look 1: can he learn as fast as today's Bob and keep as much as NEW?
Same life as in the big test: 40 school lives of Snake, exam (22 boards, the first 2 not counted, learning off), at least 15,000 steps of Button World, the same exam, 10 lives at home. All three have an own predictor and scorer for each body and refreshed memories.

| Bob | the older half of his 16 | from |
|---|---|---|
| EVEN (= NEW) | evenly | the big test |
| **HALF** | in turn: one evenly, one by surprise | new |
| **SURPRISE** | by surprise | new |
| TODAY (shared, not refreshed, by surprise) | by surprise | the big test |
| RANDOM moves | | the big test |

240 Bobs (3000-3239). What is counted, paired by Bob, with a 95% interval from 10,000 draws:
1. learning: apples a life in school lives 31 to 40; 2. keeping: apples in the exam after the trip (and the share of his own school exam); 3. home again: apples over the ten lives.

**How it will be read.** HALF is worth a real test on new Bobs if all three hold: he learns faster than EVEN (whole interval above 0); after the trip he is not clearly worse than EVEN (lower end above -0.5 apples); at home, over the ten lives, his mean is not below TODAY's. If SURPRISE does all three as well, then reliving evenly was never needed, and the simpler SURPRISE is the one to test. If neither does, learning fast and keeping are a real either-or in this brain, and the way out is not in the mix.

**Guesses (written before the first life):** school 31-40: EVEN 3.5, HALF 4.3, SURPRISE 4.9, TODAY 5.0. After the trip: EVEN 2.2, HALF 2.2, SURPRISE 1.9, TODAY 1.2. HALF passes all three: 50%. SURPRISE passes all three: 35%. HALF learns faster than EVEN: 85%.

## Look 2: does more room stop the forgetting? (the creator's idea)
Everything as SMALL and BIG in the big test (one know-how for both bodies, evenly, refreshed). Only the number of inner cells of predictor and scorer grows. 96 Bobs (3000-3095).

| Bob | inner cells | numbers in his know-how | from |
|---|---|---|---|
| x1 (SMALL) | 32 | 3,393 | the big test |
| x2 (BIG) | 73 | 6,755 | the big test |
| **x4** | 156 | 13,561 | new |
| **x8** | 322 | 27,173 | new |
| **x16** | 653 | 54,315 | new |
| split x2 (NEW) | 32 for each body | 2 x 3,393 | the big test |
| **split x8** | 156 for each body | 2 x 13,561 | new |

**How it will be read**, on the apples in the exam after the trip, paired by Bob:
- *More room helps* if the slope over x1, x2, x4, x8, x16 (apples per doubling, fitted for each Bob) has its whole interval above 0.
- *Room alone is enough* if x16 is clearly above split x2 (whole interval of the difference above 0). Then the creator is right and I am wrong. *Keeping apart does more than room* if it is clearly below. In between: open.
- *Does keeping apart still help when there is room?* split x8 minus x8.
- Beside it: the share kept, and how fast each size learns (school 31 to 40).

**Guesses:** share kept x1 39%, x2 45%, x4 47%, x8 48%, x16 48%; split x2 62%, split x8 63%. More room helps (slope above 0): 55%. Room alone is enough: 8%. Keeping apart does more than x16: 55%. split x8 above x8: 60%. x16 learns Snake faster than x1: 35%.

## Beside the results: the newborn and the lying hunger
For each new kind of Bob, 24 of them (3000-3023): the same 22 boards on the day of his birth, and after a school in which an apple feels good or bad by dice and a crash feels like nothing. If one of them eats clearly more than random moves *and* than the newborn, something is given and the look is not clean. Button World has no such trial (random presses survive every life there).

## What it cannot say
- One order of two worlds, one length of trip, old Bobs whose other arms I have already seen.
- The arms from the big test lived on the rented machine, the new ones on this PC. 12 of 12 lives lived again here had the same moves, so I do not expect a difference.
- Look 2 grows only his know-how. His head (24 numbers), his senses part and his memory (5,000 moments) stay as they are. The step with which a wire learns stays the same too, and in a wider brain the same step moves the whole more. So a "no" is a "no" for this way of growing, not for size as such.
- With 96 Bobs the difference of two sizes is known to about half an apple. Small gains will stay unseen.

## Prior work
- **How to split the reliving:** picking by surprise, and mixing it with picking evenly, is Schaul et al. 2016 (*Prioritized Experience Replay*, arXiv 1511.05952). Always keeping a share of fresh moments: Zhang & Sutton 2017 (arXiv 1712.01275). By surprise, by reward, or evenly against forgetting: Isele & Cosgun 2018 (arXiv 1802.10269), where even keeping was best. Half new, half old against forgetting: Rolnick et al. 2019 (CLEAR, arXiv 1811.11682). So no way of mixing here is new; only what it does in this small brain with two bodies.
- **Size and forgetting:** Mirzadeh et al. 2022 (ICML, arXiv 2110.11526): wider networks forget less, deeper ones do not. Ramasesh et al. 2022 (ICLR): bigger networks that were trained on much before forget less. But a 2025 paper (arXiv 2506.16884) finds that this hangs on how the learning step is scaled with width, and another (arXiv 2310.00137) that width helps only if each task is not learned to the end. (Abstracts and search summaries only.)
- **An own part for each task:** Progressive Networks (Rusu et al. 2016, arXiv 1606.04671) and many since.

# Results (25 Dec 2026, 22:37)
864 lives and 288 newborn / lying-hunger trials, all done, none left out. Counted with `show.py` as committed before the first result was read; outputs `show_1_out.txt`, `show_2_out.txt`, `show_trial_out.txt` in `portable/studies/split_size/`. Look 1 was read at 20:51, while look 2 was still running; nothing was changed after it. Nobody else has recounted these looks.

## Nothing given
In all six new kinds the lying-hunger Bob eats no more than random moves (0.11 to 0.23 against 0.31) and no more than the newborn (0.17 to 0.33). All clean by the rule.

## Look 1, 240 old Bobs, apples a life
| Bob | school 31-40 | exam after school | after the trip | home, ten lives |
|---|---|---|---|---|
| TODAY | 5.17 [4.66, 5.69] | 4.33 | 1.22 [1.07, 1.39] | 3.47 [3.10, 3.87] |
| EVEN (= NEW) | 3.51 [3.26, 3.79] | 3.99 | 2.43 [2.14, 2.77] | 3.26 [3.06, 3.48] |
| HALF | 5.80 [5.30, 6.34] | 4.98 | 2.18 [1.93, 2.47] | 4.47 [4.06, 4.89] |
| SURPRISE | 5.30 [4.78, 5.87] | 4.55 | 1.87 [1.67, 2.09] | 4.00 [3.61, 4.41] |
| random moves | | 0.34 | 0.33 | 0.33 |

| | school | after the trip | home |
|---|---|---|---|
| HALF minus EVEN | +2.29 [+1.75, +2.85] | -0.25 [-0.66, +0.15] | +1.21 [+0.77, +1.65] |
| HALF minus TODAY | +0.64 [-0.02, +1.28] | +0.96 [+0.66, +1.28] | +1.00 [+0.45, +1.54] |
| SURPRISE minus EVEN | +1.79 [+1.27, +2.34] | -0.56 [-0.91, -0.23] | +0.73 [+0.31, +1.16] |
| SURPRISE minus TODAY | +0.14 [-0.49, +0.77] | +0.65 [+0.39, +0.91] | +0.53 [+0.03, +1.02] |

**By the rule written before: neither is worth a real test.** Both pass points 1 and 3 and fail point 2 (lower end above -0.5): HALF with -0.66, SURPRISE with -0.91.
- SURPRISE is clearly worse than EVEN after the trip. That miss is real.
- HALF's miss is a "not known": he may be as good as EVEN after the trip, or up to 0.66 apples worse. With 240 Bobs the interval is 0.4 wide to each side, so a Bob who is truly equal would have failed this point about one time in three. I did not work that out before setting the rule. **Said after seeing the result**, so it is no reason to call it passed; it is a reason to ask it again with more, new Bobs and a rule fixed before.
- The rule's last sentence ("if neither does, learning fast and keeping are a real either-or") goes further than these numbers for HALF. For SURPRISE it holds in part: more keeping than TODAY, less than EVEN.

## Look 2, 96 old Bobs, apples a life
| Bob | school 31-40 | after the trip | share kept | home, ten lives |
|---|---|---|---|---|
| x1 | 3.41 | 1.30 [1.09, 1.54] | 35% [27, 46] | 2.42 |
| x2 | 3.46 | 1.71 [1.43, 2.01] | 48% [38, 60] | 2.81 |
| x4 | 3.52 | 1.45 [1.18, 1.80] | 34% [28, 42] | 2.87 |
| x8 | 3.12 | 1.72 [1.37, 2.14] | 57% [43, 75] | 2.70 |
| x16 | 3.28 | 1.72 [1.47, 2.00] | 55% [45, 67] | 2.60 |
| split x2 (= NEW) | 3.41 | 2.32 [1.85, 2.89] | 62% [49, 79] | 3.29 |
| split x8 | 3.52 | 2.05 [1.75, 2.39] | 49% [40, 59] | 3.48 |
| TODAY | 5.36 | 1.22 [1.03, 1.43] | 27% [22, 34] | 3.50 |

- **More room helps: not shown, by a hair.** +0.09 apples per doubling [-0.00, +0.17]. x16 minus x1 is +0.42 [+0.10, +0.74], but x2 minus x1 is the same +0.41 [+0.07, +0.77]: what room gives came with the first doubling, and eight times more on top added nothing that can be seen.
- **Room alone is not enough; keeping apart does more.** x16 minus split x2: -0.60 [-1.22, -0.08], with an eighth of the know-how numbers on the split side.
- **Does keeping apart still help when there is room?** split x8 minus x8 after the trip: +0.34 [-0.19, +0.84], open. Over the ten lives back home: +0.78 [+0.38, +1.19], yes.
- **Size does not make him learn faster:** school -0.06 per doubling [-0.17, +0.05].
- x1 and split x2 have the same school lives, and so have x4 and split x8, as they must (one body, same brain).
- "x16" is the know-how only; the whole brain with two bodies goes from about 10,150 to about 62,300 numbers, six times.

## The guesses
Right or near: HALF learns faster (85%); school of EVEN, SURPRISE, TODAY; after the trip all four of look 1; share kept of x1, x2, split x2; room alone not enough (I gave 8%); keeping apart does more than x16 (55%); x16 does not learn faster (35%).
Wrong: HALF in school (4.3, came out 5.8, above TODAY); HALF passes all three (50%, no); slope above 0 (55%, no); share kept of x4 (47%, came out 34%), x8 and x16 (48%, came out 57 and 55%), split x8 (63%, came out 49%); split x8 above x8 after the trip (60%, not shown).

## What stays open
Whether HALF keeps as much as EVEN. That needs new Bobs (from 4336), more of them, and the creator's yes. `portable/core` is not changed.

## Added at 22:50: what the table above does not say
Counted by the six rules of the big test (`portable/studies/half/pretend.py`), HALF passes all six against TODAY. Against NEW, the plan's three points left out two things that speak against HALF:
- **The share of his own school apples that he keeps: HALF 44% [38, 51], NEW 61% [52, 71]; -17 points [-28, -7].** He comes home with nearly the same number of apples, but he left with more, so he loses more.
- **Walls after the trip, per 1,000 chances: HALF 40 [32, 52], NEW 24 [18, 31], TODAY 61 [49, 76]; HALF minus NEW +17 [5, 30].** Fewer than today's Bob, more than NEW.
So "HALF keeps almost as much as NEW" is true for the apples and not for the share, and he is less careful at walls.
