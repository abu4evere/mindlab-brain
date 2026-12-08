# V2-12 amendment A1, recorded 8 Dec 2026, before any study data

## Calibration (fixed now; `output/calib.json`)
BEST frozen in the PN world, 20 calibration lives (lands 996001-020, seeds 1-16 in turn), 30,161 steps. Mean per-step
values: staleness term 0.03335; table LP 0.01726; filter LP 0.00647; table error 0.00437; filter error 0.02028.
Constants (each channel's mean = half of STALE's mean): **k_T 0.9663, k_F 2.5781, k_ET 3.8155, k_EF 0.8220**.

## Implementation notes (how the plan was built)
1. Table events are W3r's own (blocked for the cell tried; fed and rested for the cell stood on, with W3r's fair
   negatives); each is recorded with the table's prediction before its update. Filter events: every attempted move
   while training, the filter's "can I enter here?" for the cell tried (the 3 x 3 map patch, as W3p's lessons read it)
   before the step, and whether the move happened; keyed by the cell's colour as remembered.
2. LP and error sums are per step (all events of that step). LP per key: fast and slow running averages (0.3, 0.05),
   started at the first error; LP = max(0, slow − fast − 0.05) from the 3rd event. A known property, named now: after
   a colour is learned, repeated correct events still pay a fading LP while the slow average catches up (about 20-60
   events), as any windowed progress measure does.
3. Puzzle and noise tiles are walls in the world's own map, so food never moves onto them, the reflexes and the
   memory treat them as walls, and the open land stays connected; a noise entry that succeeds opens that one cell for
   that one step. Their colours replace the wall colour in the remembered colour map.
4. Without tiles (checks only) the same code is V2-9's H world; check 1 shows STALE there equals V2-9's FREE bit for bit.
5. Training lives: lands 82,000,000 + 1000 x seed + i; the training generator seeded (20261208, seed, 7).
6. PN tests: no learning, reflexes on; "never right" lives count 3,000 steps; idle rest = steps at the shelter with
   tiredness 0. Home tests: V2-7's R2 and BARE, as V2-8 and V2-9 ran them.
7. An interrupted run restarts from the start (deterministic). SHAM-LP seed s waits for LP seed (s mod 16)+1.
8. Checks `checks_v212.log`: All PASS (10/10) on this laptop.
