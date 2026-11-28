# V2-3 blind recompute (28 Nov 2026, ~9:40 am EST)

A fresh subagent, given only `questions.md`, `amendment.md` and the raw files (B_/H_ jsonl at 1M, bp_output), and told
not to open `analyse_v23.py` or its outputs, wrote its own script (`recompute/blind_v23.py`): per seed the mean over 50
lives, paired by seed, 95% percentile bootstrap over 16 seeds, 10,000 resamples, a fresh `default_rng(20261201)` for each
interval. It checked: 50 lives per file, lands exactly 997001-050 (B) and 910001-050 (home), 768 Bob Profile files.

Plain means: FROZEN B 0.670, lifespan 2408.4, home 0.859, Bob Profile 0.562 | FREE 0.709, 2431.7, 0.843, 0.523 |
SLOW 0.696, 2404.9, 0.861, 0.558 | ANCHOR 0.683, 2367.2, 0.857, 0.553 | REHEARSE 0.718, 2426.7, 0.834, 0.541 |
REPLAY 0.181, 993.4, 0.325, 0.329.

(a) B survival, arm − FROZEN: FREE +0.039 [−0.030, +0.113]; SLOW +0.026 [−0.021, +0.077]; ANCHOR +0.013 [−0.042, +0.069];
REHEARSE +0.048 [−0.010, +0.106]; REPLAY −0.489 [−0.594, −0.380]. All fail.

(b) Bob Profile lower ends (L2 R2 R5d M2 M2e G2 A2 A5s), then home survival arm − FROZEN:
- FREE −0.058 −0.137 −0.039 −0.125 −0.065 −0.088 −0.040 −0.181; home −0.016 [−0.060, +0.031]. Fail.
- SLOW −0.005 −0.118 −0.008 −0.029 −0.025 −0.062 +0.018 −0.089; home +0.003 [−0.022, +0.030]. Fail (R2, G2, A5s).
- ANCHOR −0.014 −0.066 −0.047 −0.031 −0.056 −0.086 −0.000 −0.121; home −0.001 [−0.036, +0.036]. Fail.
- REHEARSE −0.079 −0.068 −0.086 −0.075 −0.069 −0.072 −0.022 −0.144; home −0.025 [−0.100, +0.039]. Fail.
- REPLAY −0.617 −0.227 −0.133 −0.499 −0.305 −0.139 −0.379 −0.314; home −0.534 [−0.669, −0.398]. Fail.

vs SLOW (B; home; Bob Profile mean): ANCHOR −0.014 [−0.052, +0.021]; −0.004 [−0.024, +0.017]; −0.006 [−0.023, +0.011] |
REHEARSE +0.021 [−0.039, +0.079]; −0.027 [−0.094, +0.024]; −0.018 [−0.036, +0.002] | REPLAY −0.515 [−0.621, −0.404];
−0.536 [−0.667, −0.405]; −0.230 [−0.289, −0.174].

**Agreement with the frozen analysis: every number above matches `output/analysis.md` to the third decimal.**
The recompute's remark, adopted in findings: since FREE itself did not gain clearly in B, the protection question was
tested weakly.
