# What does he keep when his memory is full? (looks 33 and 34, night of 25 to 26 Dec 2026)

**A look, not a test.** Old Bobs only, so whatever comes out is a hint. Bob himself (`portable/core`) is not changed, no new Bob is born.
The creator, 26 Dec, after midnight: "How Dreamer solve forgetting issue with memory which we struglling with", and on the proposal below: "yes test it on old Bobs tonight".
On 23 Dec they had the thought of two memories: a slow one for the most important things and a fast one for daily life.

## The idea
Bob keeps 5,000 moments. The last 500 always stay. When the store is full, the **least surprising** old moment goes first. So after a long life his old memory is a book of the strangest days.
We have changed often what he *goes back over* (evenly, by surprise, in turn, HERE). We never changed what he *keeps*. Whoever goes back evenly over a one-sided book still reads a one-sided book.

- **KEEP** = HALF, but the 4,500 old moments are an even sample of his whole life. A die is thrown for each stretch of 16 moments; when the store is full, the stretch with the lowest die goes, moment by moment.
- **BOTH** = HALF, but one half of the old memory (2,250) keeps the most surprising moments, and the other half an even sample of all the rest. This is nearest to the creator's two memories: the important things in one, normal days in the other.

Why stretches: the refreshing (NEW and HALF have it) can put a new inner state on a memory only while the moment before it is still there. Single moments drawn by dice would lie alone. 16 is the number he already uses elsewhere, not a tuned one. With stretches the neighbours are there as often as before (95% against 96%, below), so KEEP changes one thing only.
**Is something given?** We write the rule for what stays, as we wrote the old one. It says nothing about food, walls, houses or bodies. He is not told that he has moved.

## Known before this plan
What lies in his 5,000 memories when he comes home from the first trip (`check_keep.py`, 3 practice Bobs, 1907-1909; no score was looked at):

| | of his whole life so far | of his 5,000 memories | from how many of his 40 school lives | Snake memories whose neighbour is still there |
|---|---|---|---|---|
| HALF (the least surprising goes) | 22% Snake | **58%** Snake | 40 | 96% |
| KEEP | 21% | **19%** | 31 | 95% |
| BOTH | 22% | **37%** | 40 | 93% |

**This speaks against the idea in the trip to Button World.** Snake is the more surprising world, so today's rule protects it without meaning to: it keeps three times as many Snake moments as an even sample would. What I told the creator before (that he "keeps the weddings and accidents") is only half the story; here it helps him.
In the two houses it is the other way round: both houses are equally surprising, and today's Bob comes home with 1,161 of 5,000 memories from home (23%); an even sample would hold about half. So KEEP has its best chance in look 33 and a poor one in look 34.

## Look 33: the same body, another house
The hardest case so far: no way kept home. 48 old Bobs (4000-4047), 15,000 steps in each house, everything as in the locked test (`study_two_houses_frozen.md`) and look 30. New: KEEP and BOTH, each as the one who moves and the one who stays. Saved: TODAY, NEW, HALF, random moves.
**How it will be read,** paired by Bob, 95% intervals. *It helps here* if both hold: 1. right first bites at home after the trip minus HALF's: whole interval above 0; 2. he still learns both houses by the locked rule (at least 75% in both, more good food than random moves). *He pays for it* if he is clearly under HALF in the second house. Whether he still *forgets* is said by the locked rule. Under 50% at home he still uses the other house's rule, whatever the comparison says.
**Guesses:** home after the trip HALF 39% (known), KEEP 48%, BOTH 44%; second house HALF 80% (known), KEEP 74%, BOTH 77%; KEEP clearly better at home than HALF 45%, BOTH 25%; KEEP still learns both 45%, BOTH 60%; it helps here by both rules: KEEP 25%, BOTH 15%; every one of them still forgets 90%.

## Look 34: another body, four times away and home again
The life of look 31: school, then four times Button World, the exam, ten lives at home. 192 old Bobs (3000-3191). New: KEEP, later in the night BOTH. Saved by then: TODAY, NEW, HALF (look 31).
**How it will be read,** all four trips together, paired by Bob. KEEP (or BOTH) takes HALF's place in the plan of the real test if all three hold: 1. exams after the trips minus HALF's: whole interval above 0; 2. at home not clearly worse than HALF (lower end above -0.5 apples); 3. Button World survival minus HALF's: lower end above -5 points. Told beside: school, walls and bites, all 80 normal lives, the comparison with NEW and TODAY.
The creator chose on the same night that Bob should first of all **live well** ("because he has to survive in different worlds and have to react threats"). So a way that keeps more but lives worse at home does not win.
**Guesses:** exams after the trips, minus HALF: KEEP -0.5, BOTH -0.1; home minus HALF: KEEP -0.4, BOTH -0.1; KEEP takes HALF's place 5%, BOTH 12%; KEEP is clearly *worse* than HALF after the trips 60%.

## Beside it
24 Bobs (3000-3023) with each way: a newborn, and one whose hunger lied all through school (an apple feels good or bad by dice, a crash like nothing). If one of them eats clearly more than random moves *and* the newborn, something is given and the look is void. The newborn has an empty memory, so he must be the newborn HALF.

## What it cannot say
Two more ways on Bobs that have been looked at many times: whoever looks often enough finds something. 48 Bobs do not show a difference under about 6 points. If KEEP wins, it is open whether it is the evenness or the neighbours.

## Files
`portable/studies/keep/`: `core.cpp` (the engine of `studies/half` plus `pb_keep`), `keep.py` (runner), `check_keep.py`, `show_keep.py` (the counting, committed with this plan).
Checks, all ok (`check_keep_out.txt`): the old ways live the saved lives move for move (two of the trip, one of the houses); in 13,000 to 14,700 steps of three practice Bobs the moments in his store were, at each of 127 to 154 looks, exactly those that the rule gives when it is worked out anew in Python; KEEP is HALF for the first 500 steps and BOTH for the first 2,750. After that the same dice point to other moments, because the store lies in another order, so already the school lives of the arms differ a little by chance. The first run of the checks said "wrong" five times; the mistakes were in two conditions of the check itself (it counted the very last moments as never seen, and expected KEEP to be HALF for 5,000 steps), not in the rule: no wrong moment was found.

## Prior work
**Nothing here is new; it is an application to a very small brain.** [How much was read stands behind each.]
- An even sample of the whole life against surprise, reward or coverage as the rule for what is stored: Isele & Cosgun 2018 ([arXiv 1802.10269](https://arxiv.org/abs/1802.10269)): surprise and reward mostly still forgot, the even sample did not. [parts]
- The same in world models: Kessler et al. 2022 ([arXiv 2211.15944](https://arxiv.org/abs/2211.15944)), five rules compared on DreamerV2, the even sample was chosen; Yang et al. 2024, WMAR ([arXiv 2401.16650](https://arxiv.org/abs/2401.16650)), a DreamerV3 with one memory for the newest moments and one with an even sample of **whole stretches** (512 steps): about nine times less forgetting in Atari, but what it knew helped less in new games. **Nearest to KEEP.** [first half of each read for me, the rest as a summary]
- Two memories, a short and a long one: Isele & Cosgun 2018; ARROW 2026 ([arXiv 2603.11395](https://arxiv.org/abs/2603.11395)); Multi-Timescale Replay 2020 ([arXiv 2004.07530](https://arxiv.org/abs/2004.07530)). [parts, summaries]
- For BOTH (surprising ones in one half, an even sample of the rest in the other) one search found nothing that does just this. That says little; I do not call it new. Keeping the most surprising ones against an even sample, in language models: SuRe 2025 ([arXiv 2511.22367](https://arxiv.org/abs/2511.22367)). [search summary]

# Results
## Look 33, the same body, another house (read 26 Dec, 03:29; `show_houses_out.txt`)
| 48 old Bobs, right first bites | home before | second house | home after | moments from home in his memory when he comes back | learned both? |
|---|---|---|---|---|---|
| TODAY (saved) | 95.4% | 82.6% | 34.5% | 23% | yes |
| HALF (saved) | 95.3% | 80.4% | **38.9%** | 22% | yes |
| **KEEP** | 96.3% | 82.0% | 29.2% | **46%** | yes |
| **BOTH** | 96.9% | 80.8% | 32.5% | 37% | no (in the second house not clearly more good food than random moves: +1.2 [-0.3, 2.9]) |

- **Neither helps here, by the rule. Both keep less of home than HALF, clearly:** KEEP -9.8 points [-14.3, -4.7], BOTH -6.4 [-11.2, -1.5].
- **He came home with twice as many moments from home in his memory, and he knew less of home.** So in this case the number of old moments he carries is not what is missing. Why it even hurts was not tested.
- KEEP is above NEW in the second house (+11.4 [6.1, 16.8]) and far below NEW at home (-16.7 [-22.3, -11.0]).
- **Guesses, mostly wrong:** home after KEEP 48% (29), BOTH 44% (33); second house KEEP 74% (82), BOTH 77% (81); clearly better at home 45% / 25% (no, no; clearly worse); learns both 45% / 60% (yes, no); helps by both rules 25% / 15% (no, no); still forgets 90% (yes, all).

## Look 34, another body, four times away and home again (read 26 Dec, 06:07; `show_trips_out.txt`, `show_trial_out.txt`)
192 old Bobs, all four trips together:

| | TODAY | NEW | HALF | **KEEP** | **BOTH** |
|---|---|---|---|---|---|
| exams after the trips, apples | 1.59 | 2.35 | 2.45 | 1.65 | 2.52 |
| at home, apples | 3.65 | 3.18 | 4.49 | 3.87 | 4.75 |
| Button World, % survived | 93.9 | 95.4 | 95.3 | 96.4 | 95.4 |
| exams after the trips, walls of 1,000 chances | 50 | 30 | 44 | 65 | 37 |
| exams after the trips, bites of 1,000 chances | 117 | 73 | 71 | 130 | 69 |

- **KEEP does not take HALF's place.** After the trips he knows clearly less than HALF (-0.80 [-1.06, -0.56]), at home he eats clearly less (-0.62 [-0.99, -0.24]), and he runs into walls and into himself clearly more often. An even sample of his whole life throws away most of his Snake days, because by then most of his life was Button World. The count before the look (19% Snake memories against 58%) had said so.
- **BOTH does not take HALF's place either.** He is about as good as HALF everywhere (after the trips +0.06 [-0.19, 0.32], at home +0.26 [-0.11, 0.62]); the rule asked for clearly more after the trips.
- **The old rule, "the least surprising goes", stays.** What helps him here is that the surprising days of the harder world stay by themselves.
- **Nothing is given:** newborn 0.20 apples for both, lying hunger 0.14 and 0.20, random moves 0.31.
- **Guesses:** exams after the trips minus HALF: KEEP -0.5 (-0.80), BOTH -0.1 (+0.06); home: KEEP -0.4 (-0.62), BOTH -0.1 (+0.26); takes HALF's place 5% / 12% (no, no); KEEP clearly worse after the trips 60% (yes).

**What both looks say together:** changing what he keeps does not clearly help him, in neither of the two journeys. Changing what he goes back over does (HERE, look 32 in `half_looks_v1.md`).
