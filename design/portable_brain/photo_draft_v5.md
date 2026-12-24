# The photo: can the sight of his old house bring it back? DRAFT v5 (step 2)

23 Dec 2026. **Locked the same evening as `study_photo_frozen.md`; that file counts, not this one.** **As written here, nothing was locked, built or run with a Bob. The council has seen draft 4 and this one (`roundtable_photo_v5_2026-12-23.md`): lock it after three repairs, which are written there.**
The idea is the creator's: an old photo brings old times back, so perhaps the memory was never gone and only needs something that opens it.
Step 1: `findings_two_houses.md`. This plan changes nothing in the big forgetting test (`study_forgetting_cure_frozen.md`).

## In one paragraph
Today's Bob came home and used the other house's rule, although almost a quarter of his memory was still from home. So: before he plays a room he looks at it once. What he sees picks old days that look like it, he relives them, then he plays. Does he know his home again? And was it the picture, or would other old days have done the same?

## What is new since draft 4
| | draft 4 | now |
|---|---|---|
| "home comes back" | the balance goes up | the balance goes up **and** he makes more good first bites. Before, he could pass by not eating at all: that alone gives back 22% |
| how much he relives | one amount for all, picked with the cheat | the old Bobs try every way with three amounts; **each way takes its own best amount** into the test |
| rivals of the photo | ANY, OLDEST, HALF | ANY, OLDEST, **EVEN** (a better mix) and **SHUFFLED** (the same days, the wrong rooms) |
| STRANGER | "something of home was still in his head" | "his earlier life at home helps him" |
| random moves | forgotten by me | in, as in every study |
| new Bobs | 48 | 48, or 96 if the Bobs differ a lot (rule below) |

## What we know
- Right first bites at home: 95% before the trip, 35% after it. Bobs who stayed: 97%.
- When he comes home, 1,161 of his 5,000 stored moments are from home.
- On the trip his scorer relived at least 55,000 moments from home, and he forgot it anyway. So it is open whether reliving can bring anything back.
- One look at home picks days from the right house 68% of the time (any days: 16%), in house B 96% (any: 84%). A blurred photo, but it finds home.

## The ways
He relives runs of 8 moments. Each way picks 100 runs, and they are drawn again and again until the amount is reached: **1,000, 4,000 or 16,000 moments**. One relived moment is one lesson for the predictor with the need head and one for the scorer. The senses part does not learn from it, as always.

| way | which days | from home, on the old Bobs' memories |
|---|---|---|
| **NONE** | none | - |
| **ANY** | by dice | 16% |
| **OLDEST** | the oldest he has | 99%, but from fewer than 3 lives |
| **EVEN** | the same number from every part of his life | in pieces of 1,000 steps 31%, in two halves 49% |
| **PHOTO** | the 100 that look most like the room | 69% at home, 4% in B |
| **SHUFFLED** | PHOTO's picks, but for another room, in either house | 36% |
| **TOLD** | by dice from the right house: we cheat | 100% at home, 0% in B |

- **EVEN is the strongest blind mix I could find.** In two halves it is the old HALF, but with 658 different moments in place of 123. The old Bobs try both forms; the better one goes into the test.
- **SHUFFLED** needs no reliving of its own: the copy that relived the days for one room plays four other rooms, drawn by dice from both houses. So the days and the amount are the same, and only the link between the picture and the room is gone.
- **WRONG PHOTO**, only told: the same room in the other house.
- **OLD SELF**, only told, my own idea: every 1,000 steps he puts away a copy of his know-how (3,457 numbers), and the picture opens the copy from the time most of the picked days come from. No reliving. 30 copies are 103,710 numbers; his memory holds about 165,000 for what he sensed alone. (Draft 4 said "much smaller". It is only smaller.)
- **RANDOM**: random moves in the same rooms.

**How it goes.** 15,000 steps in house A, 15,000 in house B, as in step 1. Then copies of him wake up in A, others in B, and nobody tells them which. For PHOTO a fresh copy looks at the first view of one room, relives, and plays it. The blind ways do not look, so one copy may play several rooms. While he plays, learning and curiosity are off. The exam is the one of step 1: 40 rooms, what counts is the first bite.

## The number: the balance
**Good first bites minus bad first bites, out of 100 rooms.** All right is +100; knowing nothing, or eating nothing, is 0; the other house's rule is below 0. At home it was +84 before the trip and -24 after it; in B after the trip +56.
Good, bad and no bite are always shown beside it, because the balance alone can fool us.

## Part 1: the old Bobs (4000-4047)
They live again, step by step the same, and try every way with every amount. The numbers in the table above come from `mix_look.py` and `memory_look.py` (no Bob run). Part 1 decides three things and proves nothing:
1. **Do we go on?** Only if TOLD or PHOTO brings something back at home, with at least one amount: a fifth of what he lost or more (22 points), **and** more good first bites than NONE (interval above 0). If not, we stop and say: in this Bob, reliving does not bring home back.
2. **Which amount for each way?** The one with the highest average balance of both houses; if equal, the smaller one. The same for the two forms of EVEN.
3. **How many new Bobs?** For each rival we take PHOTO minus rival, Bob by Bob. If the largest of the four spreads (standard deviation) is 20 points or less: 48, otherwise 96. (On paper, if the photo leads all four rivals by 10 points: at a spread of 20, 48 Bobs show it in 81% of the studies; at a spread of 30 only in 33%, and 96 Bobs in 75%.)

## Part 2: the test, with new Bobs (from seed 4096)
Every way with its own amount (SHUFFLED has PHOTO's, they are the same copies), and one more:
**STRANGER**: a grown-up Bob who lived only in B for the same time. He relives PHOTO's days, the same amount. They are not his own memories; we put them in.

95% intervals, whole Bobs drawn, 10,000 draws, `default_rng(0)`. "Above" means the whole interval of the difference is above 0.

| we may say | only if |
|---|---|
| **1. "The photo brings something back"** | at home, PHOTO above NONE in the balance **and** in good first bites |
| **2. "The picture matters"** | sentence 1 holds, **and** PHOTO above ANY, OLDEST, EVEN and SHUFFLED, each on the average of both houses |
| **3. "His earlier life at home helps him"** | at home, Bob with PHOTO ends above STRANGER **and** gains more than STRANGER (each against himself without reliving) |

- If EVEN is as good as PHOTO, he does not need a picture, only a better mix. That is a useful answer too.
- **If home comes back and B goes away, we say it.** Every copy is examined in both houses, and we count the rooms he gets right in both. In step 1 that was 14.6%, chance alone 25%.
- PHOTO against TOLD and OLD SELF is told, without a rule.

## Weak points, said now
- **We choose the moment of looking.** A Bob who does it by himself would be the next step, with its own yes.
- I expect that the photo turns him round, home up and B down, and does not give him two memories at once.
- If the loss sits in the senses part, reliving cannot repair it.
- STRANGER's senses grew up elsewhere. If he does worse, part of it may be his eyes. Sentence 3 is the weakest.
- The walls have their own clean numbers. One trip, two houses, a rule turned round completely, today's Bob only. The new Bob does not take this test: he could not learn both houses.

## Before any new Bob is born
1. The 48 old Bobs live again exactly as saved. 2. Reliving a list does the same as his normal reliving with the same days. 3. NONE gives the numbers of step 1. 4. The Bob who lives on is not touched. 5. The analysis is right on made-up Bobs: the picture works; only the mix works; the shuffled photo works as well; it is only school; **he only stops eating (the answer must be no)**; nothing works.
The analysis is committed before the data; afterwards a blind recompute.
**Time, a rough sum:** part 1 about an hour, part 2 one to three hours. It is more than draft 4 said, because every way is tried with every amount. It is measured first on throwaway Bobs (1180-1183).

## Prior work (how much was read is in brackets)
**The photo as such is not new.** What is left for us is the test: a small Bob with a body who really forgot his home, against a good blind mix, shuffled days and a stranger. I did not find that. Not found is not new.
- **Closest: de Masson d'Autume et al. 2019** (arXiv 1906.01076) [main text read for me]: a language model looks up the 32 stored examples most like the question, learns from them on a copy, answers, and throws the copy away. 70.6% right, with random examples 58.2%. No body; the oldest or shuffled examples were not found in what was read.
- **Relive what looks like now:** Sun, Zhou & Li 2020 (https://doi.org/10.1609/aaai.v34i04.6049), Sprechmann et al. 2018 (arXiv 1802.10542) [read for me, whole].
- **A sign of an old place opens an old memory:** Ritter et al. 2018 (arXiv 1805.09692) [most of it read for me]: the old inner state is put back, no weight changes.
- **Alike memories choose the move or teach:** Blundell et al. 2016 (arXiv 1606.04460), Pritzel et al. 2017 (arXiv 1703.01988) [main texts read for me], Lin et al. 2018 (arXiv 1805.07603) [abstract and the parts on the memory]. No forgetting in them, as far as read.
- **Same view, opposite rule:** Kessler et al. 2022, OWL (arXiv 2106.02940) [most of it read for me]: an own output part per task, found by which one predicts well. Closest to OLD SELF, with libraries of old policies (arXiv 2204.07729, 2401.15098) [search summaries only].
- **An even mix of old and new:** Isele & Cosgun 2018 (arXiv 1802.10269) [parts], Rolnick et al. 2019 (arXiv 1811.11682) [abstract].
- **Same body, two places, coming home:** Walther et al. 2021, found through PubMed (https://doi.org/10.1038/s41598-021-81157-z) [the parts that matter]: the old habit came back by itself with a large memory. Our Bob has a memory of that size and it did not.

## My guesses, lower than in draft 4
| | chance |
|---|---|
| part 1: we go on | 75% |
| sentence 1, the photo brings something back | 55% |
| PHOTO above ANY / OLDEST / EVEN / SHUFFLED, both houses together | 65 / 75 / 40 / 60% |
| sentence 2, the picture matters | 30% |
| sentence 3, his earlier life helps | 40% |
| when home comes back, B gets clearly worse | 80% |
| OLD SELF does better at home than PHOTO | 60% |

## Questions for the council, if the creator sends it
1. What is still wrong? 2. Can part 1 still favour the photo in a way I do not see? 3. Lock it, lock it after one change (which?), or not? 4. Your guesses for mine.

Words not allowed: "solved", "cured", "never forgets", "he lives in Cradle".
