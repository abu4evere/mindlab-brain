# CC1 findings: the ceiling check (9 Dec 2026)

Plan `questions.md` (CC1-frozen, the creator's "ok go ahead"). Code `cc1.py`; numbers `output/analysis.md`. Tests only;
run on the laptop. (A slip in the frozen script: when SCRIPT and RAND both score 0 the share is undefined, and the
printed reading said "both"; the reading for those rows is given below by hand. Recorded, nothing else changed.)

| world | Bob | RAND | SCRIPT (the hand-written "ceiling") | brain share | reading |
|---|---|---|---|---|---|
| home | BEST 0.978 | 0.020 | 0.960 | **1.02** [0.97, 1.09] | Bob is at the ceiling: the home body is used up |
| H (hungry) | BEST frozen 0.249; FREE 0.698 | 0.000 | **0.000** | undefined | Bob is far above the "ceiling" |
| PN (hungry + tiles) | BEST frozen 0.220; STALE 0.586 | 0.000 | **0.000** | undefined | Bob is far above the "ceiling" |

1. **At home the body is the limit.** Bob survives as well as the forager that knows every colour for free (share
   1.02). No brain can do much better in this body and world.
2. **In the hungry worlds the hand-written forager dies every time** (lifespan about 470 steps, 4.4 meals per 100 where
   5.0 is break-even). It was written for the normal body; it waits too long to eat. Bob, especially after adult
   learning (0.70, 0.59), beats the best brain we ever wrote by hand. So in those worlds we have **no ceiling**: the
   check cannot say how much room is left.
3. **Crafter** (from CX3): random moves score about as well as Bob, the sign of a body/interface ceiling.

## What it means
- Home and Crafter: the body is the limit, so more brain work there will show little.
- Hungry worlds: the brain has already outgrown our hand-written knowledge; to know how much room is left we need a
  true upper bound, e.g. an "oracle" forager that sees the real food everywhere and plans perfectly (tests only).

## CC2 (10 Dec 2026, the creator's "ok"): an oracle ceiling for the hungry worlds (`cc2.py`, `output/analysis_cc2.md`)
An ORACLE forager that sees the true world (every full food cell, the real walls, the shelter) and follows fixed eat
and rest rules **survives every life in both hungry worlds** (1.000; 5.4 meals per 100 steps, above the 5.0
break-even). So the hungry body allows full survival. Bob's share of the gap between random moves and the oracle:
| world | Bob | brain share [95%] | reading (CC1's thresholds) |
|---|---|---|---|
| H | BEST frozen 0.249 | 0.25 [0.20, 0.30] | brain is the limit |
| H | FREE adult learner 0.698 | 0.70 [0.64, 0.76] | on the line: mostly brain |
| PN | BEST frozen 0.220 | 0.22 [0.17, 0.27] | brain is the limit |
| PN | STALE adult learner 0.586 | 0.59 [0.51, 0.66] | brain is the limit |
Limit: the oracle sees everything (including food Bob has never seen); part of the gap is information Bob can't have,
so the true room for a brain with Bob's senses is somewhat smaller than these shares suggest.

**Overall:** home and Crafter: the body is the limit. Hungry worlds: the brain still has real room (30-40% of the gap).
