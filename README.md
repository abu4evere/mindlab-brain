# Mind Lab: building Bob's brain, one ability at a time

Mind Lab is the brain workshop of the [Artificial Civilization Laboratory (ACL)](https://khudoyberdiev.com/),
an independent research project by Abdurashid Khudoyberdiev. ACL is a world of early people where only nature is
programmed; its people survived for centuries but never built on what they learned. The world was not the problem; the
minds were. So since November 2026 the world is frozen and a mind is being built here, from scratch.

**Bob** is that mind: a small neural network (no language model) that learns only from his own life. Nobody tells him
what anything means. Since 19 December 2026 he is a **portable brain**: one shared core of 6,777 numbers that moves from
body to body, with a small extra part for each new body. Since 26 December the half of the core that reads his senses is
shared by all his bodies, and every body after the first gets its own predictor and scorer. Only two things are built in: his body's feelings (like hunger)
and a pull toward what he is still getting better at (curiosity). The design is in
[`design/portable_brain/design.md`](design/portable_brain/design.md).

Plain-words summary: **[Bob's brain](https://khudoyberdiev.com/bob.html)**.

## What the portable Bob can and cannot do (26 December 2026)
On 26 December he got a new way of going back over his memories (first row). The other rows were measured with the Bob
before it and have not been run again (`before_here()` in `portable/config.py` is that Bob).

| | result | record |
|---|---|---|
| Go away to another world and come home, four times (720 new Bobs, frozen plan, counted twice) | **lives longer at home (164 steps a life; the two Bobs before him 122 and 118) and eats more (5.2 apples; 3.4 and 3.2)**, with fewer crashes. He still forgets: 53% of his school apples are left after the first trip. Right after a trip he lives shorter and bites himself more often than the Bob who relives his days evenly | `design/portable_brain/findings_who_lives_best.md` |
| Learn Snake | 7.83 apples per life (0.85 before a bug fix; random moves 0.33). No frozen plan; numbers recomputed blind | `portable/studies/candidate_b_validation` |
| Learn 3D Snake | reaches an apple in 42-55% of lives (random moves 3-4%) | branch `pilot/snake-3d-transfer` |
| Carry skill between worlds | **not shown:** flat Snake practice gave no clear gain in 3D; any earlier life may give a warm start (+7 points on the harder boards) | branch `pilot/snake-3d-transfer` |
| Live in Button World, where the buttons get new jobs every life | **96.9% of lives** since his old tests go stale and pull him again (81.0% before), but **random presses still survive every life**. Most of the gain comes from trying things at all; no sign yet that he relearns the new jobs better | `portable/studies/curiosity_wake`, `button_random` |
| Explore by curiosity | tries all five buttons in 96% of lives, 85% without curiosity (random presses try them all) | `portable/studies/curiosity_partB` |
| Tell "lamp on" from "lamp off" in his curiosity | **not yet:** version 1.2 failed its frozen check and stays off | branch `curiosity-v1-2` |
| Hidden states, new combinations | not tested yet | `design/portable_brain/design.md`, section 6 |

## The first Bob (November to mid-December 2026): does not count until run again
**An audit on 18 December 2026 ([`AUDIT_meanings_2026-12-18.md`](AUDIT_meanings_2026-12-18.md)), and a follow-up the
next day, found that this Bob had hidden help:** a parent whose moves I had scripted, reflexes that knew where food and shelter were, a view from above,
walls marked for him, and a sense that told him winter was coming. The results below are kept as they were found, but
**they do not count until they are run again with a clean Bob.** One clean rerun is done (`brain_v2/V234`): without that
help he survives 76.8% of lives on new lands, and none when his learned meanings are scrambled.

| | result | record |
|---|---|---|
| Plan around walls, learned from bumps | finds food behind a wall in 100% of cases (the brain before: 28%) | `brain_v2/V28` |
| Learn what things mean on a new land | survives 99% of lands never seen | `brain_v2/V28` |
| Keep learning as an adult | in a hungrier world, survival 25% -> 70%, no loss of home skills | `brain_v2/V29` |
| How much room is left | at home the body is the limit; in hungry worlds Bob reaches about two-thirds of a forager that sees everything | `brain_v2/CC1` |
| Learn a new world without losing the old one | not yet: only by freezing his planner, and then he learns nothing new | `brain_v2/V210`, `V211`, `exam_crafter/CX3` |
| Prepare for tomorrow | **yes, since V2-17:** with a slow memory of his own hunger that he feels and that hurts, he fills up when warned (not when unwarned) and survives both winters in 44% of lives vs 5% untrained; earlier, plain learning only ate more always, and a first memory learned the wrong sign. **It holds untrained in new worlds** (longer winters, three winters, scarcer food; V2-20), not with a much shorter warning | `brain_v2/V215`, `V216`, `V217`, `V220` |

The step-by-step record of the first Bob's line, appended after every study: [`brain_v2_roadmap_draft.md`](brain_v2_roadmap_draft.md).

## How the main studies are done
(Small exploratory tests skip some of these steps, and their records say so.) Each study folder holds, in this order:
1. `questions_draft.md`: the draft, and `roundtable_*.md`: a review by several AI models (GPT, Gemini, DeepSeek, Grok)
   acting as a critical panel (opinions, never sign-off);
2. `questions.md`: the **frozen plan**, signed off by the creator and tagged (`V2xx-frozen`) before any code or data;
3. the code, `checks_*.py` and `checks_*.log` (the checks pass before any run), and `analyse_*.py`, committed **before
   any data exists**;
4. `output/`: the raw results (every run records its machine);
5. `recompute_*_blind.md`: the key numbers recomputed independently by a fresh session that never saw the analysis;
6. `findings.md`: the answer, including every "no". Corrections are appended, never rewritten.

## Layout
- `portable/`: the portable brain (the core, the worlds, the tests, its studies); `design/portable_brain/`: its design,
  frozen plans and reviews.
- `workbench/`: the first brain studies (W1 to W3r: perception, planning, memory, reflexes, learned meanings).
- `brain_v2/`: Brain v2, the first Bob's line (V2-1 to V2-35) and the ceiling checks (CC1). V2-21 is the
  mind reader (Bob's planner read from the inside); V2-22 tests whether his own small pull can grow into a goal.
- `exam_crafter/`: the outside exam in the Crafter game world (CX1 to CX3).
- `levin/`: a test of Michael Levin's proposal for telling an agent's own goals apart (LV1).
- `body/`: Bob's body (Body v1, hands and a crafting station).
- `scorecard/`: the Bob Profile, a fixed yardstick of learning, reasoning, memory, generalisation and autonomy.

Studies run on rented cloud machines and the creator's computers, never on GitHub. The code is plain Python and NumPy.
