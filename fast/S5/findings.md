# C++ step 5 findings: Bob's childhood in C++ gives the same Bob (final, 15 December 2026)

Plan `questions.md` (CPP5-frozen); frozen analysis `analyse_s5.py`; blind recompute `recompute_s5_blind.md` (a fresh
subagent, blind to the analysis script): **matches every number**.

## Answer: SAME
16 BEST childhoods grown in C++ (Oracle seeds 1-10, Google 11-16) against V2-8's 16 Python BEST childhoods, both kept
copies tested now with the same code (50 lives per seed per land):

| | C++ | Python | C++ − Python [95%] |
|---|---|---|---|
| fresh-land survival (primary, margin ±0.03) | 0.980 | 0.986 | −0.006 [−0.016, +0.000] |
| test-land survival | 0.974 | 0.978 | −0.004 [−0.010, +0.000] |

Survival is identical on 14 of 16 seeds; the whole difference is two seeds (14 and 15, at most 0.06 each), as expected
from rounding chaos over 4M steps.

## Also
- Short runs are identical step for step (30k and 200k steps: the same lives, every update count, numbers to 4e-15)
  on the PC, Google and Oracle (`check_child_*.log`).
- **Speed:** a whole 4M-step childhood took about 26 minutes on Oracle (the Python recipe took 10-18 hours per childhood
  there); 3.0-3.4x faster than the Python with the C++ planner.

## What it means
Bob's childhood may be grown in C++ for new studies (each run's machine recorded; every arm of a study on the same
engine). V2-26 uses these brains.
