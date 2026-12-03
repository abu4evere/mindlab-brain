# V2-8 implementation notes (A1), recorded 2 Dec 2026, before any study data

None changes an arm, a measure or a threshold of the frozen plan (`questions.md`, tag V28-frozen).

1. **The recipe.** Each run is configured as W3r's "RM" (`w3r.configure("RM", seed)`, the run "RM": every setting and
   random stream of the recipe is RM's, including the parent, the replay, the kept copies and the W3 snapshot tests at
   2.4M-3.6M); only the brain class differs (BEST: W3p's BumpVIN; NOBUMP: MoveVIN) and, for BEST, the world's bump
   lessons. Files are named by the arm (`output/BEST_CS_{seed}.npz` is the kept copy tested). Check 1 confirms that this
   path with DriveVIN and no bumps trains RM bit for bit.
2. **The bump lessons in W3r's world** are W3p's rule unchanged (each attempted move while training, the 3 x 3 patch
   of the map **as the brain sees it**, i.e. the meaning table's predictions, and whether the move happened; balanced
   batches of 64, learning rate 0.05). Check 2 confirms the same code reproduces W3p's MBb training on W3n's world.
3. **Tests** are V2-7's battery (`brain_v2/V27/v27.py`, unchanged) in W3r's world (RMW), on the kept copies: BEST with
   the colour table plain (the primaries) and with the surprise rule (BESTs), NOBUMP plain. The references are V2-7's
   own files for RM (RMS), RMs and the RMW controls (RAND, GREEDY), not rerun.
4. **Primary A:** per seed, V2-7's R2 success in the planner column (reflexes off), BEST − RM, seeds 1-16 paired.
   **Primary B:** fresh-land survival = V2-7's BARE test, body column, undisturbed (lands 910001-050, reflexes on; for RM
   this is W3r's primary, 0.859), BEST − RM, lower end above −0.03. Bootstrap: 10,000 resamples of seeds, a fresh
   generator seeded V28_SEED 20261203 for every interval, percentiles 2.5 and 97.5.
5. **The ablation:** BEST − NOBUMP on seeds 1-8, paired, on the same two measures.
6. **The Bob Profile secondary** is read from the battery's equivalent tests (R2, R5d, M2 and M2E, DENSE for G2, BARE
   planner for A5s, LIFE_TEST lifespan for L2, CONFLICT for A2), side by side with RM; the Bob Profile's own scorer is
   built for W3's brains and is not rerun.
7. **The Levin profile** uses analyse_v27's rules unchanged (items 16-18 and 20 of V2-7's amendment), with V2-7's RMW
   controls.
8. **The filter gap** (W3p's measure: the filter's "can I enter here?" at walls and at open places, memory fully known,
   the 50 test lands, W3r's probe history in the table) for BEST and NOBUMP; MBb's own value from W3p (0.970) is cited.
9. **BEST against MBb** (seeds 1-8) is descriptive only (different worlds).
10. **Machines:** Oracle, Google and the second PC (desktop-b9pa260, Windows, Ryzen 5 5600; W3k's machine guard allows
    it); each run records its machine. A run that stops resumes from its checkpoint.
11. **A wiring fix, 2 Dec 2026, before any test data.** `v28.py job` trains first, which leaves the arm's brain class
    installed; V2-7's `setup` then loaded RM's reference brain into that class and stopped ("Wp is not a file in the
    archive"), so every finished job failed at its first test (Google NOBUMP 6; PC BEST 15-16, NOBUMP 7-8). `test()`
    now puts DriveVIN back first. Training is untouched (the kept copies were saved before the tests); finished runs
    get only their tests (`runner.py` lines "test AGENT SEED"; a job would train again from the start, since a finished
    run's checkpoint is removed). No arm, measure or threshold changes.
12. **Six runs moved to the second PC, 2 Dec 2026 (to finish sooner), before any of their test data.** Oracle ran 16
    runs on 8 cores, about half the PC's speed per run. BEST 4, 5, 6, 8, 9 and 10 were stopped on Oracle at about step
    2.85M and resumed on the PC from their checkpoints at the 2.8M snapshot (`jobs_pc2.txt`); the steps after the
    checkpoint were discarded and are re-trained on the PC. Oracle's copies of their files are kept in
    `output/moved_to_pc/` (not used). Both machines pass W3k's machine guard; each run's machine record lists both. **Not bit for bit:** BEST 4's first
    line after resuming (step 2,819,157) has the same lives and survivals as Oracle's but weight norms differing in the
    16th digit (Oracle Ws 4.028515047799013, PC 4.028515047799014), so a moved run's later steps may drift from what
    Oracle would have produced; it is still a valid run of the same recipe, and the move is marked in the findings. Their tests run on the PC, not in Oracle's list. No arm, measure or threshold changes.
13. **The second PC lost power, 3 Dec 2026 (~04:50 UTC; electricity cut in Uzbekistan), before any result was read.**
    (a) BEST 4, 5, 6, 8, 9 and 10 restart on **Oracle** from Oracle's own 2.8M checkpoints (kept in
    `output/moved_to_pc/`, copied back; `jobs_oracle2.txt`): the same machine as their first 2.8M steps, so they are
    Oracle's runs as first planned and item 12's caveat no longer applies to them. The PC's partial copies of these six
    are not used. (b) BEST 15, 16 and NOBUMP 7, 8 trained only on the PC; backups train from the start on **Google**
    (`jobs_google_backup.txt`). Rule fixed now: if the PC returns with these four runs and their tests complete when the
    analysis starts, the PC's originals are used; the Google backups are used only if not, and the findings say which.
14. **The PC came back, 3 Dec 2026 (~06:30 UTC).** Its six test files (BEST and BESTs 15-16, NOBUMP 7-8) held 13 of 15
    tests each, every one with both columns (V2-7's battery saves after each whole test); the last two (BELIEFS, HANDS)
    and the filter gap run on the PC from where they stopped. Under item 13's rule these PC originals are used; the
    Google backups are stopped once these finish. The PC's partial copies of the six moved runs stay unused there.
