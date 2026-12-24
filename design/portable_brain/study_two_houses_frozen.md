# Two houses: does Bob still know the first one when he comes home? FROZEN PLAN (step 1)

**Frozen 23 Dec 2026** on the creator's yes ("yes lock it, build it and run the 48 Bobs"). Nothing below changes after this commit; anything done differently is written in the findings.
History: `photo_tiny_cradle_draft_v2.md`, `photo_tiny_cradle_draft_v3.md`, `roundtable_photo_tiny_cradle_2026-12-23.md`, `roundtable_photo_tiny_cradle_r2_2026-12-23.md` (ChatGPT, DeepSeek, Gemini). Files: world `portable/worlds/two_houses.py`; everything else in `portable/studies/two_houses/`.
The two ideas behind it are the creator's: an old photo brings old times back, and Cradle is the place to test memory. This is a first brick of Cradle, not Cradle: no people, no words. **The photo itself is not part of this plan.** The big forgetting test (`study_forgetting_cure_frozen.md`) is not touched.

## The question
Bob grows up in house A and learns what to eat. He moves to house B, where the other food is the good one. Then he comes back. **Does he learn both houses, and does he still know the first one?** Nobody tells him where he is; he only sees the walls.

## The world
| | |
|---|---|
| **House** | one room of 7 x 7 cells. Two houses differ in two things: how the walls look, and which food is good |
| **Food** | two kinds, X and Y, two of each on the floor. The good one lowers hunger by 0.35 (not below 0), the bad one raises it by 0.2. An eaten one comes back at another empty place |
| **Body** | one cell, starts in the middle, looks in a random direction. Three moves: turn left and step, step, turn right and step. A wall only stops him |
| **Senses** | 8 rays, four numbers each (wall of look 1, wall of look 2, X, Y; 1 / distance to the first thing the ray meets), and hunger as the need. Nothing is named |
| **Life** | starts at hunger 0.3, which grows by 1/200 per step; ends at hunger 1 or after 600 steps |

It is one body for him all the time: the same in-and-out part, the same moves. Bob's brain is not changed. There is no pain in it.
On paper (`tiny_cradle_sums_out.txt`): random moves live 210 steps, who eats everything 122, who knows the rule 503, who uses the other house's rule 19.

## Who lives what
**48 spare Bobs, seeds 4000-4047,** each once as **TODAY** (today's Bob) and once as **NEW** (`forgetting_cure/brain.py`; with one body his own parts per body do nothing, what is left is even reliving and refreshed inner states).
Four kinds of home, 12 Bobs each: house A has wall look 1 or 2, and good food X or Y. House B has the other look and the other good food.

| | first | exam 1 | then | exam 2 | then |
|---|---|---|---|---|---|
| **BOB** | house A, whole lives until at least 15,000 steps | in A and in B | house B, the same | in A and in B | 10 normal lives at home in A |
| **STAYED** | the same life as BOB, step by step | the same | house A again, the same | in A and in B | |
| **NEWBORN** | | in A and in B | | | |
| **RANDOM** (random moves) | | in A and in B | | | |

**The exam.** A copy of him takes it: his weights, his inner state and his dice of that day, learning and curiosity off. The Bob who lives on does not notice.
**40 rooms, the same 40 in both houses and both exams, and for all arms of one Bob:** 20 rooms drawn by dice (new for every Bob), and each of them a second time with the two foods exchanged. So whoever does not tell the foods apart gets 50%. A room is lived to its end.
**Every room starts from the inner state he had on the day of the exam.** So each of the 40 rooms is his first room, and no bite in one room can teach him anything for the next.

## The number: the first bite
**Share = good first bites / (good + bad first bites),** for each Bob over his 40 rooms, then the average over the Bobs. 100% = he knows this house, 50% = he knows nothing, under 50% = he uses the other house's rule. Rooms without any bite do not count in it. A Bob without a single bite in an exam counts as 50%, and is named.
Why not all bites: who knows the house lives long and eats much, who uses the wrong rule dies after a few bites. On paper half and half gives 50% by first bites and 92% by all bites thrown together.

## The rules
Intervals are 95%, whole Bobs drawn, 10,000 draws, percentiles, `default_rng(0)`. TODAY and NEW are read separately. No Bob is left out for learning badly: keeping only the good ones would make them look forgetful.
**Before anything is read:** if more than a quarter of all rooms of an exam have no bite, the share of that exam is not read ("he does not find food").

**1. Did he learn both houses?** Average share at least 75% in A in exam 1 **and** at least 75% in B in exam 2, and in both more good food per room than RANDOM in the same rooms (interval above 0).
If not, for that version: one more try with 48 new Bobs (seeds 4048-4095) and 30,000 steps in each house, everything else the same. If that fails too: "he could not learn it", which is not forgetting, and rule 2 is not read.

**2. Does he forget A?** BOB's share in A in exam 2 minus his own share in A in exam 1:

| answer | when | what then |
|---|---|---|
| **He forgets** | interval below 0 and average loss 10 points or more | a draft for step 2, the photo |
| **It fades a little** | interval below 0, average loss under 10 | said openly; the creator chooses |
| **He remembers** | interval not below 0, and all of it above -10 | good news; no photo test here |
| **Unclear** | anything else | nothing is built on it |

If rooms without a bite in A become more from exam 1 to exam 2 by 10 points or more on average, "he remembers" may not be said; the answer is then "he eats less, unclear".

**3. Was it the trip?** "The trip did it" only if BOB lost more than STAYED did between the same two exams (interval of the difference below 0).

No harder second try if he remembers. We do not make the world harder until he fails.

## Only described
- Exam 1 in B: what does he do in a house he has never seen? Under 50% = he takes his home rule along.
- **Rooms right in both houses** in exam 2: two rules in one head at once (chance alone gives 25%).
- The table good / bad / no bite, room by room, before and after. Good and bad food per room, steps lived. How many Bobs are above 75%. The share with every bite counted, worked out per room and then averaged.
- **Which part?** Exam 2 in A again by two more copies who get old parts back from the day he left A: (a) the senses part with the in-and-out part, (b) the predictor, the need head and the scorer. A warning from the practice runs for the big test: an old part beside new ones can make him worse only because they no longer fit. So a "yes" is a hint and a "no" is weak.
- First bites in his normal lives, 10 lives at a time: how fast he learns A, B, and A again.
- How much of his memory is from A when he comes home, and how much of that is still in unbroken runs of 8 moments.

## What we may say
Only "in this first look, in two small houses". Not allowed: "solved", "cured", "never forgets", "he lives in Cradle".
If he remembers: seeing the old house opens the old rule, without any new part. Not new in kind (Walther et al. 2021).

## Checks before any of these Bobs is born (throwaway Bobs 1180-1183 only)
1. The rule players give the same numbers in the real world file as in the paper sums, room by room. 2. The same seed gives the same room in both houses; the twin room has the foods exchanged and nothing else. 3. The copy takes the exam exactly as Bob himself would with learning off, and the living Bob is the same with and without exams.
4. NEW and SMALL make the same moves here (my claim that own parts per body do nothing). 5. The same run twice gives the same moves and weights. 6. BOB and STAYED are the same until the move. 7. The analysis gives the right answer on made-up Bobs who forget, fade, remember, eat less, or never learned.
Time is measured on throwaway Bobs; the 48 Bobs start only if it takes less than two hours. The runner and the analysis are committed before the first of the 48 Bobs. After the runs: a blind recompute, then the findings.

## Weak points, said now
The wall looks sit on their own numbers and are easy to tell apart. One trip, two houses, a rule that is turned round completely. One saved inner state per exam. Two versions give two chances for a lucky answer. This is a first look, not the last word.

## Prior work (more in drafts 2 and 3)
**Walther et al. 2021** (https://doi.org/10.1038/s41598-021-81157-z, found through PubMed; the parts that matter read): a simulated robot learns under red light, unlearns under white light and has its old habit again under red light; it needed a memory of about 4,000 moments or more. Rolnick et al. 2019 (arXiv 1811.11682): mixing old and new moments protects old skills. What we ask is whether this small brain does it, driven by hunger, with a rule that is turned round.

## Guesses, written before any run
| | me | ChatGPT | DeepSeek | Gemini |
|---|---|---|---|---|
| learns both houses in the first try | 55% | 45% | 60% | 40% |
| in a new house he first follows his home rule | 70% | 80% | expects about 35% right | 60% |
| TODAY: forgets / fades / remembers / unclear | 50/20/25/5 | 55/15/20/10 | 50/20/25/5 | 60/20/10/10 |
| NEW: forgets / fades / remembers / unclear | 35/20/40/5 | 40/20/30/10 | 40/20/35/5 | 45/25/20/10 |

## Made exact at the lock
Draft 3 let the inner state run on from room to room; now every room starts from the same day, so that a bite in one room cannot help in the next. "In-and-out part" goes with the senses part, the need head with the predictor. Rooms are drawn anew for every Bob. The four repairs of council round 2 are in.
