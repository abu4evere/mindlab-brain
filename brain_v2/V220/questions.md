# V2-20: Does preparing for tomorrow hold up? (FROZEN PLAN)

**Frozen** 12 Dec 2026 (tag V220-frozen). **Sign-off: the creator, 12 Dec 2026 (received before 22:04 EST, the clock read
when this file was started): "before you launched it write full handoff ... so first run it then write everything"**,
after the assistant's report of the round-table and the proposed changes (`roundtable_v220_2026-12-12.md`). The draft
is the history; this file binds. Code, checks and the frozen analysis come after this tag and before any data.

## Question (zero-shot transfer of frozen brains; not the robustness of the learner)
Do V2-17's trained Bobs (ANTIC2R, and ANTIC2 beside it), with no further training, still fill up before winter and
survive it better than untrained Bob and plain learners when winters are **longer**, come **three times**, or food is
**scarcer**? And how does preparing change with a **shorter warning**?

## Conditions (world W otherwise; memories and brains frozen; new test lands)
| condition | change | lands |
|---|---|---|
| **LONG** | winters of 180 steps (W: 165) | 994001-994050 |
| **THREE** | three winters of 165: first at a uniform step in [300, 800], second in [first + 165 + 400, first + 165 + 700], third in [second + 165 + 400, 3000 - 165 - 50]; each after its autumn | 993001-993050 |
| **SPARSE** | food regrowth time x 1.5 all life (rounded), winters as W | 991001-991050 |
| SHORT (separate) | the warning (autumn) lasts 100 steps (the sense rises 0 -> 1 over 100), winters as W | 992001-992050 |
| SHORT-AO / SHORT-WO | SHORT with autumns but no winters / winters but no autumns | 992001-992050 |

## Arms (16 seeds; saved brains, tests only)
FROZEN (BEST), RULE (FROZEN + "walk to food while warned", V2-15), FREE (V2-15), ANTIC2 and ANTIC2R (V2-17, memories
frozen as at their tests).

## Measures (per seed mean over 50 lives; paired by seed; 95% percentile bootstrap over the 16 seeds, 10,000 resamples)
For **ANTIC2R** in each of LONG, THREE, SPARSE:
- **P1:** energy at winter onset (pooled over winters reached alive), ANTIC2R - FROZEN, lower end above 0.
- **P2:** the same, ANTIC2R - FREE, lower end above 0.
- **P3:** share of lives alive at the end of the last winter, ANTIC2R - FROZEN, lower end above 0.
- **HOLDS = P1, P2 and P3 pass in all three conditions.** Each condition is also reported alone.
**SHORT (separate):** P1-P3 in SHORT; probes: autumn-end energy in SHORT-AO and winter-onset energy in SHORT-WO,
ANTIC2R - FROZEN, and (AO gain - WO gain) (anticipation if AO gain > 0 and > WO gain); h and energy in the warning.
**Secondaries:** the same for ANTIC2; calm-time energy (steps with no warning, not in winter, no winter within 300
steps) vs FROZEN (no chronic overeating); share of the written rule's gain closed, (ANTIC2R - FREE) / (RULE - FREE) on
P1 and P3; THREE: winters reached and energy at onset per winter (1, 2, 3); P3 vs FREE; h late warning vs calm.

## Predictions (before data)
LONG holds 80%, THREE 75%, SPARSE 60%; HOLDS overall 40%. SHORT: ANTIC2R fills up above FROZEN 55%; anticipation by
SHORT probes 45%.

## Machines
Oracle (16 at once) and Google (8 at once); the saved brains are copied from the laptop's committed outputs. Never
GitHub. Download before ~15 Dec.
