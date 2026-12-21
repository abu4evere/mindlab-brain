# Independent Blind Recompute — Part B (Curiosity v1.1 REAL vs REAL-ZEROED)

**Verifier:** Fresh subagent (`Blind Recompute Verifier Part B`, `76b5e76a-dc04-43ab-b7c4-18eb2a5a472f`), reading only [`study_curiosity_check_partB_frozen.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_partB_frozen.md) and `portable/output/curiosity_v1_1_partB/partB_all.json` (never opened `analyse_partB.py`).
**Method:** Standalone script using 10,000 bootstrap resamples (`np.random.default_rng(0)`, 2.5th and 97.5th percentiles).

## Comparison against `analyse_partB.py`

| Metric | `analyse_partB.py` | Blind Recompute | Match |
|---|---|---|---|
| **Zero-LP check** (`lp_sum == 0`, `flips == 0`) | `16/16` seeds | `16/16` seeds (`max |lp_sum| = 0.0`, `total flips = 0`) | Exact |
| **Primary: `cov5`** (`REAL` vs `ZEROED`, diff CI, verdict) | `0.9625` vs `0.8500`, `+0.1125` `[0.0250, 0.2000]`, `Improves` | `0.9625` vs `0.8500`, `+0.1125` `[0.0250, 0.2000]`, `Improves` | Exact |
| **Safety: `survival_rate`** (diff CI, outcome, dir harm) | `+0.0500` `[-0.0375, 0.1375]`, `Within tolerance`, `False` | `+0.0500` `[-0.0375, 0.1375]`, `Within tolerance`, `False` | Exact |
| **Safety: `mean_meals` rel** (rel CI, raw CI, outcome, dir harm) | `-0.126368` `[-0.295409, 0.097109]`, `-21.65` `[-56.6756, 14.6775]`, `Crosses margin`, `False` | `-0.126368` `[-0.295409, 0.097109]`, `-21.65` `[-56.6756, 14.6775]`, `Crosses margin`, `False` | Exact |
| **Safety: `mean_felt`** (diff CI, outcome, dir harm) | `-0.030283` `[-0.066008, 0.002272]`, `Within tolerance`, `False` | `-0.030283` `[-0.066008, 0.002272]`, `Within tolerance`, `False` | Exact |
| **Secondary: `distinct_buttons`**, `min_visits`, `steps/life` | `+0.1500`, `+22.5875`, `+226.3000` | `+0.1500`, `+22.5875`, `+226.3000` | Exact |
| **Overall Verdict** | `Exploration: Improves \| Safety: Safety not established (crosses margin)` | `Exploration: Improves \| Safety: Safety not established (crosses margin)` | Exact |
