# S5 blind recompute

- **Who:** a fresh Claude subagent that was blind to the analysis. It did not open `analyse_s5.py`, `analysis.json`,
  `findings.md` or any other analysis or findings file. It read only `recompute_prompt.md` and the raw files in `output/`.
- **Date:** Tue 15 Dec 2026, 02:52 EST (from `date`).
- **Script:** `recompute_s5_blind.py`. Its printed output is saved in `recompute_s5_blind_output.txt`.
- **Machine:** the creator's Windows PC.

## Method (as `recompute_prompt.md` asks)
- Files: `output/test_fresh_{C,PY}_{1..16}.json` (fresh land) and `output/test_{C,PY}_{1..16}.json` (test land).
- Per-seed survival: the mean of `"survived"` over the lives in one file. Every value was checked to be 0 or 1.
- Difference: C++ (C) minus Python (PY), paired by seed. The mean is taken over the 16 seeds.
- 95% interval: a percentile bootstrap over the seeds, with `numpy.random.default_rng(0)`, indices from
  `rng.integers(0, 16, size=(10000, 16))` and 10,000 resamples. The bounds are the 2.5th and 97.5th percentiles.
- The same index draw (a fresh `default_rng(0)`) was used for each land.

## Results
Population: 16 seeds per engine, 50 test lives per file, so 800 lives per engine per land.

| Land | Mean survival C++ | Mean survival Python | C++ − Python (paired mean) | 95% bootstrap CI | Inside ±0.03? |
|---|---|---|---|---|---|
| **Fresh (PRIMARY)** | 0.9800 | 0.9863 | **−0.0062** | **[−0.0162, +0.0000]** | **Yes** |
| Test | 0.9738 | 0.9775 | −0.0038 | [−0.0100, +0.0000] | Yes |

The pooled survival (all 800 lives together) equals the seed mean, because every file holds 50 lives.

**What the seeds show:** on fresh land, the two engines give exactly the same survival on 14 of 16 seeds. The only
differences are seed 14 (0.92 vs 0.98, −0.06) and seed 15 (0.94 vs 0.98, −0.04). On test land it is again 14 of 16
the same: seed 14 (0.96 vs 0.98, −0.02) and seed 15 (0.94 vs 0.98, −0.04). This recompute does not judge why. The
per-seed table is in the output file.
