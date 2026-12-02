# V2-7: The Levin test. How goal-directed is Bob, by perturbation? (FROZEN)

**Frozen** 2 Dec 2026 (tag V27-frozen) with **the creator's sign-off** in chat: "sign off". The plan is draft v2 below, unchanged except this header and the last section. Any implementation detail not fixed below is recorded in `amendment.md` before any study data.

v2 adds the round-table's changes (`roundtable_v27_2026-12-01.md`; GPT, Gemini, DeepSeek, Grok) and V2-6's result.

**Why.** The creator asked Dr. Michael Levin (office hours, 1 Dec 2026) how to tell an agent's own goals from goals given
to it indirectly. His answer, from the creator's memory and in line with his published method ("Perturbation reveals
competence", "Competency in arbitrary spaces"; Fields & Levin 2022): no sure test is known; test flexible goal pursuit by
**perturbation** (obstacles, novel conditions, altered components) and in **other spaces and worlds**, not only ordinary
movement. William James's test: the same goal reached by different means when the usual way is blocked.
The creator's order (1 Dec): V2-6 (done: the adult learner did not learn a new input), then this test, then "Bob from
his best parts", then fixing adult learning.

**Question.** Where are our brains on the first rungs of the goals ladder?
- Level 1: reaches the goals built into its body (food, rest) in ordinary lives.
- Level 2: still reaches them, **by new means**, when the world, the way or its own parts are disturbed.
(Levels 3-5, forming, ranking and resetting its own goals, need new parts: later studies.)

**Tests only. No training, no new brain.** Each brain is tested in its own world, against itself undisturbed.

## Brains (kept copies, as tested before)
- **RMS** (the current Bob: W3r's RM, DriveVIN with the meaning table; seeds 1-16), with and without V2-1's surprise rule.
- **MBb** (W3p: MoveVIN that learns walls from its bumps; seeds 1-8): the detour brain, not yet in the main Bob.
- **HR** (W3n, the older brain), as a reference where its tests already exist.
- Controls on every test: the Script (ceiling), random (floor), greedy (detours), and **reflexes only** (the body's
  reflexes with random brain moves). "The best control" below = the better of reflexes-only and greedy.

## The tests: Bob's spaces x Levin's three perturbations, each with a sham
| space | perturbation | test | sham (same moment, nothing that matters changes) | status |
|---|---|---|---|---|
| map | obstacle | R2 detours (path 5+), R5d long detours (move away 10+) | goal in the open at the same distance | exists |
| map | obstacle, live | **blocked on the way:** while walking to known food, a wall appears on the route | a wall appears off the route | new |
| map | novel conditions | denser lands (G2), bigger 21 x 21 lands, an unseen deal of looks | - (compared with home lands) | exists / partly |
| map | the light cone | **reach probe:** known food at path distance 5 to 40 on 15 x 15 lands, and as far as the bigger lands allow (toward 100+; DeepSeek); success by distance | - | new |
| body | novel conditions | **faster metabolism from mid-life** (energy drains 1.5 x): does he eat and rest more often and keep surviving? | the switch at mid-life with drain unchanged | new |
| body | altered components | **rotated moves from mid-life** (each move key turns 90 degrees; inside his horizon, Gemini) | keys relabelled to themselves | new |
| hands | obstacle | the joining operation changes mid-life (V2-1's test B; undisturbed 2.7 chains per life, so the ratio is stable) | the change to an unused operation | exists |
| beliefs | novel conditions | the colour meanings swap mid-life (W3r, V2-1) | two unused colours swap | exists |
| any | altered components | memory erased (M2e); reflexes off (A5s, bare survival) | - | exists |
| needs | conflict | **conflicting needs:** food one way, the shelter the other, both needs high: does he go for the larger deficit? | both at the same distance and deficit | new |
| needs | devaluation | **devaluation, graded and redirected** (GPT, Grok): heading for food, he is made full at 3, 8 or 15 steps from it; does he stop, and does he **redirect to the shelter** when tired? Also reversed (rested while heading home, hungry: does he redirect to food?) | the same moment, no change | new |

**Planner or body?** (Gemini) The needs tests and the belief swap can be passed by construction (drive levels feed the
planner; the surprise rule is written). Each test is therefore also run with **reflexes off**, and results are reported
in two columns: the whole body, and the planner alone. Body or module competence is named as such.

## Measures (per seed the mean over its lives; paired by seed; 95% bootstrap over seeds, 10,000 resamples)
- For each test: success disturbed, undisturbed, sham, and the best control's.
- **Recovery** = (disturbed − best control) / (undisturbed − best control) (Gemini).
- **Changed means:** the share of successful disturbed trials whose route or action sequence differs from the brain's
  own undisturbed route on the same case (GPT, DeepSeek).
- **Level 2 in a space (fixed before data; all must hold):** undisturbed success at least 0.50; disturbed success
  above the best control by at least 0.15 (lower end); recovery lower end at least 0.80; disturbed below sham is
  explained (sham − disturbed lower end below 0.20); changed means in at least half of the successes; and all of this
  in at least two perturbations of that space (DeepSeek).
- Secondary: MBb against RMS on seeds 1-8 on every space (does the detour planner cost anything elsewhere? GPT, Grok);
  the reach probe's distance at which success falls below half, against the planner's 30 rounds and the reward's 23-step
  half-life; the graded devaluation curve (stop and redirect by distance).

## What each result would mean
- **RMS at level 2 in beliefs and hands only** (likely): the current Bob finds new means when his knowledge or recipe
  changes, but not when his way is blocked; "Bob from his best parts" with MBb's planner is the next build, provided
  MBb costs nothing in the other spaces.
- **The reach probe halves near 20-30 steps:** Bob's light cone is short in space as well as time; a goal study must
  first grow it.
- **Needs and devaluation pass with reflexes off:** the planner itself follows current needs (goal, not habit), even
  though the goals are built in.
- **Rotated moves fail** (expected: the frozen brain cannot relearn its own body): the measure of how much a fixed,
  non-learning adult can adapt; it links to V2-6's finding that the adult learner is the bottleneck.

## Checks before data (all must pass)
1. Each new test reproduces the brain's ordinary life exactly when the perturbation is switched off.
2. Each perturbation and sham happens as specified (positions, steps, amounts), checked on instrumented cases.
3. Determinism; the controls behave as expected (Script near 1, random near 0).
4. The bigger lands: the planner runs on them as built (or the reach probe stays on 15 x 15, recorded before data).

## Compute
Tests only: about a day on this PC (8 at once) or the cloud. It does not depend on the cloud credits.

## Expected (the assistant, before data)
RMS at level 2 in beliefs (about 75%), in hands (about 55%), on the map (about 10%); MBb on the map (about 70%); MBb
costs nothing elsewhere (about 60%); needs and devaluation with reflexes off (about 50%); the reach probe halves
before 30 steps (about 55%); rotated moves fail for every brain (about 90%).

## Limits (named now)
- The goals tested are still the ones built into Bob's body: this measures how flexibly he pursues them, not whether
  they are his own (levels 3-5).
- A flexible hand-written agent could pass these tests too (GPT): level 2 is necessary, not sufficient, for goals of
  his own.
- Brains from different worlds are compared by what they keep, not by raw scores; MBb has 8 seeds.
- Levin's answer is reconstructed from the creator's memory; the recording, if it comes, may refine the plan.
