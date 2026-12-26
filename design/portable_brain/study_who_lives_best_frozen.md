# Who lives best when he goes away and comes home? FROZEN PLAN

**Frozen 26 Dec 2026, 06:16.** Nothing below changes after this commit; anything done differently is written in the findings.
**Whose yes this is, said openly.** The creator, 26 Dec, about 03:00: "ok so we should try on new Bob and then put all best Bobs in one brain and try it together." And about 04:10, before going to sleep: "so keep working without me run new worlds with Bob i am leaving it to you bro". I read this as the yes to run this test on new Bobs, with the open decisions left to me. If I read it wrongly, the run can be stopped; what is done stays.
**What I decided for them:** the candidate (by the rules written before the looks), 720 new Bobs, walls right after a trip do not stop him but are always told. **The council did not read this plan:** a draft goes to it only on the creator's own yes, and that was not given.
How we got here: `half_draft_v1.md`; looks 30 to 34 in `half_looks_v1.md` and `keep_look_v1.md`. The seven rules are those of the draft, only the candidate is now HERE; the guesses were made new for him. New are "Why this candidate" and "Made exact at the lock".
Files, all in `portable/studies/half/`: engine `core.cpp`, the life `looks.py` and `here.py`, runner `run_half.py`, analysis `analyse_half.py`, check `check_test.py` and what it said, `check_test_out.txt`. Bob himself (`portable/core`) is not changed.

## In one paragraph
The big test showed that NEW forgets less than today's Bob, but learns more slowly. HERE divides his going back over old days: one half evenly over everything, the other half by surprise, but surprise only counts for the body he is in now. On old Bobs he learns fast, knows more than today's Bob when he comes home, and lives better at home than both. Old Bobs were used many times, so this can be luck. This test asks 720 new Bobs: does HERE really live better, also when danger counts?

## What the creator decided
Asked what Bob should be best at (26 Dec): "living well, because he has to survive in different worlds and have to react threats." So the first question is no longer how much he keeps. It is **how well he lives after coming home**, with walls and bites counted.

## What the old Bobs said (192 of them, four trips; `check_test_out.txt`)
| forty lives at home | TODAY | NEW | HERE |
|---|---|---|---|
| steps a life | 127 | 118 | **171** |
| apples a life | 3.65 | 3.18 | **5.44** |
| walls hit, of 1,000 chances | 38 | 40 | **24** |
| bites, of 1,000 chances | 77 | 91 | **48** |

| the exam right after a trip | TODAY | NEW | HERE |
|---|---|---|---|
| steps a life | 108 | **137** | 125 |
| apples a life | 1.59 | 2.35 | **2.68** |
| walls hit, of 1,000 chances | 50 | 30 | 29 |
| bites, of 1,000 chances | 117 | **73** | 85 |

**The weak place, said openly:** right after a trip HERE eats more than NEW, but he lives a little shorter (-12 steps [-19, -4]) and bites himself more often (+12 of 1,000 chances [1, 24]). At home he is ahead of both from the first ten lives on.

## The test
School (40 lives of Snake), the exam, then four rounds: Button World (whole lives, at least 15,000 steps), the exam, ten lives of Snake at home. In the exam he does not learn, and it always starts from the day he left school.

| arm | Bobs | what for |
|---|---|---|
| HERE | 720 new | the candidate |
| NEW | the same 720 | the winner of the big test |
| TODAY | the same 720 | Bob as he is |
| random moves | the same 720 | is it more than luck? |
| HERE, newborn (no school) | 48 of them | does he bring something along that we gave him? He should do about as well as random moves |
| HERE, lying hunger | 48 of them | his hunger tells him nonsense. If he still learns to eat well, something else is helping him |

The same boards and the same dice for the same Bob in every arm. New Bobs: seeds 4336 to 5055; none of them was ever born before.

## The rules (all of them, written before any new Bob is born)
Whole Bobs are drawn again 10,000 times; "clearly" means the whole 95% interval.
1. **He lives longer at home:** steps a life clearly more than TODAY and clearly more than NEW.
2. **He eats more at home:** apples a life clearly more than TODAY and clearly more than NEW.
3. **He reacts to danger at home:** walls and bites, each per 1,000 chances, on average not above TODAY's and not above NEW's, and not worse by 14 or more anywhere in the interval.
4. **He reacts to danger right after a trip:** the same against TODAY.
5. **He comes back well:** in the exams after the trips he eats clearly more than TODAY, and not clearly less than NEW (lower end above -0.5 apples).
6. **He learns faster than NEW:** school lives 31 to 40, apples, clearly more.
7. **He can live in the other world:** Button World survival, lower end above -5 points against TODAY and against NEW.

**Told, whatever it says:** steps, walls and bites right after a trip against NEW. Where HERE is clearly worse, the findings and every telling of the result must say it. It does not stop him, because the lives after it are longer.

**Who becomes Bob:** HERE, if he passes all seven. If not, Bob stays as he is, and the rule he failed is the next problem. In both cases nothing goes into `portable/core` without the creator's yes.

## Why this candidate
The rules for this were committed before the looks were run.
- **HERE takes HALF's place** (look 32, 240 old Bobs, first trip): after the trip +0.69 apples over HALF [0.29, 1.10], at home +0.95 [0.56, 1.35], Button World -0.4 points [-2.0, 1.3]. All three conditions hold. In the later trips he is no better than HALF right after a trip (+0.06 [-0.16, 0.27]) but clearly better at home (+0.97 [0.62, 1.32]).
- **KEEP and BOTH do not** (look 34, 192 old Bobs, four trips; another choice of which old moments stay in his memory): exams after the trips minus HALF -0.80 [-1.06, -0.56] and +0.06 [-0.19, 0.32]; the rule asked for clearly more.
- **HALF is not an arm of this test.** It asks who lives best, HERE or the two Bobs we have. What exactly makes HERE good (that surprise stays here) rests on old Bobs until it is asked by itself.

## Made exact at the lock
- **A life:** 40 lives of Snake (10 x 10, two apples, at most 600 steps), learning on. The exam. Then four times: Button World in whole lives until at least 15,000 steps are lived there, the exam, ten lives of Snake with learning on.
- **The exam:** 22 boards, always the same for one Bob, learning off. He starts it with the inner state and the dice of the day he left school. The first two boards do not count. After it he goes on as if it had not been.
- **Steps, apples a life:** all steps (apples) of all Bobs divided by all lives. "At home" is the forty lives after the four trips together, "right after a trip" the four exams together, "school" lives 31 to 40.
- **A chance to hit a wall:** a step in which at least one of his three moves would hit a wall and at least one would harm nothing. Walls = how often he then took the wall, per 1,000 such steps. The same for bites. (Moving where his own tail is just leaving harms nothing.)
- **Button World:** the share of lives that he survived.
- **The interval:** whole Bobs are drawn 10,000 times (`default_rng(0)`), the same Bobs in every arm, every share worked out anew in each draw; the middle 95%.
- **The danger margin:** 14 of 1,000 chances, as in the forgetting test; "on average not above" means the plain difference is 0 or less.
- **Newborn and lying hunger:** the exam boards of the first 48 new Bobs. The newborn plays them on the day of his birth. The other one goes to a school in which an apple feels good or bad by dice and a crash feels like nothing. **If one of them eats clearly more than random moves and clearly more than the other, something is given to him, and the test is void.**
- **Is the record true?** Every saved move is played again by other code; hunger, end and apples must agree. 24 Bobs drawn by lot (`default_rng(3)`) live a second time in all arms; every move and the last weights must be the same. One difference, and there is no analysis until it is explained.
- **No look before the end.** The runner prints only how many lives are done. The analysis refuses to start before all lives are there.
- **Afterwards** somebody who has not seen the numbers counts the seven rules again from the raw files before the findings are final.

## How many Bobs, how long
The number was set for HALF, before HERE was known: if his lead over today's Bob were only half as big with new Bobs, 720 would see it in 77% (steps) and 93% (apples) of tests. HERE's lead on the old Bobs is about twice HALF's, and in 400 pretend tests drawn from the 192 old Bobs he passed all seven rules every time. That says only that 720 are enough, not that he will pass: old results usually shrink with new Bobs, and he was the best of several.
**Time:** the look needed 193 minutes for 576 lives of coming and going with 6 workers. 720 Bobs with three learning arms are 2,160, so **about 12 hours on this PC** (a night and a morning). The rented machine is not needed.

## Guesses (written before the test)
| | chance |
|---|---|
| 1 lives longer at home than both | 92% |
| 2 eats more at home than both | 94% |
| 3 danger at home | 90% |
| 4 danger right after a trip, against TODAY | 87% |
| 5 comes back well | 92% |
| 6 learns faster than NEW | 97% |
| 7 Button World | 96% |
| all seven | 74% |
| right after a trip clearly more walls than NEW | 12% |
| right after a trip clearly more bites than NEW | 45% |
| right after a trip clearly shorter lives than NEW | 60% |
| his lead over TODAY at home, apples | +1.3 (old Bobs +1.8) |

## Is something given to him?
- **From us:** hunger and curiosity, the wiring, the rule which memories he goes back over (half evenly, half by surprise, and surprise only for the body he is in), a separate know-how for each body, and that every memory carries the body it was lived in. HERE did not invent this rule, we did. That must be said wherever the result is told.
- **From himself:** what food, walls and buttons mean, and every move. No reward for apples, no hint about danger, no map.
- The newborn and the lying-hunger Bob check it again.

## What it cannot say
- Two small worlds, always in the same order, one kind of snake. "He lives best in different worlds" would be too big a word.
- His danger is a wall that stands still and his own body. Nothing hunts him. Reacting to a real threat needs a world that has one.
- He does not stop forgetting. On the old Bobs about four tenths of his school apples were gone after the first trip.
- HERE was chosen on old Bobs among several ways (look 1 and 2 of `split_size_looks_v1.md`, looks 30 to 34). Only the new Bobs count.
- May not be said: "cured", "never forgets", "he remembers the game", "one universal mind", "nothing tells him that his body changed".

## Prior work
- Relive by surprise: Schaul et al. 2016 (arXiv 1511.05952). Kept evenly, memories forget less: Isele & Cosgun 2018 (arXiv 1802.10269); a mix of new and old: CLEAR, Rolnick et al. 2019 (arXiv 1811.11682); WMAR, Yang et al. 2024 (arXiv 2401.16650).
- Going back and forth between tasks: Yang, Jones, Mozer & Ren 2024 (arXiv 2403.09613); Lesort et al. 2022 (arXiv 2207.04543); arXiv 2504.12712.
- Own know-how for each task on shared senses: OWL, Kessler et al. 2022 (arXiv 2106.02940).
- One memory with surprise for the present task and evenness for the old ones: two searches (25 Dec) found no paper that does just this. Close are a short memory for the new beside an evenly filled one for the old (ARROW 2026, arXiv 2603.11395; Multi-Timescale Replay 2020, arXiv 2004.07530). It is a small step from these, and I would not call it new.
- **So the parts are known.** What we add is a careful test of the mix in a very small mind that has only hunger and curiosity, over a life of coming and going. How much of each paper was read is in `PRIOR_WORK.md`; most of these only as abstracts or summaries.
