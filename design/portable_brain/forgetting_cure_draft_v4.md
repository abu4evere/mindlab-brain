# Can Bob live in a new world and still know the old one? (DRAFT v4 of part 2, 23 Dec 2026)

**Status:** a draft for the creator. Not locked. No test Bob was used, and Bob himself (`portable/core`) is not changed. The council has not seen v4.
v4 = v3 (`forgetting_cure_draft_v3.md`) after council round 2 (`roundtable_forgetting_cure_r2_2026-12-23.md`), the two looks the council asked for, and the literature check (`LITERATURE_CHECK.md`).

## In one paragraph
Today's Bob keeps 28% of his Snake apples after a long stay in Button World. With his own know-how for each body and memories that are refreshed while he relives them (**NEW**), he keeps 60%.
The council asked: is that the own know-how, or only a bigger brain? A bigger shared brain with the same refreshed memories keeps 43%. So NEW stays the candidate, by a rule that was saved first. **But whether NEW is really better than a bigger brain is not settled yet.** The real test must answer it.

## What the council changed
1. **A guard for bites** (Gemini, ChatGPT). A Bob who avoids walls but bites himself could have passed.
2. **"He keeps a bigger share" is a rule of its own now** (ChatGPT). A Bob who only learned more in school could have passed.
3. **The school limit is called what it is: a trade.** He may lose up to a quarter of what he learns in school. It is not "no harm".
4. **A small shared brain with refreshed memories is one more arm** (DeepSeek, ChatGPT, Gemini). Without it we could not say which half of NEW does the work.
5. **My words about the bigger brain were wrong** and are corrected (ChatGPT). If NEW does not beat it, that does not show that "a bigger brain forgets less". For that, the bigger brain must beat TODAY itself.

## New look 1: only a bigger brain? (`try_big_fresh.py`, the same 96 spare Bobs, seeds 1900-1995)
The rule was committed before any of these runs (25e35912): the bigger shared brain becomes the candidate if it passes what NEW had to pass **and** eats at least 90% of what NEW eats after Button World.

| 96 Bobs | walls | bites | apples | kept | of today's school apples |
|---|---|---|---|---|---|
| today | 23.1 -> 84.8 | 58.3 -> 95.6 | 4.13 -> 1.15 | 28% [21, 36] | 28% |
| small, shared, refreshed (EVEN + FRESH) | 14.5 -> 42.5 | 51.8 -> 101.7 | 3.70 -> 1.52 | 41% [33, 51] | 37% |
| **bigger, shared, refreshed (BIG + FRESH)** | 12.4 -> 32.0 | 55.7 -> 62.2 | 4.35 -> 1.87 | 43% [35, 53] | 45% |
| own know-how, not refreshed (OWN) | 18.0 -> 23.6 | 59.7 -> 53.4 | 3.74 -> 1.81 | 48% [39, 59] | 44% |
| **own know-how, refreshed (NEW)** | 14.5 -> 33.5 | 51.8 -> 78.1 | 3.70 -> 2.21 | **60% [49, 73]** | **53%** |

(walls and bites: per 1,000 chances. The arrow: after school -> after Button World.)

- **The bigger shared brain misses the rule:** 43% and 45% where 50% was needed, and 85% of NEW's apples where 90% was needed. **NEW stays the candidate.**
- **Is NEW better? Not settled.** Apples after Button World +0.33 [-0.23, +0.89]. The share kept is clearly bigger (+16.5 points [+2.0, +32.9]), but a share can also look good because the school was weaker, and NEW's school was a little weaker (-0.65 [-1.73, +0.43]).
- **The bigger brain is a real rival.** It helps against today (+0.73 [+0.21, +1.27] apples), it learned the most in school, and it bites less.
- **Own know-how does its part:** NEW against the same small brain with everything shared: +0.68 [+0.36, +1.02] apples.

## New look 2: why does he forget? The same recorded days (`same_days.py`, 32 of these Bobs, described only)
The council asked for this check. I took recorded Snake days that he still has in memory, and asked his Snake predictor to guess the next moment, starting from two different inner states:
**stored** (the one in his memory now) and **today's** (the one he would have now, had he lived that school again). Beside them stand the **new days** he really lives in the exam.
What each result would mean was written down before the runs (f0c1ce6e). All 128 lives were exactly the lives of the repeat.

Error after Button World (0 = perfect, 1 = no better than guessing "nothing changes"):

| | from the stored inner state | from today's inner state | on the new days of the exam | (exam, before the trip) |
|---|---|---|---|---|
| own know-how, not refreshed (OWN) | 0.21 | **0.47** | 0.82 | 0.35 |
| **own know-how, refreshed (NEW)** | 0.24 | **0.25** | **0.37** | 0.41 |
| small, shared, refreshed | 0.30 | 0.30 | 0.70 | 0.41 |
| bigger, shared, refreshed | 0.31 | 0.32 | 0.59 | 0.30 |

- **Reason 1: old inner states.** Without refreshing he practises from inner states that he no longer has: he looks good in practice (0.21) and is twice as wrong from today's state (0.47). Refreshing removes that gap almost fully (0.260 -> 0.005; difference -0.256 [-0.38, -0.16]).
- **Reason 2: new situations.** The shared brains know the old recorded days well, but guess clearly worse on new days (about 1.5 to 2 times as wrong, depending on how the Bobs are averaged). So it is not enough to remember the old days. NEW is the only one of the four that is no worse in the exam after the trip than before it (also with medians, and with all days pooled).
- **What is left is not explained.** NEW's predictor is as good after the trip as before, and still he eats 40% less. The scorer, or rare moments such as biting an apple, may be the reason. Nobody has looked yet.
- **Careful:** the exam days are his own days, so each version is asked about different days, and a Bob who dies early has few. This look explains; it proves nothing about which brain is better.
- **A correction:** draft v3 and my notes said that the earlier look (`why_own.py`) compared different days. It had compared the same days. The answer was right and is the same here.

## The real test (needs its own freeze and its own yes)
School (40 lives of Snake) -> exam -> 15,000 steps of Button World -> the same exam -> 10 normal lives at home.

| arm | what it answers |
|---|---|
| **TODAY** | the Bob we have |
| **NEW** | own know-how per body + even reliving + refreshed memories: the candidate |
| **BIG + FRESH** | everything shared, as many numbers as NEW: is it only a bigger brain? |
| **EVEN + FRESH** | everything shared, small: does the own know-how do anything? |
| **OWN** | NEW without refreshing: does the refreshing do anything? |
| NEWBORN in Button World | does an old brain help or hurt him in a new world? |
| RANDOM | random moves in both worlds |

**NEW is adopted only if all six hold** (against TODAY; paired by seed, 10,000-draw bootstrap, `default_rng(0)`, 95%)
1. **He eats more after the trip:** apples after Button World: interval above 0.
2. **He forgets less:** the share of his own school apples that he keeps: interval above 0.
3. **Not bought with walls:** wall crashes per 1,000 chances after Button World: average not above TODAY's, upper end below +14.
4. **Not bought with bites:** the same for biting himself.
5. **A limited price in school:** apples after school: lower end above -25%. This is a trade, not "no harm". It is also reported in apples.
6. **A small price in the new world:** Button World lives survived: lower end above -5 points.

**What we may say, each decided by its own interval in apples after Button World**

| sentence | needs |
|---|---|
| "It is not only a bigger brain." | NEW minus BIG + FRESH above 0 |
| "The own know-how helps." | NEW minus EVEN + FRESH above 0 |
| "The refreshing helps." | NEW minus OWN above 0 |
| "A bigger shared brain forgets less, too." | BIG + FRESH passes rules 1 and 2 against TODAY |
| "He remembers the game." | at least 75% kept, lower end above 50%. I do not expect it. |

**If NEW fails and BIG + FRESH would pass all six,** BIG + FRESH is not adopted from this test. It becomes the next candidate, with other Bobs. In the pretend tests it passes all six practically always, mostly because it loses nothing in school.

**Size: 960 new Bobs (seeds 3000-3959).** `v4_power.py` played the test 400 times with the Bobs we have:

| Bobs | NEW passes all six | the school rule alone | NEW beats BIG + FRESH |
|---|---|---|---|
| 576 | 75% | 78% | 81% |
| **960** | **94%** | 94% | **96%** |

These chances are only true if the averages of our 96 Bobs are the true ones, and NEW was picked because it looked good. So the real chances are lower.
The number is fixed before the first run and nobody is added later. Five brains x 960 Bobs is about nine hours on this PC (today: 192 lives in 21 minutes), or shorter with the cloud PC beside it. Because of last night's memory error, the memory test should come first.

**Before the data:** the analysis is written and committed, tried on made-up data; afterwards a fresh blind recompute.

## Prior work, added to v3's list
How much I read is in brackets. The whole list: `LITERATURE_CHECK.md`.
- **Each piece of NEW is known.** Even reliving: Isele & Cosgun 2018 (arXiv 1802.10269) and ARROW (arXiv 2603.11395) [parts]. An own part per task: OWL (arXiv 2106.02940) and Continual World (arXiv 2105.10919), where separate parts were the best [parts]. Refreshing: DreamerV3 (arXiv 2301.04104) [the replay part]. **So NEW is an application, not an invention.**
- **Nijjer 2026** (arXiv 2607.19749) [most]: a big agent keeps every memory and still forgets. The parts that predict and score still know the old task; the part that acts does not. Bob has no separate acting part: he tries moves in his predictor. So his trouble must sit elsewhere. Look 2 finds it in the predictor: old inner states, and new situations.
- **ShiftBench 2026** (arXiv 2612.33029) [whole]: one memory network plays small games one after another. It shows that a method that wins on one kind of change can lose on another. So a win here is a win for this trip only.
- **What would be ours:** these pieces together in a very small brain with a body, tested from birth against copies of itself, with every piece taken out once.

## Words we must keep to
- **"Shared senses, own know-how for each body."** Not "one universal mind".
- **His wiring knows which body he is in,** because each body has its own in-and-out part, and now also its own know-how. His brain gets no word or number for it, but we may not write that nothing tells him.
- "He forgets less", not "he is cured": at 60% he still loses two apples of every five.

## What it does not show
Two worlds, one order, one trip. Not the same body in a new world: there the own know-how changes nothing. NEW grows with every body (3,393 more numbers each); BIG + FRESH does not.

## My guesses
| | chance |
|---|---|
| NEW passes all six | 65% |
| NEW beats BIG + FRESH | 65% |
| NEW beats EVEN + FRESH | 95% |
| NEW beats OWN | 75% |
| "he remembers the game" | 5% |

(In v3 I gave NEW 85% against the bigger brain. The council called that too sure, and the look agrees with them.)

## Questions for the creator
1. May the council see v4?
2. If both work about equally well, which Bob do you want: own know-how for each body (he keeps more of his old world), or one bigger shared brain (closer to "one brain for any body")?
