# V2-30d amendments (each written before the data it touches)

## A1: build notes (17 Dec 2026, before any brain data)
1. **Where the suspicion acts.** `fast/adult.cpp` (World: `wary`, `wpi`, `wn`, `hcnt`): the map's hurt channel for the
   three food colours (the ordinary food's, the safe food's, the poison's) is max(HAZ's hurt, pi / (1 + n_c)) in WARY
   and FIXED, max(HAZ's hurt, pi) in FLAT. Walls, the shelter and empty ground are untouched (when the ordinary food's
   colour code is the same as empty ground's, the ground shares the food's hurt, as it already shares HAZ's). The
   tests' own readings of hurt (`hurt_poison`, `hurt_safe`, the AMBIG line) stay HAZ's. HAZ and the blame are unchanged.
2. **n_c:** a bite counts once it is 200 steps old, or at a sickness step when its age equals the gap HAZ blames for
   its colour (`haz_gap`, read after that step's HAZ update). Counted in FLAT too, but not used there.
3. **pi's update:** at the end of each finished training life (death or 3,000 steps); the life cut by the 1M-step
   budget is not used. Among the three food colours with n_c >= 3, the share whose HAZ hurt is >= 0.5 at the life's
   end; pi += 0.02 x (share - pi); no colour qualifies: no change. Starts at 0; frozen in tests (no update is called).
4. **FLAT yoked:** FLAT's life i uses the pi WARY had during its own life i (same seed and delay); lives beyond WARY's
   count use WARY's final pi; tests use WARY's final pi. One job runs WARY then FLAT (`pair`).
5. **FIXED:** pi = 1/3 throughout, never updated; tests 1/3.
6. **The new measures (tests, every life):** death by poison = a sickness in the 50 steps up to and including the
   death step, else starvation; the death step; the first meal's step and the energy just before its step; deaths
   before any meal; bites of each kind at steps < 300; poison bites before the first sickness; the first bite of the
   safe and of the poison food; repeated bites of each within D steps after its first bite (the first not counted);
   ordinary food offered (a full ordinary cell next to Bob) and taken (as V2-29's poison and safe).
7. **Re-tests:** HAZ (V2-29b's brains) and MEAN (V2-30c's brains) are tested again on this build into `output/retest`,
   only for the new measures; their old measures must equal the reused tests life by life (the analysis checks this;
   MEAN-S seed 1 re-tested on the PC was identical in all 50 lives). The primary and guards use the reused tests.
8. **Reuse check:** MEAN seeds 1-2 at both delays rerun (`repro`) on Google, V2-30c's machine.
9. **Machines:** WARY and FLAT (`pair`) on Azure (ARM); FIXED, the MEAN reruns and the re-tests on Google (x86). WARY
   and FLAT of a seed are always on the same machine.
10. **Checks before data:** `check_v230d.py`, 7 checks, run on each machine before its jobs (20,000 steps); 7/7 on the
    PC at 4,000 steps. The previous engine for check 4 is built from `output/prev_build` (the sources before V2-30d).
11. **The planner's view of a new food** (secondary): `diag_values_v230d.py`, after the data, on V2-30c's fixed map,
    for a lone food at hurt pi (each brain's final pi; FIXED 1/3) against hurt 0, for MEAN, WARY, FLAT and FIXED brains.
12. The frozen plan's date read 18 Dec by mistake; corrected to 17 Dec (no other change).

## A2: after the data (17 Dec 2026, labelled as after the data; no verdict depends on it)
1. **FLAT-L seed 16's test pi.** FLAT trained 3 fewer lives than WARY; the code stored FLAT's own last pi (0.2649, WARY's
   pi in life 352) as `pi_final`, and the test used it, not WARY's final 0.2559 as A1.4 says. Found by the blind
   recompute. Re-tested on Azure with 0.2559 (`output/fix_flat16`): survival 0.86 both ways; poison 3.19 -> 3.11,
   all meals 47.4 -> 48.5 per 1,000. The frozen analysis keeps the original file; G5 (lo +0.035 at D 42) cannot change.
   The other 31 FLAT brains trained at least as many lives as WARY or ended on WARY's final pi (checked by the recompute:
   pi_final equals WARY's in 31/32).
