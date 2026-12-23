# Can Bob live in a new world and still know the old one? FROZEN PLAN (part 2 of "a bad memory": the cure)

**Frozen 23 Dec 2026** on the creator's yes to draft v5 (question: "May I lock draft 5 and build the test, without starting the long run?"). Nothing below changes after this commit; anything done differently is written in the findings.
**The long run is not started by this commit. It needs its own yes.** No test Bob has been born, and Bob himself (`portable/core`) is not changed.
How we got here: `forgetting_cure_draft_v1.md` to `v5.md`, council rounds 1 to 3 (`roundtable_forgetting_cure*_2026-12-23.md`). The rules, the table of who becomes Bob, the sentences and the guesses are word for word those of v5. New is only the part "Made exact at the lock".
Files, all in `portable/studies/forgetting_cure/`: engine copy `core.cpp`, the versions of Bob `brain.py`, runner `run_cure.py`, analysis `analyse_cure.py`, checks `check_build.py` and `check_analysis.py`, and what the checks said in `build_report.md`.

## In one paragraph
After a long stay in Button World, today's Bob keeps 28% of his Snake apples. Two new brains forget less on 96 practice Bobs:
**NEW** (the senses stay shared, but each body has its own know-how) keeps 60%, and **BIG** (everything shared, only bigger) keeps 43%. Both also refresh their old memories while they relive them.
The test asks three things: do they really forget less, what does it cost, and which one should become Bob.

## The two brains
| | shared by all bodies | own for each body | numbers for two bodies | each further body |
|---|---|---|---|---|
| **NEW** | senses part | predictor + scorer (+ the small in-and-out part that every Bob has) | 3,384 + 2 x 3,393 | + 3,393 |
| **BIG** | senses part, predictor, scorer (73 inner cells instead of 32) | only the small in-and-out part | 3,384 + 6,755 | + 0 |

Both relive the older half of their moments evenly instead of by surprise (EVEN), and both refresh: the inner state he ends in when he relives a moment is written into the next stored moment (FRESH).

## Why does he still lose apples? The look at the scorer (`who_lost_it.py`, 96 practice Bobs, described only)
All three advisers suspected the scorer: he may still know what will happen, but no longer how good it is. What each result would mean was committed before the run (52104104).

**Old parts put back after the trip, then the same exam** (apples; in brackets the share of the lost apples won back):

| | NEW | BIG |
|---|---|---|
| after school | 3.70 | 4.35 |
| after the trip | 2.21 | 1.87 |
| ... with only his old scorer back | **2.69 (32% [8, 62])** | 2.08 (8% [-6, 21]) |
| ... with his old predictor, need head and scorer back | 1.75 (-31%) | 2.39 (21% [-1, 45]) |
| ... with only his old senses part back | 1.37 (-56%) | 1.28 (-24%) |

- **"It is mainly the scorer": no, by the rule** (at least half was needed). For NEW the scorer is a real part of it, about a third. No single part explains the rest.
- **The parts grew together.** Putting an old part beside new ones often makes him worse, most of all the old senses. So this is not one broken part. It also means that a "no" for one part is weaker than a "yes".

**The same recorded school days, asked before and after the trip** (the same situations, which ChatGPT rightly missed in v4):

| | NEW | BIG | NEW's change minus BIG's |
|---|---|---|---|
| he picks the apple beside him | 64% -> 56% | 69% -> 50% | +11 points [+6, +16] |
| he picks a crash that he could avoid | 7.7% -> 8.4% | 6.9% -> 13.6% | -6.0 points [-8.6, -3.6] |
| apple / crash can be read from his inner state (1 = perfect) | 1.00 / 0.97, unchanged | 1.00 / 0.97, unchanged | |

- **He still sees the apple and the wall. He uses what he sees less well.** The knowledge is in his inner state, but the parts that decide have drifted.
- **On the same old days NEW forgets less than BIG,** for apples and for danger. This was not a planned comparison, so it counts as a hint; the real test decides.
- **A surprise beside the question:** also right after school he takes only about half of the apples that lie beside him (exam: 49% and 55%). That may be fine when he is not hungry; nobody has looked yet. It is another study.

**Nothing in the test changes because of this look.** A repair of the scorer would be a new candidate, with its own looks and its own test.

## The test
School (40 lives of Snake) -> exam -> 15,000 steps of Button World -> the same exam -> 10 normal lives at home. In the exam he does not learn.

| arm | what it answers |
|---|---|
| **TODAY** | the Bob we have |
| **NEW** | candidate 1 |
| **BIG** | candidate 2; and: is NEW only a bigger brain? |
| **SMALL** | everything shared, 32 inner cells, EVEN + FRESH: what the old size does with the same memories |
| **OWN** | NEW without refreshing: does the refreshing do anything? |
| NEWBORN in Button World | does an old brain help or hurt him in a new world? |
| RANDOM | random moves in both worlds |

**960 new Bobs (seeds 3000-3959).** Every Bob goes through every arm. The number is fixed now. Nobody is added later, and nobody looks at results before all Bobs are done.

### The six rules
Each candidate against TODAY; whole Bobs are drawn, 10,000 draws, `default_rng(0)`, 95%; every share and risk is worked out anew in each draw.
1. **He eats more after the trip:** apples after Button World: interval above 0.
2. **He forgets less:** the share of his own school apples that he keeps: interval above 0.
3. **Not bought with walls:** wall crashes per 1,000 chances after Button World: average not above TODAY's, upper end below +14.
4. **Not bought with bites:** the same for biting himself.
5. **A limited price in school:** apples after school: lower end above -25%. This is a trade, not "no harm". It is also told in apples.
6. **A small price in the new world:** Button World lives survived: lower end above -5 points.

### Who becomes Bob
| ending | Bob from then on |
|---|---|
| BIG passes all six, and NEW does not (or does not beat BIG) | **BIG** |
| NEW passes all six and beats BIG: apples after Button World, whole interval above 0 | **NEW** |
| only NEW passes all six | **NEW** |
| neither passes | **as he is today** |

- A tie does not show that the two are equal. It is a choice for the simpler brain, because NEW grows with every body and BIG does not. We say it like that.
- Two candidates have two chances to pass. That is why each needs all six rules, and why the result is told for both.
- If the 96 practice Bobs are typical (`v5_endings.py`): NEW wins clearly in 90% of 300 pretend tests, a tie in 6%, NEW fails in 4%. NEW was picked because it looked good, so the real chances are lower.

### What we may say
| sentence | needs (apples after Button World, whole interval above 0) |
|---|---|
| "NEW is more than a bigger brain" (this bigger brain, two bodies) | NEW minus BIG |
| "Own predictor and scorer for each body help him keep Snake, beside refreshed memories" | NEW minus SMALL; to be told together with NEW minus BIG, because SMALL has fewer numbers |
| "Refreshing helps, when each body has its own know-how" | NEW minus OWN |
| "A bigger shared brain with refreshed memories forgets less" | BIG passes rules 1 and 2 |
| "He keeps at least three quarters of his school apples" | the lower end of the share kept is above 75% (v4 said 50%; too easy) |

Not allowed: "cured", "he remembers the game", "one universal mind", "nothing tells him that his body changed" (his wiring knows it: each body has its own in-and-out part).

### Told beside the rules, no rule hangs on it
Lives and deaths by kind, apples per 100 steps, wall and bite chances met, what each part of the brain moved, learning in Button World, the 10 lives at home.

### Before and after
The analysis is written and committed before the first run and tried on made-up data. Afterwards a fresh blind recompute, then the findings, then the website (each with the creator's yes).
**Time:** v5 said about nine hours. That counted neither the ten lives at home nor the newborns; the measured time is in `build_report.md`. The Windows memory test should come first, because of the blue screen on 23 Dec at 03:09. Every run is saved when it is done, so a crash loses little.

## Made exact at the lock (v5 left these open; no test Bob was born)
1. **Boards.** Every Bob has his own boards, the same ones in all his arms (`board(seed, phase, life)` as in `run_forget.py`). Button World gives new jobs every life. The trip is whole lives until at least 15,000 steps.
2. **The exam.** 22 boards, learning and curiosity off; the first 2 do not count, so his inner state can settle. **Both exams start from the same inner state and the same dice,** those of the day he left school. So the two exams differ only in what he has learned since. After each exam he gets his own state back: the exam leaves no trace.
3. **The 10 lives at home** are normal lives, with learning and curiosity, on new boards. They start from the state he is in after the trip.
4. **The numbers.** Apples = apples per life over the 20 counted exam lives, mean over all Bobs. Share kept = apples after the trip / apples after school, each summed over all Bobs. A wall (or bite) chance = a step on which one move crashes him that way and another move is safe; the risk is crashes per 1,000 chances, summed over all Bobs.
   Button World survival = lives survived / lives lived, summed over all Bobs. "Interval" = 2.5% to 97.5% of the 10,000 draws, the same Bobs in both arms. "Average" = the measured value. In rule 5 the share is (candidate minus TODAY) / TODAY, worked out anew in each draw.
5. **NEWBORN** is two arms, one for each candidate: a new brain of NEW's kind (with one body NEW and SMALL are the same brain) and one of BIG's kind, only in Button World, on the same boards as the others. They are compared with NEW and with BIG.
6. **RANDOM** moves by dice on the boards of the exam, of Button World and of the lives at home.
7. **Is the record sound?** This PC had a memory error on 23 Dec. So before the analysis: (a) every saved move is played again in the worlds and must give the same lives; (b) 24 Bobs, drawn with `default_rng(3)`, live again in all arms, and every move and the last weights must be the same; (c) NEW and SMALL must have the same school and the same first exam, for every Bob.
   If anything differs, the results are not used until the reason is found, and the findings say so.
8. **Where.** On this PC with 6 workers. If a rented machine helps, all arms of a Bob run on one machine, and it must first give the same moves as this PC. The runner prints only how many runs are done.
9. **Missing runs.** The analysis refuses to start unless all 960 Bobs have finished every arm.

## Prior work
How much I read is in brackets. The whole list: `LITERATURE_CHECK.md`; the older list: v3.
- **Each piece is known; the test is an application, not an invention.** Even reliving: Isele & Cosgun 2018 (arXiv 1802.10269), ARROW (arXiv 2603.11395) [parts]. An own part per task: OWL (arXiv 2106.02940), Continual World (arXiv 2105.10919) [parts]. Refreshing: DreamerV3 (arXiv 2301.04104) [the replay part].
- **Nijjer 2026** (arXiv 2607.19749) [most]: a big agent keeps every memory and still forgets, because the part that acts forgets. Bob has no separate acting part.
- **ShiftBench 2026** (arXiv 2612.33029) [whole]: a method that wins on one kind of change can lose on another. So a win here is a win for this trip only.
- **What would be ours:** these pieces together in a very small brain with a body, tested from birth against copies of itself, with every piece taken out once.

## What it does not show
Two worlds, one order, one trip. Not the same body in a new world: there the own know-how changes nothing. Not three or more bodies, where NEW has more numbers than BIG.

## Guesses before the test
| | me | ChatGPT | DeepSeek | Gemini |
|---|---|---|---|---|
| NEW passes all six | 65% | 75% | 55-60% | 55% |
| NEW beats BIG | 65% | 70% | 55-60% | 58% |
| NEW beats OWN | 75% | 85% | 70-75% | 72% |
| BIG passes all six | 85% | - | - | - |
| three quarters kept, by either | 3% | - | - | - |
