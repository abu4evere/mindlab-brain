# Independent Blind Recompute — Part A (Curiosity v1.1 REAL vs SHAM)

**Verifier:** Fresh subagent (`Blind Recompute Verifier`, `b4d5d20c-8ee9-4590-8313-54662b4d9a22`), reading only [`study_curiosity_check_partA_frozen.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_partA_frozen.md) and `portable/output/curiosity_v1_1_partA/partA_all.json` (never opened `analyse_partA.py`).
**Method:** Standalone script using 10,000 bootstrap resamples (`np.random.default_rng(0)`, 2.5th and 97.5th percentiles).

## Comparison against `analyse_partA.py`

| Metric | `analyse_partA.py` | Blind Recompute | Match |
|---|---|---|---|
| **A1** `lp_sum_REAL` mean `[95% CI]`, pos seeds | `2508.778245` `[2056.875735, 2985.315390]`, `16/16` | `2508.778245` `[2056.875735, 2985.315390]`, `16/16` | Exact |
| **A2** `lp_mean_REAL - lp_mean_SHAM` `[95% CI]`, wins | `0.175662` `[0.144582, 0.210387]`, `16/16` | `0.175662` `[0.144582, 0.210387]`, `16/16` | Exact |
| **A3** `lp_mean_SHAM`, ratio, `pos_frac`, `max_felt` | `0.023254`, `0.116903`, `0.011904`, `3.851708` | `0.023254`, `0.116903`, `0.011904`, `3.851708` | Exact |
| **A4** `N_vis`, `N_mast` (excl), `lp_early` -> `lp_late`, diff CI | `16`, `13` (`106,109,112`), `0.305074` -> `0.805574`, `+0.500500` `[0.088864, 1.036693]` | `16`, `13` (`106,109,112`), `0.305074` -> `0.805574`, `+0.500500` `[0.088864, 1.036693]` | Exact |
| **A5** `N_qual`, `switch_late_e_lamps` CI, `switch_explained` CI | `16`, `0.079426` `[0.075152, 0.083753]`, `0.276215` `[0.239803, 0.309868]` | `16`, `0.079426` `[0.075152, 0.083753]`, `0.276215` `[0.239803, 0.309868]` | Exact |
| **A5** `noise` flip share, `noise_e_lamps` CI, `switch - noise` err/exp | `1.0`, `0.191547` `[0.181458, 0.200928]`, `-0.112122`, `+0.285032` | `1.0`, `0.191547` `[0.181458, 0.200928]`, `-0.112122`, `+0.285032` | Exact |
| **A6** `REAL` flips, `SHAM` flips, ratio, diff CI | `0.032165`, `0.006033`, `0.187577`, `0.026131` `[0.020643, 0.032025]` | `0.032165`, `0.006033`, `0.187577`, `0.026131` `[0.020643, 0.032025]` | Exact |
| **Verdicts** (A1..A6) | PASS, PASS, PASS, FAIL, FAIL, PASS | PASS, PASS, PASS, FAIL, FAIL, PASS | Exact |
