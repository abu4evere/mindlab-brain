# V2-15: The tomorrow test (FROZEN PLAN)

**Frozen** 10 Dec 2026 (tag V215-frozen). **Sign-off: the creator, 10 Dec 2026 (received before 23:09 EST, the clock read when this file was started): "ok go ahead"**, after the
assistant's report of the round-table's verdict and the proposed changes (`roundtable_v215_2026-12-10.md`). The draft
(`questions_draft.md`) is the history; **this file is the binding plan**. Code and the frozen analysis come after this
tag and before any data.

## Question
In a world with a lean season that comes with a warning, does Bob **fill up before it** (eat past his setpoint while
warned), and so survive it? Is it **anticipation** (tied to the warning) or a general habit of eating more? Does a
**longer horizon** (the learner's discount 0.995 instead of 0.97) make the difference?

## Why (short; the draft has the long version)
ACL's people lived hand to mouth and stopped foraging when fed (U1, W1, E9.3). Bob has the same shape: his reward is the
drive below the setpoint (energy 150 of 200); above 150 he feels nothing, so eating more pays only later. His reach
halves at about 25 steps (V2-7); adult learning plateaus at two-thirds of an oracle in the hungry world (V2-14). The
body already has a reserve (energy up to 200), so filling up is possible today.

## The worlds (W3r's home: colours dealt anew on every land, the meaning table, the HR body with both reflexes, normal
metabolism, life 3,000 steps)
- **Winter:** for L steps no food cell is full (cells are not eaten or reset; they become full again when winter ends,
  as their regrowth times allow). L is set by the feasibility pilot below.
- **Autumn:** the 200 steps before a winter. **Food is unchanged in autumn.** The warning is a **season sense** a, a
  fourth body level beside hunger, fatigue and curiosity: a = (steps into autumn + 1) / 200, rising to 1 over each
  autumn, and 0 at all other times (like day length, which real animals use to fatten before winter).
- **World W:** two winters per life at random times drawn from the land's seed: the first winter starts at a uniform
  step in [300, 1300]; the second at a uniform step in [first end + 400, 3000 - L - 50]; each is preceded by its autumn.
- **World U (the anticipation control):** the same two winters (same draw), and two autumns placed independently at
  uniform random times such that no autumn overlaps a winter or another autumn, and **no winter starts within 300
  steps after an autumn ends**. The same sense, the same food, the same lean time; the warning carries no information.
- **Probes (test only, W-trained brains):** **AO**, autumns as in W but no winters; **WO**, winters as in W but no autumns.

## The brain
BEST's kept copies (V2-8), seeds 1-16, surprise rule off, bump lessons on while learning (as V2-9). The season sense
enters the planner's reward map exactly as the other levels do: r = W0 x + s Ws x + f Wf x + c Wc x + **a Wa x** + br,
with **Wa** (1 x 5 x 3 x 3 = 45 numbers) **starting at 0**, so a brain that has not learned ignores the sense entirely
(FROZEN is BEST exactly). The planner's own gamma g keeps learning in every arm, as in V2-9, and is reported.

## Arms (16 seeds each)
| arm | world while learning | learning (1M adult steps; V2-9's FREE rule: BEST's actor-critic, 64-step segments, bootstrapped from the critic at each segment's end, BEST's learning rate) |
|---|---|---|
| FROZEN | none | none (tests only) |
| FREE | W | learner's discount 0.97 (BEST's) |
| LONG | W | learner's discount 0.995 (the future halves about every 140 steps); nothing else changed |
| FREE-U | U | as FREE |
| LONG-U | U | as LONG |
| RULE (positive control, never evidence) | none | FROZEN plus a written rule: while a > 0 and energy < 175, when the body's reflexes do not act, walk to the nearest remembered food. Tests only. It shows whether this body can fill up when told when; it counts for no claim. |
Snapshots at 250k, 500k and 750k steps are saved and tested on W (curves).

## Feasibility pilot (before any brain is trained; pilot lands 999101-999150, never used for tests)
Two fixed-rule oracles that see the true world (CC2's oracle; its rest rule): **O-FED** walks to food only when energy
is below 150; **O-FILL** does the same outside autumn and walks to food whenever energy is below 175 in autumn. Both
sense the season the same way Bob does. FROZEN = BEST seeds 1-4 on the same lands. For L in {150, 165, 180, 195, 210},
in world W: choose the **smallest L** at which O-FILL survives both winters in at least 0.90 of lives, O-FED in at most
0.50, and FROZEN (mean of seeds 1-4) in at most 0.50. If no L qualifies, the study stops and returns to the creator.

## Measures (per seed, mean over 50 test lives; paired by seed; 95% bootstrap over 16 seeds, 10,000 resamples)
Test lands: W 996001-996050, U 995001-995050, AO and WO on the W lands (996001-996050), home 910001-910050.
- **Primary 1, fill-up:** mean energy at winter onset (over winters reached alive), in W. **LONG - FROZEN**, lower end
  above **+10**. (FREE - FROZEN reported the same way.)
- **Primary 2, anticipation:** the **season signature** = (share of meals eaten at or above the setpoint while a > 0) -
  (the same share while a = 0), each arm tested in its own training world. **LONG - LONG-U**, lower end above 0.
  (FREE - FREE-U the same way.)
- **Primary 3, it matters:** share of lives alive at the end of the second winter, in W. **LONG - FROZEN**, lower end
  above 0. (FREE - FROZEN the same way.)
- **The study's YES for LONG = Primaries 1, 2 and 3 all pass.** The same reading for FREE is secondary.
- **Probe check (key secondary):** in AO, energy at the end of each autumn, arm - FROZEN (fills up after a warning even
  with no winter); in WO, energy at winter onset, arm - FROZEN (should not rise before an unwarned winter). Anticipation
  is supported when AO's gain is above 0 and larger than WO's.
- **No-loss gate:** home fresh-land survival (body on) arm - FROZEN, lower end above -0.03; A5s (reflexes off) and R2
  (detours, planner alone) lower ends above -0.05 (V2-9's battery).
- **Learning curves:** Primary 1 at 250k / 500k / 750k / 1M. If an arm's Primary 1 still rises between 750k and 1M
  (the 1M value minus the 750k value has a lower end above 0), a NO for that arm is read as **inconclusive**, not
  "cannot".
- **Descriptive:** the RULE control's Primaries 1 and 3; Wa's size; the planner's gamma; the oracles' numbers; deaths
  before the first winter; winters reached alive.

## Predictions (written before data)
FREE fills up (Primary 1): about 25%. LONG fills up: about 40%. If LONG fills up, it is anticipation (Primary 2): about
50%. LONG's full YES: about 20%. RULE fills up and survives better than FROZEN: about 85%. No home loss for FREE: about
75%; for LONG: about 55%. Risk recorded: V2-6 found a new input not learned even when it paid (before V2-9); a NO may
repeat that, which the RULE control and the curves help read.

## Machines
Training on the Oracle VM (16 at once) and the Google VM (8); tests on both. The laptop runs only the checks. Never
GitHub. Each run records its machine. Everything is downloaded as it finishes, before about 15 Dec.
