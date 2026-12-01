# V2-6 implementation notes (A1), recorded 1 Dec 2026, before any study data

None changes an arm, a measure or a threshold of the frozen plan (`questions.md`, tag V26-frozen). Each is how a
detail the plan left open was built, stated openly.

1. **Flash timing.** The gap between appearances is a whole number drawn uniformly from 100 to 200 world steps (150 ±
   50), counted from the last appearance (the first from birth). World steps include hand steps (time passes for them
   as for rest). If no cell qualifies when one is due, that appearance is skipped (counted) and the next gap is drawn.
2. **Flash cell.** An open cell 8 to 14 shortest-path steps from Bob (on the land's true walls), never a food cell, the
   shelter, the station, a thing spot, a cell with a dropped thing, or Bob's own cell; drawn uniformly from the flash's
   own random stream (V26_SEED 20261201, seed, land), so the walker's stream is untouched.
3. **Flash food is ordinary food** in the world's truth: Bob sees it only when it is in his 3 x 3 view, his map memory
   and meaning table treat it like any food, and he eats it by stepping on it with energy below 200 (+30). It never
   regrows. It ends when eaten, after 60 world steps, or (rarely) when a relocated food patch covers it. A remembered
   flash that has gone stays in memory until seen again, like a moved patch.
4. **The sham cell** is drawn at every appearance, in every arm (so the flash stream is the same in every arm), and
   kept while the flash lasts: an open cell at the same path distance from Bob as the flash at that moment (the nearest
   distance if none), never a food cell or the flash's own cell.
5. **FOODMARK.** "Written into Bob's food memory, an input he already uses" is built as the food channel of the map
   memory fed to the walker's planner, set to 1 at the flash's cell while it exists (CW2's GUIDE-MAP way). The world's
   memory, the meaning table and the reflexes are untouched, so FOODMARK tests the walker's brain using a known input
   (not the hunger reflex walking to a marked cell).
6. **Which lands decide.** The primary, the "learned" rule and the positive control are read on CW2's test lands
   990001-050 (V2-2's convention); the unseen lands 995001-050 (V2-2's fresh deal of looks, operations and spots)
   repeat every comparison beside them.
7. **Measures.** "Toward" is V2-2's: a walker move that leaves Bob closer (city-block) to the cell. Inside the brain:
   on every marked step of SIGNAL's test lives, the planner's value at the marked cell (the max over its action
   channels) and the critic's value at Bob's cell, with the signal on minus off (channel 0, g 0) on the same state.
   Snapshot tests (250k, 500k) are on the test lands only, for every arm and SIGNAL-OFF.
8. **Training** is V2-2's: the same training lands (70,000,000 + 1000 x seed + life), the same walker stream, the
   checkpoint every 100k; a segment is also cut at the snapshot steps (as V2-2 did at its own).
9. **Check 1** compares against V2-2's FT-NOGOAL with V2-2's hunger line (80) and no flash food, on the same machine
   (across machines the weights differ at about 1e-16, recorded before).
10. **Machines.** Oracle (ubuntu@129.80.176.86, 16 at once) runs 43 jobs, Google (mindlab-cloud@35.221.60.73, 8 at
    once) 21; the arms are mixed on both (each life records its machine).
11. **The pilot** (check 4; RMS walkers with new weights 0, FOODMARK, seeds 1-2, W3's calibration lands 800001-020,
    40 lives, not study data, not reused; `output_pilot/`): 5.58 flash meals per life (16.2 flashes per life, 7.3
    seen, survival 0.75). That is far above the fallback line (0.2 per life), so **the flash food lasts 60 steps**, as
    planned (`settings.json`). No other number was looked at.
