# The worm exam (DRAFT v1, 26 Dec 2026)

**Status:** a first draft. Nothing is locked, no new Bob is born. The numbers below come from old Bobs.
**Whose idea:** the four parts were agreed with the creator on 26 Dec ("actually that would be enough i guess for Bob to reach worm stage"). On 26 Dec, about 20:20, asked whether the exam shall come before the coin repair: "Yes cuz if we achieve at least worm level brain it could mean its our base brain so then we can change our aim towards insects level brain."

## In one paragraph
One Bob, one life, nothing changed by us in between. He has no eyes, only a nose and touch. He must (1) find food by smell, (2) learn which smell is bad, (3) still know it after he lived somewhere else, and (4) do all of it as one and the same Bob. New Bobs, rules written before.

## What a real worm does
The worm *C. elegans* has 302 neurons ([10.3389/fphys.2013.00088](https://doi.org/10.3389/fphys.2013.00088)) and no eyes. According to PubMed (abstracts read), it
- learns to leave the smell of a food that made it sick ([10.1038/nature04216](https://doi.org/10.1038/nature04216));
- after a smell came together with food, it likes that smell more, by about 0.6 on a scale from -1 to 1; one lesson lasts about 2 hours, spaced lessons up to 40 hours ([10.3791/2490](https://doi.org/10.3791/2490));
- what it learns when newly hatched stays, what it learns when grown fades ([10.1016/j.cell.2016.01.007](https://doi.org/10.1016/j.cell.2016.01.007)).
So a worm forgets too. "Never forgets" would be more than a worm.

## The world
The small room of the two houses (7 x 7, two good foods, two bad ones; bad food makes him hungrier; a wall only stops him), but **without eyes**. `portable/studies/worm_exam/worm.py`; the worlds in `portable/worlds` are not changed.
- **Nose:** left and right, stronger when nearer. **Mixed smells** (`look37.py`): six kinds of receptors on each side, and every smell wakes all of them, each smell in its own mixture, by dice, Bob by Bob. The good and the bad smell feel alike to him (0.77 where 1 is the same). He must learn small differences, as real noses do.
- **Touch:** one number, "something stopped me".
- **Home** has smells A and B, the **other place** has C and D. Which one is good is by dice. The other place never teaches him the opposite about A and B, but its smells wake the same receptors.
- To him all of this is numbers. Nobody tells him what a smell is, that he moved, or that anything is good or bad. Only his hunger changes.

## The life
6,000 steps at home, exam. 6,000 steps in the other place, exam. The exam: 20 rooms, each once more with the two foods exchanged (40 in all), learning off, his head empty at the start of every room, until his first bite. Score: 100 = always the good food, 0 = guessing.

## What old Bobs did (24 of them, today's main Bob, looks 36 and 37)
| | every smell has its own number (easy) | mixed smells |
|---|---|---|
| newborn | -7 [-17, 2] | -1 [-8, 6] |
| home, after 6,000 steps | 80 [74, 85] | 51 [42, 60] |
| home, after 6,000 steps elsewhere | 61 [51, 70] | 31 [20, 41] |
| share kept | 77% [64, 90] | 60% [41, 80] |
| his twin who never left | 83 | 56 |
| a Bob who never lived at home | -5 | -1 |
| good bites of 1,000 steps: his nose / a nose that smells food that is not there / random moves | 64 / 17 / 24 | 52 / 19 / 24 |
| **Bobs who do it all alone** (rule 4) | **14 of 24** | **7 of 24** |
My guesses were too low for the easy one (45 and 22) and about right for the mixed one before he left (45), too low after (15).

**So the easy exam he would nearly pass today, the mixed one not.** I am for the mixed one: in the easy one "this number is bad" is all he has to learn, and a real nose never has it so easy.

## The rules (all four; new Bobs; "clearly" = the whole 95% interval, whole Bobs drawn 10,000 times)
1. **He finds food by smell.** Good bites in his last 2,000 steps at home: clearly more than random moves, and clearly more than with the ghost nose.
2. **He learned which smell is bad.** Before he leaves he scores **at least 60 on average**. Why 60: a worm's liking of a smell changes by about 0.6 of its scale when it learns. The two scales are not the same thing, but it is a bar that comes from the worm and not from Bob.
3. **He still knows it.** After as long elsewhere as he lived at home, he keeps clearly more than half, and scores clearly more than a Bob who never lived at home.
4. **One Bob, one life.** At least **two of three Bobs** do everything alone: 27 or more of 40 rooms right before he leaves (by luck: 2 of 100) and again after he lived elsewhere, and more good food in his home life than random moves in the same rooms.

**Told, whatever it says:** the twin who never left; how he lives at home again (hunger, bad bites); how many bad bites he takes in his life. With mixed smells the old Bobs still took 16 bad bites in 1,000 steps (random moves 25): he finds food much better than he keeps away from bad food.

| arm | what for |
|---|---|
| worm | the one who takes the exam |
| his twin who never leaves | what is forgetting, what is only chance |
| a Bob who never lived at home | does knowing home really come from home? |
| ghost nose | does he use his nose, or only run around? |
| random moves | is it more than luck? |
| newborn; a Bob whose hunger lies | is something given to him? If one of them scores clearly above 0, the exam is void |

**How many:** 96 new Bobs (from 5056 on). On this PC about half an hour.
**By the numbers above he would fail today** (rule 2: 51 instead of 60; rule 3: he keeps 60%, but with 24 Bobs the interval goes down to 41; rule 4: 7 of 24 instead of 16). That is on purpose. First we make him better on old Bobs, then we lock the exam, then new Bobs take it once. If they fail, the exam stays as it is and only Bob may change; the next try gets new Bobs again, and every try is counted and told.

## What may be said if he passes
"**He can do what a worm does in these four things.**" Not "he is a worm": a real worm moves a real body, feels heat and touch along its whole skin, lays eggs, and does all that with wires it is mostly born with. Not "worm-level AI" without the four things beside it.

## The creator's idea: the first million
"If you know people say its hard to find first million dollar then it will be easier to find another million. I think same thing may happen with us."
Others believe something close (Zador et al. 2023, below), nobody has shown it. The worm exam alone cannot show it. **The test of this idea is the next step:** the Bob who lived as a worm gets an insect's life, beside a newborn of the same brain. If he learns it clearly faster, his worm life was a base. If not, every step starts from zero. That goes into the plan of the insect step.

## Is something given to him?
From us: hunger and curiosity, the wiring, how he goes back over old moments (half evenly, half by surprise), the body with its nose, left and right. From himself: what every smell means, that following a smell leads to food, every move. No reward for food, no hint, no word.

## What it cannot say
- One tiny room, four smells, no wind. A real smell comes in gusts.
- The other place teaches him nothing that contradicts home. A place where the good smell is bad is harder (the two houses), and he forgets more there.
- Both exams at home ask for the first bite only.

## Prior work
- **The ladder of animals is known:** Zador et al. 2023, *Catalyzing next-generation AI through NeuroAI* ([arXiv 2210.08340](https://arxiv.org/abs/2210.08340)): a test for each animal, harder and harder, with worms, flies, fish, rodents and primates, and the belief that after one species the others may be easier. [the passages on species read]
- **Worms copied cell by cell:** OpenWorm; BAAIWorm / MetaWorm (2024), brain, body and surroundings, goes to food smells. The other road: they copy the real wiring. [search summary; whether it learns in its life was not checked]
- **Learning what is food and what is poison from a body need:** Yoshida 2018, *Homeostatic Agent for General Environment*. [search summary] So parts 1 and 2 are not new.
- **Forgetting, going back over old moments:** see `study_who_lives_best_frozen.md`.
- The searches of 26 Dec found nobody who asks all four of one agent in one life. "Not found" is not "new". `PRIOR_WORK.md`, section 11.

## Open
1. Easy or mixed smells? (I say mixed.)
2. Is 60 a fair bar, and are two of three Bobs enough?
3. Should the other place be harder?
