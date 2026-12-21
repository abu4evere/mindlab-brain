# Independent Blind Recompute — Logged Curiosity v1.1 Part B Baseline

- **Raw data:** `D:\mindlab\portable\output\curiosity_v1_1_partB_logged\partB_logged_all.json` (16 seeds `100..115`, 5 lives/seed = 80 lives/arm)
- **Verifier:** Fresh `self` subagent (`Blind Recompute Verifier Part B Logged`), prohibited from reading `analyse_partB_logged.py` or any findings file.
- **Bootstrap:** 10,000-draw 95% percentile bootstrap (`np.random.default_rng(42)`).

## Agreement Check

- **Bit-exact baseline check (`run_partB_logged.py --merge`):** `BIT_EXACT_MATCH: 160/160 lives` against `portable/output/curiosity_v1_1_partB/partB_all.json`.
- **Coverage timing (all 80 lives):** Exact match on all counts (`40/80` vs `28/80` at step 50; `48/80` vs `36/80` at step 100; `68/80` vs `50/80` at step 210; `73/80` vs `57/80` at step 500; `76/80` vs `64/80` at step 1000; `76/80` vs `67/80` at step 1500; `77/80` vs `68/80` at step 3000) and exact match on all 16-seed paired diffs (`+0.1500`, `+0.1500`, `+0.2250`, `+0.2000`, `+0.1500`, `+0.1125`, `+0.1125`).
- **Conditional timing & per-role first visits:** Exact match on all `n`, means, medians, IQRs, mins, maxes, and per-role rates/diffs.
- **Opportunity-adjusted feeder counts & rates:** Exact match on all pooled counts (`steps_total`, `steps_feeder_available`, `feeder_visits_total`, `feeder_visits_when_available`, `feeder_visits_when_unavailable`, `meals_earned`), all 16-seed paired means (`avail_frac`, `visits_per_avail_step`, `visits_per_unavail_step`, `meals_per_avail_step`, `conv_when_avail`, `conv_overall`, `zero_hunger_share_of_avail_visits`), and all paired diffs. 95% bootstrap CIs match within `~0.001` Monte Carlo tolerance (`rng(0)` vs `rng(42)`).
