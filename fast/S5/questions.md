# Step 5: does Bob's childhood in C++ give the same Bob as the Python? (FROZEN plan)

**Frozen 14 December 2026, at the creator's word on step 5** ("obviously it would be better", to porting the
childhood). Tag `CPP5-frozen` (Mind Lab). An engineering check, not a brain study: no council round (named), as step 4.
Changes after this go into `amendment.md`, never here.

## Why
Step 5 moved BEST's childhood (V2-8: W3r's RM run with MoveVIN and balanced bump lessons; the parent until 2.4M, Y,
FR and the replay, the kept copy CS) into C++ (`fast/life.cpp` `run_child`, driven by `fast/cchild.py`). Over 30k steps
it repeats the Python exactly (`check_child_pc_30k.log`: the same lives, the same update counts, numbers equal to
3.6e-15). Over a whole childhood the two part by rounding chaos, as the Python already does between Windows and Linux,
so the only fair test is statistical: do the grown-up Bobs come out the same?

## Design
Grow BEST seeds 1-16 in C++ (4M steps, the full recipe, snapshots at 2.4M-3.6M as the Python, the same lands and random
streams). The Python side is V2-8's own BEST, seeds 1-16 (`brain_v2/V28/output/BEST_CS_{seed}.npz`, the kept copies).
**Both sets of kept copies are tested now with the same test code** (W3r's own test lives, `w3i.test_all`, the C++
planner; the reflexes on), so only the childhood's engine differs. Outputs in `fast/S5/output/`. Machines: whichever is
free (the clouds stop 18 Dec; the PC at Idle while the creator is around); each record names its machine.

## Measures (per seed, 50 lives each)
Fresh-land survival (Bob's fresh lands 910001-050, W3r's primary and V2-8's primary B) and test-land survival (W3's
lands 900001-050).

## Primary (equivalence)
**Fresh-land survival of the kept copy: C++ − Python, paired by seed, 95% bootstrap interval over the 16 seeds (10,000,
generator 0), entirely inside ±0.03** (V2-8's own no-loss margin).

## Secondaries (descriptive)
Test-land survival (±0.03); the kept copy's training measure (cs_best: the mean life length over its 200k window) and
its step; the update counts (A2C, copy, Y, replay); lives in training; speed per childhood on each machine.

## Expected (the assistant, before data)
Equivalence holds: 80% (BEST's fresh-land survival is near its ceiling, 0.99, with little spread).

## If it fails
The C++ childhood is not used for new studies until the cause is found; studies keep the Python childhood with the
C++ planner.

## Method
The check before data (`check_child.py`: passes on the PC; each other machine's log before it runs a childhood); the
analysis (`analyse_s5.py`) committed before data; a blind recompute by a fresh session from the raw files.
