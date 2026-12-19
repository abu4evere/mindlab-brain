# V2-33 amendment (before any study data)

A1 (19 Dec 2026, after the build, the checks and the pilot; before any study job).
1. **Build details.** The eye is `fast/eye.hpp` (one code for the childhood engine `life.cpp` and the test engine
   `adult.cpp`). Receptor k looks along angle 2 pi k / 32 (x to the right, y down the grid). Each receptor also reports
   whether it stopped at a closed corner gap (it saw the edge where two opaque cells meet); the map-builder needs it to
   re-trace that ray from the outputs alone. The own cell is read by touch (its kind under Bob). In this study the
   memory still stores kinds (wall, food, shelter) decoded from the seen colour, as BEST's memory does: the clean
   memory of colours only is V2-34.
2. **The swap check** named in the plan ("the swap of hidden kinds, keeping colours, opacity and consequences, changes
   nothing") is, for the eye, met by construction and checked: the receptors are computed only from opacity and colour
   (`eye::look` takes nothing else), the map-builder only from the receptors' outputs (`eye::build` takes nothing else),
   and checks 2-4 compare both with an independent Python reference. In this world each kind has its own colour, so a
   kind cannot be swapped while keeping the colours; the full swap check belongs to V2-34 (memory of colours only).
3. **Tests** run in the C++ adult engine on lands without new foods (V2-28's chain with no sickness and no new foods),
   the same engine for every arm (OLD too, with the old view); the eye's measures (map samples every 100 steps, first
   step on the shelter) are also taken for OLD. EYE-BLIND: sight off, touch of the own cell only.
4. **Checks** (`check_v233.py`, `checks_v233_Isroil.log`): 6/6 on the PC (the old view equals the build before V2-33 bit
   for bit, 74,208 rays equal the Python reference with 760 corner cases, the map-builder marks exactly what was seen,
   6,302 living steps with every seen cell right, blind changes nothing but the own cell, determinism).
5. **Pilot** (seed 17, not a study seed; a short childhood of 400,000 steps with the eye; 20 lands 970001-020; reports
   only): EYE survival 1.00, cells seen 218 (right 217), first step on the shelter 56 on average; OLD (step 5's seed-1
   kept copy, old view) 1.00, 222 (221), 59. Smoke test: OLD's brain blind survived 0 of 10 lives.
6. **Jobs:** 48 childhoods (EYE, EYENEAR, EYECLEAR x 16 seeds), each followed by its tests; OLD's tests (16). On the
   Azure VM, 4 at once, after the 6 checks pass there. Analysis `analyse_v233.py`, committed before data.

A2 (19 Dec 2026 02:50 EST, before any data from seeds 1-12; seeds 13-16 started on the PC at 02:00 have no
results yet). **Machines.** The Azure sign-in asked for the creator's phone (two-step code) at 02:00 and the creator
went to sleep, so Azure is not used: seeds 13-16 (16 jobs) run on the creator's PC (Isroil, Intel i3-1315U, Windows) and
seeds 1-12 (48 jobs, `jobs_uz.txt` = the former `jobs_azure.txt`) on the Uzbekistan PC (Ryzen 5 5600, Windows), each
built there with the same g++ flags and started only after the 6 checks pass on that machine (`checks_v233_<host>.log`).
All jobs at Idle priority (`run_pc.py`); every result file records its machine. Nothing else changes.

A3 (19 Dec 2026 08:21 EST; the analysis has not been run and no result has been looked at). **The primary's lower
bound.** The plan says "95% bootstrap interval ... adopted if the lower bound is at least 0.80", i.e. the 2.5th
percentile of the bootstrap means. `analyse_v233.py` as committed before data used the 5th percentile (a one-sided
bound); it now uses the plan's 2.5th percentile. The stricter of the two, so this cannot make adoption easier.

A4 (19 Dec 2026 09:22 EST; no analysis run). **Two jobs re-run on the PC.** On the Uzbekistan PC at 18:52 local
time six processes were ended at once with no error (V2-24b seeds 1, 2, 6, 7 and V2-33 `job EYE 12`, `job EYECLEAR 12`,
both in their childhoods at about 1.1M and 0.9M steps; no results written). Those two jobs run again from the start
on the creator's PC (`jobs_pc2.txt`, Idle). The Uzbekistan PC's partial logs `child/EYE_12.log` and
`child/EYECLEAR_12.log` are not brought over. The same code and seed, so the jobs are the same jobs; only the machine
(recorded in each file) differs.
