# fast/: Mind Lab in C++ (started 13-14 December 2026, at the creator's word)

The creator: "first what we using right now mindlab and brain everything i do not think we should rewrite acl right now".
ACL stays in Python. Studies already running keep their Python code; new studies may use this engine once step 4 passes.

## What is here
| file | what |
|---|---|
| `bobcore.cpp`, `bobcore.py` | Step 1: Bob's planner (MoveVIN / MoveVINA: plan and backprop) in C++, swapped in with `bobcore.install()` |
| `rng.hpp` | numpy's PCG64 and its `random`, `choice` and `integers` draws, bit for bit |
| `life.cpp`, `lifecore.py` | Step 2: a whole training life (the world's 7 layers, both reflexes, the meaning table, seasons, V2-23's trace memory, A2C, bump lessons); step 3: the test life (V2-20/V2-15 measures, conditions, clamps) |
| `ctrain.py`, `ctest.py` | V2-23's `train` and `test` on the C++ life: the same lands, calendars, colours, random streams and output files |
| `build.py` | `python build.py` (g++ -O3 -march=native -ffp-contract=off; on Windows MSYS2's g++ at D: or E:) |
| `check_bobcore.py`, `check_life.py`, `check_tests.py` | the checks against the Python, one per step |
| `diag_divergence.py` | where a long Python and C++ training part, life by life |

## The checks (logs `*_pc.log`, `*_<host>.log`)
- Step 1 (planner): values within 1.4e-13; choices differ only at exact ties (gap 7e-15); gradients within 1e-14;
  a 20k-step training identical. 3/3 on the PC, Oracle, Google and the Uzbekistan PC.
- Step 2 (life): world and reflexes identical step by step (26,340 steps, map difference 0); ONE and MULTI 20k-step
  trainings identical (same lives, weights within 6e-14).
- Step 3 (tests): V2-23's tests, 19 condition/clamp jobs x 4 lands = 76 rows, every field equal (largest float
  difference 8e-17).

## Long runs part, by rounding (14 Dec 2026; `check_life_pc_200k.log`, `diag_divergence_ONE_pc.log`)
Over 200k steps the Python and C++ trainings end with different lives (ONE 154 vs 153). The diagnosis, life by life:
the actions, life lengths, random streams and the hunger memory stay identical for 80 lives (102,569 steps); only the
brain's numbers differ, growing smoothly from 8e-13 (life 20) to 4e-8 (life 80), about 40x per 20 lives, with no jump;
near life 100 the difference tips a random choice and the lives part. That is rounding chaos: numpy hands some sums
to BLAS, which adds in another order than this code, and learning amplifies the last bits. The same happens between
Windows and Linux in Python (the project's rule: machines do not train bit-identically; record each run's machine).
So the C++ engine counts as another machine: short runs are checked for identity, long runs by step 4.

## Step 4: done (14 Dec 2026, `S4/findings.md`; blind recompute matches)
V2-23 repeated in C++ on the PC against V2-23's Python output: ONE's onset energy C++ − Python W −1.05 [−2.30, +0.14],
SHORT +1.32 [−1.61, +4.40], both inside ±5: SAME RESULTS. 9 of 10 secondaries inside (SLOW SHORT's lower end −5.04).
V2-23's verdict is the same on both engines. The engine may be used for new studies, recorded as its own machine;
every arm of a study on the same engine.

## Speed (the PC, 20k training steps)
Pure Python 46 s; Python with the C++ planner 11 s; the C++ life 3.7 s (about 12x). Tests about 7x faster than
Python with the C++ planner. A 1M-step training: about 3 minutes on the PC.
