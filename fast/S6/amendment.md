# Step 6 check: amendment and build notes (recorded before any data)

## Build notes
1. `analyse_s6.py` smoke-tested before data on copies of V2-28's Python records used as both engines' data: every
   difference 0, SAME, verdicts the same.
2. `go_s6.sh` on each cloud waits for that cloud's V2-28b jobs (Oracle 66, Google 30), then runs `build.py` and
   `check_adult.py 2000` there; the jobs start only if the check passes (logs `output/go_s6.out`,
   `output/check_adult.out`, `../check_adult_<host>.log`). Oracle seeds 1-11 (16 at once), Google 12-16 (8 at once).

## A1 (16 Dec 2026, 02:45 EST; before any Google data; Oracle's 66 jobs had already run under the unchanged check)
Google's `check_adult.py 2000` failed 6/9 only on check 1's map: largest difference 1.1e-16 (the last bit; numpy's
vectorised exp on that processor against the C library's), with every reflex choice, body value, meal, bite, sickness,
meaning-table entry and the SHUF stream identical, and checks 2-3 (test lives; 2,000 training steps, brain within
2.2e-16) passing. Check 1's map test demanded exactly 0, stricter than every other check (1e-12); it now allows 1e-12.
Nothing else changes. Google's check is rerun with this tolerance and its 30 jobs start only if it passes.
