# Two houses: does Bob still know the first one when he comes home? DRAFT v3

**Seen by the council on 23 Dec (`roundtable_photo_tiny_cradle_r2_2026-12-23.md`): all three would lock it after one repair each. The repairs are listed there and go into the locked plan.**

23 Dec 2026. **Nothing here is locked, built or run with a Bob.** It changes nothing in the big forgetting test (`study_forgetting_cure_frozen.md`).
History: `fly_photo_draft_v1.md`, `photo_tiny_cradle_draft_v2.md`, `roundtable_photo_tiny_cradle_2026-12-23.md` (ChatGPT, DeepSeek, Gemini). Two ideas behind it are the creator's: an old photo brings old times back, and Cradle is the place to test memory.

**This draft is about step 1 only:** does he learn two houses, and does he forget the first one? The photo is step 2. It gets its own lock, and only if there is something to bring back.

## In one paragraph
Bob grows up in house A and learns what to eat. He moves to house B, where the other food is the good one. Then he comes back to A. He takes the same exam in the same rooms just before he leaves and just after he comes back. Nobody tells him where he is; he only sees the walls.
If he still knows house A, then one small brain in one body keeps two opposite rules, and what he sees opens the right one. If not, we have a fair place to test the photo.

## The world (as in draft 2, a first brick of Cradle; no people, no words)
| | |
|---|---|
| **House** | one room of 7 x 7 cells. Two houses differ in two things: how the walls look, and which food is good |
| **Food** | two kinds, X and Y, two of each on the floor. The good one makes him less hungry (-0.35), the bad one more hungry (+0.2). An eaten one comes back at another place |
| **Body** | one cell. Three moves: left, straight, right. A wall only stops him |
| **Senses** | 8 rays, four numbers each (wall of look 1, wall of look 2, X, Y; nearness = 1 / distance), and hunger: 33 numbers. Nothing is named |
| **Life** | starts at hunger 0.3, which grows by 1/200 per step; ends at hunger 1 or after 600 steps |

- Four kinds of home, 12 Bobs each: look 1 or 2, good food X or Y. So no wall and no food is special.
- A new file beside Snake and Button World. **Bob's brain is not changed, and no old world is changed.** There is no pain in it; a bad bite only makes him hungrier.
- **Why the bad food stays at +0.2.** Two of the council wanted it softer. On paper that breaks the world: at +0.05 the player who eats everything lives longer (595 steps) than the one who knows the rule (503), and at +0.1 about as long (491). Then there is nothing worth remembering.

## Who lives what
48 spare Bobs, seeds 4000-4047, each once as **today's Bob** and once as **NEW**. With only one body NEW's own parts per body do nothing; what is left of it is even reliving and refreshed inner states.

| | first | exam 1 | then | exam 2 | then |
|---|---|---|---|---|---|
| **Bob** | house A, whole lives until at least 15,000 steps | A and B | house B, the same | A and B | 10 normal lives at home in A |
| **STAYED** | the same life as Bob, step by step | the same | **house A again**, the same time | A and B | |
| **NEWBORN, RANDOM** | nothing; a fresh brain, and random moves | A and B | | | |

**The exam.** Learning and curiosity are off. A copy takes it, so the Bob who lives on does not notice. **40 rooms, the same 40 in both houses and in both exams.** Food and starting place are the same in A and B, so if he bites differently in the two houses, only the walls can have told him.

## The number: the first bite
**In how many of the 40 rooms is his first bite the good food?** First for each Bob, then the average over the Bobs. 100% = he knows this house, 50% = he knows nothing, under 50% = he brought the other house's rule with him.

**Draft 2 did not say how to count, and the easy way would have fooled us.** If all bites of all Bobs are thrown together, those who know the house live long and eat a lot, and those who forgot die after a few bites. On paper (`tiny_cradle_sums_v3.py`): half of the Bobs know the house, half use the wrong rule; the first bites say **50%**, all bites together say **92%**. Neither the council nor I had seen this before.
A player who knows the rule but makes a fifth of his moves at random still gets 96%, and with half of them at random 85%. So the number asks what he knows, not how well he walks.

Shown beside it, without a rule: good and bad food per life, steps lived, the very first room alone, all bites counted per room, how many Bobs are above 75%. If more than a quarter of the rooms have no bite at all, the number is not read, because then he cannot find food.

## The rules, set now
All intervals are 95%, whole Bobs are drawn, 10,000 draws, `default_rng(0)`. Today's Bob and NEW are read separately. **No Bob is left out because he learned badly:** keeping only the good ones would make them look forgetful, since a lucky first exam is followed by a normal second one.

**1. Did he learn both houses?** At least 75% in A in exam 1, and at least 75% in B in exam 2, and in both more good food per life than random moves (interval above 0).
If not: one more try with 48 new Bobs (4048-4095) and 30,000 steps in each house. If that fails too, we stop and say "he could not learn it". That is not forgetting.

**2. Does he forget A?** His exam 2 in A minus his own exam 1 in A:

| answer | when | what then |
|---|---|---|
| **He forgets** | interval below 0, average loss 10 points or more | rule 3, then a draft for step 2 |
| **It fades a little** | interval below 0, average loss under 10 | said openly; the creator chooses |
| **He remembers** | interval not below 0, and all of it above -10 | good news; no photo test here |
| **Unclear** | anything else | said openly; nothing is built on it |

**3. Was it the trip?** We say so only if he lost more than STAYED did between the same two exams (interval of the difference below 0).

**No harder second try.** Draft 2 wanted 45,000 steps in B if he does not forget. That is gone: we do not make the world harder until he fails.

**How sure can 48 Bobs make us?** On paper, 1,000 made-up studies for each case: if he loses nothing, "he remembers" comes out in 95%. If he loses 15 points, "he forgets" comes out in 95 to 100%. At exactly 10 points it is a coin toss between "forgets" and "fades a little".

## Only described
- **What does he do in a house he has never seen?** Exam 1 in B. I expect that he takes his home rule with him, so far under 50%.
- Does he learn B slower because he knows A? How fast does he come back in his 10 lives at home?
- How much of his memory is still from A when he comes home, and how much of that is still in unbroken runs of 8 moments (step 2 needs them)?

## What we may say
Only "in this first look, in two small houses". Not allowed: "solved", "cured", "never forgets", "he lives in Cradle".
**If he remembers,** then for these two houses the walls are already his photo: seeing the old house opens the old rule, without any new part. That is nice, but not new (Walther 2021). The photo as an extra part then waits for a place where he really forgets. A fair next question would be how many houses fit into his head, which needs its own draft.

## Before any of these Bobs is born
The rule players must give the same numbers in the real world file as on paper. The same seed must give the same room in both houses. NEW and SMALL must make the same moves here (that checks my claim that own parts do nothing). An exam must leave the living Bob as he was. Two throwaway Bobs show how long it takes; I do not know that yet.
Then the analysis is written and checked on made-up Bobs with known answers. After the runs comes a blind recompute.

## Step 2, the photo, only as a sketch
- **Two doors.** After the trip some copies come home to A, others wake up in B once more, and nobody tells them which. A blind way of picking memories does the same behind both doors, so it cannot be right behind both. A picture can.
- **Ways:** NONE, ANY, **OLDEST** (house A came first, so old age alone finds it without any picture), PHOTO, WRONG PHOTO, TOLD (a cheat, to compare). All in runs of 8 moments and in the same amounts (250, **1,000**, 10,000).
- **"The picture matters"** needs PHOTO above ANY and above OLDEST, both doors together.
- **"Something of A was still in his head"** needs Bob above **STRANGER**, a grown-up Bob who never was in A and relives the same days.
- Every copy is examined in both houses. If A comes back and B goes away, he was only overwritten once more.
- Then the version in which he looks by himself at the start of every life.

## What changed since draft 2
| found by | what | now |
|---|---|---|
| ChatGPT, DeepSeek | STAYED had twice as much practice in A, so a Bob who lost nothing could be called forgetful | each Bob is compared with himself |
| me | bites thrown together hide forgetting | the first bite, Bob by Bob |
| ChatGPT | the oldest days need no picture | OLDEST, and two doors |
| ChatGPT, all | BLANK is a weak check | STRANGER |
| ChatGPT, Gemini | ANY must come in runs too | all ways in runs of 8 |
| ChatGPT | 45,000 steps in B are not needed | gone |
| DeepSeek, Gemini | softer bad food | not taken, the sums speak against it |

## Weak points, said now
- Clean wall colours on their own numbers are easy to tell apart. Real places are not that clean.
- One trip, two houses, a rule that is turned round completely. Most real moves are milder.
- The exam starts with the inner state he brings along from the last house. That is part of coming home, so I leave it; the first room is shown alone.
- Today's Bob and NEW give two chances for a lucky "he forgets". This is a first look, not the last word.

## Prior work (the long list is in draft 2; how much was read is in brackets)
- **Walther et al. 2021**, found through PubMed (https://doi.org/10.1038/s41598-021-81157-z) [the parts that matter read by me]: a simulated robot learns under red light, unlearns under white light, and has its old habit again under red light. A memory of about 4,000 moments or more was needed; Bob has 5,000. **So step 1 is known in kind.** What we ask is whether *this* small brain does it, driven by hunger, with a rule that is turned round and not only switched off.
- **Rolnick et al. 2019**, *Experience Replay for Continual Learning* (arXiv 1811.11682) [from our earlier list, not read again today]: mixing old and new moments protects old skills. That is Bob's way too, and a reason to expect that he remembers.
- **For step 2:** Ritter et al. 2018 (arXiv 1805.09692) [most of it read for me]: the sign of an old maze puts an old inner state back in. Sun et al. 2020 (https://doi.org/10.1609/aaai.v34i04.6049) and Sprechmann et al. 2018 (arXiv 1802.10542) [read for me]: relive what looks like now. The photo as such is not new.

## My guesses, after the council
| | chance |
|---|---|
| he learns both houses in the first try | 55% |
| in a new house he first follows his home rule (exam 1 in B under 40%) | 70% |
| today's Bob: forgets / fades a little / remembers / unclear | 50 / 20 / 25 / 5% |
| NEW: forgets / fades a little / remembers / unclear | 35 / 20 / 40 / 5% |
