# V2-8 findings: Bob from his best parts (3 December 2026)

**Plan:** `questions.md` (frozen 2 Dec 2026, tag V28-frozen, the creator's sign-off "go ahead"), round-table
`roundtable_v28_2026-12-02.md`, implementation notes `amendment.md` (items 1-14; 11-14 written during the runs, each
before the data it touches was read), checks `checks_v28.log` (5/5 PASS), frozen analysis `analyse_v28.py` (committed
before data).
- **Runs:** 24 brains of 4M steps (BEST seeds 1-16, NOBUMP 1-8) on Oracle (16), Google (4) and the second PC (4), then
  V2-7's battery on each (BEST, BESTs, NOBUMP: 40 test files) and the filter gap (24). Data complete (`output/`).
- **What went wrong on the way (amendment 11-14):** the first tests crashed on a wiring bug (fixed, tests rerun, training
  untouched); six runs were moved from Oracle to the PC to finish sooner, then the PC lost power (an outage in
  Uzbekistan), so those six were restarted on Oracle from Oracle's own 2.8M checkpoints: they are Oracle's runs as first
  planned, with Oracle machine records only. The PC's own four runs (BEST 15-16, NOBUMP 7-8) and their tests survived the
  outage intact and are the ones used; the Google backups of them were stopped unused.
- **Blind recompute** by a fresh subagent that never saw the analysis script or its outputs (`recompute_v28_blind.md`):
  both primaries, the ablation, the surprise-rule and colour-swap numbers, the filter gap and every Levin verdict agree.

## Answer: yes. The new Bob keeps MBb's detours and keeps (in fact improves) the learned meanings. Best parts: both.

| | BEST (new Bob) | RM (current Bob) | difference [95%] | seeds | verdict |
|---|---|---|---|---|---|
| **A. Detours** (R2, planner alone) | **1.000** | 0.278 | **+0.722 [+0.681, +0.760]** | 16 up, 0 down | PASS (lower end > 0) |
| **B. Fresh lands** (colours dealt anew, body on) | **0.986** | 0.859 | **+0.128 [+0.090, +0.168]** | 16 up, 0 down | PASS (lower end > −0.03) |

Prediction before data: A about 75%, B about 65%, both about 55%. Both held, and B is a gain, not just "no loss".

1. **The bump lessons are what carry the detours** (the ablation, seeds 1-8). The same brain without bump lessons
   (NOBUMP) finds the detour in 0.441 of cases; with them 1.000 (**+0.559 [+0.427, +0.701]**, 8 of 8 seeds). On fresh
   lands the lessons add a little (0.990 vs 0.972, +0.018 [+0.003, +0.035]). The mechanism shows directly: BEST's "can
   I enter here?" filter says yes to open cells 0.994 and to walls 0.043 (gap **0.951**, W3p's MBb: 0.970); NOBUMP's
   filter barely tells them apart (0.753 vs 0.707, gap 0.046). Learned meanings did not get in the way: the filter
   learned walls from bumps even though the map it reads is the meaning table's guess, not the truth.
2. **The brain now survives without the body's help.** With the reflexes off, on fresh lands, BEST survives **0.824**
   against RM's 0.274; on denser lands 0.712 against 0.075; mean lifespan 2,385 against 1,260 steps. V2-7 found that
   the reflexes hid the current Bob's brain; this brain stands without them. (Body on, the reflexes still lift every
   brain near the ceiling.)
3. **Needs are followed as well as before or better:** choosing the larger of two needs (conflict, planner alone)
   0.970 against 0.530.
4. **The Levin profile (planner alone):** BEST reaches **level 2 on the map** (R2, BLOCK, DENSE) and **in needs**
   (CONFLICT, DEVAL), the profile V2-7 found only in MBb, now in a Bob who also learns meanings. Body: no (turned keys
   still 0 for every seed; faster metabolism partly). Hands: no (fails the floor, as every brain). Beliefs (whole
   body): provisional, **even without the surprise rule** (see 5).
5. **The mid-life colour swap** (wall and food colours exchanged halfway through a life, body on): BEST survives
   **0.901 without the surprise rule** (RM 0.226) and 0.985 with it (RMs 0.851). The new planner is far less fooled
   by a wrong belief; the surprise rule still helps (+0.084 [+0.071, +0.096]).
   **The one place BEST is worse:** with the reflexes off, under the swap, BESTs survives 0.092 against RMs's 0.129
   (−0.036 [−0.070, −0.004]). Both are low; a swapped world without the body's reflexes is still nearly fatal.
6. **On fresh lands the surprise rule changes nothing** (BESTs − BEST exactly 0.000, identical life by life): the colours
   never change there, so nothing triggers it. It matters only when a belief is contradicted (point 5).
7. **Memory erased** (M2E) is the one Bob Profile test with no gain (0.458 vs 0.474, −0.016 [−0.051, +0.019]): a Bob
   who forgets his map is no better at rebuilding it.
8. **Reach (descriptive):** BEST holds about 1.0 up to 20 steps, where RM has fallen to about 0.5; both halve at about
   25 (thin data beyond 20: 3 or fewer cases per seed). The light cone did not get longer; what lies inside it got much
   more reliable.

## Secondary: BEST against MBb (seeds 1-8; descriptive, different worlds)
The meaning world costs the planner nothing on R2 (both 1.000) or the needs tests, and something on long detours (R5d
0.672 vs 0.875), denser lands (0.728 vs 0.948), faster metabolism (0.425 vs 0.718) and reflexes-off fresh lands (0.818 vs
0.988). Learning what colours mean, rather than being told, is not free; but it is far cheaper than the current Bob's
gap to MBb.

## What it means
- **The frozen plan's reading for "both kept": BEST becomes the main Bob for every later study** (the adult-learning
  fix next, then the light cone and grown goals).
- Parts that each worked alone did combine; the bump-trained filter is the piece that matters, and it works through
  learned meanings.
- Unchanged by this study (named in the plan's limits): BEST still has the written reflexes and a written parent in
  childhood; it does not learn as an adult (turned keys 0); its reach is still about 25 steps.

## Files
`output/tests/RMW_{BEST,BESTs,NOBUMP}_{seed}.json`, `output/tests/FILTER_{BEST,NOBUMP}_{seed}.json`,
`output/analysis.md/json` (frozen script), `recompute_v28_blind.md` (independent), kept copies `output/{ARM}_CS_{seed}.npz`.

## Correction (3 Dec 2026, appended)
Point 4 and "What it means" cite turned keys 0 as "no adult learning". As V2-7's correction says, ROTATE runs with
learning off and the brain's moves are wired to fixed directions, so it cannot show adult learning either way. BEST's
lack of adult learning rests on V2-2 to V2-6, not on ROTATE.
