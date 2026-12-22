# Independent Blind Recompute — Candidate B ButtonWorld Non-Inferiority Check

- **Raw data:** `D:\mindlab\portable\output\candidate_b_bw_ni\bw_ni_all.json` (`160` seeds `300..459`, `5` lives/seed = `800` lives/arm).
- **Verifier:** Fresh `self` subagent (`Blind Recompute Verifier BW NI`), prohibited from reading `analyse_bw_ni.py`, `study_candidate_b_buttonworld_frozen.md`, or `findings_bw_ni.md`.
- **Bootstrap:** `10,000`-draw percentile bootstrap (`np.random.default_rng(42)`).

## Agreement Check

- **Data integrity:** Exact match (`160` seeds `300..459`, `800` lives/arm, `0` pilot seeds `100..107`/`200..215`, `0` missing/non-finite values).
- **Primary outcome (`survived`):**
  - Baseline: `595/800` (`0.743750`) — exact match.
  - Candidate: `639/800` (`0.798750`) — exact match.
  - Paired diff: `+0.055000` (SD `0.277409`, SE `0.021931`) — exact match.
  - One-sided 95% lower bound: `+0.018750` (vs `+0.0188` in `analyse_bw_ni.py`) — exact match.
  - One-sided 95% upper bound: `+0.091250` (vs `+0.0913`) — exact match.
  - Two-sided 95% CI: `[+0.012500, +0.097500]` — exact match.
  - Verdict: **PASS** — exact match.
- **Secondary context metrics:** Exact match on all means and paired diffs (`full_cov +0.0400`, `felt_mean -0.019152`, `meals +19.7725`, `v_mean -1.214219`, `v_min` seed mean `-12.943522` vs `-5.025690`, overall `-60.986871` vs `-21.001270`), with 2-sided 95% CIs matching within `~0.004` Monte Carlo tolerance (`rng(0)` vs `rng(42)`).
