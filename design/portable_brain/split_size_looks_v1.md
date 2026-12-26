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
