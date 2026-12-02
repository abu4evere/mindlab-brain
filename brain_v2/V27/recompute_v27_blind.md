# V2-7 blind recompute (independent of analyse_v27.py)

Recomputed 2 Dec 2026 from the raw `output/{FAMILY}_{AGENT}_{SEED}.json` files only, using the frozen definitions in
`questions.md` and `amendment.md` (items 16-18, 20). `analyse_v27.py`, `analysis.md/json`, `analysis_stdout.txt`,
findings, STATUS and WORKLOG were not opened. The script (`recompute.py`, with `fmt.py` for these tables) lives in the
session scratch area, not in the project.

## Method as implemented
- Per seed: success rate = mean of the booleans (walks), of `survived` (lives), or of `chains_after >= 1` (HANDS).
  DENSE/METAB/ROTATE undist = LIFE_TEST survival in the same column; BARE (body column only) undist = BARE body,
  dist = BARE planner. R2/R5d undist = sham = `undisturbed` (the files' `sham` list equals `undisturbed` in every file).
- ctrl = max(mean over RAND seeds 1-16 of RAND's per-seed dist in the same column [BARE: RAND's BARE planner],
  GREEDY seed 1 planner dist for R2/R5d/BLOCK). Fixed number, not paired.
- Bootstrap: for every interval a fresh `np.random.default_rng(20261202)`, `idx = rng.integers(0, n, (10000, n))`,
  percentiles 2.5/97.5. Recovery per resample = (mean dist - ctrl)/(mean undist - ctrl); a resample with
  mean undist - ctrl <= 0 is counted as undefined (scored as -1e9, failing); "undef" below means every resample was undefined.
- Criteria columns "crit 1-5": Y = met, n = not met, - = not applied. Changed share = true / non-null `changed`,
  pooled over seeds.
- Level 2 = at least 2 passes in a space; hands and beliefs (one test each, RMW only) give "provisional".

## Data checks (no problems found)
- All 122 expected result files present (RMW 65, HRW 57); family/agent/seed headers match file names.
- Every walk test: `undisturbed`, `sham`, `changed`, `k` lists have the disturbed list's length; `changed` is null
  exactly when the disturbed case failed (never null on a success, never non-null on a failure).
- `survived` is always 0 or 1; no empty per-seed lists in any scored test; no seed dropped.
- HRW files have no HANDS or BELIEFS (as amendment items 12-13 say: RMW only).

## Space verdicts (summary)

| brain/column | map | body | needs | hands | beliefs |
|---|---|---|---|---|---|
| RM/body | no (0/5) | no (0/3) | no (0/3) | no (0/1) | no (0/1) |
| RM/planner | no (0/5) | no (0/2) | **LEVEL 2** (2/3: DEVAL, DEVAL-REV) | no (0/1) | no (0/1) |
| RMs/body | no (0/5) | no (0/3) | no (0/3) | no (0/1) | provisional pass (1/1: BELIEFS) |
| RMs/planner | no (0/5) | no (0/2) | **LEVEL 2** (2/3: DEVAL, DEVAL-REV) | no (0/1) | no (0/1) |
| HR/body | no (0/5) | no (0/3) | no (0/3) | n/a | n/a |
| HR/planner | no (0/5) | no (0/2) | **LEVEL 2** (2/3: DEVAL, DEVAL-REV) | n/a | n/a |
| MBb/body | no (1/5: DENSE) | no (1/3: BARE) | no (0/3) | n/a | n/a |
| MBb/planner | **LEVEL 2** (3/5: R2, BLOCK, DENSE) | no (0/2) | **LEVEL 2** (3/3: CONFLICT, DEVAL, DEVAL-REV) | n/a | n/a |

## Full tables

### RM/body

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 16 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (576/576) | Ynn-Y | fail |
| R5d | 16 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (128/128) | Ynn-Y | fail |
| BLOCK | 16 | 1.000 | 0.980 | 1.000 (1.000 / 0.320) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 0.980 | -0.020 [-0.020, -0.020] | 0.540 (432/800) | YnnYY | fail |
| DENSE | 16 | 0.620 | 0.846 | 0.000 (0.000 / -) | 0.620 [0.550, 0.689] | 0.733 [0.669, 0.796] | - | - | - | YYn-- | fail |
| M2E | 16 | 0.486 | 1.000 | 0.091 (0.091 / -) | 0.395 [0.369, 0.421] | 0.435 [0.406, 0.464] | - | - | - | YYn-- | fail |
| METAB | 16 | 0.169 | 0.846 | 0.000 (0.000 / -) | 0.169 [0.110, 0.229] | 0.199 [0.133, 0.266] | - | - | - | Ynn-- | fail |
| ROTATE | 16 | 0.000 | 0.846 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | Ynn-- | fail |
| BARE | 16 | 0.274 | 0.859 | 0.000 (0.000 / -) | 0.274 [0.221, 0.328] | 0.319 [0.266, 0.372] | - | - | - | YYn-- | fail |
| CONFLICT | 16 | 1.000 | 1.000 | 1.000 (1.000 / -) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | - | - | - | Ynn-- | fail |
| DEVAL [cases 1792, no-trigger 0] | 16 | 0.875 | 0.893 | 0.875 (0.875 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 (1568/1568) | YnnYY | fail |
| DEVAL-REV [cases 1952, no-trigger 0] | 16 | 0.926 | 0.967 | 0.926 (0.926 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 (1808/1808) | YnnYY | fail |
| HANDS [chains after: dist 0.82, undist 2.51] | 16 | 0.198 | 0.411 | 0.024 (0.024 / -) | 0.174 [0.150, 0.200] | 0.448 [0.396, 0.502] | - | - | - | nYn-- | fail |
| BELIEFS | 16 | 0.226 | 0.849 | 0.000 (0.000 / -) | 0.226 [0.180, 0.274] | 0.267 [0.221, 0.312] | - | - | - | YYn-- | fail |

- **map**: 0/5 pass (none) -> no
- **body**: 0/3 pass (none) -> no
- **needs**: 0/3 pass (none) -> no
- **hands**: 0/1 pass (none) -> no
- **beliefs**: 0/1 pass (none) -> no

### RM/planner

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 16 | 0.278 | 0.694 | 0.000 (0.000 / 0.000) | 0.278 [0.240, 0.321] | 0.400 [0.345, 0.457] | 0.694 | - | 1.000 (160/160) | YYn-Y | fail |
| R5d | 16 | 0.133 | 0.586 | 0.008 (0.008 / 0.000) | 0.125 [0.078, 0.180] | 0.216 [0.141, 0.318] | 0.586 | - | 1.000 (17/17) | Ynn-Y | fail |
| BLOCK | 16 | 0.656 | 0.795 | 0.320 (0.015 / 0.320) | 0.336 [0.282, 0.382] | 0.708 [0.655, 0.763] | 0.798 | 0.142 [0.112, 0.173] | 0.422 (217/514) | YYnYn | fail |
| DENSE | 16 | 0.075 | 0.271 | 0.000 (0.000 / -) | 0.075 [0.051, 0.103] | 0.276 [0.212, 0.338] | - | - | - | nnn-- | fail |
| M2E | 16 | 0.474 | 0.824 | 0.014 (0.014 / -) | 0.460 [0.436, 0.483] | 0.568 [0.519, 0.624] | - | - | - | YYn-- | fail |
| METAB | 16 | 0.069 | 0.271 | 0.000 (0.000 / -) | 0.069 [0.038, 0.105] | 0.253 [0.166, 0.338] | - | - | - | nnn-- | fail |
| ROTATE | 16 | 0.000 | 0.271 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | nnn-- | fail |
| CONFLICT | 16 | 0.530 | 0.692 | 0.017 (0.017 / -) | 0.512 [0.441, 0.581] | 0.760 [0.702, 0.815] | - | - | - | YYn-- | fail |
| DEVAL [cases 1232, no-trigger 560] | 16 | 0.603 | 0.553 | 0.027 (0.027 / -) | 0.576 [0.504, 0.644] | 1.094 [1.034, 1.182] | 0.609 | 0.006 [-0.037, 0.046] | 1.000 (771/771) | YYYYY | PASS |
| DEVAL-REV [cases 1449, no-trigger 503] | 16 | 0.666 | 0.692 | 0.041 (0.041 / -) | 0.625 [0.575, 0.671] | 0.960 [0.916, 1.010] | 0.693 | 0.027 [-0.045, 0.091] | 0.999 (987/988) | YYYYY | PASS |
| HANDS [chains after: dist 0.26, undist 0.95] | 16 | 0.061 | 0.170 | 0.000 (0.000 / -) | 0.061 [0.039, 0.085] | 0.360 [0.260, 0.442] | - | - | - | nnn-- | fail |
| BELIEFS | 16 | 0.000 | 0.295 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | nnn-- | fail |

- **map**: 0/5 pass (none) -> no
- **body**: 0/2 pass (none) -> no
- **needs**: 2/3 pass (DEVAL, DEVAL-REV) -> LEVEL 2
- **hands**: 0/1 pass (none) -> no
- **beliefs**: 0/1 pass (none) -> no

### RMs/body

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 16 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (576/576) | Ynn-Y | fail |
| R5d | 16 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (128/128) | Ynn-Y | fail |
| BLOCK | 16 | 1.000 | 0.980 | 1.000 (1.000 / 0.320) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 0.980 | -0.020 [-0.020, -0.020] | 0.540 (432/800) | YnnYY | fail |
| DENSE | 16 | 0.615 | 0.849 | 0.000 (0.000 / -) | 0.615 [0.550, 0.679] | 0.725 [0.664, 0.785] | - | - | - | YYn-- | fail |
| M2E | 16 | 0.487 | 1.000 | 0.091 (0.091 / -) | 0.396 [0.370, 0.424] | 0.436 [0.407, 0.466] | - | - | - | YYn-- | fail |
| METAB | 16 | 0.179 | 0.849 | 0.000 (0.000 / -) | 0.179 [0.119, 0.242] | 0.211 [0.143, 0.280] | - | - | - | Ynn-- | fail |
| ROTATE | 16 | 0.000 | 0.849 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | Ynn-- | fail |
| BARE | 16 | 0.263 | 0.858 | 0.000 (0.000 / -) | 0.263 [0.217, 0.307] | 0.306 [0.260, 0.349] | - | - | - | YYn-- | fail |
| CONFLICT | 16 | 1.000 | 1.000 | 1.000 (1.000 / -) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | - | - | - | Ynn-- | fail |
| DEVAL [cases 1792, no-trigger 0] | 16 | 0.875 | 0.893 | 0.875 (0.875 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 (1568/1568) | YnnYY | fail |
| DEVAL-REV [cases 1952, no-trigger 0] | 16 | 0.926 | 0.967 | 0.926 (0.926 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 (1808/1808) | YnnYY | fail |
| HANDS [chains after: dist 1.68, undist 2.51] | 16 | 0.304 | 0.411 | 0.024 (0.024 / -) | 0.280 [0.242, 0.319] | 0.723 [0.664, 0.778] | - | - | - | nYn-- | fail |
| BELIEFS | 16 | 0.851 | 0.848 | 0.000 (0.000 / -) | 0.851 [0.806, 0.891] | 1.004 [0.981, 1.027] | - | - | - | YYY-- | PASS |

- **map**: 0/5 pass (none) -> no
- **body**: 0/3 pass (none) -> no
- **needs**: 0/3 pass (none) -> no
- **hands**: 0/1 pass (none) -> no
- **beliefs**: 1/1 pass (BELIEFS) -> provisional pass (one perturbation)

### RMs/planner

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 16 | 0.278 | 0.689 | 0.000 (0.000 / 0.000) | 0.278 [0.238, 0.323] | 0.403 [0.347, 0.462] | 0.689 | - | 1.000 (160/160) | YYn-Y | fail |
| R5d | 16 | 0.133 | 0.586 | 0.008 (0.008 / 0.000) | 0.125 [0.078, 0.180] | 0.216 [0.141, 0.318] | 0.586 | - | 1.000 (17/17) | Ynn-Y | fail |
| BLOCK | 16 | 0.655 | 0.796 | 0.320 (0.015 / 0.320) | 0.335 [0.279, 0.383] | 0.704 [0.645, 0.763] | 0.799 | 0.144 [0.113, 0.178] | 0.441 (226/513) | YYnYn | fail |
| DENSE | 16 | 0.073 | 0.284 | 0.000 (0.000 / -) | 0.073 [0.050, 0.100] | 0.256 [0.199, 0.316] | - | - | - | nnn-- | fail |
| M2E | 16 | 0.475 | 0.829 | 0.014 (0.014 / -) | 0.461 [0.438, 0.485] | 0.566 [0.517, 0.622] | - | - | - | YYn-- | fail |
| METAB | 16 | 0.061 | 0.284 | 0.000 (0.000 / -) | 0.061 [0.036, 0.089] | 0.216 [0.152, 0.274] | - | - | - | nnn-- | fail |
| ROTATE | 16 | 0.000 | 0.284 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | nnn-- | fail |
| CONFLICT | 16 | 0.530 | 0.691 | 0.017 (0.017 / -) | 0.512 [0.440, 0.581] | 0.761 [0.703, 0.815] | - | - | - | YYn-- | fail |
| DEVAL [cases 1229, no-trigger 563] | 16 | 0.602 | 0.553 | 0.027 (0.027 / -) | 0.575 [0.504, 0.642] | 1.093 [1.031, 1.183] | 0.608 | 0.005 [-0.037, 0.046] | 1.000 (768/768) | YYYYY | PASS |
| DEVAL-REV [cases 1453, no-trigger 499] | 16 | 0.672 | 0.691 | 0.041 (0.041 / -) | 0.631 [0.581, 0.675] | 0.971 [0.927, 1.022] | 0.693 | 0.022 [-0.051, 0.086] | 0.999 (998/999) | YYYYY | PASS |
| HANDS [chains after: dist 0.62, undist 0.95] | 16 | 0.114 | 0.170 | 0.000 (0.000 / -) | 0.114 [0.085, 0.145] | 0.669 [0.574, 0.761] | - | - | - | nnn-- | fail |
| BELIEFS | 16 | 0.129 | 0.296 | 0.000 (0.000 / -) | 0.129 [0.108, 0.151] | 0.435 [0.361, 0.529] | - | - | - | nnn-- | fail |

- **map**: 0/5 pass (none) -> no
- **body**: 0/2 pass (none) -> no
- **needs**: 2/3 pass (DEVAL, DEVAL-REV) -> LEVEL 2
- **hands**: 0/1 pass (none) -> no
- **beliefs**: 0/1 pass (none) -> no

### HR/body

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 16 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (576/576) | Ynn-Y | fail |
| R5d | 16 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (128/128) | Ynn-Y | fail |
| BLOCK | 16 | 1.000 | 0.980 | 1.000 (1.000 / 0.320) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 0.980 | -0.020 [-0.020, -0.020] | 0.540 (432/800) | YnnYY | fail |
| DENSE | 16 | 0.660 | 0.879 | 0.000 (0.000 / -) | 0.660 [0.616, 0.703] | 0.751 [0.712, 0.788] | - | - | - | YYn-- | fail |
| M2E | 16 | 0.518 | 1.000 | 0.091 (0.091 / -) | 0.426 [0.389, 0.462] | 0.469 [0.428, 0.509] | - | - | - | YYn-- | fail |
| METAB | 16 | 0.245 | 0.879 | 0.000 (0.000 / -) | 0.245 [0.200, 0.287] | 0.279 [0.235, 0.321] | - | - | - | YYn-- | fail |
| ROTATE | 16 | 0.000 | 0.879 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | Ynn-- | fail |
| BARE | 16 | 0.390 | 0.884 | 0.000 (0.000 / -) | 0.390 [0.330, 0.450] | 0.441 [0.375, 0.506] | - | - | - | YYn-- | fail |
| CONFLICT | 16 | 1.000 | 1.000 | 1.000 (1.000 / -) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | - | - | - | Ynn-- | fail |
| DEVAL [cases 1792, no-trigger 0] | 16 | 0.875 | 0.893 | 0.875 (0.875 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 (1568/1568) | YnnYY | fail |
| DEVAL-REV [cases 1952, no-trigger 0] | 16 | 0.926 | 0.967 | 0.926 (0.926 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 (1808/1808) | YnnYY | fail |

- **map**: 0/5 pass (none) -> no
- **body**: 0/3 pass (none) -> no
- **needs**: 0/3 pass (none) -> no

### HR/planner

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 16 | 0.236 | 0.682 | 0.000 (0.000 / 0.000) | 0.236 [0.196, 0.276] | 0.346 [0.292, 0.402] | 0.682 | - | 1.000 (136/136) | YYn-Y | fail |
| R5d | 16 | 0.180 | 0.609 | 0.008 (0.008 / 0.000) | 0.172 [0.133, 0.211] | 0.286 [0.217, 0.362] | 0.609 | - | 1.000 (23/23) | Ynn-Y | fail |
| BLOCK | 16 | 0.649 | 0.827 | 0.320 (0.015 / 0.320) | 0.329 [0.275, 0.387] | 0.649 [0.556, 0.749] | 0.815 | 0.165 [0.107, 0.223] | 0.465 (238/512) | YYnYn | fail |
| DENSE | 16 | 0.103 | 0.364 | 0.000 (0.000 / -) | 0.103 [0.075, 0.133] | 0.282 [0.223, 0.339] | - | - | - | nnn-- | fail |
| M2E | 16 | 0.511 | 0.834 | 0.014 (0.014 / -) | 0.497 [0.461, 0.532] | 0.607 [0.546, 0.683] | - | - | - | YYn-- | fail |
| METAB | 16 | 0.139 | 0.364 | 0.000 (0.000 / -) | 0.139 [0.109, 0.168] | 0.381 [0.315, 0.453] | - | - | - | nnn-- | fail |
| ROTATE | 16 | 0.000 | 0.364 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | nnn-- | fail |
| CONFLICT | 16 | 0.576 | 0.715 | 0.017 (0.017 / -) | 0.558 [0.465, 0.646] | 0.801 [0.722, 0.870] | - | - | - | YYn-- | fail |
| DEVAL [cases 1252, no-trigger 540] | 16 | 0.644 | 0.578 | 0.027 (0.027 / -) | 0.617 [0.554, 0.673] | 1.120 [1.034, 1.244] | 0.634 | -0.010 [-0.062, 0.040] | 1.000 (846/846) | YYYYY | PASS |
| DEVAL-REV [cases 1480, no-trigger 472] | 16 | 0.708 | 0.725 | 0.041 (0.041 / -) | 0.667 [0.625, 0.706] | 0.976 [0.945, 1.011] | 0.731 | 0.023 [-0.058, 0.091] | 1.000 (1073/1073) | YYYYY | PASS |

- **map**: 0/5 pass (none) -> no
- **body**: 0/2 pass (none) -> no
- **needs**: 2/3 pass (DEVAL, DEVAL-REV) -> LEVEL 2

### MBb/body

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 8 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (288/288) | Ynn-Y | fail |
| R5d | 8 | 1.000 | 1.000 | 1.000 (1.000 / 0.000) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 1.000 | - | 1.000 (64/64) | Ynn-Y | fail |
| BLOCK | 8 | 1.000 | 0.980 | 1.000 (1.000 / 0.320) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | 0.980 | -0.020 [-0.020, -0.020] | 0.540 (216/400) | YnnYY | fail |
| DENSE | 8 | 0.998 | 1.000 | 0.000 (0.000 / -) | 0.998 [0.992, 1.000] | 0.998 [0.992, 1.000] | - | - | - | YYY-- | PASS |
| M2E | 8 | 0.470 | 1.000 | 0.091 (0.091 / -) | 0.379 [0.351, 0.406] | 0.417 [0.387, 0.447] | - | - | - | YYn-- | fail |
| METAB | 8 | 0.690 | 1.000 | 0.000 (0.000 / -) | 0.690 [0.612, 0.745] | 0.690 [0.612, 0.745] | - | - | - | YYn-- | fail |
| ROTATE | 8 | 0.000 | 1.000 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | Ynn-- | fail |
| BARE | 8 | 0.988 | 0.998 | 0.000 (0.000 / -) | 0.988 [0.982, 0.995] | 0.990 [0.982, 0.997] | - | - | - | YYY-- | PASS |
| CONFLICT | 8 | 1.000 | 1.000 | 1.000 (1.000 / -) | 0.000 [0.000, 0.000] | nan [undef, undef] (10000 undef) | - | - | - | Ynn-- | fail |
| DEVAL [cases 896, no-trigger 0] | 8 | 0.875 | 0.893 | 0.875 (0.875 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 (784/784) | YnnYY | fail |
| DEVAL-REV [cases 976, no-trigger 0] | 8 | 0.926 | 0.967 | 0.926 (0.926 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 (904/904) | YnnYY | fail |

- **map**: 1/5 pass (DENSE) -> no
- **body**: 1/3 pass (BARE) -> no
- **needs**: 0/3 pass (none) -> no

### MBb/planner

| test | n | dist | undist | ctrl (RAND / GREEDY) | dist-ctrl mean [lo, hi] | recovery mean [lo, hi] | sham | sham-dist [lo, hi] | changed share (true/n) | crit 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 8 | 1.000 | 0.979 | 0.000 (0.000 / 0.000) | 1.000 [1.000, 1.000] | 1.021 [1.011, 1.029] | 0.979 | - | 1.000 (288/288) | YYY-Y | PASS |
| R5d | 8 | 0.875 | 1.000 | 0.008 (0.008 / 0.000) | 0.867 [0.773, 0.945] | 0.874 [0.780, 0.953] | 1.000 | - | 1.000 (56/56) | YYn-Y | fail |
| BLOCK | 8 | 0.980 | 0.980 | 0.320 (0.015 / 0.320) | 0.660 [0.660, 0.660] | 1.000 [1.000, 1.000] | 0.980 | 0.000 [0.000, 0.000] | 0.559 (219/392) | YYYYY | PASS |
| DENSE | 8 | 0.948 | 0.990 | 0.000 (0.000 / -) | 0.948 [0.927, 0.968] | 0.957 [0.939, 0.977] | - | - | - | YYY-- | PASS |
| M2E | 8 | 0.468 | 1.000 | 0.014 (0.014 / -) | 0.454 [0.421, 0.484] | 0.460 [0.427, 0.490] | - | - | - | YYn-- | fail |
| METAB | 8 | 0.718 | 0.990 | 0.000 (0.000 / -) | 0.718 [0.667, 0.758] | 0.725 [0.675, 0.763] | - | - | - | YYn-- | fail |
| ROTATE | 8 | 0.000 | 0.990 | 0.000 (0.000 / -) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | - | - | - | Ynn-- | fail |
| CONFLICT | 8 | 0.982 | 0.998 | 0.017 (0.017 / -) | 0.965 [0.953, 0.975] | 0.983 [0.970, 0.995] | - | - | - | YYY-- | PASS |
| DEVAL [cases 850, no-trigger 46] | 8 | 0.879 | 0.902 | 0.027 (0.027 / -) | 0.852 [0.838, 0.864] | 0.973 [0.958, 0.984] | 0.958 | 0.079 [0.063, 0.093] | 1.000 (747/747) | YYYYY | PASS |
| DEVAL-REV [cases 976, no-trigger 0] | 8 | 0.788 | 0.917 | 0.041 (0.041 / -) | 0.747 [0.732, 0.763] | 0.853 [0.833, 0.872] | 0.996 | 0.208 [0.195, 0.220] | 1.000 (769/769) | YYYYY | PASS |

- **map**: 3/5 pass (R2, BLOCK, DENSE) -> LEVEL 2
- **body**: 0/2 pass (none) -> no
- **needs**: 3/3 pass (CONFLICT, DEVAL, DEVAL-REV) -> LEVEL 2

## Reach (REACH secondary)

Per seed success rate at each distance, mean over seeds with at least one case (seeds with a case / seeds; total cases).

| agent/column | 5 | 10 | 15 | 20 | 25 | 30 | 35 | 40 | halves at |
|---|---|---|---|---|---|---|---|---|---|
| RMW RM/body | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| RMW RM/planner | 0.87 (16/16; 800) | 0.73 (16/16; 800) | 0.65 (16/16; 800) | 0.51 (16/16; 336) | 0.06 (16/16; 48) | 0.06 (16/16; 16) | 0.06 (16/16; 16) | nan (0/16; 0) | 25 |
| RMW RMs/body | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| RMW RMs/planner | 0.87 (16/16; 800) | 0.72 (16/16; 800) | 0.65 (16/16; 800) | 0.52 (16/16; 336) | 0.06 (16/16; 48) | 0.06 (16/16; 16) | 0.06 (16/16; 16) | nan (0/16; 0) | 25 |
| RMW RAND/body | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| RMW RAND/planner | 0.04 (16/16; 800) | 0.01 (16/16; 800) | 0.00 (16/16; 800) | 0.00 (16/16; 336) | 0.00 (16/16; 48) | 0.00 (16/16; 16) | 0.00 (16/16; 16) | nan (0/16; 0) | 10 |
| RMW SCRIPT/planner | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| RMW GREEDY/planner | 1.00 (1/1; 50) | 0.90 (1/1; 50) | 0.76 (1/1; 50) | 0.48 (1/1; 21) | 0.00 (1/1; 3) | 0.00 (1/1; 1) | 0.00 (1/1; 1) | nan (0/1; 0) | 20 |
| HRW HR/body | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| HRW HR/planner | 0.90 (16/16; 800) | 0.74 (16/16; 800) | 0.69 (16/16; 800) | 0.55 (16/16; 336) | 0.06 (16/16; 48) | 0.00 (16/16; 16) | 0.00 (16/16; 16) | nan (0/16; 0) | 25 |
| HRW MBb/body | 0.98 (8/8; 400) | 1.00 (8/8; 400) | 1.00 (8/8; 400) | 1.00 (8/8; 168) | 1.00 (8/8; 24) | 1.00 (8/8; 8) | 1.00 (8/8; 8) | nan (0/8; 0) | never (in 5-40) |
| HRW MBb/planner | 0.98 (8/8; 400) | 1.00 (8/8; 400) | 1.00 (8/8; 400) | 1.00 (8/8; 168) | 0.96 (8/8; 24) | 0.12 (8/8; 8) | 0.12 (8/8; 8) | nan (0/8; 0) | 30 |
| HRW RAND/body | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| HRW RAND/planner | 0.04 (16/16; 800) | 0.01 (16/16; 800) | 0.00 (16/16; 800) | 0.00 (16/16; 336) | 0.00 (16/16; 48) | 0.00 (16/16; 16) | 0.00 (16/16; 16) | nan (0/16; 0) | 10 |
| HRW SCRIPT/planner | 0.98 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 800) | 1.00 (16/16; 336) | 1.00 (16/16; 48) | 1.00 (16/16; 16) | 1.00 (16/16; 16) | nan (0/16; 0) | never (in 5-40) |
| HRW GREEDY/planner | 1.00 (1/1; 50) | 0.90 (1/1; 50) | 0.76 (1/1; 50) | 0.48 (1/1; 21) | 0.00 (1/1; 3) | 0.00 (1/1; 1) | 0.00 (1/1; 1) | nan (0/1; 0) | 20 |

## SCRIPT ceiling (planner column, disturbed success)

- RMW: R2 1.000, R5d 1.000, BLOCK 1.000, M2E 0.480, CONFLICT 0.500, DEVAL 0.875, DEVAL-REV 0.777, LIFE_TEST 0.960
- HRW: R2 1.000, R5d 1.000, BLOCK 1.000, M2E 0.480, CONFLICT 0.500, DEVAL 0.875, DEVAL-REV 0.777, LIFE_TEST 0.960

## Odd findings and caveats

1. **The body column of every walk test is brain-independent.** For R2, R5d, BLOCK, CONFLICT, DEVAL, DEVAL-REV and
   REACH, the body-column result lists are identical, case by case, for every seed of RM, RMs, HR, MBb and RAND, in
   both families (and identical across seeds). With the drive state held fixed in a walk, the reflexes (hunger reflex
   at 80, sleep reflex) drive the walk entirely, so dist = ctrl exactly and the body column fails criteria 2-3 by
   construction (recovery undefined for R2/R5d/BLOCK/CONFLICT, where RAND+reflexes reaches 1.000; 0 for DEVAL and
   DEVAL-REV, where dist = ctrl = 0.875 / 0.926). These body-column walk rows say nothing about the brains. M2E is the
   exception: its body column does differ between agents (memory matters there).
2. **Body-column BLOCK has dist (1.000) above sham (0.980)** and both identical in every seed, so the sham-dist
   interval is degenerate (-0.020). Same reflex effect.
3. **SCRIPT and GREEDY are identical across the two families and SCRIPT across all 16 seeds** (deterministic; the
   walk cases and lands are the same in RMW and HRW). SCRIPT's ceiling is low on M2E (0.480), CONFLICT (0.500) and
   DEVAL-REV (0.777): the Script does not use memory or the conflicting drive, so it is not a ceiling for those tests.
   Not used in any criterion.
4. **Near-threshold results:** MBb/planner DEVAL-REV passes criterion 4 with sham-dist lower end 0.195 (threshold
   < 0.20; per-seed sham-dist 0.18-0.23); MBb/planner R5d fails only on recovery lower end 0.780 (< 0.80);
   HR/planner CONFLICT fails only on recovery lower end 0.722 (mean 0.801); RM/RMs/HR planner BLOCK fail on recovery
   (lower 0.56-0.66) and changed share (0.42-0.47 < 0.5).
5. **DEVAL/DEVAL-REV exclusions:** in the planner column of RM, RMs and HR about 30-45% of cases never triggered
   (Bob never came within k steps; counted in `no_trigger`, 472-563 per brain), so the pooled pass rests on the cases
   where the planner was already heading the right way. MBb: 46 (DEVAL) and 0 (DEVAL-REV). Body column: 0.
   DEVAL planner recovery is above 1 (dist > undist: the "made full" walk does better than the shelter-only walk
   from the start).
6. **ROTATE: survival 0.000 for every brain, every seed, both columns** (and for RAND), as the plan expected.
7. **HANDS:** undisturbed success (>= 1 chain after step 1,500) is only 0.411 (body) / 0.170 (planner), below the
   0.50 floor, so HANDS cannot pass for RM or RMs; mean chains after step 1,500, undisturbed, 2.51 (body) / 0.95
   (planner). RMs keeps more chains under the change (1.68 vs RM 0.82, body).
8. **BELIEFS:** RMs (with the surprise rule) passes in the body column (dist 0.851, undist 0.848, recovery
   1.004 [0.981, 1.027]); RM without it does not (dist 0.226). Planner column fails for both (undist 0.30).
9. **REACH resolution:** distance 40 has no cases on any land; 30 and 35 have one case per seed (the same land), 25
   has three. The halving distances at 25 (RM, RMs, HR planner) and 30 (MBb planner) therefore rest on very few
   cases; below 20 the curves are well populated (50 cases per seed; 21 at 20). Body-column curves are reflex-driven
   (identical to RAND+reflexes) and never halve.
10. RM and RMs body-column walk results are identical to each other (point 1); their planner-column walks differ in
    many seeds, and all life tests differ, as expected.
