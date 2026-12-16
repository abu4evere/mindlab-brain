# Step 6 check: amendment and build notes (recorded before any data)

## Build notes
1. `analyse_s6.py` smoke-tested before data on copies of V2-28's Python records used as both engines' data: every
   difference 0, SAME, verdicts the same.
2. `go_s6.sh` on each cloud waits for that cloud's V2-28b jobs (Oracle 66, Google 30), then runs `build.py` and
   `check_adult.py 2000` there; the jobs start only if the check passes (logs `output/go_s6.out`,
   `output/check_adult.out`, `../check_adult_<host>.log`). Oracle seeds 1-11 (16 at once), Google 12-16 (8 at once).
