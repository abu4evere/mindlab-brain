# V2-9 blind recompute (independent session, 5 Dec 2026)

## Blind statement
This recompute was done by a fresh assistant session (subagent) from the raw output files only. It did **not** open, read,
grep or run `analyse_v29.py`, and did not open `output/analysis*.md/json`, `output/analysis_stdout.txt`, any findings file
or any other recompute file. `questions.md` and `amendment.md` were read for the definitions and the dose rule; `v29.py`
was grepped only for file formats (gate log keys, the dose scale, the yoking rule, test lands). The script is my own,
numpy only, kept outside D:\mindlab (session scratchpad, `rc29.py`). `output/first_run/` was ignored.

## Files read (all under `D:\mindlab\brain_v2\V29\output`)
- `H_{ARM}_{SEED}.jsonl`, 6 arms x 16 seeds = 96 files; `H_{ARM}_{SEED}_snap250k.jsonl`, `_snap500k.jsonl` for the 5 trained arms (160 files).
- `tests/RMW_{ARM}_{SEED}.json`, 96 files.
- `gate_{ARM}_{SEED}.npz` (80), `kl_{ARM}_{SEED}.json` (80), `trainlog_STRESS-S_{SEED}.json` (16, only for the dose-rule scale).

## Definitions used
- Per seed: H = mean of `survived` over the 50 lives; home = mean `survived` of `tests.BARE.body`; A5s = mean `survived`
  of `tests.BARE.planner`; R2 = mean of `tests.R2.planner.disturbed` (booleans).
- Differences paired by seed (n = 16); percentile bootstrap over seeds, 10,000 resamples (numpy default_rng seed
  20261205; the same resample index set for every contrast). Primary 97.5% (two gates, Bonferroni); the rest 95%.
- Dose = mean of `mult` in each run's gate file.

## Data checks
- All 96 H files, 160 snapshot files, 96 battery files, 80 gate files and 80 KL files present.
- Every H file (main and snapshots): exactly 50 lines, lands exactly 997001-997050 (no duplicates, none missing), every
  line parses, `arm` and `seed` fields match the file name, `survived` is 0 or 1. **No issues.**
- Battery: every file has 50 BARE body lives, 50 BARE planner lives, 36 R2 planner disturbed entries; `seed` matches.
- Machines (H files): FROZEN and FREE on `mindlab-1` (Google), STRESS and SHAM arms on `mindlab-2` (Oracle).
- Yoking: each SHAM-X seed s applies exactly STRESS-X seed (s mod 16)+1's multipliers in order (checked element by
  element). Three SHAM runs made more updates than their source and wrapped by a few updates: SHAM-D 13 (15,733 vs
  15,729), SHAM-S 11 (15,745 vs 15,728), SHAM-S 15 (15,744 vs 15,741). As amendment note 3 allows.
- Dose rule: the trainlogs of STRESS-S seeds 4, 5, 7, 9, 10, 11, 12, 13, 16 show scales 1.0527-1.0738 (the repeats),
  matching the nine seeds named in amendment A1.

## 1. Arm means (n = 16 seeds; H 50 lives each, battery 50 / 50 / 36)
| arm | H | home | A5s | R2 |
|---|---|---|---|---|
| FROZEN | 0.2488 | 0.9863 | 0.8237 | 1.0000 |
| FREE | 0.6975 | 0.9963 | 0.8175 | 1.0000 |
| STRESS-D | 0.5038 | 0.8812 | 0.7200 | 0.9462 |
| STRESS-S | 0.5162 | 0.9862 | 0.8438 | 1.0000 |
| SHAM-D | 0.7000 | 0.9950 | 0.7975 | 1.0000 |
| SHAM-S | 0.6725 | 0.9938 | 0.8088 | 1.0000 |

Snapshots, H survival (250k / 500k / 1M): FREE 0.6725 / 0.7150 / 0.6975; STRESS-D 0.5925 / 0.5025 / 0.5038;
STRESS-S 0.6212 / 0.5388 / 0.5162; SHAM-D 0.6450 / 0.6800 / 0.7000; SHAM-S 0.6625 / 0.7250 / 0.6725.

Per-seed H: FROZEN 0.52 0.28 0.14 0.22 0.16 0.10 0.18 0.32 0.08 0.60 0.06 0.30 0.08 0.62 0.06 0.26;
STRESS-D 0.54 0.54 0.38 **0.00** 0.52 0.58 0.56 0.52 0.58 0.38 0.62 0.52 0.58 0.66 0.48 0.60;
STRESS-S 0.54 0.60 0.52 0.56 0.48 0.58 0.44 0.50 0.40 0.44 0.58 0.52 0.52 0.56 0.48 0.54.

## 2. Primary (97.5% intervals, n = 16 pairs)
| contrast | diff | 97.5% interval | rule | reading |
|---|---|---|---|---|
| STRESS-D − FROZEN, H | +0.2550 | [+0.1150, +0.3787] | lower > 0 | pass |
| STRESS-D − FROZEN, home | −0.1050 | [−0.2637, −0.0188] | lower > −0.03 | **fail** |
| STRESS-D − FROZEN, A5s | −0.1037 | [−0.2388, −0.0100] | lower > −0.05 | **fail** |
| STRESS-D − FROZEN, R2 | −0.0538 | [−0.2153, +0.0000] | lower > −0.05 | **fail** |
| STRESS-S − FROZEN, H | +0.2675 | [+0.1563, +0.3613] | lower > 0 | pass |
| STRESS-S − FROZEN, home | +0.0000 | [−0.0100, +0.0088] | lower > −0.03 | pass |
| STRESS-S − FROZEN, A5s | +0.0200 | [−0.0088, +0.0475] | lower > −0.05 | pass |
| STRESS-S − FROZEN, R2 | +0.0000 | [+0.0000, +0.0000] | lower > −0.05 | pass |

**STRESS-D primary: FAIL. STRESS-S primary: PASS. Study YES (by the plan's rule: either gate passes).**

STRESS-D's home loss is driven largely, not only, by seed 4, which collapsed (H 0.00, home 0.02, A5s 0.00, R2 0.139);
other seeds also sit below FROZEN on home (e.g. seed 3 0.78, seed 7 0.82, seed 2 0.86). R2 for FROZEN, FREE, STRESS-S
and both SHAMs is 1.000 in every seed, so those R2 intervals are degenerate at 0.

## 3. Timing (95%): STRESS-X − SHAM-X
| contrast | diff | 95% interval | rule | reading |
|---|---|---|---|---|
| D: home | −0.1138 | [−0.2388, −0.0350] | lower > 0 | fail |
| D: A5s | −0.0775 | [−0.1987, +0.0162] | lower > 0 | fail |
| D: R2 | −0.0538 | [−0.1615, +0.0000] | lower > 0 | fail |
| D: H | −0.1962 | [−0.2875, −0.1150] | lower > −0.03 | fail |
| S: home | −0.0075 | [−0.0175, +0.0013] | lower > 0 | fail |
| S: A5s | +0.0350 | [+0.0100, +0.0600] | lower > 0 | pass |
| S: R2 | +0.0000 | [+0.0000, +0.0000] | lower > 0 | fail (all 1.000) |
| S: H | −0.1562 | [−0.2037, −0.1113] | lower > −0.03 | fail |

**Timing secondary fails for both gates.** The only timing contrast that clears its bar is STRESS-S − SHAM-S on A5s;
in H both gated arms gain clearly less than their yoked shams.

## 4. Against free learning, and FREE's wall (95%)
| contrast | diff | 95% interval |
|---|---|---|
| STRESS-D − FREE, H | −0.1937 | [−0.2838, −0.1237] |
| STRESS-S − FREE, H | −0.1812 | [−0.2212, −0.1412] |
| FREE − FROZEN, H | +0.4487 | [+0.3650, +0.5262] |
| FREE − FROZEN, home | +0.0100 | [+0.0025, +0.0175] |
| FREE − FROZEN, A5s | −0.0062 | [−0.0475, +0.0313] |
| FREE − FROZEN, R2 | +0.0000 | [+0.0000, +0.0000] |

Gating costs gain (both gated arms gain about 0.18-0.19 less in H than FREE). **FREE loses nothing at home** (home
slightly up; A5s interval inside −0.05; R2 unchanged): this test bed does not show the wall, so by the plan's own reading
("If FREE loses nothing at home, the study says so and makes no protection claim") STRESS-S's pass is not a protection
result: free learning also gains and keeps the home skills, and gains more.

## 5. Dose (mean multiplier per run, 16 runs each)
| arm | min | mean | max | all in 0.95-1.05 | updates per run |
|---|---|---|---|---|---|
| FREE | 1.0000 | 1.0000 | 1.0000 | yes | 15,701-15,738 |
| STRESS-D | 0.9713 | 0.9869 | 1.0051 | **yes** | 15,729-18,674 |
| STRESS-S | 0.9519 | 0.9822 | 1.0192 | **yes** (after the dose-rule repeats) | 15,728-15,770 |
| SHAM-D | 0.9713 | 0.9869 | 1.0048 | yes | 15,710-15,754 |
| SHAM-S | 0.9520 | 0.9823 | 1.0193 | yes | 15,708-15,745 |

Correlation of the applied multiplier with the run's own stress (mean over 16 runs): STRESS-D 0.895, STRESS-S 0.489,
SHAM-D −0.003, SHAM-S 0.003 (yoking works as intended). STRESS-S lowest dose: seed 8, 0.9519 (inside, close to the edge).
STRESS-D made many more updates in some runs (up to 18,674: more, shorter lives); its yoked SHAMs used only the first
~15.7k of those multipliers.

## 6. KL to BEST on 2,000 home states (mean over 16 seeds)
FREE 0.870 (0.648-1.324); STRESS-D 1.692 (1.060-2.455); STRESS-S 1.813 (1.152-2.522); SHAM-D 0.986 (0.509-1.485);
SHAM-S 0.915 (0.421-1.481). The gated arms moved about twice as far from BEST as FREE or the shams.

## Data issues
None in the files. Notes: STRESS-D seed 4 is a collapsed run (survives nothing anywhere); three SHAM runs wrapped their
yoked sequence by 4-17 updates; arms ran on two machines (FROZEN/FREE Google, STRESS/SHAM Oracle), so FREE vs the gated
and sham arms also differ by machine. Bootstrap intervals here use my own resampling seed and may differ from the study's
in the third decimal; no pass/fail reading sits close enough to its bar for that to matter except STRESS-S − SHAM-S home
(upper +0.0013, not relevant to the lower-end rule) and STRESS-D − FROZEN R2 (upper exactly 0).
