# Does Bob forget danger? And should his brain keep it better? (DRAFT v2, 23 Dec 2026)

**Status:** a draft for the creator. Not locked, nothing built, no Bob was run. v2 = v1 after council round 1 (`roundtable_bad_memory_2026-12-23.md`). The facts from saved runs, the choice of ways, and
the full prior work are in `bad_memory_draft_v1.md`; the number checks are in `portable/studies/bad_memory/`.

## The question
Bob learned by himself that walls are bad, with no pain sense. **After a long good time, does he still know it?** Only if he does not, we ask how his own brain could keep it.

## Why a test before a cure
The saved runs show no forgetting: his wall risk does not rise with time since his last crash, and it keeps falling with practice (165 crashes per 1,000 chances in lives 1-3, 27 in lives
31-40). But he has almost never been away from walls for long. And part of him already works like a bad memory: crashes are the last thing he throws out.

## Part 1: does he forget? (nothing about Bob changes)
**School** (Snake with eyes, 10 x 10, 40 lives, about 4,300 steps) **-> a long time of at least 15,000 steps -> an exam -> 10 normal lives.**

| arm | the long time | what it tells us |
|---|---|---|
| **TWIN** | none | what he knew when he left school |
| **HOME** (new) | the same Snake, walls and all | does living longer change him by itself? |
| **AWAY** | Button World: another body, nothing to crash into | does life in another body push it out? (A -> B -> A) |
| **OPEN** | the same Snake body on a very wide board, as many apples per cell | does he lose it when walls are rarely met? |
| NEWBORN, RANDOM | never lived; random moves | the floors |

All arms of one Bob have exactly the same school, checked step by step.

**The exam:** learning and curiosity off. 22 new boards, the same for all; the first 2 do not count, so that his inner state can settle. **Then 10 normal lives** with everything on.
**Size:** 96 Bobs, seeds 1200-1295. Under an hour on this PC with the C++ engine.

**Main number:** wall crashes per 1,000 wall chances (steps on which one move hits a wall and another is safe). His own body is reported the same way beside it.

**The four answers** (AWAY minus TWIN, and OPEN minus TWIN, each on its own; paired by seed; 10,000-draw bootstrap over the 96 Bobs, `default_rng(0)`, 97.5% intervals). The limit is **28 more crashes per
1,000 chances**: a fifth of what practice removed in the saved runs, and about double his trained risk. Luck alone gives about 2.

| answer | when | what then |
|---|---|---|
| **He forgets** | interval above 0, average 28 or more | go on to the next check |
| **It fades a little** | interval above 0, average below 28 | said openly; the creator chooses |
| **He remembers** | interval not above 0, and all of it below 28 | nothing is built |
| **Unclear** | anything else | nothing is built |

**The next check: does it cost him in normal life?** In the first 5 normal lives his wall risk must also be above TWIN's (95% interval above 0). If not, he forgot on paper but learned it back at once, and nothing is built.

**HOME decides the words.** If HOME loses as much as AWAY or OPEN, living longer did it, not the good time.
**More afraid?** Fewer wall crashes than TWIN together with fewer apples or more starving (95% intervals) is reported as "more afraid". It speaks against a stronger bad memory.

**Looks inside** (described, not part of the rules):
- **Forgot, or knew and did it anyway?** At every crash with a safe move left: how big a hunger jump did he expect? Under a quarter of the true one = he did not see it coming; over three quarters = he saw it and chose it.
  **If most are "saw it", more memory is the wrong cure,** whatever the rest says.
- **Which part forgot?** The made-up walk toward a wall, and real moments from his own school (up to 20 just before a wall crash and 20 before a body crash, with the 16 steps before each), read after school and after the long time:
  does he still *predict* the crash, and does the place still *score* badly?
- **What is still in his memory?** How many old crashes he keeps, and how often each part of him relives them.

**Pilot first** (seeds 1190-1197, never looking at the exam): the OPEN board is the smallest of 40, 60 and 80 cells wide with at most a quarter of the wall crashes per step he had in school lives 21-40. If none
manages it, OPEN is dropped and we say so.

## Part 2: the cure, chosen by what Part 1 finds (its own draft and its own yes)
| what we find | what to try first |
|---|---|
| old crashes were thrown out | protect them, nothing else |
| they are kept, but his scorer forgot | let the scorer relive a few more of them, a small dose with a cap |
| his senses part changed, so old moments look different | let that part relive old moments too |
| he saw the crash and chose it | no bad memory: a study of how he chooses |

Fixed already: a sham with an equal dose; TODAY and RANDOM arms; he must not become timid (apples, meals and survival, limits of the curiosity test), and that is also checked in Button World. v1's dose, one crash relived at every step, was too
big: about 6% of everything his scorer relives, against 1% now.

**Is it a gift?** The council disagrees (yes / slightly / no). My view: it tells him nothing about walls, but it is an inborn lean, *"what hurt you most, you remember longest."* We would write that down as built in, like hunger and curiosity.

## My guesses before the data
| | mine | ChatGPT |
|---|---|---|
| forgets after AWAY | 40% | 50% |
| forgets after OPEN | 15% | 15% |
| HOME loses as much | 10% | |
| more afraid somewhere | 15% | |
| most crashes in the exam: "saw it and chose it" | 40% | |
| a cure is needed | 35% | 50% |

## What can go wrong
- An exam without learning is not real life; he may circle and starve. That is why the normal lives count too.
- A wide board can teach habits that do not fit a small one. That would look like forgetting; the looks inside help, but do not prove it.
- In AWAY his senses part learns from another body. "He forgot" and "he sees it differently" may be the same thing for him.
- His new curiosity makes old tests go stale. After a long time everything is stale, so he may test walls again in the normal lives. It is off in the exam, so the two can be told apart.

## What it cannot show
One need, one sudden and deadly danger, one body with eyes. Nothing about slow harm such as poison, about a new body, or about whether he feels anything.

## How it would run
Analysis written and committed before the runs, tried on made-up data with known answers. A fresh recompute from the raw files before the findings are final.
