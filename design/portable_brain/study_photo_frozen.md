# The photo: can the sight of his old house bring it back? FROZEN PLAN

**Frozen 23 Dec 2026** on the creator's yes ("yes lock it, build it and run part 1"). Nothing below changes after this commit; anything done differently is written in the findings.
**The yes covers part 1, with the 48 old Bobs. Part 2, with new Bobs, needs its own yes.** It is locked here already, so that part 1 cannot shape its rules.
The idea is the creator's: an old photo brings old times back, so perhaps the memory was never gone and only needs something that opens it.
History: `photo_draft_v4.md`, `photo_draft_v5.md`, `roundtable_photo_v4_2026-12-23.md`, `roundtable_photo_v5_2026-12-23.md` (ChatGPT, DeepSeek, Gemini). Step 1: `findings_two_houses.md`. World: `portable/worlds/two_houses.py`. Everything else: `portable/studies/photo/`. The big forgetting test (`study_forgetting_cure_frozen.md`) and Bob himself are not touched.

## The question
Today's Bob came home and used the other house's rule, although almost a quarter of his memory was still from home. So: before he plays a room he looks at it once. What he sees picks old days that look like it, he relives them, then he plays. **Does he know his home again? And was it the picture, or would other old days have done the same?**

## What we know (step 1, today's Bob, seeds 4000-4047)
Right first bites at home: 95% before the trip, 35% after it; Bobs who stayed 97%. When he comes home, 1,161 of his 5,000 stored moments are from home. On the trip his scorer relived at least 55,000 moments from home, and he forgot it anyway. So it is open whether reliving can bring anything back.

## Reliving
- He relives **runs of 8 moments** that he still has without a gap (a run does not cross the move). Each way picks 100 runs; they are relived in a random order, all of them once, then all of them again in a new order, until the amount is reached: **1,000, 4,000 or 16,000 moments**. It is one copy that goes on: it is examined after 1,000, after 4,000 and after 16,000.
- One relived moment is one lesson for the predictor with the need head and one for the scorer, 16 moments at a time, exactly as in his normal reliving: **from the inner state that is stored with the moment**, with his own running averages of the learning. The senses part does not learn from it, as always.
- If a way finds fewer than 100 runs it takes all there are. In the two halves of EVEN, what is missing in one half comes from the other.

| way | which 100 runs | from home, on the old Bobs' memories |
|---|---|---|
| **NONE** | none | - |
| **ANY** | by dice | 16% |
| **OLDEST** | the oldest he has | 99%, but from fewer than 3 lives |
| **EVEN** | the same number from every part of his life. Two forms: **pieces** of 1,000 steps that take turns, or **two halves**, 50 runs each | 31% / 49% |
| **PHOTO** | the 100 that look most like the room | 64% at home, 3% in B |
| **SHUFFLED** | PHOTO's, but for another room | about 34% |
| **TOLD** | by dice from the right house: we cheat | 100% at home, 0% in B |

- **How a view is compared.** What he senses at the first moment (32 numbers and hunger) goes through a fixed random wiring: 480 cells, each on 6 of the 33 numbers, drawn once per Bob; the 24 strongest are on. Likeness of two views = how many cells they share. Nobody tells him what a wall is. A stored run is judged by its first moment.
- **Ties are drawn by dice.** Found while writing this plan: about 97 runs sit exactly on the edge of the 100, and my looks had given such ties to the oldest moment, which is always one from home. That was a gift: 69% in draft 5 is 64% without it (`tie_look.py`).
- **SHUFFLED** needs no reliving of its own. Every PHOTO copy also plays four other rooms, two in each house, never its own room, its twin or the same room in the other house. Every room is played four times this way: by two copies with a photo from A and two with a photo from B.

**Only told, no rule:**
- **WRONG PHOTO:** the PHOTO copy also plays its own room in the *other* house. This is what the same head does in the other house.
- **OLD SELF,** my own idea: every 1,000 steps he puts away a copy of his know-how (3,457 numbers). The picture opens the copy from the end of that piece of 1,000 steps in which most of the 100 picked runs begin (if equal, the later piece). No reliving. 30 copies are 103,710 numbers; his memory holds about 165,000 for what he sensed alone.
- **RANDOM:** random moves in the same rooms (saved in step 1).

## The exam
15,000 steps in house A, 15,000 in house B, as in step 1. Then **a fresh copy of him for every trial**, always from exactly the same day. Nobody tells it where it is. The exam rooms are those of step 1: 20 rooms and their twins with the foods exchanged, in both houses, 80 in all. Every room starts from the inner state and the dice of that day; learning and curiosity are off. **A room ends with his first bite,** because nothing after it counts here.
PHOTO: 80 copies, one per room. The blind ways do not look: 20 copies each, and copy k plays room k and its twin in both houses. TOLD: 20 copies per house.

**The number: the balance** = good first bites minus bad first bites, out of 100 rooms. All right is +100; knowing nothing, or eating nothing, is 0; the other house's rule is below 0. At home it was +84 before the trip and -24 after it; in B after the trip +56. Good, bad and no bite are always shown beside it.
"Average of both houses" = (balance in A + balance in B) / 2, Bob by Bob.

## Part 1: the old Bobs (seeds 4000-4047)
They live again, step by step the same, and try every way with every amount. Part 1 decides three things and proves nothing:
1. **Which amount for each way?** The one with the highest average balance of both houses, over all Bobs; if equal, the smaller one. The better form of EVEN is chosen the same way (if equal, pieces). SHUFFLED always has PHOTO's amount.
2. **Do we go on?** Only if **PHOTO itself, with the amount just chosen,** brings back a fifth of what he lost or more at home (22 points of balance above NONE), **and** makes more good first bites at home than NONE (interval above 0).
   If not, we stop. TOLD then tells why, by the same two conditions with its own amount: if TOLD works, his photo is too blurred; if TOLD fails too, reliving does not bring home back in this Bob.
   If PHOTO fails and EVEN passes these two conditions, we say so; that would be a study of its own.
3. **How many new Bobs?** For each of the four rivals (ANY, OLDEST, the better EVEN, SHUFFLED), PHOTO minus rival on the average of both houses, Bob by Bob. If the largest of the four standard deviations is 20 points or less: 48, otherwise 96.

## Part 2: the test, with new Bobs (from seed 4096), only after another yes
Every way with its own amount, and one more: **STRANGER**, a grown-up Bob of the same seed who lived only in B, for the same time. He relives the days that BOB's photo picked, the same amount. They are not his own memories; we put them in. So that he has inner states of his own for them, his senses first watch BOB's whole life, without learning.

95% intervals, whole Bobs drawn, 10,000 draws, percentiles, `default_rng(0)`. "Above" means the whole interval of the difference is above 0. No Bob is left out.

| we may say | only if |
|---|---|
| **1. "The photo brings something back"** | at home, PHOTO above NONE in the balance **and** in good first bites |
| **2. "The picture matters"** | sentence 1 holds, **and** PHOTO above ANY, OLDEST, EVEN and SHUFFLED, each on the average of both houses |
| **3. "The picture itself helps to bring home back"** | sentence 1 holds, **and** at home alone PHOTO above SHUFFLED |
| **4. "His earlier life at home helps him"** | at home, BOB with PHOTO ends above STRANGER with PHOTO **and** gains more than STRANGER (each against himself without reliving) |

- If PHOTO is not above EVEN, we may not say that he needs a picture; a better mix may do.
- **If home comes back and B goes away, we say it.** Told in two ways: who looks before every room has a fresh photo in B too (PHOTO in B against NONE in B); and what the same copy does in the other house (WRONG PHOTO). Also the rooms that are right in both houses (step 1: 14.6%, chance alone 25%).
- PHOTO against TOLD and OLD SELF is told, without a rule.

## Checks
**Before the 48 old Bobs live again (throwaway Bobs 1180-1183 only):** 1. Reliving a list gives the same weights, bit by bit, as his normal reliving when it is given the same moments. 2. Every copy starts from exactly the same day: the order of the ways changes nothing. 3. The rooms are the rooms of step 1, and every room of SHUFFLED is played as planned. 4. The picks are right, compared with a second script written apart. 5. The same run twice is the same. 6. The analysis gives the right answer on made-up Bobs: the photo works; it only stops him from eating (**the answer must be no**); only TOLD works; only EVEN works; nothing works; large and small spreads; equal amounts.
**In every one of the 48:** NONE gives the first bites of step 1, room by room. And after all ways are tried, the Bob himself lives his 10 lives at home as in step 1: every move of his whole life and his last weights must be those of step 1. So he was the same Bob, and nothing we did touched him.
The analysis is committed before the 48 live again. They start only if the throwaway Bobs say it takes less than two hours. Afterwards a blind recompute, then the findings.
Before part 2 its own script is committed, with made-up Bobs also for: only the mix works; the shuffled photo works as well; it is only school.

## Weak points, said now
- **We choose the moment of looking.** A Bob who does it by himself would be the next step, with its own yes.
- I expect that the photo turns the same head round, home up and B down, and does not give him two memories at once.
- If the loss sits in the senses part, reliving cannot repair it.
- STRANGER's senses grew up elsewhere. If he does worse, part of it may be his eyes. Sentence 4 is the weakest.
- The best of three amounts looks a little too good by luck in part 1, for every way alike. The new Bobs are not touched by it.
- The walls have their own clean numbers. One trip, two houses, a rule turned round completely, today's Bob only. The new Bob does not take this test: he could not learn both houses.

## Prior work (how much was read is in brackets)
**The photo as such is not new.** What is left for us is the test: a small Bob with a body who really forgot his home, against a good blind mix, shuffled days and a stranger. I did not find that. Not found is not new.
- **Closest: de Masson d'Autume et al. 2019** (arXiv 1906.01076) [main text read for me]: a language model looks up the 32 stored examples most like the question, learns from them on a copy, answers, and throws the copy away. 70.6% right, with random examples 58.2%. No body; the oldest or shuffled examples were not found in what was read.
- **Relive what looks like now:** Sun, Zhou & Li 2020 (https://doi.org/10.1609/aaai.v34i04.6049), Sprechmann et al. 2018 (arXiv 1802.10542) [read for me, whole].
- **A sign of an old place opens an old memory:** Ritter et al. 2018 (arXiv 1805.09692) [most of it read for me]: the old inner state is put back, no weight changes.
- **Alike memories choose the move or teach:** Blundell et al. 2016 (arXiv 1606.04460), Pritzel et al. 2017 (arXiv 1703.01988) [main texts read for me], Lin et al. 2018 (arXiv 1805.07603) [abstract and the parts on the memory]. No forgetting in them, as far as read.
- **Same view, opposite rule:** Kessler et al. 2022, OWL (arXiv 2106.02940) [most of it read for me]: an own output part per task, found by which one predicts well. Closest to OLD SELF, with libraries of old policies (arXiv 2204.07729, 2401.15098) [search summaries only].
- **An even mix of old and new:** Isele & Cosgun 2018 (arXiv 1802.10269) [parts], Rolnick et al. 2019 (arXiv 1811.11682) [abstract].
- **Same body, two places, coming home:** Walther et al. 2021, found through PubMed (https://doi.org/10.1038/s41598-021-81157-z) [the parts that matter]: the old habit came back by itself with a large memory. Our Bob has a memory of that size and it did not.

## Guesses, written before any run
| | me | ChatGPT | DeepSeek | Gemini |
|---|---|---|---|---|
| we go on after part 1 | 55% (narrower door) | 80% (old door) | 60% (old door) | 65% (old door) |
| sentence 1, the photo brings something back | 50% | 60% | 45% | 45% |
| PHOTO above ANY / OLDEST / EVEN / SHUFFLED | 65 / 75 / 40 / 60% | 75 / 85 / 45 / 65% | 60 / 70 / 35 / 55% | 60 / 70 / 35 / 50% |
| sentence 2, the picture matters | 30% | 35% | 25% | 20% |
| sentence 3, it helps to bring home back | 45% | - | - | - |
| sentence 4, his earlier life helps | 40% | 35% | 35% | 30% |
| the same copy gets clearly worse in the other house | 80% | 45% (read it differently) | 75% | 75% |
| OLD SELF better at home than PHOTO | 60% | 65% | 55% | 70% |

## Made exact at the lock
The three repairs of the council's second round (only PHOTO itself opens the door, with its own amount; sentence 3; the stored inner states). Ties by dice. One copy goes on through the three amounts. Rooms end with the first bite. The numbers of copies, the plan of SHUFFLED, WRONG PHOTO on the same copy, what happens when runs are missing.

Words not allowed: "solved", "cured", "never forgets", "he lives in Cradle".
