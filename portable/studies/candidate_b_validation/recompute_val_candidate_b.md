# Independent Blind Recompute — Candidate B Validation (Seeds 200..215)

- **Raw data:** `D:\mindlab\portable\output\candidate_b_val\candidate_b_val_all.json` (16 seeds `200..215`; 5 lives/seed in ButtonWorld, 80 lives/seed in SnakeWorld).
- **Verifier:** Fresh `self` subagent (`Blind Recompute Verifier Candidate B`), prohibited from reading `analyse_val_candidate_b.py` or any findings file.
- **Bootstrap:** 10,000-draw 95% percentile bootstrap (`np.random.default_rng(42)`).

## Agreement Check

- **ButtonWorld (80 lives/arm):** Exact match on all means (`full_cov`: `0.9000` vs `0.9500`, `survived`: `0.7875` vs `0.7750`, `felt_mean`: `0.106718` vs `0.096537`, `meals`: `137.7625` vs `165.0250`, `v_mean`: `3.015976` vs `1.928133`, `v_min`: `-20.391889` vs `-11.939800`) and all paired diffs.
- **SnakeWorld (1,280 lives/arm across L1–20, L21–50, L51–80):** Exact match on all block means, death-reason rates (`early_wall`, `wall`, `self`, `starved`), `v_mean`, `v_min`, and `max_apples`.
- **Per-seed ranking:** Exact match (`#8 seed=208` at `6.30`, `#9 seed=205` at `5.90`, overall 16-seed median `6.10` apples/life in L51–80).
- **95% Bootstrap CIs:** Match within `~0.002` Monte Carlo tolerance (`rng(0)` vs `rng(42)`).
