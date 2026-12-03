# V2-8 blind recompute (independent check, 3 Dec 2026)

**What this is.** An independent recompute of V2-8 ("Bob from his best parts") from the raw test files and the frozen
definitions only, written so the project can check its own analysis against it.

**What I opened (definitions and format only):** `V28/questions.md`, `V28/amendment.md`, `V27/questions.md`,
`V27/amendment.md`, and `V27/v27.py` and `V28/v28.py`, read only to learn what each key in the raw files means.
**Raw data read:** `V28/output/tests/RMW_{BEST,BESTs,NOBUMP}_*.json` and `FILTER_{BEST,NOBUMP}_*.json`;
`V27/output/RMW_{RM,RMs,RAND,GREEDY}_*.json`; `V27/output/HRW_{MBb,RAND,GREEDY}_*.json`.
**Not opened:** `analyse_v28.py`, `analyse_v27.py`, any `analysis.md`/`analysis.json`/`analysis_stdout.txt`, any
`findings.md`, `STATUS.md`, `D:\acl\WORKLOG.md`, `brain_v2_roadmap_draft.md`, `checks_v28.*`, the round-table notes and
the logs. No `analyse_*.py` was run. No project file was changed apart from creating this one, and nothing was committed.
The script and its full JSON output are in the session scratchpad
(`...\scratchpad\recompute28\recompute.py`, `results_20261203.json`, plus `results_20261202.json` for the sensitivity
check in M9).

## Method as implemented

**M1. Per-seed values.** For each brain, seed, test and column, the success rate is the mean over that seed's cases or
lives. Arm means are means of the per-seed rates. Seeds: BEST, BESTs, RM and RMs 1-16; NOBUMP 1-8; MBb 1-8.

**M2. Bootstrap.** For every interval, a fresh `np.random.default_rng(20261203)`,
`idx = rng.integers(0, n, (10000, n))`, the mean of each resample, and percentiles 2.5 and 97.5. Paired tests take
per-seed differences and resample those. *Judgement call:* V2-7's amendment (item 18) seeds the Levin bootstrap with
V27_SEED 20261202, and V2-8 item 7 says "analyse_v27's rules unchanged", but my brief said to use 20261203 for every
interval, so I did. Every verdict and PASS/FAIL below comes out the same with 20261202 (checked; see M9).

**M3. Primary A.** R2, planner column, `disturbed` list (the detour cases, path 5+ with detour 4+; 36 cases per seed).
BEST − RM, paired over seeds 1-16. PASS if the lower end is > 0.

**M4. Primary B.** BARE, **body** column (reflexes on, lands 910001-050, 50 lives), mean of `survived`. BEST − RM,
paired over seeds 1-16. PASS (no loss) if the lower end is > −0.03.

**M5. Ablation.** BEST − NOBUMP on the same two measures, paired over seeds 1-8. The plan sets no threshold for the
ablation, so I report the interval only.

**M6. Levin profile.** These are V2-7 amendment items 16-18 and 20 as I read them (I did not see analyse_v27):
- dist / undist / sham per test:
  - R2, R5d, BLOCK, M2E, CONFLICT, DEVAL, DEVAL-REV: the `disturbed` / `undisturbed` / `sham` lists. R2's and R5d's
    sham is the undisturbed list.
  - DENSE, METAB, ROTATE: dist = survival in that test's lives; undist (= sham) = LIFE_TEST survival in the same
    column (items 7 and 10).
  - BARE: undist = BARE body column, dist = BARE planner column (reflexes off). It counts **in the body column only**
    (item 11).
  - BELIEFS: survival in the `disturbed` vs `undisturbed` lives.
  - HANDS: per life, success = `chains_after >= 1` (item 13).
- Best control: in the disturbed condition (item 20), the larger of RAND's mean in the same column and GREEDY's mean
  (R2, R5d and BLOCK only; GREEDY has one column, used for both). For BARE the control is RAND's planner-column BARE
  (random moves, no reflexes). RAND has 16 runs; its value is the mean of its per-run rates, a fixed number that is not
  resampled. GREEDY exists for seed 1 only, in both families.
- Criteria:
  - (1) mean undist >= 0.50.
  - (2) lower end of bootstrap(dist − ctrl) >= 0.15.
  - (3) recovery: inside each resample, (mean dist − ctrl)/(mean undist − ctrl), using the same idx for dist and
    undist; lower end >= 0.80. It fails outright if the overall mean undist <= ctrl. *Judgement call:* a resample whose
    denominator is <= 0 counts as −inf. This never happened in a test where the overall undist > ctrl, so it changed
    nothing.
  - (4) BLOCK, DEVAL and DEVAL-REV only: lower end of the paired bootstrap of (sham − dist) < 0.20.
  - (5) R2, R5d, BLOCK, DEVAL and DEVAL-REV only: changed means in >= half of the successes.
- *Judgement call on (5):* I pool across all seeds' disturbed successes (sum of changed / sum of successes). I also
  computed the mean over seeds of each seed's share, and the verdict comes out the same in every test, arm and column.
- Spaces: map = R2, R5d, BLOCK, DENSE, M2E; body = METAB, ROTATE, BARE (body column only, so 2 tests in the planner
  column); needs = CONFLICT, DEVAL, DEVAL-REV; hands = HANDS; beliefs = BELIEFS.
  - "level 2" = at least two tests pass.
  - Hands and beliefs have one test each, so a pass there is "provisional (one perturbation)" (item 17).
  - Otherwise the verdict is "not".
- DEVAL / DEVAL-REV pool k = 3, 8, 15.
- I also ran the same rules on RM, RMs and MBb (MBb with the HRW family's own RAND/GREEDY controls) as context.

**M7. Bob Profile equivalents (amendment item 6).**
- R2 and R5d = `disturbed` success.
- M2 = M2E `undisturbed` (food in memory); M2E = M2E `disturbed` (food erased).
- G2 = DENSE survival.
- A5s = BARE planner-column survival.
- L2 = LIFE_TEST mean lifespan in steps (I also give LIFE_TEST survival).
- A2 = CONFLICT `disturbed` (the conflict states); I also give CONFLICT `undisturbed`.

*Judgement call:* item 6 does not name a column. I report both. In the body column, R2, R5d, M2 and CONFLICT are
saturated at 1.000 for every brain **and for RAND with reflexes**, because the hunger reflex walks the body to the food.
So the planner column is the informative one for those tests. A5s is planner-only by definition, and fresh-land
survival is body-only by definition.

**M8. Filter gap.** The mean over seeds of each file's `open`, `walls` and `gap`. I checked that gap = open − walls in
every file.

**M9. Seed sensitivity.** I re-ran everything with 20261202 (V27_SEED). Primary A: 0.722 [0.679, 0.760]. Primary B:
0.128 [0.090, 0.169]. Ablation R2: 0.559 [0.427, 0.705]. Ablation fresh: 0.018 [0.000, 0.033]. No test pass or space
verdict changed for any arm or column.

**M10. Reach probe (descriptive).** For each distance, the mean over seeds of per-seed success. Halving distance = the
first distance whose success is below half of success at 5. Distances 25, 30 and 35 have only 3, 1 and 1 cases per seed,
and 40 has none (no land has a start at path 40), so any halving at 25 or beyond rests on 3 cases per seed.

## Data checks

- **All expected files are present:**
  - RMW_BEST 1-16, RMW_BESTs 1-16, RMW_NOBUMP 1-8 and FILTER_BEST 1-16, FILTER_NOBUMP 1-8 (64 files in `tests/`, no
    extras).
  - V2-7's RMW_RM and RMW_RMs 1-16, RMW_RAND 1-16 and RMW_GREEDY **1 only**; HRW_MBb 1-8, HRW_RAND 1-16 and HRW_GREEDY
    1 only.
- **Headers:** every file's family/agent/seed matches its file name.
- **Tests:** every brain file holds all 15 tests: R2, R5d, BLOCK, REACH, M2E, CONFLICT, DEVAL, DEVAL-REV, LIFE_TEST,
  DENSE, METAB, ROTATE, BARE, BELIEFS and HANDS. MBb holds the first 13, as HRW has no BELIEFS or HANDS.
- **Columns:** every test in every brain and RAND file has both a body and a planner column. GREEDY has a planner
  column only, which is by design.
- **Case counts are consistent where they should be:**
  - R2 36, R5d 8, M2E 50 and CONFLICT 76 (38 starts × 2 states) in every file and column.
  - LIFE_TEST, DENSE, METAB, ROTATE and BARE have 50 lives; BELIEFS and HANDS have 50 per condition.
  - DEVAL has 112 cases + no_trigger and DEVAL-REV 122 in every V2-8 and RM/RMs seed-column.
  - Excluded no-trigger cases depend on the brain: for example, BEST's planner column excludes 10 in DEVAL.
- **Empty lists:** only REACH distance 40, which is empty in every file and column (226 file-columns), because no test
  land has a start at path 40. This is expected and not a data fault.
- **BLOCK case count varies with the brain in the planner column only:** 50 for every V2-8 file, and 45-49 for some
  RM, RMs and RAND files. This follows from the frozen rule of skipping a case when no wall can be placed at step 3,
  which depends on where the walker is at that point. I flag it, but it is not an error.
- **Machines (each file's `machine.node`):**
  - BEST and BESTs 1-11: Oracle (mindlab-2). This includes 4, 5, 6, 8, 9 and 10, which matches amendment item 13(a).
  - BEST and BESTs 12-14: Google.
  - BEST and BESTs 15-16 and NOBUMP 7-8: DESKTOP-B9PA260 (the PC originals), which matches item 14.
  - NOBUMP 1-5: Oracle. NOBUMP 6: Google.
- **Filter files:** `gap` equals open − walls in all 24 files.
- **Observation, not a fault:** BESTs and BEST are identical, life by life, in the BARE body column on all 16 seeds, so
  fresh-land survival with and without the surprise rule is exactly equal. They are not duplicate files: they differ in
  METAB, ROTATE, BELIEFS, HANDS, the BLOCK planner column and elsewhere. For RM against RMs, BARE body is identical in
  only 4 of 16 seeds. So with BEST's brain, the surprise rule never changed an action in the 800 fresh-land lives.
- **Reference sanity check:** my recomputed RM numbers match the figures quoted in V2-8's questions.md, which I did not
  use as inputs:
  - R2 planner 0.278; BLOCK planner 0.656; DENSE planner 0.075.
  - Fresh-land survival 0.859; RMs colour swap survival 0.851.
  - MBb planner: R2 1.000, BLOCK 0.980, DENSE 0.948.

## Results

### Primary A: detours kept (R2 success, planner column)

| | BEST | RM | BEST − RM [95%] | seeds +/−/0 | verdict |
|---|---|---|---|---|---|
| R2 planner | 1.000 | 0.278 | **0.722 [0.681, 0.760]** | 16/0/0 | **PASS** (lower end > 0) |

BEST succeeds on all 36 detour cases in every one of the 16 seeds.

### Primary B: meanings kept (fresh-land survival, BARE body, undisturbed)

| | BEST | RM | BEST − RM [95%] | seeds +/−/0 | verdict |
|---|---|---|---|---|---|
| fresh-land survival | 0.986 | 0.859 | **0.128 [0.090, 0.168]** | 16/0/0 | **PASS** (lower end > −0.03; it is in fact a gain) |

**Both kept: yes (A and B pass).**

Per seed:

| seed | BEST R2 | RM R2 | BEST fresh | RM fresh | NOBUMP R2 | NOBUMP fresh |
|---|---|---|---|---|---|---|
| 1 | 1.000 | 0.306 | 1.000 | 0.840 | 0.167 | 0.960 |
| 2 | 1.000 | 0.194 | 0.980 | 0.880 | 0.472 | 1.000 |
| 3 | 1.000 | 0.333 | 0.980 | 0.940 | 0.167 | 0.980 |
| 4 | 1.000 | 0.194 | 1.000 | 0.740 | 0.250 | 0.960 |
| 5 | 1.000 | 0.278 | 1.000 | 0.920 | 0.583 | 0.960 |
| 6 | 1.000 | 0.222 | 1.000 | 0.720 | 0.694 | 0.960 |
| 7 | 1.000 | 0.333 | 0.980 | 0.840 | 0.583 | 0.980 |
| 8 | 1.000 | 0.222 | 0.980 | 0.860 | 0.611 | 0.980 |
| 9 | 1.000 | 0.250 | 0.980 | 0.900 | – | – |
| 10 | 1.000 | 0.194 | 0.960 | 0.800 | – | – |
| 11 | 1.000 | 0.417 | 0.980 | 0.960 | – | – |
| 12 | 1.000 | 0.472 | 1.000 | 0.900 | – | – |
| 13 | 1.000 | 0.306 | 1.000 | 0.900 | – | – |
| 14 | 1.000 | 0.194 | 0.980 | 0.900 | – | – |
| 15 | 1.000 | 0.333 | 0.980 | 0.940 | – | – |
| 16 | 1.000 | 0.194 | 0.980 | 0.700 | – | – |

### Ablation: BEST − NOBUMP (seeds 1-8, paired)

| measure | BEST (1-8) | NOBUMP | BEST − NOBUMP [95%] | +/−/0 |
|---|---|---|---|---|
| R2 planner | 1.000 | 0.441 | **0.559 [0.427, 0.701]** | 8/0/0 |
| fresh-land survival | 0.990 | 0.972 | **0.018 [0.003, 0.035]** | 4/1/3 |

The bump lessons carry the detours: NOBUMP's R2 is 0.441. NOBUMP's planner R5d is 0.078 against BEST's 0.688. The
fresh-land difference is small and its lower end is marginal: 0.003 with seed 20261203 and 0.000 with 20261202.

### Secondaries: surprise rule and mid-life colour swap (BELIEFS)

| comparison | a | b | a − b [95%] | +/−/0 |
|---|---|---|---|---|
| fresh-land: BESTs − BEST | 0.986 | 0.986 | 0.000 [0.000, 0.000] | 0/0/16 (identical) |
| fresh-land: BESTs − RM | 0.986 | 0.859 | 0.128 [0.090, 0.168] | 16/0/0 |
| fresh-land: BESTs − RMs | 0.986 | 0.858 | 0.129 [0.094, 0.167] | 16/0/0 |
| colour swap, body: BESTs − BEST | 0.985 | 0.901 | 0.084 [0.071, 0.096] | 16/0/0 |
| colour swap, body: BEST − RM | 0.901 | 0.226 | 0.675 [0.622, 0.725] | 16/0/0 |
| colour swap, body: BESTs − RMs | 0.985 | 0.851 | 0.134 [0.095, 0.180] | 16/0/0 |
| stable lives (BELIEFS undist), body: BESTs − BEST | 0.986 | 0.985 | 0.001 [0.000, 0.004] | 1/0/15 |
| stable lives, body: BEST − RM | 0.985 | 0.849 | 0.136 [0.095, 0.180] | 16/0/0 |
| colour swap, planner: BESTs − BEST | 0.092 | 0.000 | 0.092 [0.056, 0.133] | 15/0/1 |
| colour swap, planner: BEST − RM | 0.000 | 0.000 | 0.000 | 0/0/16 |
| colour swap, planner: BESTs − RMs | 0.092 | 0.129 | **−0.036 [−0.070, −0.004]** | 6/9/1 |
| stable lives, planner: BEST − RM | 0.809 | 0.295 | 0.514 [0.441, 0.583] | 16/0/0 |

Means per arm for the colour swap (survival):

| | BEST | BESTs | NOBUMP | RM | RMs |
|---|---|---|---|---|---|
| body | 0.901 | 0.985 | 0.873 | 0.226 | 0.851 |
| planner | 0.000 | 0.092 | 0.000 | 0.000 | 0.129 |

One point against BEST: with reflexes off and the surprise rule on, BEST survives the colour swap slightly less often
than RMs (−0.036, interval excluding 0). With reflexes on, BESTs is clearly better.

### Filter gap (W3p's mechanism measure)

| arm | open | walls | gap | gap range over seeds |
|---|---|---|---|---|
| BEST (16) | 0.994 | 0.043 | **0.951** | 0.907 – 0.973 |
| NOBUMP (8) | 0.753 | 0.707 | **0.046** | −0.005 – 0.126 |

BEST − NOBUMP gap on seeds 1-8: 0.904 [0.880, 0.928], 8/0. For reference, MBb's own value from W3p is 0.970, cited in
amendment item 8 and not recomputed here.

### Bob Profile equivalents (means per arm; NOBUMP is seeds 1-8)

**Planner column** (the informative one for the walks):

| measure | BEST | BESTs | NOBUMP | RM | RMs | BEST − RM [95%] (+/−) |
|---|---|---|---|---|---|---|
| R2 | 1.000 | 1.000 | 0.441 | 0.278 | 0.278 | 0.722 [0.681, 0.760] (16/0) |
| R5d | 0.688 | 0.688 | 0.078 | 0.133 | 0.133 | 0.555 [0.469, 0.633] (16/0) |
| M2 (food in memory) | 1.000 | 1.000 | 0.995 | 0.824 | 0.829 | 0.176 [0.125, 0.235] (16/0) |
| M2E (memory erased) | 0.458 | 0.458 | 0.450 | 0.474 | 0.475 | −0.016 [−0.051, 0.019] (8/8) |
| DENSE survival (G2) | 0.712 | 0.705 | 0.473 | 0.075 | 0.073 | 0.637 [0.587, 0.682] (16/0) |
| BARE planner survival (A5s) | 0.824 | 0.821 | 0.708 | 0.274 | 0.263 | 0.550 [0.494, 0.602] (16/0) |
| LIFE_TEST lifespan (L2, steps) | 2384.610 | 2385.465 | 1955.350 | 1259.624 | 1278.427 | 1124.986 [980.936, 1268.642] (16/0) |
| LIFE_TEST survival | 0.765 | 0.766 | 0.580 | 0.271 | 0.284 | 0.494 [0.434, 0.556] (16/0) |
| CONFLICT disturbed (A2) | 0.970 | 0.970 | 0.799 | 0.530 | 0.530 | 0.440 [0.371, 0.515] (16/0) |
| CONFLICT undisturbed | 0.992 | 0.992 | 0.957 | 0.692 | 0.691 | 0.300 [0.244, 0.367] (16/0) |

**Body column** (reflexes on; R2, R5d, M2 and CONFLICT are saturated by the reflexes for every brain and for RAND):

| measure | BEST | BESTs | NOBUMP | RM | RMs | BEST − RM [95%] (+/−) |
|---|---|---|---|---|---|---|
| R2 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 (0/0) |
| R5d | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 (0/0) |
| M2 (food in memory) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 (0/0) |
| M2E (memory erased) | 0.460 | 0.459 | 0.455 | 0.486 | 0.487 | −0.026 [−0.064, 0.011] (7/9) |
| DENSE survival (G2) | 0.964 | 0.962 | 0.912 | 0.620 | 0.615 | 0.344 [0.274, 0.415] (16/0) |
| LIFE_TEST lifespan (L2, steps) | 2944.005 | 2945.219 | 2844.860 | 2688.139 | 2696.244 | 255.866 [187.575, 324.767] (16/0) |
| LIFE_TEST survival | 0.978 | 0.979 | 0.932 | 0.846 | 0.849 | 0.131 [0.096, 0.167] (16/0) |
| CONFLICT disturbed (A2) | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 0.000 (0/0) |
| fresh-land survival (BARE body) | 0.986 | 0.986 | 0.972 | 0.859 | 0.858 | 0.128 [0.090, 0.168] (16/0) |

Memory erased (M2E) is the one equivalent where BEST is not ahead of RM; the difference is about zero in both columns.

### Reach probe (planner column; body column is 0.980-1.000 at every distance for every arm)

| arm | 5 | 10 | 15 | 20 | 25 | 30 | 35 | halving |
|---|---|---|---|---|---|---|---|---|
| BEST | 0.981 | 1.000 | 1.000 | 0.985 | 0.354 | 0.000 | 0.000 | 25 |
| BESTs | 0.968 | 1.000 | 1.000 | 0.982 | 0.354 | 0.000 | 0.000 | 25 |
| NOBUMP | 0.980 | 0.990 | 0.962 | 0.774 | 0.000 | 0.000 | 0.000 | 25 |
| RM | 0.871 | 0.726 | 0.651 | 0.515 | 0.062 | 0.062 | 0.062 | 25 |
| RMs | 0.872 | 0.721 | 0.654 | 0.518 | 0.062 | 0.062 | 0.062 | 25 |

Cases per seed: 50, 50, 50, 21, 3, 1, 1 (and 0 at 40). Every arm halves at 25, but beyond 20 the curve rests on 3 or
fewer cases per seed. BEST holds about 1.0 up to 20, where RM has fallen to about 0.5.

### BEST against MBb, seeds 1-8 (descriptive only; different worlds)

| test (column) | BEST | MBb |
|---|---|---|
| R2 dist (planner) | 1.000 | 1.000 |
| R5d dist (planner) | 0.672 | 0.875 |
| BLOCK dist (planner) | 0.945 | 0.980 |
| DENSE survival (planner) | 0.728 | 0.948 |
| LIFE_TEST survival (planner) | 0.768 | 0.990 |
| METAB survival (planner) | 0.425 | 0.718 |
| CONFLICT dist (planner) | 0.967 | 0.982 |
| DEVAL dist (planner) | 0.873 | 0.879 |
| DEVAL-REV dist (planner) | 0.773 | 0.788 |
| M2E dist (planner) | 0.485 | 0.468 |
| DENSE survival (body) | 0.965 | 0.998 |
| LIFE_TEST survival (body) | 0.978 | 1.000 |
| METAB survival (body) | 0.515 | 0.690 |
| BARE reflexes off (body col. dist) | 0.818 | 0.988 |
| fresh-land / BARE reflexes on | 0.990 | 0.998 |

The meaning world costs the planner something on long detours (R5d), denser lands, the faster metabolism and
reflexes-off survival. It costs nothing on R2 or the needs tests.

### Levin profile

Space verdicts (V2-7 rules, V2-7's RMW controls; in the body column the body space includes BARE):

| arm | column | map | body | needs | hands | beliefs |
|---|---|---|---|---|---|---|
| **BEST** | body | not (1/5: DENSE) | not (1/3: BARE) | not (0/3) | not | **provisional** |
| **BEST** | planner | **level 2** (3/5: R2, BLOCK, DENSE) | not (0/2) | **level 2** (2/3: CONFLICT, DEVAL) | not | not |
| **BESTs** | body | not (1/5: DENSE) | not (1/3: BARE) | not (0/3) | not | **provisional** |
| **BESTs** | planner | **level 2** (3/5: R2, BLOCK, DENSE) | not (0/2) | **level 2** (2/3: CONFLICT, DEVAL) | not | not |
| **NOBUMP** | body | not (1/5: DENSE) | not (0/3) | not (0/3) | not | **provisional** |
| **NOBUMP** | planner | not (1/5: BLOCK) | not (0/2) | **level 2** (2/3: DEVAL, DEVAL-REV) | not | not |
| RM (ref.) | body | not (0/5) | not (0/3) | not (0/3) | not | not |
| RM (ref.) | planner | not (0/5) | not (0/2) | level 2 (2/3: DEVAL, DEVAL-REV) | not | not |
| RMs (ref.) | body | not (0/5) | not (0/3) | not (0/3) | not | provisional |
| RMs (ref.) | planner | not (0/5) | not (0/2) | level 2 (2/3: DEVAL, DEVAL-REV) | not | not |
| MBb (ref., HRW controls) | body | not (1/5: DENSE) | not (1/3: BARE) | not (0/3) | n/a | n/a |
| MBb (ref., HRW controls) | planner | level 2 (3/5: R2, BLOCK, DENSE) | not (0/2) | level 2 (3/3) | n/a | n/a |

Notes on the reading:
- BEST's beliefs is "provisional" even **without** the surprise rule (body column). The swap survival is 0.901 against
  0.985 undisturbed, with recovery lower end 0.904. The plan expected this only with the rule. With the rule (BESTs),
  recovery is 0.999 [0.995, 1.003].
- BEST's and BESTs's DEVAL-REV (planner) fails only on criterion (4): sham − dist lower end is 0.211, just above the
  0.20 limit. This is a near miss and does not change the needs verdict, since 2 of 3 still pass.
- In the body column, R2, R5d, BLOCK, CONFLICT, DEVAL and DEVAL-REV cannot pass for any brain. RAND with reflexes
  scores 1.000 / 1.000 / 1.000 / 1.000 / 0.875 / 0.926 there, and the brains score the same. The reflexes do these
  tasks.
- HANDS fails criterion (1) in every arm: undisturbed success (at least one chain after mid-life) is 0.43 or less.

Full per-test detail for the three V2-8 arms. Criteria 1-5 are shown as y / n / – (– = not applied). "changed" is
pooled over seeds.

**BEST, body column**

| test | undist | dist | best ctrl | dist−ctrl [95%] | recovery [95%] | sham | sham−dist [95%] | changed | criteria 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – (undist <= ctrl) | – | – | 1.000 | ynn–y | fail |
| R5d | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | 1.000 | ynn–y | fail |
| BLOCK | 0.980 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | 0.980 | −0.020 [−0.020, −0.020] | 0.540 | ynnyy | fail |
| DENSE | 0.978 | 0.964 | 0.000 (RAND) | 0.964 [0.944, 0.980] | 0.986 [0.974, 0.996] | – | – | – | yyy–– | PASS |
| M2E | 1.000 | 0.460 | 0.091 (RAND) | 0.369 [0.341, 0.399] | 0.406 [0.376, 0.439] | – | – | – | yyn–– | fail |
| METAB | 0.978 | 0.521 | 0.000 (RAND) | 0.521 [0.443, 0.605] | 0.533 [0.453, 0.619] | – | – | – | yyn–– | fail |
| ROTATE | 0.978 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |
| BARE | 0.986 | 0.824 | 0.000 (RAND) | 0.824 [0.806, 0.841] | 0.835 [0.819, 0.851] | – | – | – | yyy–– | PASS |
| CONFLICT | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | – | ynn–– | fail |
| DEVAL | 0.893 | 0.875 | 0.875 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 | ynnyy | fail |
| DEVAL-REV | 0.967 | 0.926 | 0.926 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 | ynnyy | fail |
| HANDS | 0.427 | 0.182 | 0.024 (RAND) | 0.159 [0.133, 0.186] | 0.393 [0.343, 0.443] | – | – | – | nnn–– | fail |
| BELIEFS | 0.985 | 0.901 | 0.000 (RAND) | 0.901 [0.887, 0.915] | 0.915 [0.904, 0.925] | – | – | – | yyy–– | PASS |

**BEST, planner column**

| test | undist | dist | best ctrl | dist−ctrl [95%] | recovery [95%] | sham | sham−dist [95%] | changed | criteria 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 0.984 | 1.000 | 0.000 (RAND) | 1.000 [1.000, 1.000] | 1.016 [1.009, 1.023] | – | – | 1.000 | yyy–y | PASS |
| R5d | 1.000 | 0.688 | 0.008 (RAND) | 0.680 [0.625, 0.727] | 0.685 [0.630, 0.732] | – | – | 1.000 | yyn–y | fail |
| BLOCK | 0.979 | 0.943 | 0.320 (GREEDY) | 0.622 [0.616, 0.629] | 0.945 [0.936, 0.954] | 0.970 | 0.028 [0.020, 0.034] | 0.529 | yyyyy | PASS |
| DENSE | 0.765 | 0.712 | 0.000 (RAND) | 0.712 [0.666, 0.755] | 0.931 [0.879, 0.990] | – | – | – | yyy–– | PASS |
| M2E | 1.000 | 0.458 | 0.014 (RAND) | 0.444 [0.415, 0.476] | 0.450 [0.421, 0.483] | – | – | – | yyn–– | fail |
| METAB | 0.765 | 0.427 | 0.000 (RAND) | 0.427 [0.360, 0.498] | 0.559 [0.477, 0.645] | – | – | – | yyn–– | fail |
| ROTATE | 0.765 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |
| CONFLICT | 0.992 | 0.970 | 0.017 (RAND) | 0.952 [0.940, 0.963] | 0.977 [0.965, 0.987] | – | – | – | yyy–– | PASS |
| DEVAL | 0.911 | 0.883 | 0.027 (RAND) | 0.856 [0.842, 0.869] | 0.969 [0.958, 0.979] | 0.952 | 0.069 [0.054, 0.085] | 1.000 | yyyyy | PASS |
| DEVAL-REV | 0.902 | 0.774 | 0.041 (RAND) | 0.733 [0.722, 0.746] | 0.852 [0.839, 0.865] | 0.997 | 0.223 [0.211, 0.235] | 1.000 | yyyny | fail |
| HANDS | 0.323 | 0.134 | 0.000 (RAND) | 0.134 [0.104, 0.165] | 0.415 [0.327, 0.506] | – | – | – | nnn–– | fail |
| BELIEFS | 0.809 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |

**BESTs, body column**

| test | undist | dist | best ctrl | dist−ctrl [95%] | recovery [95%] | sham | sham−dist [95%] | changed | criteria 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | 1.000 | ynn–y | fail |
| R5d | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | 1.000 | ynn–y | fail |
| BLOCK | 0.980 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | 0.980 | −0.020 [−0.020, −0.020] | 0.540 | ynnyy | fail |
| DENSE | 0.979 | 0.962 | 0.000 (RAND) | 0.962 [0.941, 0.980] | 0.983 [0.972, 0.994] | – | – | – | yyy–– | PASS |
| M2E | 1.000 | 0.459 | 0.091 (RAND) | 0.367 [0.341, 0.397] | 0.404 [0.376, 0.437] | – | – | – | yyn–– | fail |
| METAB | 0.979 | 0.532 | 0.000 (RAND) | 0.532 [0.454, 0.616] | 0.544 [0.464, 0.631] | – | – | – | yyn–– | fail |
| ROTATE | 0.979 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |
| BARE | 0.986 | 0.821 | 0.000 (RAND) | 0.821 [0.804, 0.838] | 0.833 [0.817, 0.848] | – | – | – | yyy–– | PASS |
| CONFLICT | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | – | ynn–– | fail |
| DEVAL | 0.893 | 0.875 | 0.875 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 | ynnyy | fail |
| DEVAL-REV | 0.967 | 0.926 | 0.926 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 | ynnyy | fail |
| HANDS | 0.427 | 0.320 | 0.024 (RAND) | 0.296 [0.259, 0.333] | 0.734 [0.695, 0.771] | – | – | – | nyn–– | fail |
| BELIEFS | 0.986 | 0.985 | 0.000 (RAND) | 0.985 [0.978, 0.992] | 0.999 [0.995, 1.003] | – | – | – | yyy–– | PASS |

**BESTs, planner column**

| test | undist | dist | best ctrl | dist−ctrl [95%] | recovery [95%] | sham | sham−dist [95%] | changed | criteria 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 0.984 | 1.000 | 0.000 (RAND) | 1.000 [1.000, 1.000] | 1.016 [1.009, 1.023] | – | – | 1.000 | yyy–y | PASS |
| R5d | 1.000 | 0.688 | 0.008 (RAND) | 0.680 [0.625, 0.727] | 0.685 [0.630, 0.732] | – | – | 1.000 | yyn–y | fail |
| BLOCK | 0.967 | 0.943 | 0.320 (GREEDY) | 0.622 [0.616, 0.629] | 0.961 [0.948, 0.975] | 0.948 | 0.005 [−0.004, 0.014] | 0.561 | yyyyy | PASS |
| DENSE | 0.766 | 0.705 | 0.000 (RAND) | 0.705 [0.664, 0.743] | 0.920 [0.872, 0.974] | – | – | – | yyy–– | PASS |
| M2E | 1.000 | 0.458 | 0.014 (RAND) | 0.444 [0.414, 0.476] | 0.450 [0.420, 0.483] | – | – | – | yyn–– | fail |
| METAB | 0.766 | 0.426 | 0.000 (RAND) | 0.426 [0.362, 0.494] | 0.556 [0.483, 0.637] | – | – | – | yyn–– | fail |
| ROTATE | 0.766 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |
| CONFLICT | 0.992 | 0.970 | 0.017 (RAND) | 0.952 [0.940, 0.963] | 0.977 [0.965, 0.987] | – | – | – | yyy–– | PASS |
| DEVAL | 0.909 | 0.886 | 0.027 (RAND) | 0.859 [0.846, 0.871] | 0.973 [0.964, 0.983] | 0.952 | 0.066 [0.052, 0.081] | 1.000 | yyyyy | PASS |
| DEVAL-REV | 0.903 | 0.774 | 0.041 (RAND) | 0.733 [0.722, 0.745] | 0.851 [0.838, 0.863] | 0.997 | 0.223 [0.211, 0.234] | 1.000 | yyyny | fail |
| HANDS | 0.323 | 0.240 | 0.000 (RAND) | 0.240 [0.210, 0.271] | 0.744 [0.696, 0.792] | – | – | – | nyn–– | fail |
| BELIEFS | 0.808 | 0.092 | 0.000 (RAND) | 0.092 [0.056, 0.133] | 0.115 [0.070, 0.163] | – | – | – | ynn–– | fail |

**NOBUMP, body column** (seeds 1-8)

| test | undist | dist | best ctrl | dist−ctrl [95%] | recovery [95%] | sham | sham−dist [95%] | changed | criteria 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | 1.000 | ynn–y | fail |
| R5d | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | 1.000 | ynn–y | fail |
| BLOCK | 0.980 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | 0.980 | −0.020 [−0.020, −0.020] | 0.540 | ynnyy | fail |
| DENSE | 0.932 | 0.912 | 0.000 (RAND) | 0.912 [0.900, 0.925] | 0.979 [0.960, 0.997] | – | – | – | yyy–– | PASS |
| M2E | 1.000 | 0.455 | 0.091 (RAND) | 0.364 [0.334, 0.396] | 0.400 [0.367, 0.436] | – | – | – | yyn–– | fail |
| METAB | 0.932 | 0.435 | 0.000 (RAND) | 0.435 [0.318, 0.568] | 0.466 [0.340, 0.611] | – | – | – | yyn–– | fail |
| ROTATE | 0.932 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |
| BARE | 0.972 | 0.708 | 0.000 (RAND) | 0.708 [0.663, 0.755] | 0.728 [0.687, 0.771] | – | – | – | yyn–– | fail |
| CONFLICT | 1.000 | 1.000 | 1.000 (RAND) | 0.000 [0.000, 0.000] | – | – | – | – | ynn–– | fail |
| DEVAL | 0.893 | 0.875 | 0.875 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.125 [0.125, 0.125] | 1.000 | ynnyy | fail |
| DEVAL-REV | 0.967 | 0.926 | 0.926 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 1.000 | 0.074 [0.074, 0.074] | 1.000 | ynnyy | fail |
| HANDS | 0.375 | 0.163 | 0.024 (RAND) | 0.139 [0.099, 0.181] | 0.395 [0.303, 0.498] | – | – | – | nnn–– | fail |
| BELIEFS | 0.950 | 0.873 | 0.000 (RAND) | 0.873 [0.840, 0.900] | 0.918 [0.898, 0.939] | – | – | – | yyy–– | PASS |

**NOBUMP, planner column** (seeds 1-8)

| test | undist | dist | best ctrl | dist−ctrl [95%] | recovery [95%] | sham | sham−dist [95%] | changed | criteria 1-5 | pass |
|---|---|---|---|---|---|---|---|---|---|---|
| R2 | 0.958 | 0.441 | 0.000 (RAND) | 0.441 [0.299, 0.573] | 0.460 [0.314, 0.596] | – | – | 1.000 | yyn–y | fail |
| R5d | 0.969 | 0.078 | 0.008 (RAND) | 0.070 [0.008, 0.133] | 0.073 [0.008, 0.138] | – | – | 1.000 | ynn–y | fail |
| BLOCK | 0.972 | 0.932 | 0.320 (GREEDY) | 0.612 [0.605, 0.617] | 0.939 [0.938, 0.939] | 0.970 | 0.037 [0.032, 0.040] | 0.507 | yyyyy | PASS |
| DENSE | 0.580 | 0.473 | 0.000 (RAND) | 0.473 [0.435, 0.512] | 0.815 [0.748, 0.881] | – | – | – | yyn–– | fail |
| M2E | 0.995 | 0.450 | 0.014 (RAND) | 0.436 [0.411, 0.459] | 0.445 [0.419, 0.470] | – | – | – | yyn–– | fail |
| METAB | 0.580 | 0.302 | 0.000 (RAND) | 0.302 [0.233, 0.380] | 0.522 [0.396, 0.662] | – | – | – | yyn–– | fail |
| ROTATE | 0.580 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |
| CONFLICT | 0.957 | 0.799 | 0.017 (RAND) | 0.782 [0.741, 0.828] | 0.832 [0.787, 0.885] | – | – | – | yyn–– | fail |
| DEVAL | 0.861 | 0.844 | 0.027 (RAND) | 0.817 [0.795, 0.835] | 0.979 [0.967, 0.993] | 0.764 | −0.080 [−0.123, −0.034] | 1.000 | yyyyy | PASS |
| DEVAL-REV | 0.884 | 0.815 | 0.041 (RAND) | 0.774 [0.751, 0.793] | 0.917 [0.892, 0.941] | 0.977 | 0.163 [0.144, 0.184] | 1.000 | yyyyy | PASS |
| HANDS | 0.245 | 0.108 | 0.000 (RAND) | 0.108 [0.085, 0.133] | 0.439 [0.366, 0.531] | – | – | – | nnn–– | fail |
| BELIEFS | 0.635 | 0.000 | 0.000 (RAND) | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | – | – | – | ynn–– | fail |

## Ambiguities and things to compare against the project's own analysis

1. **Bootstrap seed for the Levin intervals.** V2-7's rules say V27_SEED (20261202); the brief and V2-8 item 4 say
   20261203. I used 20261203, and no verdict depends on the choice.
2. **"Changed means" aggregation** (pooled successes vs mean of per-seed shares). Both give the same verdict
   everywhere. The narrowest case is NOBUMP BLOCK planner at 0.507.
3. **Bob Profile column.** Item 6 does not name one, so I reported both. In the body column, R2, R5d, M2 and CONFLICT
   are at the reflex ceiling (1.000 for every arm and for RAND).
4. **The control is a fixed number** (V2-7 item 2), not resampled. With 16 RAND runs this hardly matters. GREEDY has
   one run per family.
5. **DEVAL-REV criterion (4)** fails for BEST and BESTs by a small margin (sham − dist lower end 0.211 against the
   0.20 limit). An analysis that used ≤ 0.20 or a different pooling over k could differ here. The needs verdict does
   not change either way.
6. **BEST's beliefs is "provisional" without the surprise rule** (body column). If the project's reading expects this
   only for BESTs, check that point.
7. **Fresh-land survival with and without the surprise rule is identical** for BEST (all 800 lives). This is plausible,
   since the rule may never fire on fresh lands for this brain, but worth confirming.
8. **The ablation's fresh-land lower end is about 0** (0.003 or 0.000 depending on the seed). The plan names no
   threshold.
