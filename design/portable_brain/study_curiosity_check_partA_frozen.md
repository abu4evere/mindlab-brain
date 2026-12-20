# Curiosity v1.1 Check — Part A (REAL vs SHAM Button World)

**STATUS: PART A FROZEN — 20 December 2026 (tag `curiosity-v1-1-partA-frozen`, creator sign-off).**
**Code commit:** `e48ba2ca` (`D:\mindlab` `master`). **Tests:** `127 passed in 153.23s` (`python -m pytest portable/tests -q`), including `test_matched_probes_zero_side_effects` verifying bit-for-bit identical actions, life metrics, RNG state, weights, optimizer states, and `LearningProgress` values with probes on vs off in both REAL and SHAM.
**Part B (REAL vs REAL-ZEROED):** Kept strictly separate; not frozen and not run here.

References:
- Design: [`design.md`](file:///D:/mindlab/design/portable_brain/design.md) §14 (items 1–8, gift audit item 6, amendments 7–8)
- Draft history: [`study_curiosity_check_draft_v3_1.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_draft_v3_1.md) (and `v1`–`v3`)

---

## 1. Plain-language question (Part A)
Does curiosity v1.1 detect learnable control in the assembled agent when nothing is written in for Bob?
Specifically: does it fire in REAL, beat SHAM, keep SHAM near zero, fade after verified within-life lamp-switch mastery, learn lamp-switch control in its predictor (`ProgressHeads`), and reach decisions in REAL while staying tightly capped in SHAM?

---

## 2. Frozen Setup, Config & Parameter Counts
- **Agent:** `portable.agent.Agent(Config(), np.random.default_rng(s))` with default `Config()`:
  `d_in=16`, `d_z=24`, `d_a=6`, `hidden=32`, `lr=1e-3`, `bptt=16`, `slow_rate=0.005`, `replay_size=5000`, `replay_batch=16`, `replay_old_share=0.5`, `depth=3`, `top_k=3`, `budget=60`, `lp_protos=8`, `lp_window=20`, `reward_scale=10.0`, `gamma=0.97`.
- **Verified parameter counts (`ButtonWorld(n_buttons=5, n_lamps=6)`):**
  - **Shared core:** **6,777** (`encoder.gru`: `3,384` + `model`: `2,560` + `value`: `833`)
  - **Body-specific bundle:** **3,756** (`adapter`: `1,189` + `head`: `64` + `heads.action`: `1,472` + `heads.blind`: `1,031`)
  - **Total (`agent.n_params()`):** **10,533**
- **World:** `ButtonWorld(n_buttons=5, n_lamps=6, life=3000, hunger_rate=1/300, meal=0.3)`. Five reshuffled lives per seed (`lives = 5`, `max_steps = None`), **16 paired seeds `100..115`**, land seeds `s * 100003 + k`. One `Agent` and one `Body` object reused across all 5 lives per arm per seed.
- **Paired arms:**
  - **REAL:** plain `ButtonWorld`.
  - **SHAM:** `sham_body(ButtonWorld(), np.random.default_rng([s, 9003]))` (`_SHAM_TAG = 9003`; forwards uniformly random action, never marked fake to Bob).
- **Read-only instrumentation:**
  - Shadow re-plan with `_zero_lp_bonus` on a cloned pre-`act` RNG state.
  - Matched snapshot probes (`record_probes=True`) at `step = 1` and `step in {100, 200, ..., 2900}` while alive, scoring `copy.deepcopy(bundle.heads)` pre-update on `copy.deepcopy(body)` for each button `0..4`, then discarding copies.
  - Per-switch visit windows (`W_init` `1..20`, `W_early` `41..120`, `W_late` `161..200`, sub-blocks `161..180` & `181..200`) and descriptive natural-visit role breakdown.

---

## 3. Frozen Pass Rules — Part A (A1–A6)
All bootstrap intervals are **95% percentile bootstrap CIs** (10,000 resamples, `np.random.default_rng(0)`, 2.5th and 97.5th percentiles). Thresholds are frozen before data and never changed after seeing results.

- **A1. REAL clearly above zero:**
  - 95% CI lower bound of mean `lp_sum_REAL > 0`, **and**
  - `lp_pos_steps > 0` in at least **14 of 16** REAL seeds.
- **A2. REAL beats SHAM:**
  - 95% CI lower bound of paired `(lp_mean_REAL - lp_mean_SHAM) > 0` (`lp_mean = lp_sum / total_steps`), **and**
  - `lp_mean_REAL > lp_mean_SHAM` in at least **14 of 16** paired seeds.
- **A3. SHAM stays near zero:**
  - `mean(lp_mean_SHAM) <= 0.15 * mean(lp_mean_REAL)`. Raw SHAM `lp_mean`, `lp_pos_frac`, and `max_felt` always reported beside.
- **A4. Within-life lamp-switch mastery then curiosity fade (REAL, live bonus):**
  - Track repeated visits `v = 1..V` to each individual `switch` button within each reshuffled life (`W_init`: `1..20`, `W_early`: `41..120`, `W_late`: `161..200` with sub-blocks `161..180` and `181..200`; min `V >= 200`).
  - *Missing-seed handling:* `N_vis` = REAL seeds with `>= 1` `(life, switch)` reaching `V >= 200` (non-qualifying seeds excluded and listed, never imputed). If `N_vis < 10` -> **`INSUFFICIENT DATA (sparse repeat visits)`**.
  - *Mastery prerequisite:* `e_late <= 0.5 * e_init`, `e_late <= 0.05`, and both late 20-visit sub-blocks `<= 0.05` on pre-update raw lamp MSE `e_action_lamps`. `N_mast` = REAL seeds with `>= 1` mastered switch having `lp_early > 0` (non-mastered seeds excluded and listed). If `N_mast < 10` -> **`INSUFFICIENT DATA (fewer than 10 qualifying mastered seeds)`** (NOT a failed mastery effect).
  - *Fade (when `N_mast >= 10`, averaged per seed over its mastered switches):* `mean(lp_late) < 0.5 * mean(lp_early)` (`lp_sig`, with `lp_bonus` reported beside) **and** paired 95% CI `UB` of `(lp_late - lp_early) < 0`. Across-life `lp_mean_per_life` is diagnostic only.
- **A5. The predictor learns lamp-switch control (matched snapshot probes inside REAL):**
  - *Scope:* Evidence about the **predictor** (`ProgressHeads`), **NOT** proof that Bob prefers controllable buttons or that curiosity ignores `noise`. Live `lp_sig` by role is reported separately as a descriptive breakdown only.
  - *Missing-seed handling:* `N_qual` = REAL seeds with `>= 1` life reaching `step >= 1000` (excluded seeds listed, never imputed). If `N_qual < 12` -> **`INSUFFICIENT DATA`**. When `N_qual >= 12`, directional per-seed checks must hold in **`>= ceil(0.85 * N_qual)`** qualifying seeds (`11/12`, `12/13`, `12/14`, `13/15`, `14/16`), with 95% CIs over the `N_qual` seeds.
  - *Deterministic `switch` alone:* late `mean(e_action_lamps(switch)) < 0.05`, improves vs `step = 1` (paired 95% CI `UB < 0`), paired 95% CI `LB` of `(e_blind_lamps - e_action_lamps) > 0`, and `explained(switch) > 0` (95% CI `LB > 0`, `>= ceil(0.85 * N_qual)` seeds).
  - *`noise` verification & contrast:* `noise` flips 1 lamp on `100%` of probe transitions (lamp-index distribution logged) with `mean(e_action_lamps(noise)) >= 0.10` (near/above Bayes floor `5/36 ≈ 0.1389`); `switch` beats `noise` on `e_action_lamps` (`<`) and `explained` (`>`) with 95% CIs excluding 0 and `>= ceil(0.85 * N_qual)` seeds.
  - `feeder` (overall and split by `enabling_lamp`), `nothing`, and natural visits by role are reported separately.
- **A6. Curiosity reaches decisions in REAL, capped in SHAM:**
  - `decisions_changed > 0` in `>= 14/16` REAL seeds;
  - `mean(decisions_changed_frac_SHAM) <= 0.05` **and** `<= 0.25 * mean(decisions_changed_frac_REAL)`, with paired 95% CI `LB` of `(decisions_changed_frac_REAL - decisions_changed_frac_SHAM) > 0`.

---

## 4. Part B (Separate, Unfrozen, Not Run Here)
- **Primary outcome:** per-life full-button coverage (`buttons_tried == 5`), REAL vs REAL-ZEROED (`16` seeds, `5` lives).
- **Safety metrics & margins (`REAL - REAL-ZEROED` 95% CIs):** `survival_rate` (`-0.05`), `mean_meals` relative (`-0.10`), `mean_felt` (`+0.02`).
- **Three outcomes per safety metric:**
  1. *Within tolerance:* entire 95% CI stays inside the margin.
  2. *Harm established beyond margin:* entire 95% CI lies strictly beyond the harm margin.
  3. *Crosses margin (safety not established):* 95% CI crosses the margin (directional harm noted separately if CI also excludes 0, e.g. survival `[-0.08, -0.02]`).
- Exploration direction allows **Improves** (`CI_LB > 0`), **Neutral** (CI includes 0), or **Worsens** (`CI_UB < 0`), even if safety passes.
