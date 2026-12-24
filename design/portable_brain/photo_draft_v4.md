# The photo: can the sight of his old house bring it back? DRAFT v4 (step 2)

23 Dec 2026. **Nothing here is locked, built or run with a Bob.** The council has seen it (`roundtable_photo_v4_2026-12-23.md`): it needs changes before a lock, so this version stays as it was sent.
The idea is the creator's: an old photo brings old times back, so perhaps the memory was never gone and only needs something that opens it.
History: `fly_photo_draft_v1.md`, `photo_tiny_cradle_draft_v2.md`, step 2 in `photo_tiny_cradle_draft_v3.md`. Step 1 is done: `findings_two_houses.md`. It changes nothing in the big forgetting test (`study_forgetting_cure_frozen.md`).

## In one paragraph
Today's Bob came home and used the other house's rule. Yet almost a quarter of his memory was still from home. So: before he plays a room, he looks at it once. What he sees picks old days that look like it, and he relives them. Then he plays. Does he know his home again? And was it really the picture, or would any old days have done the same?

## What we know since step 1
| | |
|---|---|
| right first bites at home | 95% before the trip, 35% after it |
| his 5,000 stored moments when he comes home | 1,161 from home, 603 of them in unbroken runs of 8 or more |
| his old know-how put back by us (a hint only, too many empty rooms) | 86% right |

**One sum makes me doubt the easy version.** On the trip he relived old days in every step. His memory never held less than 23% home. So his scorer had **at least 55,000 lessons about home while he was away, and he forgot it anyway.** Draft 2 wanted 1,000 relived moments as the main amount. That is what he does in about 60 normal steps. I now think it is too little.
So the first question is not the picture. It is whether reliving can bring home back at all.

## A look into his real memory (no Bob was run)
The key of drafts 2 and 3 was only tried on a made-up memory: 87% of the picked days came from the right house. Now on the real memories of the 48 Bobs (`portable/studies/photo/memory_look.py`, `key_look.py`):

| | at home (A) | in house B |
|---|---|---|
| any days: share from the right house | 16% | 84% |
| **days picked by one look** | **68%** | **96%** |

- The picture does find home, four times better than chance. But it is a blurred photo: about one look in four at home brings up mostly the wrong house.
- Two other ways to compare views were not better at home (67% and 45%), so the simple key stays: his raw senses through fixed random wiring into 480 cells, the 24 strongest awake. It never learns, and nobody tells it what a wall is.

## Part 1: can reliving bring home back at all?
The same 48 Bobs of today's kind (4000-4047) live their lives once more, step by step the same. When they come home we cheat and pick the days for them (**TOLD**: only days from home), with 1,000, 4,000 and 16,000 relived moments.

What he lost is 108 points on the balance (explained below). Average over the Bobs, at home:

| what comes back of it | then |
|---|---|
| less than a fifth, with every amount | **stop.** Reliving cannot do it, so no picture can. We say so |
| a fifth or more | go on. The amount for part 2 is the smallest one that brings back at least half; if none does, the best one |

This is cheap, and it can kill the idea before new Bobs are born for it.

## Part 2: does the picture do it?
**48 new Bobs, seeds 4096-4143, today's Bob.** House A for 15,000 steps, house B for 15,000 steps, as in step 1.
**Two doors.** Then copies of him wake up in A, others in B. Nobody tells them which. The exam is the one of step 1: 40 rooms, learning and curiosity off while he plays.
**Before every room a fresh copy** looks at the first view of exactly this room, relives, and plays it. He does the same behind both doors, so nothing tells him that he moved.

| way | which days | what it answers |
|---|---|---|
| **NONE** | none | what is left |
| **ANY** | any | does thinking first help at all? |
| **OLDEST** | the oldest he has (home came first) | is old age enough? |
| **HALF** | half the oldest, half the newest | could he hold both houses without any picture? **New, and the hardest rival** |
| **PHOTO** | the 100 runs that look most like the room | the idea |
| **TOLD** | runs from the right house, picked by us | a cheat: the best that is possible |
| **STRANGER** | the same days as PHOTO, but in a grown-up Bob who lived only in B, for the same time | was something of home still in his head, or is it simply school? |

The same for all: 100 runs of 8 moments (or as many as he has; one Bob had only 56 from home), drawn again and again until the amount is reached; one relived moment is one lesson for the predictor with the need head and one for the scorer. The senses part does not learn from it, as always. Every run starts with an empty inner state, because the stranger cannot use another Bob's inner states.
**WRONG PHOTO costs nothing extra:** the copies that saw a room in B also play that room in A, and the other way round.

## The number: the balance
**Good first bites minus bad first bites, out of 100 rooms.** All right is +100, knowing nothing is 0, eating nothing is 0, the other house's rule is below 0.
Why not the share as in step 1: three exams of today's Bob could not be read there, because he did not eat in more than a quarter of the rooms. The balance needs no such rule. The share is shown beside it.
In step 1 the balance at home was **+84** before the trip and **-24** after it. In house B after the trip it was +56.

## The rules, set now
95% intervals, whole Bobs drawn, 10,000 draws, `default_rng(0)`. "Above" means the whole interval of the difference is above 0.

| we may say | only if |
|---|---|
| **"The photo brings something back"** | PHOTO above NONE at home |
| **"The picture matters"** | PHOTO above ANY **and** above OLDEST **and** above HALF, both doors together (the average of the balance at home and in B) |
| **"Something of home was still in his head"** | at home, with the same days: Bob ends above STRANGER **and** gains more than STRANGER (each against himself without reliving) |

- If HALF is as good as PHOTO: he does not need a picture, only a better mix of old and new days. That would be a useful answer too.
- **If home comes back and B goes away, we say it.** Then the photo turned him round once more; it did not give him two memories. Every copy is examined in both houses, and we count the rooms he gets right in both (14.6% in step 1, chance alone 25%).
- 48 Bobs show differences from about 10 to 14 points in nine of ten studies, if the Bobs spread as they did in step 1.

## What I expect, and why it may disappoint
I expect that the photo turns him round: home up, B down. In step 1 he never held both rules at once. For a Bob who looks at every new place that would still be useful, like a person who needs a moment in the old flat until the hand finds the light switch.
Also: **we choose the moment of looking.** A Bob who does it by himself at the start of every life would be step 3, with its own yes.

## My own rival idea (creator, your choice)
Reliving is a detour: he learns again what he once knew. **OLD SELF** would do without it. Every 1,000 steps he puts away a copy of his know-how (3,457 numbers), and what he sees opens the copy from the days that look like it. Nothing is ever deleted; the photo only opens it.
- **For it:** the hint of step 1 (old know-how back: 86% right). It costs no reliving, and 30 copies are much smaller than his memory of 5,000 moments.
- **Against it:** he becomes his old self again and does not know what he learned since. It grows with his age. And saved copies that are picked again are known in kind.
- **My vote:** take it in as one more way, only described. It needs no new Bobs.

## What about the new Bob?
He does not take this test. He failed twice to learn both houses (71% in B with twice the time, 75% needed; `findings_two_houses.md`), so we cannot know what he forgets.

## Before any Bob is born for it
1. The 48 old Bobs must live again exactly as saved. 2. Reliving a list of days must do the same as his normal reliving does with the same days; the copy also gets the state of his learning rule. 3. NONE must give the numbers of step 1 for the old Bobs. 4. The Bob who lives on is not touched. 5. The analysis must be right on made-up Bobs: the picture works, only the mix works, only school, nothing works.
Time, a rough sum: part 1 about half an hour, part 2 between three quarters of an hour and an hour and a half. It is measured first on throwaway Bobs (1180-1183). The analysis is committed before the data; afterwards a blind recompute.

## What changed since the sketch in draft 3
| | then | now |
|---|---|---|
| first question | the picture | can reliving do it at all (part 1) |
| main amount | 1,000 moments | chosen by part 1 with a fixed rule |
| looking | one look for all rooms | one look before every room, behind both doors |
| blind rivals | ANY, OLDEST | and HALF |
| number | share of right first bites | the balance |

## Weak points, said now
- The walls have their own clean numbers. Real places are not that clean, and even here the photo is blurred.
- The stranger's senses grew up in B only. If he does worse, a part of it may be his eyes and not his missing memories. So that sentence is the weakest of the three.
- If the loss sits in the senses part, no reliving can repair it.
- One trip, two houses, a rule that is turned round completely, today's Bob only.

## Prior work (how much was read is in brackets)
- **Relive what looks like now:** Sun, Zhou & Li 2020 (https://doi.org/10.1609/aaai.v34i04.6049) and Sprechmann et al. 2018 (arXiv 1802.10542) [read for me, whole]. **The photo as such is not new.**
- **A sign of an old place opens an old memory:** Ritter et al. 2018 (arXiv 1805.09692) [most of it read for me]: the old inner state is put back in, no weight changes.
- **The three papers named by the council:** Blundell et al. 2016 (arXiv 1606.04460) [main text read for me]: a fixed random key and the most alike memories, used directly to choose a move; no weight changes. Pritzel et al. 2017 (arXiv 1703.01988) [main text read for me]: a learned key; memories choose the move, and the network learns from random ones. Lin et al. 2018 (arXiv 1805.07603) [abstract, and the parts on the memory]: a fixed random key; the memory only teaches. None of them, as far as read, tests forgetting or coming back to an old place.
- **The same view, the opposite rule:** Kessler et al. 2022, OWL (arXiv 2106.02940) [most of it read for me]: one shared part, an own output part per task. At test time it tries them and keeps the one whose predictions fit. So it finds out by results, not by a picture. Closest to OLD SELF, together with work on libraries of old policies (arXiv 2204.07729, 2401.15098) [search summaries only].
- **Same body, two places, coming home:** Walther et al. 2021, found through PubMed (https://doi.org/10.1038/s41598-021-81157-z) [the parts that matter read by me]: the old habit came back by itself with a large memory. Our Bob has a memory of that size and it did not.
- **Not found** in three quick searches today: a first view that picks the days to relive before the first move, tested against the oldest days, a mix, a wrong picture and a stranger. Not found is not new.

## My guesses
| | chance |
|---|---|
| part 1: at least a fifth comes back | 75% |
| part 1: at least half comes back | 50% |
| PHOTO above NONE at home | 60% |
| PHOTO above ANY / above OLDEST / above HALF, both doors together | 65 / 70 / 45% |
| "the picture matters" (all three) | 40% |
| Bob above STRANGER, both ways | 50% |
| when home comes back, B gets clearly worse | 85% |

## Questions for the council, when the creator sends it
1. Is HALF the right rival, or is there an even simpler blind way? 2. Is the balance a fair number? 3. Is part 1 allowed to choose the amount, since it uses old Bobs only? 4. Should OLD SELF be in it? 5. Which close paper is missing?

Words not allowed: "solved", "cured", "never forgets", "he lives in Cradle".
