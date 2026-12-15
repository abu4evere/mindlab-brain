# Step 5 blind recompute (do not open analyse_s5.py, analysis.json or findings.md)

Raw files: `output/test_fresh_{ENG}_{SEED}.json` and `output/test_{ENG}_{SEED}.json`, ENG in C (C++ childhood) and PY
(V2-8's Python childhood), SEED 1-16. Each file is a JSON list of test lives; each life has a key "survived" (0 or 1).

Per seed and engine: survival = the mean of "survived" over that file's lives.
1. PRIMARY: fresh-land survival, C++ − Python, paired by seed; mean and a 95% percentile bootstrap over the 16 seeds
   (10,000 resamples, numpy default_rng(0), indices from rng.integers(0, 16, size=(10000, 16))). Is the interval entirely
   inside ±0.03?
2. The same for the test-land files (`test_{ENG}_{SEED}.json`).
3. The mean survival per engine for both. Report every number with its population (seeds, lives per file).
