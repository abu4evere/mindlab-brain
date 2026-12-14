# Step 4 blind recompute (do not open analyse_s4.py or output/analysis.*)

C++ raw files: D:/mindlab/fast/S4/output/test/{COND}_{ARM}_{SEED}.jsonl. Python raw files:
D:/mindlab/brain_v2/V223/output/test/{COND}_{ARM}_{SEED}.jsonl. One JSON line per life (key "land"; keep one row per
land). ARM in ONE, MULTI, SLOW; COND W or SHORT; SEED 1-16.
Per seed: onset energy = mean of all "onsetE" values pooled over its 50 lives; survival = mean of "past_last_winter".
Compute, paired by seed, C++ minus Python, with a 95% percentile bootstrap over the 16 seeds (10,000 resamples,
numpy default_rng(0)):
1. PRIMARY: ONE onset energy in W and in SHORT. Is each interval entirely inside (-5, +5)?
2. MULTI and SLOW onset energy in W and SHORT (margin ±5); survival past the last winter for all three arms in W and
   SHORT (margin ±0.10). How many of these 10 are inside?
3. On each engine separately: SHORT onset energy MULTI − SLOW and MULTI − ONE.
Report every number with seeds and lives beside it.
