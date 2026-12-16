# Step 6 check: blind recompute (16 Dec 2026)

Done by a separate assistant run on the local PC, from the raw test records only, before seeing the project's own
analysis. Script: `C:/Users/User/AppData/Local/Temp/claude/D--aiiab/cd081e49-8f2c-4a18-ae50-9d73a7d1d91c/scratchpad/recompute_s6/recompute.py`
(plus `perseed.py` for the per-file identity count; numbers also in `results.json` there). Python 3.14 + numpy.

## What I opened
- Plans: `fast/S6/questions.md`, `fast/S6/amendment.md`, `brain_v2/V228b/questions.md`, `brain_v2/V228/questions.md`.
- Raw data: `fast/S6/output/test/{ARM}_{SEED}.json` (C++) and `brain_v2/V228b/output/test/{ARM}_{SEED}.json` (Python),
  ARM in NOW-S, MEM-S, SHUF-S, NOW-L, MEM-L, SHUF-L, SEED 1-16.
- Not opened: `analyse_s6.py`, S6 `analysis.json`, `findings_numbers.md`, `output/v228b_on_cpp/`, any findings or
  recompute file, `D:/acl/WORKLOG.md`, `D:/mindlab/papers`, `analyse_v228b.py`, V2-28b's `analysis.json`.

## Method
- Per file: the mean over its 50 lives of `poison_per_1000`, `safe_per_1000` and `survived` (each life weighted equally).
- Equivalence: C++ minus Python, paired by seed (16 differences); percentile bootstrap, 10,000 resamples, a fresh
  `numpy.random.default_rng(0)` for every interval, `idx = rng.integers(0, 16, (10000, 16))`; 95% interval = 2.5th and
  97.5th percentiles (`np.percentile`, default linear interpolation) of the resampled means. "Inside" = lower end > −margin
  and upper end < +margin. Margins: poison 1.0, safe 1.0, survival 0.03.
- V2-28b verdicts, on each engine separately: MEM − NOW poison bites per 1,000 at D_short (S) and D_long (L), paired by
  seed, same bootstrap; one-sided p = share of resampled means >= 0; Holm: the smaller p must be <= 0.025, then the larger
  <= 0.05 (if the smaller fails, both fail). Guard: MEM − NOW safe bites per 1,000, 95% lower end > −0.20 x NOW's mean
  safe bites (mean over the 16 seeds of NOW's per-seed means at that delay). YES at a delay = Holm significant and guard
  holds.

## Judgement calls
1. **Guard's "95% lower end".** The plan does not say two-sided (2.5th percentile) or one-sided (5th percentile). I
   computed both; the guard holds either way on both engines, so the choice does not matter here.
2. **Per-seed value = mean over lives** (not total bites / total living steps pooled over 50 lives). The task named this.
3. **Holm** read as the standard step-down: the larger p is only tested if the smaller passes.
4. A survival interval whose upper end is −6.9e-18 (MEM-S) is a floating-point zero; it does not change the verdict,
   which is set by the lower end.

## Data checks
- All 96 files present on both sides; every file has 50 lives.
- Every file's lands are exactly 910001-910050 in order, on both sides.
- D = 14 for every -S file and 42 for every -L file; H = 50.0 in every file; both sides agree. `arm` and `seed` fields
  match the file names.
- C++ files carry `engine: "C++"`; Python files have no `engine` field. Machines: seeds 1-11 on `mindlab-2` (Oracle),
  seeds 12-16 on `mindlab-1...` (Google), the same machine for both engines of every seed (as the amendment says).
- **61 of the 96 files are bit-identical between engines** (all 50 lives' records equal, and the top-level fields);
  the other 35 differ in all 50 lives (no file is partly identical). Identical by arm: NOW-S 10/16, MEM-S 9, SHUF-S 9,
  NOW-L 11, MEM-L 11, SHUF-L 11. Seeds 2, 8, 14, 15 differ in every arm; seeds 3, 5, 6, 9, 10, 11, 16 are identical in
  every arm. (This is the 1M-step rounding split the plan foresaw: a run either never parts or parts and stays parted.)

## 1. Primary: poison bites per 1,000, C++ − Python

| arm-delay | C++ mean | Python mean | diff | 95% interval | inside ±1.0 |
|---|---|---|---|---|---|
| MEM-L | 12.484 | 12.507 | −0.023 | −0.102 .. +0.059 | yes |
| NOW-L | 12.148 | 12.314 | −0.166 | −0.599 .. +0.164 | yes |

**SAME** (both intervals entirely inside −1.0 .. +1.0).

## 2. Secondaries

Poison bites per 1,000 (margin 1.0), other four arm-delays:

| arm-delay | C++ | Python | diff | 95% interval | inside |
|---|---|---|---|---|---|
| NOW-S | 12.010 | 11.895 | +0.115 | −0.034 .. +0.333 | yes |
| MEM-S | 11.654 | 11.430 | +0.224 | −0.211 .. +0.730 | yes |
| SHUF-S | 11.336 | 11.460 | −0.124 | −0.414 .. +0.138 | yes |
| SHUF-L | 11.925 | 12.120 | −0.195 | −0.633 .. +0.126 | yes |

Safe bites per 1,000 (margin 1.0):

| arm-delay | C++ | Python | diff | 95% interval | inside |
|---|---|---|---|---|---|
| NOW-S | 12.149 | 12.197 | −0.047 | −0.183 .. +0.084 | yes |
| MEM-S | 12.017 | 12.027 | −0.009 | −0.399 .. +0.367 | yes |
| SHUF-S | 11.746 | 11.726 | +0.020 | −0.149 .. +0.234 | yes |
| NOW-L | 12.101 | 12.170 | −0.069 | −0.284 .. +0.110 | yes |
| MEM-L | 12.070 | 12.007 | +0.063 | −0.044 .. +0.183 | yes |
| SHUF-L | 11.940 | 12.042 | −0.102 | −0.285 .. +0.059 | yes |

Survival (margin 0.03):

| arm-delay | C++ | Python | diff | 95% interval | inside |
|---|---|---|---|---|---|
| NOW-S | 0.9350 | 0.9363 | −0.0013 | −0.0100 .. +0.0088 | yes |
| **MEM-S** | 0.9200 | 0.9388 | **−0.0188** | **−0.0375 .. −0.0000** | **no** (lower end past −0.03) |
| SHUF-S | 0.9425 | 0.9388 | +0.0037 | −0.0050 .. +0.0125 | yes |
| NOW-L | 0.8988 | 0.9050 | −0.0063 | −0.0275 .. +0.0088 | yes |
| MEM-L | 0.8963 | 0.8975 | −0.0013 | −0.0088 .. +0.0063 | yes |
| SHUF-L | 0.9063 | 0.9088 | −0.0025 | −0.0213 .. +0.0150 | yes |

One of 18 secondaries falls outside its margin: **survival at MEM-S** (7 of 16 seeds differ; the largest single-seed
difference is 0.10, i.e. 5 of 50 lives). Its interval also does not reach zero from below (upper end is a floating
zero), so the C++ MEM-S Bobs survived slightly less often in this sample. Poison and safe bites at MEM-S are inside.
Descriptive only per the plan.

## 3. V2-28b's verdicts on each engine

| | C++ S | C++ L | Python S | Python L |
|---|---|---|---|---|
| MEM − NOW poison / 1,000 | −0.356 | +0.336 | −0.465 | +0.193 |
| 95% interval | −1.248 .. +0.522 | −0.405 .. +1.090 | −1.200 .. +0.184 | −0.705 .. +1.072 |
| one-sided p (share >= 0) | 0.2222 | 0.8068 | 0.0926 | 0.6607 |
| Holm significant | no (0.2222 > 0.025) | no | no (0.0926 > 0.025) | no |
| guard: MEM − NOW safe / 1,000 | −0.132 | −0.031 | −0.170 | −0.163 |
| guard lower end (2.5th / 5th pct) | −0.543 / −0.477 | −0.368 / −0.313 | −0.515 / −0.464 | −0.553 / −0.492 |
| guard threshold (−0.20 x NOW safe) | −2.430 | −2.420 | −2.439 | −2.434 |
| guard holds | yes | yes | yes | yes |
| **verdict** | **NO** | **NO** | **NO** | **NO** |

**The verdicts are the same on both engines:** NO at D_short and NO at D_long, and the guard holds at both delays,
on both. The smaller p is at D_short on both engines. (Extra, descriptive, V2-28's own secondary: MEM − SHUF poison bites
C++ S +0.318 / L +0.559, Python S −0.030 / L +0.388; not part of this check.)

## Verdict
Primary **SAME**: C++ − Python poison bites per 1,000 is −0.02 (−0.10 .. +0.06) at MEM-L and −0.17 (−0.60 .. +0.16)
at NOW-L, both well inside ±1.0. All other poison and safe-bite secondaries are inside ±1.0. One secondary is outside:
survival at MEM-S, −0.019 (−0.038 .. −0.000) against ±0.03. V2-28b's YES/NO verdicts and guards agree on the two
engines (NO, NO; guards hold). 61/96 runs are bit-identical across engines.
