# The worm exam (DRAFT v2, 26 Dec 2026)

**Status:** a draft. Nothing is locked, no new Bob is born. All numbers come from old Bobs.
**Whose idea:** the four parts were agreed with the creator on 26 Dec. The creator said yes to the exam before the coin repair, to asking the council, and (about 21:10) to these changes and to making the secret worlds.

## In one paragraph
One Bob, one life, nothing changed by us in between. He has no eyes, only a nose and touch. He must (1) find food by smell, (2) learn which smell is bad, (3) still know it after he lived somewhere else, and (4) do all of it as one and the same Bob. New Bobs, each in a world of his own, rules written before. And then three worlds that nobody on the building side has seen.

## What is new since draft 1 (after the council, `roundtable_worm_exam_v1_2026-12-26.md`)
1. Mixed smells are the exam. Easy ones are told beside it.
2. He keeps at least 75% (was: half), against his twin who never left.
3. He must learn the second place too.
4. Alone: 30 of 40 rooms (was 27).
5. Every Bob has a world of his own.
6. Three secret worlds by the creator.
Not taken: "the good smell turns bad" as part of passing. It is run and told; the creator agreed on four parts.
Changed again since the round table: there I wrote that Bob is repaired in one room only. Now he is repaired in **many** worlds (old Bobs), because repairing him in one room is exactly how one makes a Bob for one room. The secret worlds are the test of that.

## What a real worm does
The worm *C. elegans* has 302 neurons ([10.3389/fphys.2013.00088](https://doi.org/10.3389/fphys.2013.00088)) and no eyes. According to PubMed (abstracts read), it
- learns to leave the smell of a food that made it sick ([10.1038/nature04216](https://doi.org/10.1038/nature04216));
- after a smell came together with food, it likes that smell more, by about 0.6 on a scale from -1 to 1; one lesson lasts about 2 hours, spaced lessons up to 40 hours ([10.3791/2490](https://doi.org/10.3791/2490));
- what it learns when newly hatched stays, what it learns when grown fades ([10.1016/j.cell.2016.01.007](https://doi.org/10.1016/j.cell.2016.01.007)).
So a worm forgets too. "Never forgets" would be more than a worm.

## The world
A room without eyes: `portable/studies/worm_exam/dial.py` (the worlds in `portable/worlds` are not changed). Good food, and bad food that makes him hungrier. A wall only stops him.
- **Nose:** left and right, six kinds of receptors on each side. Every smell wakes all six in its own mixture, by dice, Bob by Bob. The good and the bad smell feel alike (0.77 where 1 is the same).
- **Touch:** one number, "something stopped me". And his hunger.
- **Home** has smells A and B, the **other place** C and D. Which is good is by dice.

| | practice and exam worlds, by dice | what may stand on a secret card |
|---|---|---|
| room | 6 to 9 | 5 to 11 |
| good foods, bad foods | 2 or 3 each | 1 to 4 each |
| smells carry | short, normal, far | short, normal, far |
| steps away from home | 3,000 to 9,000 | 3,000 to 12,000 |

Every world on the card can be lived in by nose: a small walker written by us, who knows the smells, finds more than twice as much good food as random moves in all 36 worlds tried (sizes 5, 7, 11). He is simple and still starves often in the mean ones.
To Bob all of this is numbers. Nobody tells him what a smell is, that he moved, or that anything is good or bad.

## The life
6,000 steps at home, exam. Then away, exam in both places. An exam: 20 rooms, each once more with every food exchanged for one of the other kind (40 in all; so guessing is 0 even when there is more good food than bad), learning off, his head empty at the start of every room, until his first bite. 100 = always the good food, 0 = guessing. Finding nothing counts as not right.

## What old Bobs did (24, today's main Bob, mixed smells)
| | one room for all (look 37) | a world of his own (look 38) | the bar |
|---|---|---|---|
| home, before he leaves | 51 [42, 60] | 47 [37, 57] | 60 |
| home, after living elsewhere | 31 [20, 41] | 28 [19, 38] | |
| kept, against his twin who never left | 55% [39, 69] | 55% [40, 70] | 75% |
| the other place | 39 [27, 50] | 31 [23, 38] | 45 |
| good bites of 1,000 steps, nose / random moves | 52 / 24 | 60 / 29 | clearly more |
| alone: 30 of 40 rooms before and after | 5 of 24 | 3 of 24 | 2 of 3 Bobs |
Look 38, guessed before the first life: 45, 24, 50%, 38, and 4 Bobs. So he is about as good in many different worlds as in one room: what he can do was not made for that room. **But he would fail rules 2 to 5 today.**

**Seen only afterwards, so a hint and no result (`by_smell.py`):** where smells carry short he scores 67 at home (10 Bobs), normal 48 (6), far 22 (8). The size of the room makes no clear difference. The reason was found right after (look 39, `mixed_smells_looks_v1.md`): far smells give flat numbers, always high and hardly moving; the smells can still be told apart. His twin, who had more time there, does it a little better (34), so time alone does not seem to help much.

## The rules (all of them; new Bobs; "clearly" = the whole 95% interval, whole Bobs drawn 10,000 times)
1. **He finds food by smell:** at home clearly more good bites than random moves and than a nose that smells food that is not there.
2. **He learned which smell is bad:** at least 60 on average before he leaves.
3. **He still knows it:** after living elsewhere at least 75% of what his twin knows who never left; and clearly more than a Bob who never lived at home.
4. **He also learned the other place:** at least 45 on average there (75% of 60; many have less time there than at home).
5. **One Bob, one life:** at least two of three Bobs, each alone: 30 of 40 rooms right at home before he leaves (by luck: 1 of 1,000) and again after, and more good food than random moves in the same world.
6. **The secret worlds:** in each of the three he is clearly better than guessing at home, before and after living elsewhere.

**60, 75%, 45 and two of three are bars that we chose.** 60 was chosen with the worm in mind (its liking of a smell changes by about 0.6 of its scale), but that is another scale; no real worm sat this exam.

**Told, whatever it says:** the easy smells; how many bad bites he takes; how he lives at home again; every Bob one by one; the good smell turned bad; the surprise worlds.

| arm | what for |
|---|---|
| worm | takes the exam |
| his twin who never leaves | what is forgetting, what is only chance |
| a Bob who never lived at home | does knowing home come from home? |
| ghost nose | does he use his nose? |
| random moves | is it more than luck? |
| newborn; a Bob whose hunger lies | is something given to him? If one of them scores clearly above 0, the exam is void |

**How many:** 96 new Bobs (from 5056 on) in worlds by dice, and 24 new Bobs in each secret world. About 40 minutes on this PC.

## The secret worlds
The creator writes three cards on paper, takes a photo, and tells nobody. The order is fixed:
1. Claude repairs Bob on old Bobs in the practice worlds, as long as it takes.
2. The exam is locked. Bob is frozen, with a mark in the project's history.
3. Only then the creator shows the cards. They are typed in as they are; no knob may be turned any more.
4. All new Bobs live. One time.
If he fails: the exam stays, only Bob may change, the next try gets new Bobs **and new cards**. Every try is counted and told.
A surprise in the creator's own words may stand on a card. It is run and told but does not count, because it may be impossible.

## What may be said if he passes
"**He can do what a worm does in these four things.**" Not "he is a worm": a real worm moves a real body, feels heat and touch along its whole skin, lays eggs, and does all that with wires it is mostly born with. Not "worm-level AI" without the four things beside it.

## The creator's idea: the first million
"If you know people say its hard to find first million dollar then it will be easier to find another million. I think same thing may happen with us."
Others believe something close (Zador et al. 2023, below), nobody has shown it. The worm exam alone cannot show it. **The test of this idea is the next step:** the Bob who lived as a worm gets an insect's life, beside a newborn of the same brain and a newborn with the brain from before the worm work (ChatGPT's addition: only so can one tell his life from our building). If he learns it clearly faster, his worm life was a base. If not, every step starts from zero. That goes into the plan of the insect step.

## Is something given to him?
From us: hunger and curiosity, the wiring, how he goes back over old moments (half evenly, half by surprise), the body with its nose, left and right. From himself: what every smell means, that following a smell leads to food, every move. No reward for food, no hint, no word.

## What it cannot say
- Small rooms, four smells, no wind. A real smell comes in gusts.
- The other place teaches him nothing that contradicts home.
- The secret cards still speak our language (size, foods, smell, time). A world of a truly different kind is not in them; only a surprise can be.
- The walker, the knobs and the bars are ours.

## Prior work
- **The ladder of animals is known:** Zador et al. 2023, *Catalyzing next-generation AI through NeuroAI* ([arXiv 2210.08340](https://arxiv.org/abs/2210.08340)): a test for each animal, harder and harder, with worms, flies, fish, rodents and primates, and the belief that after one species the others may be easier. [the passages on species read]
- **Worms copied cell by cell:** OpenWorm; BAAIWorm / MetaWorm (2024), brain, body and surroundings, goes to food smells. The other road: they copy the real wiring. [search summary; whether it learns in its life was not checked]
- **Learning what is food and what is poison from a body need:** Yoshida 2018, *Homeostatic Agent for General Environment*. [search summary] So parts 1 and 2 are not new.
- **Forgetting, going back over old moments:** see `study_who_lives_best_frozen.md`.
- The searches of 26 Dec found nobody who asks all four of one agent in one life. "Not found" is not "new". `PRIOR_WORK.md`, section 11.

## Open
1. 45 for the other place: fair?
2. What makes him better at mixed smells (rule 2)? That comes before the forgetting: his twin who never left scores only 50.
