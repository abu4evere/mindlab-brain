# V2-22 notes (A1), recorded 2026-12-13 12:38 EST, before any study data

1. **Code:** `v222.py` (the spawn law, training = V2-9's FREE life_train copied with logging hooks only, frozen tests
   using V2-21's reader), `checks_v222.py` (8/8 PASS, `checks_v222.log`), `analyse_v222.py` (frozen; smoke-tested on
   stand-in random files in a scratch folder, not data).
2. **The frontier is read from Bob's own map everywhere** (training exposure, the cost world, the tests): in W3r's world
   the wall, food and shelter channels of his map come from the colour meanings he has learned, not from the truth.
   The first version of `frontier_mask` read the true walls; check 5 caught the mismatch before any data and it was
   changed to read `obs_map()` (the plan's definition: "Bob's own map").
3. **Check 3** was rewritten before data: a random walker dies too early to see the land, so every spawn cell looked
   equally stale; with BEST living whole lives, EDGE spawn cells are staler than RANDOM-FOOD's (0.42 vs 0.19).
4. **Calibration** (`output/calib.json`, the PC, before data): eaten share EDGE 0.454, RANDOM-FOOD 0.611, both >= 0.30,
   so the interval stays 50. The two food arms differ in how much of the extra food Bob eats; meals per arm are logged
   and reported beside every result (DeepSeek's point; the plan's rule matches on the threshold only).
5. **Checkpoint names in short runs:** the B snapshots are named by thousands of steps (B50, B150 in the real 250k runs).
6. Runs: Oracle (seeds 1-11) and Google (seeds 12-16), all three arms per seed on the same machine.

# A2 (appended 2026-12-13 18:27 EST, after the runs; a correction of the record, not of the plan)
- A1.6 said "Oracle (seeds 1-11)". In fact **Oracle ran seeds 1-10, Google 12-16 and the creator's PC seed 11** (all three
  arms and their tests on User-PC, Windows); the launch is in WORKLOG (13 Dec 12:43). Every arm of a seed ran on one
  machine, so the pairing holds. Found by the blind recompute.
