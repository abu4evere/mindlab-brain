# V2-4 blind recompute

**Computed blind on 29 Nov 2026.** I did not open the study's analysis script (`analyse_v24.py`), its outputs
(`output/analysis.json`, `analysis.md`, `analysis_stdout.txt`), any findings or recompute file, or V2-3's analysis
script. I read the frozen plan (`questions.md`, mainly "## Measures") and glanced at `v24.py` only to check file
formats. All numbers come from a fresh numpy script I wrote, kept outside D:\mindlab (session scratchpad, `rc24.py`).

## Files read (1,456 in total, all present and parsed)
- Test lives, one JSON line per life, key `survived` (0/1):
  - `V24/output/{B,H}_{SLEEP,SLEEP-TAG,SHAM-TAG}_{1..16}.jsonl`.
  - The same arms with the `_snap250k` and `_snap500k` suffixes: only checked for completeness, not analysed.
  - `V24/output/H_{NOISE20,NOISE76}_{1..16}.jsonl`. There are no B files for the NOISE arms, as the plan intends.
  - `V23/output/{B,H}_{FROZEN,FREE,SLOW}_{1..16}.jsonl`.
- Bob Profile files `{TEST}_{ARM}_{SEED}.json`, for the tests L2, R2, R5d, M2, M2e, G2, A2 and A5s:
  - `V24/bp_output` for SLEEP, SLEEP-TAG, SHAM-TAG, NOISE20 and NOISE76;
  - `V23/bp_output` for RMS, FREE and SLOW.
- `V24/output/retention_{1..16}.json`.

## Data checks
- Every expected file is present, for seeds 1-16.
- Every life file has exactly 50 lives, and no line is malformed.
- The B files hold lands 997001-997050 and the H files hold lands 910001-910050, exactly.
- In every Bob Profile file, the `test` and `agent` labels match the file name.
- Every retention file has the right `seed`, with n = 2000.
- **No issues found.**

## Definitions
- **Per-seed value:** the mean of `survived` over the seed's 50 lives. Comparisons are arm − reference, paired by seed,
  so n = 16 seed differences.
- **Bob Profile score per test:** the first key present among `success`, `survived`, `ratio` and `tracks`; otherwise
  `lifespan`/3000. In practice:
  - `success` for R2, R5d, M2 and M2e;
  - `ratio` for G2;
  - `tracks` for A2;
  - `survived` for A5s;
  - `lifespan`/3000 for L2.

  This rule came with the task brief. I could not find it written in `questions.md` or `v24.py` (it comes from earlier
  Bob Profile practice).
- **Bob Profile mean:** the mean of the 8 test scores, per seed. The reference for "vs RMS" is the RMS walker in
  `V23/bp_output`. FROZEN is RMS, so its Bob Profile is RMS's.
- **Intervals:** a percentile bootstrap over the 16 seeds, with 10,000 resamples of seed indices. The generator is
  `numpy.random.default_rng(20261202)`, and one index matrix is shared by every comparison (the original's draw order
  may differ). Primary intervals are 97.5%; secondaries are 95%.
- **Retention:** the mean over the 16 seeds of each arm's KL value in `retention_{seed}.json`.

## Per-arm means (16 seeds x 50 lives)
| arm | B survival | home survival | Bob Profile mean (8 tests) |
|---|---|---|---|
| FROZEN (= RMS) | 0.6700 | 0.8588 | 0.5624 |
| FREE | 0.7087 | 0.8425 | 0.5233 |
| SLOW | 0.6963 | 0.8613 | 0.5584 |
| SLEEP | 0.6613 | 0.8462 | 0.5610 |
| SLEEP-TAG | 0.6663 | 0.8538 | 0.5633 |
| SHAM-TAG | 0.6613 | 0.8387 | 0.5575 |
| NOISE20 (check) | — | 0.8438 | 0.5495 |
| NOISE76 (check) | — | 0.5550 | 0.4274 |

Per-test means:

| arm | L2 | R2 | R5d | M2 | M2e | G2 | A2 | A5s |
|---|---|---|---|---|---|---|---|---|
| RMS | 0.896 | 0.260 | 0.125 | 0.818 | 0.502 | 0.820 | 0.804 | 0.274 |
| FREE | 0.867 | 0.174 | 0.148 | 0.754 | 0.477 | 0.780 | 0.830 | 0.156 |
| SLOW | 0.909 | 0.170 | 0.164 | 0.818 | 0.506 | 0.795 | 0.879 | 0.226 |
| SLEEP | 0.896 | 0.257 | 0.133 | 0.830 | 0.468 | 0.809 | 0.808 | 0.287 |
| SLEEP-TAG | 0.889 | 0.253 | 0.117 | 0.821 | 0.486 | 0.835 | 0.804 | 0.301 |
| SHAM-TAG | 0.884 | 0.255 | 0.117 | 0.809 | 0.499 | 0.815 | 0.812 | 0.269 |
| NOISE20 | 0.891 | 0.260 | 0.117 | 0.816 | 0.463 | 0.801 | 0.786 | 0.262 |
| NOISE76 | 0.649 | 0.163 | 0.086 | 0.644 | 0.375 | 0.742 | 0.661 | 0.100 |

## Primary, conclusion 1 (97.5% intervals, n = 16 seeds)
| part | SLEEP | SLEEP-TAG |
|---|---|---|
| 1. B survival, arm − FROZEN (lower end must be > 0) | −0.0088 [−0.0425, +0.0238] **fail** | −0.0037 [−0.0462, +0.0300] **fail** |
| 2. B survival, arm − FREE (lower end must be > −0.03) | −0.0475 [−0.1350, +0.0325] **fail** | −0.0425 [−0.1438, +0.0463] **fail** |
| 3. home survival, arm − FROZEN (lower end must be > −0.03) | −0.0125 [−0.0362, +0.0137] **fail** | −0.0050 [−0.0275, +0.0188] pass |
| 4. Bob Profile vs RMS (no lower end below −0.05) | **fail** (M2e, G2) | pass |

Part 4 in detail, arm − RMS, mean [97.5% interval]:

| test | SLEEP | SLEEP-TAG |
|---|---|---|
| L2 | +0.0002 [−0.0205, +0.0201] | −0.0072 [−0.0267, +0.0152] |
| R2 | −0.0035 [−0.0347, +0.0260] | −0.0069 [−0.0347, +0.0191] |
| R5d | +0.0078 [+0.0000, +0.0312] | −0.0078 [−0.0469, +0.0312] |
| M2 | +0.0125 [−0.0175, +0.0400] | +0.0038 [−0.0137, +0.0225] |
| M2e | −0.0350 [**−0.0638**, −0.0050] | −0.0163 [−0.0400, +0.0075] |
| G2 | −0.0115 [**−0.0559**, +0.0382] | +0.0145 [−0.0258, +0.0569] |
| A2 | +0.0045 [−0.0134, +0.0223] | +0.0000 [−0.0312, +0.0268] |
| A5s | +0.0138 [−0.0162, +0.0475] | +0.0275 [+0.0013, +0.0563] |

SLEEP's G2 lower end, −0.056, is close to −0.05. A different bootstrap draw could move it either way. This does not
change the verdict, since SLEEP fails parts 1-3 anyway.

**Reading:**
- SLEEP fails conclusion 1, on parts 1, 2, 3 and 4.
- SLEEP-TAG fails conclusion 1, on parts 1 and 2. It passes the no-loss parts (3 and 4).
- **Overall: NO.** Neither arm passes all four parts.
- Conclusion 2 (descriptive) also fails for both arms: part 2 fails, and the B − FROZEN mean is below 0 for both.

## Do the tags matter (95%)
- SLEEP-TAG − SLEEP:
  - Bob Profile mean +0.0023 [−0.0048, +0.0095];
  - home survival +0.0075 [−0.0088, +0.0250].
- SLEEP-TAG − SHAM-TAG:
  - Bob Profile mean +0.0058 [−0.0042, +0.0160];
  - home survival +0.0150 [−0.0125, +0.0425].
- Both Bob Profile lower ends are below 0, so the answer is **no: the tags are not shown to matter.**

## Other secondaries (95%)
| arm | B − FREE | B − SLOW | home − SLOW |
|---|---|---|---|
| SLEEP | −0.0475 [−0.1213, +0.0225] | −0.0350 [−0.0863, +0.0175] | −0.0150 [−0.0425, +0.0112] |
| SLEEP-TAG | −0.0425 [−0.1300, +0.0363] | −0.0300 [−0.1063, +0.0312] | −0.0075 [−0.0350, +0.0175] |
| SHAM-TAG | −0.0475 [−0.1325, +0.0325] | −0.0350 [−0.1050, +0.0263] | −0.0225 [−0.0600, +0.0112] |

## Manipulation check: policy retention, KL(pi_old || pi_now) at 1M, on 2,000 home states (mean over 16 seeds)
| arm | mean KL | min | max |
|---|---|---|---|
| FROZEN | 0.0000 | 0.0000 | 0.0000 |
| FREE | 0.5640 | 0.2035 | 1.4166 |
| SLOW | 0.3058 | 0.1215 | 0.8844 |
| SLEEP | 0.0080 | 0.0007 | 0.0459 |
| SLEEP-TAG | 0.0073 | 0.0008 | 0.0329 |
| SHAM-TAG | 0.0076 | 0.0006 | 0.0509 |

Differences, with 95% intervals:
- SLEEP − FREE: −0.5560 [−0.7110, −0.4261].
- SLEEP-TAG − FREE: −0.5567 [−0.7134, −0.4260].
- SLEEP − SLOW: −0.2977 [−0.3957, −0.2185].

The consolidation clearly worked as a manipulation: the sleep arms stay about 70 times closer to the old policy than
FREE does. But they gain nothing in B: their B survival sits at FROZEN's level, below FREE.

## Per-seed values, for anyone who checks (seeds 1-16 in order)
B survival:
- FROZEN 0.64 0.52 0.80 0.52 0.78 0.48 0.56 0.74 0.66 0.58 0.84 0.84 0.82 0.72 0.76 0.46
- FREE 0.58 0.56 0.68 0.80 0.60 0.74 0.80 0.70 0.60 0.68 0.76 0.66 0.86 0.82 0.86 0.64
- SLOW 0.68 0.50 0.88 0.62 0.68 0.76 0.62 0.70 0.72 0.54 0.70 0.76 0.78 0.80 0.80 0.60
- SLEEP 0.72 0.42 0.74 0.46 0.70 0.52 0.52 0.64 0.70 0.62 0.90 0.78 0.86 0.74 0.80 0.46
- SLEEP-TAG 0.70 0.52 0.80 0.58 0.66 0.28 0.50 0.78 0.70 0.56 0.90 0.82 0.86 0.76 0.76 0.48
- SHAM-TAG 0.68 0.60 0.74 0.44 0.70 0.36 0.62 0.68 0.74 0.54 0.90 0.86 0.80 0.72 0.74 0.46

Home survival:
- FROZEN 0.84 0.88 0.94 0.74 0.92 0.72 0.84 0.86 0.90 0.80 0.96 0.90 0.90 0.90 0.94 0.70
- FREE 0.68 0.80 0.88 0.88 0.86 0.88 0.84 0.80 0.82 0.90 0.82 0.84 0.90 0.82 0.94 0.82
- SLOW 0.86 0.80 0.88 0.80 0.92 0.82 0.80 0.80 0.94 0.86 0.94 0.90 0.90 0.84 0.94 0.78
- SLEEP 0.92 0.84 0.94 0.80 0.86 0.70 0.84 0.78 0.88 0.78 0.92 0.88 0.96 0.84 0.90 0.70
- SLEEP-TAG 0.88 0.88 0.94 0.80 0.94 0.70 0.82 0.78 0.86 0.76 0.94 0.90 0.94 0.86 0.88 0.78
- SHAM-TAG 0.94 0.78 0.96 0.72 0.90 0.60 0.86 0.86 0.88 0.78 0.90 0.86 0.92 0.80 0.94 0.72
