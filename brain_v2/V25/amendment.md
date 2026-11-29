# V2-5 implementation notes and clarifications (A1), recorded 2026-11-29 10:53 EST, before any study data

None changes an arm, a measure or a threshold of the frozen plan. Each is how the plan was built, stated openly.
1. **The recipe.** The RMS walkers were made by W3r's RM run (W3n's HR body with both reflexes, plus W3r's meaning
   table, the scripted parent until 2.4M, the Y and replay parts, the kept copy). The plan's "W3n's HR recipe" names
   the same recipe family; RM is used, so the new childhood differs from RMS's only in the world and the goal part.
   Check 1 therefore compares with RM's training (`checks_v25.log`).
2. **The test brain** is each run's kept copy (CS), as RMS is RM's kept copy. The walker at the end of 4M steps is
   tested as one more snapshot ("end"), beside 1M, 2M, 2.4M and 3M.
3. **Hand steps** happen right after each walker move, inside the world, so meals won by hand steps count in that
   move's reward (V2-2's rule: a move's reward is the drive change until the next walker move).
4. **Test lives** use the same world and step order as the childhood. V2-2's own life loop ordered the hand step
   before the walker's move, so comparisons with V2-2's adult walkers and its GUIDE-REFLEX reference (same lands) are
   read with that difference in mind; the retirement test is kept as written.
5. **Home lands** are V2-3's 910001-050 (the same lands as V2-2's plain-land test), against V2-3's FROZEN files.
6. **The pilot's two purposes** (timing and the logs) were served by the smoke runs on seed 1 (`checks_v25.log`), which
   are not study data and are not reused; no separate 400k pilot.
7. **Check 1** is a same-machine comparison: across machines the weights differ at about 1e-16 (recorded before).
