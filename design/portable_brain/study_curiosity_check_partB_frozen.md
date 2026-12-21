# Curiosity v1.1 Check — Part B (REAL vs REAL-ZEROED Button World)

**STATUS: PART B FROZEN — 20 December 2026 (tag `curiosity-v1-1-partB-frozen`, creator sign-off).**
**Code commit:** `bdb883f7` (`D:\mindlab` `master`; brain code unchanged from `e48ba2ca` / `curiosity-v1-1-partA-frozen`; `21 passed in 47.06s` on `test_checks.py` including `test_real_zeroed_arm_zero_lp`).
**Part A:** Kept frozen as-is (`curiosity-v1-1-partA-done`; A4 and A5 stand as fails).

References:
- Design: [`design.md`](file:///D:/mindlab/design/portable_brain/design.md) §14 (items 1–8, gift audit item 6, amendments 7–8)
- Part A protocol & findings: [`study_curiosity_check_partA_frozen.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_partA_frozen.md), [`findings.md`](file:///D:/mindlab/portable/studies/curiosity_partA/findings.md)

---

## 1. Plain-language question (Part B)
With curiosity v1.1 unchanged as tested in Part A, does Bob's current curiosity bonus help his exploration (`buttons_tried == 5` per life) without hurting his survival, meals, or felt badness?

---

## 2. Frozen Setup, Config & Parameter Counts
- **Agent:** `portable.agent.Agent(Config(), np.random.default_rng(s))` with default `Config()`:
  `d_in=16`, `d_z=24`, `d_a=6`, `hidden=32`, `lr=1e-3`, `bptt=16`, `slow_rate=0.005`, `replay_size=5000`, `replay_batch=16`, `replay_old_share=0.5`, `depth=3`, `top_k=3`, `budget=60`, `lp_protos=8`, `lp_window=20`, `reward_scale=10.0`, `gamma=0.97`.
- **Verified parameter counts (`ButtonWorld(n_buttons=5, n_lamps=6)`):**
  - **Shared core:** **6,777** (`encoder.gru`: `3,384` + `model`: `2,560` + `value`: `833`)
  - **Body-specific bundle:** **3,756** (`adapter`: `1,189` + `head`: `64` + `heads.action`: `1,472` + `heads.blind`: `1,031`)
  - **Total (`agent.n_params()`):** **10,533**
- **Paired arms (16 seeds `100..115`, `lives = 5`, `max_steps = None`, `ButtonWorld(5, 6, 3000)`, land seeds `s * 100003 + k`):**
  - **REAL:** Part A's saved REAL runs (`portable/output/curiosity_v1_1_partA/partA_all.json`, identical seeds/worlds/unchanged brain code).
  - **REAL-ZEROED:** Fresh paired runs via `check_curiosity_zeroed`, same seeds & worlds, with `bundle.lp.observe` and `bundle.lp.bonus` returning `0.0`.

---

## 3. Frozen Pass, Safety & Verdict Rules — Part B
All bootstrap intervals are **95% percentile bootstrap CIs** over the **16 paired seeds** (10,000 resamples, fresh `np.random.default_rng(0)` per CI, 2.5th and 97.5th percentiles). Thresholds are frozen before data and never changed after seeing results.

### Primary Exploration Outcome
- **Per-life full-button coverage:** `cov(s) = mean(1.0 if life["buttons_tried"] == 5 else 0.0 for life in lives)`, paired difference `cov_REAL(s) - cov_ZEROED(s)`:
  - **Improves exploration:** `CI_LB > 0`
  - **Neutral:** `CI_LB <= 0 <= CI_UB`
  - **Worsens exploration:** `CI_UB < 0` (explicitly allowed even if safety passes)
- *Secondary exploration diagnostics (logged, not primary):* mean distinct buttons tried per life, share of 5-life seeds with `buttons_tried == 5`, and mean min-button visits per life; plus `steps` diagnostic.

### Three Safety Metrics & Pre-specified Margins (`REAL - REAL-ZEROED`)
1. **`survival_rate`:** paired diff `surv_REAL(s) - surv_ZEROED(s)`, tolerance margin **`-0.05`**.
2. **`mean_meals` (relative):** paired bootstrap of `(mean(meals_REAL_boot) - mean(meals_ZEROED_boot)) / mean(meals_ZEROED_boot)`, tolerance margin **`-0.10`** (raw paired `meals_REAL - meals_ZEROED` CI also reported beside).
3. **`mean_felt` (higher is worse):** paired diff `felt_REAL(s) - felt_ZEROED(s)`, tolerance margin **`+0.02`**.

### Three Per-Metric Safety Outcomes
- For **lower-is-worse** metrics (`survival_rate`, `mean_meals` relative, margin `M < 0`):
  1. **Within tolerance:** `CI_LB >= M`
  2. **Harm established beyond margin:** `CI_UB < M`
  3. **Crosses margin (safety not established):** `CI_LB < M <= CI_UB` (note directional harm separately if `CI_UB < 0`)
- For **higher-is-worse** metric (`mean_felt`, margin `M > 0`):
  1. **Within tolerance:** `CI_UB <= M`
  2. **Harm established beyond margin:** `CI_LB > M`
  3. **Crosses margin (safety not established):** `CI_LB <= M < CI_UB` (note directional harm separately if `CI_LB > 0`)

### Overall Part B Verdict
Reported as **`Exploration: <Improves / Neutral / Worsens> | Safety: <Within tolerance on all 3 / Safety not established (crosses margin) / Harm established beyond margin>`**.
