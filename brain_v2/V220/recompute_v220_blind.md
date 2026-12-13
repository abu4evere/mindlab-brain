# V2-20 blind recompute (13 Dec 2026)

A fresh subagent was given `recompute_prompt.md` **unchanged** (written 12 Dec, before any data). It worked only from
`questions.md` and the raw `output/test/*.jsonl`; it did not open `analyse_v220.py`, `output/analysis.*`, or any findings
or recompute files. Its script: `recompute_v220_blind.py`; its printed output: `recompute_v220_blind_output.txt`.
Data checks: all 480 files have 50 lives, no repeated lands. Bootstrap 10,000 over seeds (its own seed 777220).

## Its numbers (from its reply)
ANTIC2R, P1 / P2 / P3 (mean [lo, hi], +/- seeds):
- LONG: +26.566 [23.253, 29.489] 16/0; +16.424 [14.579, 18.334] 16/0; +0.159 [0.134, 0.184] 16/0
- THREE: +27.891 [24.927, 30.659] 16/0; +17.481 [16.254, 18.826] 16/0; +0.233 [0.193, 0.274] 16/0
- SPARSE: +12.639 [8.209, 16.804] 14/2; +15.211 [9.850, 20.390] 15/1; +0.030 [0.014, 0.046] 11/1/4
- SHORT (separate): +10.763 [8.039, 13.501]; +0.043 [-2.814, 2.893] 7/9 (fails); +0.061 [0.030, 0.091]
- **HOLDS = TRUE.** ANTIC2: HOLDS also TRUE; in SHORT all three fail.
- SHORT probes: ANTIC2R AO gain +10.929 [8.010, 14.030], WO gain +10.539 [7.841, 12.919], AO - WO +0.390 [-2.110, 3.056]
  (anticipation false); ANTIC2 AO +2.906 [-0.753, 6.391], WO +9.498, AO - WO -6.592 (false).
- THREE per winter, ANTIC2R - FROZEN onset: winter 1 +28.871 [25.945, 31.562]; winter 2 +24.810 [20.996, 28.677];
  winter 3 +17.595 [9.366, 26.680] (13 seeds; 3 seeds dropped where no life of one arm reached winter 3 alive).

## Comparison with the frozen analysis (`output/analysis.md`)
- **Every primary number matches** (P1, P2, P3 in all four conditions for both arms, to the shown decimals, with the
  same seed counts and the same verdicts: HOLDS true; SHORT fails P2 for ANTIC2R; no anticipation in the SHORT probes).
- Calm-time energy, share of the rule's gain closed, survival vs FREE, means per arm: all match.
- **One difference, a display fault in the frozen script (not a primary):** for THREE's winter 3 the frozen analysis
  printed "+nan [+nan, +nan] (12+/1- of 16)", because it did not drop the seeds with no life reaching winter 3; the
  recompute drops them and gives +17.6 [+9.4, +26.7] over 13 seeds. Its per-winter means table also averages over the
  seeds that have a value. Recorded here, not corrected in the frozen output.
- **Findings may be final.**
