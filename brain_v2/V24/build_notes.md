# V2-4 build notes (28 Nov 2026, EST), written before any main-run data

How `v24.py` turns the frozen plan (`questions.md`) into code. These are readings of the plan where it leaves a detail
open, fixed here before any data; none changes a measure or a threshold.

- **Reuse.** `v24.py` imports V2-3's `v23.py` unchanged (worlds, the walker, returns, test lives, the Bob Profile wiring).
  The training loop is V2-3's, copied, with the sleep payments added; the training stream is V2-3's
  (`default_rng([20261201, seed, 7])`, lands 80,000,000 + 1000 x seed + life), so FREE and every new arm see the same lands.
  Check 1: with dose 0 the new loop gives V2-3's FREE bit for bit. Check 10: FREE seed 1 retrained to its first log row
  gives V2-3's drift exactly (that row is at step 102,533; the plan's "102,042" was a misreading of the log, the check
  compares whatever the first row is).
- **Asleep** = the sleep reflex is on and the walker stands on the shelter. A payment is made on the first step of each
  sleep (not every step of it) and at the end of every life; at most 64 updates per payment, the rest carried.
- **Notebook rule (stratification).** Lives in order (lands 84,000,000 + 1000 x seed + i, i = 0, 1, ...); the first 5,000
  hard states (a reflex overrode the brain's move, or E < 40) are kept; every other state, including hard states past
  the 5,000th, enters a uniform reservoir of 15,000 (`default_rng([20261204, seed])`); recording stops after the first
  life by whose end 5,000 hard states are held and 15,000 others have been seen. The realised hard share is reported.
- **Maps are stored exactly** (float64): the memory channel holds fading values (0.005, 0.0149, ...). A first build
  stored them as whole numbers; checks 2-3 caught it (the gradient at RMS was not zero), it was fixed, and all checks
  were rerun (`checks_v24_run1_fail.log` kept).
- **Tag** = |r + 0.97 v_old(next) − v_old(now)|, with v_old(next) = 0 at the end of a life (as W3's returns).
- **Danger tag (footnote only):** E < 40, or within the last 100 steps before a death.
- **R2-like state (audit only):** E ≤ 60 (the Bob Profile probes' "hungry" level), food in memory, shortest 4-move path
  over the remembered map at least 5, detour (path minus Manhattan distance) at least 4 (bp_tests' own definition).
- **Consolidation update:** 64 states drawn with replacement (`default_rng([20261202, seed, 11])`), logit gradient
  pi_now − pi_old and critic gradient 0.5 (v − v_old), summed over the 64 (as W3's A2C update sums over its segment),
  through DriveVIN's own backprop, clip and step.
- **SHAM-TAG** permutation: `default_rng([20261203, seed])`. **NOISE:** `default_rng([20261205, seed, level])`, on every
  learnable weight (not Wv's masked corners), scaled to an exact distance.
- **Retention states:** lands 85,000,000 + 1000 x seed + i, every 5th step, the first 2,000, from the frozen walker.
- **Conclusion 2** uses the same 97.5% intervals as conclusion 1 (the plan says "the same no-loss part").
- **Machines:** Oracle seeds 1-7, Google 8-11, this PC 12-16 plus NOISE; retention on this PC once every net is in.
