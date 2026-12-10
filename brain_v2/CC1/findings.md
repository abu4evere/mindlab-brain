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
