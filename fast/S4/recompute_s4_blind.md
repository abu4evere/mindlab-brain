# Step 4: blind recompute (fresh session, 14 December 2026)

**Blindness.** This session never opened, read, grepped or ran `fast/S4/analyse_s4.py` or anything in
`fast/S4/output/analysis.*`, nor V2-23's `analyse_v223.py` or its analysis or findings files. It read only
`recompute_prompt.md`, `questions.md` (the frozen plan) and the raw test files. Every number below comes from a new
script, `recompute_s4_blind.py`; its full printed output is in `recompute_s4_blind_output.txt`. Not committed to git.

## Definitions used (from `recompute_prompt.md`)
- Raw files: C++ `fast/S4/output/test/{COND}_{ARM}_{SEED}.jsonl`; Python `brain_v2/V223/output/test/{COND}_{ARM}_{SEED}.jsonl`.
  ARM in ONE, MULTI, SLOW; COND in W, SHORT; SEED 1-16. One JSON line per life; one row kept per `land` (no
  duplicate lands were found, 0 rows dropped).
- Per seed: onset energy = mean of all `onsetE` values pooled over the seed's 50 lives; survival = mean of
  `past_last_winter`.
- Difference = C++ minus Python, paired by seed; 95% percentile bootstrap over the 16 seeds, 10,000 resamples,
  `numpy.random.default_rng(0)` (re-seeded for each interval).

## Population
Every file set (2 engines x 2 conditions x 3 arms): 16 seeds x 50 lives = 800 lives. Onset values pooled (C++ / Python):
W ONE 1189 / 1212; W MULTI 1095 / 1098; W SLOW 1081 / 1092; SHORT ONE 1001 / 977; SHORT MULTI 920 / 913;
SHORT SLOW 911 / 939. Machines (from the `machine` field): C++ all User-PC; Python mindlab-2 350, mindlab-1 (Google)
150, DESKTOP-B9PA260 300 lives per file set.

## 1. Primary: ONE onset energy, C++ − Python (margin ±5; 16 seeds, 800 lives per engine per condition)
| Condition | Mean | 95% interval | Seeds >0 / <0 / =0 | Inside ±5 |
|---|---|---|---|---|
| W | −1.050 | [−2.298, +0.136] | 5 / 11 / 0 | yes |
| SHORT | +1.320 | [−1.613, +4.403] | 7 / 9 / 0 | yes |

**Both inside: the primary holds.**

## 2. Secondaries (10 intervals; 16 seeds, 800 lives per engine per cell)
| Measure | Mean | 95% interval | >0 / <0 / =0 | Inside |
|---|---|---|---|---|
| MULTI onset W (±5) | −0.324 | [−1.956, +1.253] | 9 / 7 / 0 | yes |
| SLOW onset W (±5) | +0.150 | [−1.596, +2.029] | 6 / 10 / 0 | yes |
| MULTI onset SHORT (±5) | +0.276 | [−2.843, +3.222] | 8 / 8 / 0 | yes |
| SLOW onset SHORT (±5) | −2.474 | [−5.044, +0.071] | 6 / 9 / 1 | **no** (lower end 0.044 past −5) |
| ONE survival W (±0.10) | −0.024 | [−0.074, +0.018] | 6 / 9 / 1 | yes |
| MULTI survival W (±0.10) | +0.009 | [−0.043, +0.057] | 10 / 6 / 0 | yes |
| SLOW survival W (±0.10) | −0.030 | [−0.061, −0.000] | 5 / 9 / 2 | yes |
| ONE survival SHORT (±0.10) | +0.021 | [−0.023, +0.067] | 8 / 8 / 0 | yes |
| MULTI survival SHORT (±0.10) | +0.001 | [−0.029, +0.029] | 8 / 6 / 2 | yes |
| SLOW survival SHORT (±0.10) | −0.010 | [−0.035, +0.016] | 5 / 11 / 0 | yes |

**9 of 10 inside.**

## 3. Contrasts on each engine (SHORT onset energy, paired by seed, 16 seeds, 800 lives per arm)
| Engine | MULTI − SLOW | MULTI − ONE |
|---|---|---|
| C++ | +0.345 [−3.157, +3.413], 8 >0 / 8 <0 | −3.321 [−6.296, +0.013], 4 >0 / 12 <0 |
| Python | −2.406 [−5.507, +0.569], 6 >0 / 10 <0 | −2.277 [−4.647, −0.080], 5 >0 / 11 <0 |

Arm means (mean of 16 seed means), C++ / Python: W onset ONE 181.722 / 182.772, MULTI 181.077 / 181.402, SLOW
181.948 / 181.798; SHORT onset ONE 164.028 / 162.708, MULTI 160.707 / 160.431, SLOW 160.363 / 162.836. Survival W
ONE 0.4288 / 0.4525, MULTI 0.3425 / 0.3337, SLOW 0.3337 / 0.3638; SHORT ONE 0.1362 / 0.1150, MULTI 0.0863 / 0.0850,
SLOW 0.0850 / 0.0950.
