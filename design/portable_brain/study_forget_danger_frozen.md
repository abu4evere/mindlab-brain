# Does Bob forget danger? FROZEN PLAN (part 1 of "a bad memory")

**Frozen 23 Dec 2026** on the creator's yes to draft v2 ("yes lock part 1, build it and run it"). Nothing below changes after this commit; anything done differently is written in the findings. History:
`bad_memory_draft_v1.md`, `bad_memory_draft_v2.md`, `roundtable_bad_memory_2026-12-23.md` (council round 1: ChatGPT, DeepSeek, Gemini). **Part 2, a cure, is not part of this plan:** it needs its own draft and its own yes.
Files, all in `portable/studies/bad_memory/`: runner `run_forget.py`, pilot rule `pilot_width.py`, analysis `analyse_forget.py`, checks `check_forget.py` (made-up runs with known answers) and `check_runs.py`.

## The question
Bob learned by himself that walls are bad, with no pain sense. **After a long good time, does he still know it?** Nothing about Bob changes in this study: he is today's Bob (`Config()` as it is, curiosity STALE with T = 300).

## Why ask
The saved runs show no forgetting: his wall risk does not rise with time since his last crash, and it falls with practice (165 crashes per 1,000 chances in lives 1-3, 27 in lives 31-40). But he has almost never been away from walls
for long. And part of him already works like a bad memory: crashes are the last thing he throws out.

## The test
**School** (Snake with eyes, 10 x 10, 2 apples, 40 lives of at most 600 steps) **-> a long time: whole lives until at least 15,000 steps -> an exam -> 10 normal lives.**

| arm | the long time | what it tells us |
|---|---|---|
| **TWIN** | none | what he knew when he left school |
| **HOME** | the same Snake, walls and all | does living longer change him by itself? |
| **AWAY** | Button World with new jobs every life (as in the survival test): another body, nothing to crash into | does life in another body push it out? |
| **OPEN** | the same Snake body on a very wide board, 2 apples per 100 cells as in school | does he lose it when walls are rarely met? |
| NEWBORN, RANDOM | no school, no long time; NEWBORN is a fresh brain, RANDOM moves at random | the floors |

All arms of one Bob have exactly the same school, checked step by step. **96 Bobs, seeds 1200-1295.**

**The exam:** learning and curiosity off; 22 new boards for each Bob, the same for all his arms; the first 2 do not count, so that his inner state can settle. **Then 10 normal lives** with everything on, again on the same new boards in all arms.

**Main number, wall risk:** wall crashes per 1,000 wall chances. A chance is a step on which one move hits a wall and another move is safe. Crashes and chances are summed over the Bobs. The risk of biting his own body is counted the same way beside it.

**The four answers,** for AWAY minus TWIN and for OPEN minus TWIN, each on its own (the same Bobs drawn in both arms, 10,000 draws, `default_rng(0)`, 97.5% intervals). The limit is **28 more crashes per 1,000 chances:** a fifth of what practice
removed in the saved runs, about double his trained risk. Luck alone gives about 2.

| answer | when | what then |
|---|---|---|
| **He forgets** | interval above 0, average 28 or more | go on to the next check |
| **It fades a little** | interval above 0, average below 28 | said openly; the creator chooses |
| **He remembers** | interval not above 0, and all of it below 28 | nothing is built |
| **Unclear** | anything else | nothing is built |

**The next check: does it cost him in normal life?** His wall risk in the first 5 normal lives must also be above TWIN's (95% interval above 0). If not, he forgot on paper but learned it back at once, and nothing is built.

**HOME decides the words.** If AWAY (or OPEN) is not above HOME in the exam (95% interval of the difference not above 0), we may not say the good time did it: living longer did as much, or we cannot tell them apart.
**More afraid** = wall risk below TWIN's (95% interval below 0) together with fewer apples or more starving in the exam (95% intervals). It speaks against a stronger bad memory.
**Knew and did it anyway.** If in more than half of that arm's exam wall crashes (a safe move was left) he expected over three quarters of the true jump in hunger, he saw it and chose it. Then more memory is the wrong cure, whatever the rest says.

**A cure may be drafted only if** AWAY or OPEN says "he forgets", it costs him in normal life, and he did not mostly see it and choose it.

## Looks inside (described, not part of the rules, except "knew and did it anyway")
- **How big a hunger jump did he expect?** At every crash with a safe move left, and in the exam also at the wall moves he did not take. Under a quarter of the true jump = he did not see it coming; over three quarters = he saw it.
- **Which part forgot?** Read after school and after the long time, each from an empty code: the made-up walk of `look_inside` (six columns; the wall ahead, against the same walk with the wall staying far), and real moments of his own school (his last 20 wall crashes and last
  20 body crashes with a safe move left, and 20 quiet moments beside a wall, each with the 16 steps before): what he expects from the move, how his plan scores it, how good the place feels.
- **What is still in his memory?** How many school crashes he still has, and how often the part that predicts and the part that scores relived them.

## The pilot (its rule is fixed here; seeds 1190-1197; it never holds an exam)
School, then the long time on boards 40, 60 and 80 cells wide. OPEN uses the **smallest** board on which he hits walls at most a quarter as often per step as in school lives 21-40 (all 8 Bobs together). If none does, OPEN is dropped and we say so.

## Made exact at the lock (the draft left these open)
Button World in AWAY gives new jobs every life. The boards are new for every Bob, not one set for all. "As much as HOME" and "most" have the meanings above. The looks start from an empty code, because after Button World his running code belongs to another body.

## Checks before the freeze (23 Dec, about 01:05)
- **The C++ engine got a counter** (how often each moment was relived; only counted, never read by him). 16 finished runs of the curiosity test (8 Snake, 8 Button World) came out the same in every choice.
- **The runner:** 4 throwaway Bobs (seeds 1180-1183) in all six arms with short lives plans: replaying only the saved moves gives the same lives; a Bob who is not looked at makes the same choices; the Python brain and the C++ brain agree through all four phases (AWAY and OPEN, one Bob).
- **The analysis:** 8 made-up worlds with known answers, all decided as this plan says; a Bob with a different school is refused.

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
- After a long time all his old tests are stale, so he may test walls again in the normal lives. Curiosity is off in the exam, so the two can be told apart.

## What it cannot show
One need, one sudden and deadly danger, one body with eyes. Nothing about slow harm such as poison, about a new body, or about whether he feels anything.

## Prior work
The full list is in `bad_memory_draft_v1.md` and `PRIOR_WORK.md`. Closest: **Lipton et al. 2016-18** (arXiv 1611.01211), whose agents avoid a disaster, stop meeting it, forget it and repeat it; Bob differs because he keeps striking moments. **Bouton 2002** (10.1016/S0006-3223(02)01546-9): in animals,
fear that fades is mostly covered by new learning, not erased. **Gale et al. 2004** (10.1523/JNEUROSCI.4100-03.2004) [abstract now read, through PubMed; the full text was not available]: rats froze as strongly to a tone paired with shock 16 months earlier as to one from the day before, and lost both
without one brain region. So a remembered danger can last most of a life in a real brain. **Rolnick et al. 2019** (arXiv 1811.11682): mixing in old moments protects old skills.

## How it runs
On this PC with the C++ engine, 7 at a time, all arms of a seed on the same machine; nobody looks at results before all runs are in. Under an hour. After the analysis, a fresh recompute from the raw files, without seeing my numbers, before the findings are final.
