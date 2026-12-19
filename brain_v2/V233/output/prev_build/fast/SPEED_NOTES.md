# Speed notes (17 Dec 2026, measured on the Azure ARM machine)

The creator asked for speed-ups ("find a booster or turn Python into C++"). Rule: a running study may only use a change
that keeps its numbers bit-identical; anything else waits for a new study.

## Where the time goes
- **Bob's studies (V2-30 style):** 99.6% inside the C++ engine (`adultcore.run`); the Python around it (building each
  land, starting lives) is 0.4%. Inside the engine (perf): value iteration `vi` 44%, backprop `core_back` 25%,
  `bob_plan_c` 20%: planning about 64%, learning 25%. Nothing left to move from Python to C++ that matters.
- **V2-24b (the library agent):** 99% inside torch's LSTM forward and backward (`torch.lstm` 49%, `run_backward` 45%);
  our world and glue under 1%. Only hardware or torch threads change its speed. Azure B4ps_v2 measured 62 s per
  1,000 steps at 1 thread and 20 s at 4 threads (while bursting); an Oracle seed runs about 26 s per 1,000.

## Possible engine speed-ups (bit-identical, for future studies)
1. **Reuse the step's plan in the segment update.** Each step plans its own map (`act`), and `update()` plans all 64
   maps of the segment again with the same weights. If no weight changed since a step (no bump update, no blame step),
   its stored plan can be reused exactly. Bump updates come about every 64 attempted moves, so only the steps after the
   last change in a segment can be reused: maybe 15-30% faster overall. Needs a weight-version counter, the plan
   arrays' layout (q and vtr are action/iteration-major over T), and a bit-exact check against the current build.
2. **Loop-level speed-ups in `vi` and `core_back`** (memory layout, avoiding recomputation) are possible only if every
   floating-point operation keeps its order (-ffp-contract=off already); each needs the same bit-exact check.
3. The big lever is hardware: more cores in parallel (one job per core), e.g. OSPool if granted.

## Done (17 Dec 2026): plan reuse
Speed-up 1 is in `adult.cpp` (`plan_segment`, weight version `pver`; `ad_set_reuse` turns it off for checks). Check
`check_reuse.py` on Azure: training with reuse on equals reuse off **bit for bit** for HAZ-L, BLAME-L, RAND-S, OLD-L,
MEM-S and HAZF-L (30,000 steps each), and runs **1.14-1.21x faster**. V2-30's checks pass 10/10 on this build
(including check 6, HAZ unchanged against the build before V2-30). Running studies are unaffected (same numbers).
