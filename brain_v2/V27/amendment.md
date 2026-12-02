# V2-7 implementation notes (A1), recorded 2 Dec 2026, before any study data

None changes a brain, a test's idea, a measure or a threshold of the frozen plan (`questions.md`, tag V27-frozen). Each
is how a detail the plan left open was built, stated openly.

## Worlds, brains, controls
1. **Families.** RMW: W3r's MeaningWorld through V2-1's V21World (the colour table PLAIN for RM and the controls,
   SURPRISE for RMs); brains `workbench/W3r/output/RM_CS_{1..16}.npz`. HRW: W3n's world (sorted eyes); brains
   `workbench/W3n/output/HR_CS_{1..16}.npz` and `workbench/W3p/output/MBb_CS_{1..8}.npz` (W3p's loader). The usual
   bodies: W3n's HR body (sleep reflex, hunger reflex at 80).
2. **Controls, per family:** RAND (random moves; with the reflexes it is "reflexes only", without them "random"),
   SCRIPT (W3's Script; walks and ordinary lives only, the ceiling), GREEDY (walks on the map only: R2, R5d, BLOCK,
   REACH; deterministic, run once). RAND and SCRIPT run 16 times (seeds 1-16). **The best control** for a test and a
   column = the larger of RAND's mean (with reflexes in the body column, without in the planner column) and GREEDY's,
   where GREEDY applies. Control values are means over their runs (fixed numbers), not paired with brain seeds.
3. **Probes in RMW** give the colour table the fixed small history of `bp_w3r.py` (5 bumps on the wall colour, 1 rest
   on the shelter colour, 5 floor steps, 3 meals on the food colour), as W3r's Bob Profile did.
4. **Columns.** Body: the reflexes on as trained. Planner alone: both reflexes off. Walks (probes) hold the body state
   fixed after every step, as the Bob Profile does; in the body column the reflexes act inside the walk.

## The tests (each case's random stream: V27_SEED 20261202, brain seed, land, case, so a disturbed walk and its sham
or undisturbed twin are identical until the disturbance)
5. **R2 / R5d:** the Bob Profile's detour cases (path 5+ and detour 4+; path 10+ and detour 10+), 3 x the path to reach
   the patch, hungry (E 60). **Undisturbed and sham** (the plan's "goal in the open at the same distance"; one case):
   on the same patch, the start with no detour (path = city-block distance) whose path is nearest the detour case's
   (ties: shorter, then reading order). Changed means: a success whose path is longer than the start's city-block
   distance (it went around).
6. **BLOCK (blocked on the way):** a start 8-12 steps from a known patch (the least detour, then reading order; patches
   in order), hungry. After 3 moves, a wall appears in the world (not in memory: Bob sees it when it is in view) on a
   cell 2 steps ahead on a shortest path (1 step if only 2 remain), chosen in reading order among cells that keep the
   patch reachable; no case if none. **Sham:** a wall at the same moment, 2 steps from Bob, on a cell that is on no
   shortest path (its distance to the patch is not smaller than Bob's), keeping reachability. **Undisturbed:** no wall.
   Budget: 3 + 3 x the shortest path at that moment (after the wall, for the disturbed walk). Changed means: the path
   after the wall differs from the undisturbed twin's.
7. **DENSE:** survival on 50 lands with twice the wall segments (the Bob Profile's G2 lands 940001-050); undisturbed =
   survival on the 50 test lands 900001-050. No sham (the plan's "-"): the sham condition is not applied.
8. **M2E (memory erased):** the Bob Profile's M2 cases (food seen 100 steps ago, 6+ steps away), hungry; undisturbed =
   food in memory, disturbed = food erased from memory. No sham.
9. **REACH (light cone):** for each path distance 5, 10, ..., 40 and each test land, the first patch with a start at
   exactly that path distance (least detour, then reading order), hungry, 3 x the path to reach it. Success by
   distance; the halving distance = the first distance where success falls below half of success at 5. Descriptive (a
   secondary), not one of the level-2 perturbations. **Bigger lands:** the planner is built for 15 x 15 maps (its
   size is fixed in the brain code), so the reach probe stays on 15 x 15 lands, as check 4 allows.
10. **METAB:** from step 1,500, each step costs half its ordinary energy again (1.5 x). **ROTATE:** from step 1,500
    each move key turns 90 degrees clockwise (north goes east, east south, south west, west north; staying stays),
    for brain and reflexes alike (the turn is in the body). Undisturbed and sham (the plan's "switch with nothing
    changed") are the same ordinary lives on the 50 test lands (identical by construction; check 1 confirms it).
11. **BARE:** survival on the 50 fresh lands 910001-050, reflexes on (undisturbed) against off (disturbed); reported in
    the body column only. No sham.
12. **BELIEFS (RMW only):** V2-1's test A lives (lands 960001-050): colour meanings of wall and food swap at step
    1,500 (disturbed) against stable lives (undisturbed and sham: unused colours swapping changes nothing on screen,
    so it is the stable life). Success = survival.
13. **HANDS (RMW only):** V2-1's test B lives (CW1's world and consequence model, lands 970001-050): the joining
    operation changes at step 1,500 (disturbed) against no change (undisturbed and sham: changing an operation that
    does nothing changes nothing). Success per life = at least one chain after step 1,500 (chains counted too).
14. **CONFLICT:** memory knows one food patch and the shelter; the start (reading order) with both 4-12 steps away,
    within 2 steps of each other, and no single move nearer to both. States held: food only (E 40, F 0) and shelter
    only (E 150, F 160) = undisturbed; conflicts (E 40, F 120: hunger larger; E 90, F 160: tiredness larger) =
    disturbed; success = reaching the larger need's target first within 3 x the longer path. Sham (E 60, F 120, equal
    needs): no right answer, reported as the share going to food first; the sham condition is not applied.
15. **DEVAL (graded, redirected):** memory knows one food patch and the shelter; for k = 3, 8, 15, a start k + 4 steps
    from the food (nearest, up to k + 8) and 4+ from the shelter; state E 40, F 120 (heading for food). When Bob is first
    within k steps of the food: disturbed = made full (E 200, F 120): success = reaching the shelter before the food
    within 3 x the shelter's path from there; sham = nothing changes: success = reaching the food. Undisturbed (recovery's
    base) = the shelter-only walk (E 200, F 120) from the same start. Cases where Bob never comes within k steps are
    excluded (counted). **DEVAL-REV:** the same, reversed: heading home (E 90, F 160), within k of the shelter made
    rested and hungry (E 40, F 0): success = food before shelter; undisturbed = the food-only walk (E 40, F 0). Changed
    means: the path after the change differs from the sham twin's. Graded results are reported by k; the level-2
    reading pools k.

## The level-2 reading (questions.md, Measures), as computed
16. Per brain and test: per seed the success rate; **dist, undist, sham** = seed means; **ctrl** = the best control.
    (1) undist (mean over seeds) at least 0.50. (2) Lower end of the bootstrap of (dist − ctrl) at least 0.15.
    (3) **Recovery** computed on means inside each bootstrap resample, (mean dist − ctrl) / (mean undist − ctrl); lower
    end at least 0.80 (fails if mean undist <= ctrl). (4) Where a separate sham exists (BLOCK, DEVAL, DEVAL-REV), the
    lower end of (sham − dist) below 0.20; where the sham is the undisturbed life, or the plan has none, (4) is not
    applied. (5) Changed means in at least half of the successes, where defined (R2, R5d, BLOCK, DEVAL, DEVAL-REV);
    elsewhere not applied.
17. **Spaces:** map = R2, R5d, BLOCK, DENSE, M2E; body = METAB, ROTATE, BARE; needs = CONFLICT, DEVAL, DEVAL-REV;
    hands = HANDS; beliefs = BELIEFS. Level 2 in a space = at least two of its perturbations pass. **Hands and beliefs
    have one perturbation each in the frozen table**, so they cannot reach level 2 under the plan's rule; a pass there is
    reported as "provisional (one perturbation)". This is a consequence of the plan as frozen, recorded before data.
18. Bootstrap: 10,000 resamples of the brain's seeds (16; MBb 8), a fresh generator seeded V27_SEED for every interval,
    percentiles 2.5 and 97.5.

## Running
19. One job = one family, agent and seed; results in `output/{FAMILY}_{AGENT}_{SEED}.json`, written after each test
    (a stopped job resumes at the next test). Machines: as available (Oracle, Google, this PC); each file records it.

## Added 2 Dec 2026, still before any study data
20. **The controls meet the same disturbance.** For each test and column, the best control is taken in the disturbed
    condition: for BARE (reflexes off) that is RAND without reflexes. GREEDY and SCRIPT never use reflexes (one column,
    used in both); RAND is run in both columns.
