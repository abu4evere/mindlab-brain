# V2-14 blind recompute

10 Dec 2026. An independent recompute from the raw output files only. I did not read analyse_v214.py, analysis.md/json,
findings, WORKLOG or roadmap. The definitions come from questions.md. I read v214.py and V27/v27.py only to learn the file formats.
Script: `scratchpad/recompute214/rc.py` (session scratchpad, not in the repo).

Method: per seed, the mean over 50 lives; differences paired by seed; a percentile bootstrap over the 16 seeds with 10,000
resamples and a fresh `np.random.default_rng(20261210)` for each interval, `idx = rng.integers(0,16,(10000,16))`, 2.5/97.5 percentiles.
1M = V29 `H_FREE_{s}.jsonl`; 2M = `H_C2M_{s}`; 3M = `H_C3M_{s}`. Home = BARE body survival, A5s = BARE planner survival,
R2 = share of True in the R2 planner "disturbed" list (36 cases per seed).

## Results

| Measure | Mean | 95% CI |
|---|---|---|
| H survival 1M (FREE) | 0.6975 | [0.6675, 0.7275] |
| H survival 2M | 0.6350 | [0.6075, 0.6625] |
| H survival 3M | 0.6750 | [0.6450, 0.7038] |
| **Primary: 3M − 1M** | **−0.0225** | **[−0.0700, +0.0225]** |
| 2M − 1M | −0.0625 | [−0.1062, −0.0187] |
| 3M − 2M (extra) | +0.0400 | [0.0000, +0.0812] |
| Lifespan 1M / 2M / 3M | 2539.4 / 2479.5 / 2539.1 | 3M: [2492.4, 2587.5] |
| Lifespan 3M − 1M | −0.3 | [−72.4, +72.6] |
| Home survival C3M / FROZEN | 0.9900 / 0.9863 | — |
| Home C3M − FROZEN | +0.0038 | [−0.0063, +0.0125] |
| A5s C3M / FROZEN | 0.7925 / 0.8237 | — |
| A5s C3M − FROZEN | −0.0312 | [−0.0638, +0.0037] |
| R2 C3M / FROZEN | 1.000 / 1.000 | — |
| R2 C3M − FROZEN | 0.000 | [0.000, 0.000] |

Brain share (oracle 1.000, RAND 0.000) equals the survival rate: 0.698 at 1M, 0.635 at 2M and 0.675 at 3M.
Seeds 3M vs 1M: 7 up, 2 the same, 7 down. Seeds 2M vs 1M: 4 up, 12 down.

## Verdicts
- **Primary, still learning: FAIL.** The lower end is −0.070, not above 0. The point estimate is slightly negative. The 2M step
  is a significant dip (−0.063, with the whole CI below 0). From 2M to 3M survival came back, but only to about the 1M level.
- **No home loss at 3M:** home PASS (lower end −0.0063 > −0.03); R2 PASS (0.000 > −0.05; both are at 1.000);
  **A5s FAIL** (lower end −0.0638, below −0.05; the point estimate is −0.031). Overall no-loss: **FAIL, because of A5s.**

## Data checks
- All 48 H files have 50 records each. The lands are exactly 997001-997050, the arm and seed fields are right, and survived is 0 or 1.
- H_C2M/H_C3M were all run on node `mindlab-2` (Oracle). H_FREE was run on `mindlab-1` (Google), as the plan says.
- All 32 home files have the right agent and seed. Each has 50 BARE body lives, 50 BARE planner lives and 36 R2 disturbed cases, with no None values.
- One oddity: `H_C2M_16.jsonl`, land 997016, has survived 0.0 with lifespan 3000. That is a death on the last step, since in
  every other record survived = 1 goes with lifespan 3000. It is harmless and changes nothing.
