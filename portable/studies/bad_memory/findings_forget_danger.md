# Does Bob forget danger? Findings of part 1 (23 Dec 2026)

**Plan:** `design/portable_brain/study_forget_danger_frozen.md` (tag `forget-danger-frozen`, 7218388a). Runner, analysis and checks were committed before any run.
**Runs:** 576 (96 Bobs, six arms), this PC, 23 Dec 01:12 to 01:56 EST, no errors. **Numbers:** `analysis_forget_out.txt`.
**Blind recompute:** a fresh session that saw only the frozen plan and the raw files (`recompute/recompute_forget.py`, `recompute_out.txt`): every number and every word agree, and the four schools of each Bob are identical.

## Answer
**After a long time in another world, Bob forgets, and it costs him.** Back from Button World he hits walls 60.4 times per 1,000 chances. His copy that never left: 19.3.
**After a long time on a wide board it fades a little** (39.7). **After the same time at home he loses nothing** (12.4). By the frozen rules a cure may now be drafted, for AWAY only.
**But he did not lose only the danger. He got worse at the whole game,** and his old crashes are all still in his memory. So "never throw a crash away" cannot be the cure: he already does that.

| exam, learning off | wall crashes per 1,000 chances | minus TWIN (97.5%) | word | first 5 normal lives, minus TWIN (95%) | apples per life |
|---|---|---|---|---|---|
| TWIN, no long time | 19.3 | | | | 4.61 |
| HOME, 15,000 steps of the same Snake | 12.4 | -7.0 [-16.2, +0.3] | he remembers | -5.5 [-12.3, +0.3] | 6.12 |
| **AWAY, Button World** | **60.4** | **+41.1 [+21.3, +68.6]** | **he forgets** | **+23.3 [+13.3, +34.7]** | **1.13** |
| OPEN, 40-cell board | 39.7 | +20.4 [+6.8, +34.0] | it fades a little | +11.1 [+3.3, +19.9] | 3.38 |
| NEWBORN | 217.8 | | | | 0.28 |
| RANDOM | 345.6 | | | | 0.33 |

**The words "the good time did it" are allowed:** AWAY is above HOME by +48.0 [+29.6, +72.9], OPEN by +27.4 [+18.1, +37.8].
**Nobody became more afraid.** HOME hits walls a little less (95% interval -14.7 to -0.5), but he eats more, not less. That is skill, not fear.

## How strong is it
- **The forgetting itself is solid.** The limit was 28; the average is 41. The interval reaches down to 21, so the true size could be below the limit (91% of the draws are above it). 64 Bobs got worse, 24 got better, 8 stayed the same.
  Every other way of counting that the recompute tried says the same word.
- **"Saw it and chose it" is a near miss.** The rule forbids a cure if he expected the crash in more than half of them. AWAY has **49%** (439 of 894; over Bobs 39% to 59%). That is a coin flip.
  TWIN has 51% and HOME 67%, so crashing with open eyes is how a trained Bob crashes in general. The rule lets the cure through, but by nine crashes, and averaging each Bob's own share would give 50.1% and block it. I would not lean on it.
- **What grew was every kind of crash:** the ones he saw coming (+19.7 per 1,000 chances), the ones in between (+11.3) and the ones he did not see (+10.0). (Extra, not planned.)
- **The word for OPEN depends a little on the counting.** Averaging each Bob's own risk, instead of adding them all up, would say "he forgets". The plan adds them up.
- **He did not go back to zero.** A newborn is at 217.8.
- **It comes back slowly.** Over his first 10 normal lives he is still at 38.1, his copy at 22.3.

## What was lost (described, not part of the rules)
- **More than danger.** AWAY also eats a quarter of the apples (1.13 against 4.61) and bites his own body twice as often (109.7 against 50.7 per 1,000 chances). A fairer name for AWAY is "he forgets how to play Snake, walls included".
- **OPEN is different.** His own body is no more dangerous to him than before (48.4 against 50.7). What faded there is mostly the walls.
- **The memory still has everything.** Every school crash was kept, in every Bob, and relived nearly as often by the part that predicts (4,144 times per 1,000 steps in school, 3,844 in Button World).
- **He still expects the wall to hurt.** On the made-up walk into the wall he expects 1.05 of the true jump, the same as after school (1.05). Taking away what he expects when the wall is far: 1.03, before 0.95.
- **The pull to turn away got weaker.** How much turning beats going on, near a wall against far from it: 5.21 after school, 3.75 after Button World (change -1.46 [-2.31, -0.60]). At home it grew by 1.59.
- The looks inside and the memory counts were recomputed blind too (`recompute/recompute_looks.py`): the same numbers.

## A guess about why (not tested)
When his memory is full, the moments with the lowest rank leave first. Crashes rank high, so they stay. The quiet, ordinary moments of Snake rank low, and 15,000 steps of Button World can push them out.
Then he keeps his accidents and loses the everyday life around them: he knows that this move is bad, and no longer knows well what the good move is. If this is right, the cure is to **keep some ordinary days of every world**, not more pain.
The first thing part 2 should do is count what is in his memory after Button World.

**Checked the same night, 23 Dec, about 02:05 (`count_memory.py`, 8 pilot Bobs): this guess is wrong.** After Button World he still has 56% of his ordinary school moments, about half of his whole memory.
After the same time at home he has only 33% of them, and at home he forgets nothing. So the store is not what makes him forget. The later looks (`which_part.py`, `which_part2.py`, `try_cures.py`, `try_from_birth.py`) are told in `design/portable_brain/forgetting_cure_draft_v1.md`. In short: the part that predicts forgot the most while the senses part moved under it,
and 24% of what the predictor relived in Button World were his 36 school crashes.

## Against my guesses
Forgets after AWAY 40% (yes; ChatGPT said 50%). Forgets after OPEN 15% (no, it fades a little). HOME loses as much 10% (no). More afraid 15% (no). Mostly "saw it and chose it" 40% (no for AWAY, at 49%; yes for TWIN, HOME and OPEN).
A cure is needed 35% (allowed for AWAY).

## Done differently from the plan
- The pilot was started a few seconds before the freeze was committed. It was stopped with nothing written, the freeze was committed, and the pilot ran after it.
- Nothing else that I know of.

## What it does not show
One danger, one body with eyes, one other world (about six long lives there, so about six sets of button jobs), one length of time away. Not whether a longer time away takes the rest. Not which part of the brain changed: his senses part learned from another body too, so "he forgot" and "he sees it differently" cannot be told apart here.
Nothing about whether he feels anything.
