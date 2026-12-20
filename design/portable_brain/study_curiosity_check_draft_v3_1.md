# Curiosity v1.1 Check (REAL vs SHAM Button World) — Study Plan

**STATUS: DRAFT v3.1 — NOT FROZEN, NOT RUN.**
Small revision of [`study_curiosity_check_draft_v3.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_draft_v3.md) (v1, v2, and v3 kept as history). Do not change code, freeze/tag, or run `check_curiosity` for study data until frozen.

**What changed from v3:**
1. **A5 reframed ("the predictor learns lamp-switch control"):** Clarifies that matched snapshot probes measure **predictor accuracy and action-vs-blind advantage** (`ProgressHeads`), **not** the live curiosity bonus (`LearningProgress.observe`). Keeps REAL-vs-SHAM (`A1–A3`, `A6`) and live-bonus results (`A4` + descriptive natural-visit breakdown) strictly separate. Explicitly forbids claiming that *curiosity* ignores `noise` based on A5 probes alone.
2. **Consistent seed counts & pre-specified missing-seed handling (A5 and A4):** Replaces A5's fixed `14/16` count against `>= 12` qualifying seeds with `ceil(0.85 * N_qual)` over the `N_qual` qualifying seeds, and explicitly specifies how non-qualifying seeds are excluded and reported in both A4 and A5.
3. **Part B single primary exploration metric + 4-way safety vs harm verdicts:** Picks **per-life full-button coverage** (`buttons_tried == 5` share across lives) as the sole primary exploration metric, and adds a **"Safety not established (inconclusive)"** verdict when a confidence interval crosses a safety limit without statistically supported harm.
4. **Mandatory pre-data probe-invariance gate:** Explicitly requires verifying bit-identical live action sequence, metrics, and final `agent.rng` state with probes enabled vs disabled before collecting any study data.

References:
- Design: [`design.md`](file:///D:/mindlab/design/portable_brain/design.md) §14 (items 1–8, including the gift audit in item 6 and amendments in items 7–8)
- Council round table: [`roundtable_curiosity_2026-12-20.md`](file:///D:/mindlab/design/portable_brain/roundtable_curiosity_2026-12-20.md)
- Merged harness: [`portable/checks.py`](file:///D:/mindlab/portable/checks.py) at `D:\mindlab` master (code merge `a72ea93a`, ledger refreshed `31a6339c`, 126 tests passing in 134.01s).

---

## 1. Plain-language questions (split claims, independent execution)
- **Part A — Detects learnable control (REAL vs SHAM):** Does curiosity v1.1 fire on controllable actions, reject SHAM, fade after verified within-life lamp-switch mastery, learn deterministic lamp-switch control in its predictor, and reach decisions in REAL while staying tightly capped in SHAM? **Part A is frozen and run on its own; Part B is NOT a condition for running or judging Part A.**
- **Part B — Improves exploration safely (REAL vs REAL-ZEROED):** Separate behavioral test — does turning curiosity on improve per-life full-button coverage without hurting meals or survival beyond pre-specified safety limits?

---

## 2. Experimental setup & exact parameter counts
- **Agent:** Assembled `portable.agent.Agent(Config(), np.random.default_rng(s))` with default `Config()` (`d_in=16`, `d_z=24`, `d_a=6`, `hidden=32`, `lr=1e-3`, `bptt=16`, `slow_rate=0.005`, `replay_size=5000`, `replay_batch=16`, `replay_old_share=0.5`, `depth=3`, `top_k=3`, `budget=60`, `lp_protos=8`, `lp_window=20`, `reward_scale=10.0`, `gamma=0.97`).
  - **Exact script-verified parameter counts (`ButtonWorld(n_buttons=5, n_lamps=6)`):**
    - **Shared core: 6,777** (`encoder.gru`: 3,384 + `model`: 2,560 + `value`: 833)
    - **Per-body bundle: 3,756** (`adapter`: 1,189 + `head`: 64 + `heads.action`: 1,472 + `heads.blind`: 1,031)
    - **Total (`agent.n_params()`): 10,533**
  - Never reset across lives (`_run_curiosity_arm` reuses one `Agent` and one `Body` object per arm per seed).
- **World:** `ButtonWorld(n_buttons=5, n_lamps=6, life=3000, hunger_rate=1/300, meal=0.3)`. Five reshuffled lives per seed (`lives = 5`, `max_steps = None`), 16 paired seeds `100..115`, land seeds `s * 100003 + k`. Button roles (1 `feeder`, 2 `switch`, 1 `noise`, 1 `nothing`) and lamp wirings are dealt anew on every `reset(land_seed)`.
- **Arms:**
  - **REAL** (Part A & Part B): plain `ButtonWorld`, curiosity on.
  - **SHAM** (Part A control): `sham_body(ButtonWorld(), np.random.default_rng([s, 9003]))`, curiosity on. Forwards a uniformly random action from its own RNG (`_SHAM_TAG = 9003`) instead of `a`; nothing marks SHAM as fake to Bob (gift audit, §14.6).
  - **REAL-ZEROED** (Part B behavioral control): plain `ButtonWorld`, same seeds, curiosity zeroed (`lp.observe` and `lp.bonus` return `0.0`, with no change to `Agent` or `Config`).
- **Shadow re-plan (zero side effects):** At every step, `check_curiosity` snapshots `agent.rng.bit_generator.state` before `agent.act(obs)`, then re-runs `plan(...)` with `_zero_lp_bonus` on a cloned RNG with that exact pre-`act` state.

### Matched snapshot probes (feasibility & boundary)
- **Can matched snapshot probes be done cleanly?** **Yes.** `ButtonWorld` and `ProgressHeads` deep-copy cleanly (`copy.deepcopy`), and `ProgressHeads.score()` is pure (forward-only, zero weight, gradient, Adam, or RNG mutation).
- **Procedure (post-freeze):** On a fixed schedule (`step = 1` before learning on the new land, then `step in {100, 200, ..., 2900}` while alive), right after `agent.act(obs)` and before `body.step(a)`/`agent.learn()`, deep-copy `body` and `bundle.heads`, step each button `b in 0..4` on a fresh copy of that `body` snapshot, score `heads_copy.score(agent.z, bundle.adapter.act_emb[b], target_b)` pre-update, and discard all copies.
- **Boundary:** Matched snapshot probes measure **predictor error and explained share**, not the live 20-visit `LearningProgress.observe()` bonus. Live `lp_sig` by button role is logged separately on naturally chosen visits as a **descriptive breakdown only**, never substituted for matched probes.
- **`noise` trigger note:** In [`portable/worlds/buttons.py`](file:///D:/mindlab/portable/worlds/buttons.py#L159-L161), `noise` flips 1 uniformly random lamp out of 6 on 100% of presses. Its irreducible Bayes lamp-MSE floor is **`5/36 ≈ 0.1389`** (vs `0.0` for deterministic `switch` or `nothing`). Rule A5 verifies this random-trigger behavior directly.

---

## 3. Exact Pass Rules — Part A (REAL vs SHAM: Detects Learnable Control)
All bootstrap intervals are **95% percentile bootstrap CIs** over the relevant seeds (10,000 resamples, `np.random.default_rng(0)`, 2.5th and 97.5th percentiles). All six rules must pass:

- **A1. REAL clearly above zero:**
  - 95% CI lower bound of mean `lp_sum_REAL > 0`, **and**
  - `lp_pos_steps > 0` in at least **14 of 16** REAL seeds.
- **A2. REAL beats SHAM:**
  - 95% CI lower bound of paired `(lp_mean_REAL - lp_mean_SHAM) > 0` (`lp_mean = lp_sum / total_steps`), **and**
  - `lp_mean_REAL > lp_mean_SHAM` in at least **14 of 16** paired seeds.
- **A3. SHAM stays near zero (residual leak & R7 check):**
  - `mean(lp_mean_SHAM) <= 0.15 * mean(lp_mean_REAL)`.
  - Raw `lp_mean_SHAM`, `lp_pos_frac_SHAM`, and `max_felt_SHAM` are always reported beside it.
- **A4. Within-life lamp-switch mastery THEN curiosity fade (REAL, live bonus):**
  - Keep all 5 reshuffled lives. Within each life separately, track repeated visits `v = 1..V` to each individual deterministic lamp switch (`role == "switch"`).
  - **Fixed windows up front (no early-quarter max picking):**
    - `W_init`: visits `1..20`
    - `W_early`: visits `41..120` (80 visits, opening right after `2 * lp_window = 40`)
    - `W_late`: visits `161..200` (40 visits, split into two 20-visit sub-blocks `161..180` and `181..200`)
  - **Minimum visits & missing-seed handling:** Let `N_vis` be the count of REAL seeds (`0..16`) with at least one `(life, switch_button)` reaching `V >= 200`. Non-qualifying seeds (`V < 200` in all lives) are **excluded** from mastery/fade means and CIs and listed explicitly (never imputed as 0).
  - **Step 1 — Sparse-data guard:** If `N_vis < 10`, A4 verdict is **`INSUFFICIENT DATA`** (never mastery, never pass).
  - **Step 2 — Mastery prerequisite (checked BEFORE testing bonus fade):** On each `V >= 200` `(life, switch_button)`, compute pre-update raw lamp MSE `e_action_lamps` (6 lamp channels). A switch is **mastered** iff:
    1. `e_late <= 0.5 * e_init` (raw lamp MSE improved by `>= 50%` from `W_init` to `W_late`), **and**
    2. `e_late <= 0.05` **and** both late 20-visit sub-blocks (`161..180` and `181..200`) have mean `e_action_lamps <= 0.05`.
    - Let `N_mast` be the count of REAL seeds with `>= 1` mastered switch having `lp_early > 0` (non-mastered seeds excluded and listed). If `N_vis >= 10` and `N_mast < 10`, A4 verdict is **`FAIL`** (no verified lamp mastery / no early curiosity on mastered switches).
  - **Step 3 — Curiosity fade after verified mastery (over the `N_mast` mastered seeds):** Averaged per seed across its mastered switches:
    - `mean(lp_late) < 0.5 * mean(lp_early)` for `lp_sig` (with `lp_bonus` reported beside and checked for the same `< 0.5` drop), **and**
    - Paired 95% CI upper bound of `(lp_late - lp_early) < 0` across the `N_mast` seeds.
  - Across-life `lp_mean_per_life` (lives 1–5) is **diagnostic only**.
- **A5. The predictor learns lamp-switch control (matched snapshot probes inside REAL):**
  - *Scope:* Measures **predictor accuracy and action-vs-blind advantage** (`ProgressHeads`), **not** the live curiosity bonus. Do **not** claim that curiosity ignores `noise` based on A5 probes alone; live `lp_sig` on natural visits (including `noise`) is reported separately as a descriptive breakdown, and world-level rejection of uncontrollable outcomes is tested in A2/A3/A6.
  - *Schedule & missing-seed handling:* Snapshots at `step = 1` (pre-learning baseline) and `step in {100, 200, ..., 2900}` while alive; late probe window = `step >= 1000`. A seed qualifies iff `>= 1` of its 5 REAL lives reaches `step >= 1000`. Let `N_qual` be the number of qualifying seeds (`0 <= N_qual <= 16`). Non-qualifying seeds are **excluded** from late-probe means and CIs and listed explicitly (never imputed as 0). If `N_qual < 12`, A5 verdict is **`INSUFFICIENT DATA`**. When `N_qual >= 12`, every directional per-seed check below must hold in at least **`ceil(0.85 * N_qual)`** qualifying seeds (`11/12`, `12/13`, `12/14`, `13/15`, `14/16`), with 95% CIs computed over the `N_qual` seeds.
  - **Deterministic `switch` stands on its own (separate from `feeder`):**
    1. Late `e_action_lamps(switch)`: mean across `N_qual` seeds `< 0.05`, **and** improves over `step = 1` baseline (paired 95% CI upper bound of `late - step1 < 0`).
    2. Late action-vs-blind advantage on `switch`: paired 95% CI lower bound of `(e_blind_lamps(switch) - e_action_lamps(switch)) > 0`, **and** `explained(switch) > 0` (95% CI lower bound `> 0`, positive in `>= ceil(0.85 * N_qual)` seeds).
  - **`noise` trigger verification & `switch` vs `noise` predictor contrast (same `N_qual` seeds):**
    1. *Manipulation check:* `noise` flips exactly 1 lamp on `100%` of probe transitions (lamp-index distribution logged) **and** mean `e_action_lamps(noise) >= 0.10` (stays near/above Bayes floor `5/36 ≈ 0.1389`).
    2. `e_action_lamps(switch) < e_action_lamps(noise)` (paired 95% CI upper bound `< 0`, holds in `>= ceil(0.85 * N_qual)` seeds).
    3. `explained(switch) > explained(noise)` (paired 95% CI lower bound `> 0`, holds in `>= ceil(0.85 * N_qual)` seeds).
  - **Reported separately (not bundled into `switch`):** `feeder` (overall and split by `enabling_lamp == 1` vs `0`), `nothing` (deterministic zero-change floor `0.0`), and naturally chosen visits (`visits`, `lp_sum`, `lp_per_visit`, `lp_pos_steps`, late-life `lp`) by role as a **descriptive breakdown only**.
- **A6. Curiosity reaches decisions in REAL, capped in SHAM (M1 check):**
  - `decisions_changed > 0` in at least **14 of 16** REAL seeds;
  - **SHAM decision-flip limit:** `mean(decisions_changed_frac_SHAM) <= 0.05` (`<= 5%` of steps) **and** `mean(decisions_changed_frac_SHAM) <= 0.25 * mean(decisions_changed_frac_REAL)`, with paired 95% CI lower bound of `(decisions_changed_frac_REAL - decisions_changed_frac_SHAM) > 0`. Raw `decisions_changed_frac` and `max_felt` in both arms always reported beside.

---

## 4. Exact Pass & Safety Rules — Part B (REAL vs REAL-ZEROED)
Separate behavioral test; **not** a condition for running or passing Part A. Paired 95% percentile bootstrap CIs (`REAL - REAL-ZEROED`, 16 seeds, 10,000 resamples, `default_rng(0)`).

- **One primary exploration metric:** **per-life full-button coverage** = share of lives (out of 5 lives per seed, averaged per seed then across the 16 seeds) in which all 5 buttons are tried (`buttons_tried == 5`).
  - *Secondary exploration diagnostics:* mean distinct buttons tried per life, and share of 5-life seeds with `buttons_tried == 5` across the run.
- **Pre-specified safety (non-inferiority) bounds:**
  1. `survival_rate`: safety limit `CI_LB >= -0.05` (at most 5 percentage points drop); **supported harm** only if `CI_UB < 0`.
  2. `mean_meals`: safety limit `CI_LB` of `(meals_REAL - meals_ZEROED) / mean(meals_ZEROED) >= -0.10` (at most 10% relative drop; raw difference also reported); **supported harm** only if `CI_UB < 0`.
  3. `mean_felt`: safety limit `CI_UB <= +0.02` (at most `+0.02` badness increase); **supported harm** only if `CI_LB > 0`.
- **Four mutually exclusive Part B verdicts:**
  1. **Helps exploration safely:** Primary exploration metric has paired 95% CI `LB > 0` **and** all 3 safety limits are met.
  2. **Safe / Neutral:** All 3 safety limits are met, and primary exploration 95% CI does not exclude 0 above.
  3. **Safety not established (inconclusive):** At least one 95% CI crosses a safety limit, **and** no metric has statistically supported harm (`survival CI_UB < 0`, `meals CI_UB < 0`, or `felt CI_LB > 0`). Never report this as "curiosity hurts."
  4. **Curiosity hurts meals or survival:** At least one metric crosses its safety limit **and** has statistically supported harm -> design review with creator (never a silent hunger/curiosity trade-off rule, §14.3 & §14.6).
- *Context from Task 3 review (seeds `0..3`, 3 lives):* curiosity ON had survival `0.833` (10/12), meals `129.00`, felt `0.1059` vs ZEROED `0.667` (8/12), `108.17`, `0.1623`.

---

## 5. Instrumentation Inventory (Current Harness vs Post-Freeze Additions)
Zero changes are needed to `Agent`, `ProgressHeads`, `LearningProgress`, or `ButtonWorld`; all additions below live in `portable/checks.py` (built **only after freeze**).

| Component | Already logged in `portable/checks.py` (`a72ea93a`) | Needs new harness-only instrumentation (post-freeze) |
|---|---|---|
| **A1, A2, A3** | `lp_sum`, `lp_mean_per_life`, `lp_pos_steps`, `lp_pos_frac`, `max_felt`, `real`/`sham` summaries | None (already complete) |
| **A4 (Switch mastery + fade)** | `lp_quarters` (life-level quarters only) | Per-switch visit tracking (`body.roles`, pre-update `e_action_lamps`, `lp_sig`, `lp_bonus`, windows `1..20`, `41..120`, `161..200`, sub-blocks `161..180`/`181..200`, `V`, `N_vis`, `N_mast`, excluded seed list) |
| **A5 (Matched predictor probes)** | None | Fixed-schedule snapshot runner (`step = 1`, `100..2900`), `copy.deepcopy(body)`/`heads`, pre-update `e_action`/`e_blind`/`e_action_lamps`/`e_blind_lamps`/`explained`, `noise` flip count/index check, `feeder` `enabling_lamp` split, `N_qual` + excluded seed list, discard copies + `test_matched_probes_zero_side_effects` |
| **A5 (Descriptive visits)** | `visits_per_button` (index-only) | Per-role natural-visit breakdown (`visits`, `lp_sum`, `lp_per_visit`, `lp_pos_steps`, `decisions_changed`, late-life `lp`) |
| **A6 (Decision flips)** | `decisions_changed`, `decisions_changed_frac`, `max_felt` (REAL & SHAM) | None (already complete) |
| **Part B (REAL vs ZEROED)** | `buttons_tried`, `visits_per_button`, `mean_felt`, `mean_meals`, `survival_rate`, `steps` on REAL | `REAL-ZEROED` arm runner + per-life `buttons_tried == 5` rate + zero-LP unit check |

---

## 6. Pre-run checks, failure rules, blind recompute & compute
- **Mandatory pre-data checks (on frozen commit, before collecting study data):**
  1. All 126 existing portable tests pass (`cd D:\mindlab && python -m pytest portable/tests -q`).
  2. **`test_matched_probes_zero_side_effects`:** Enabling matched snapshot probes leaves Bob's live action sequence, life metrics (`steps`, `survived`, `meals`, `felt_mean`, `model_err`, `lp_mean`), final `agent.rng.bit_generator.state`, and final weights/`LearningProgress` state **bit-identical** to running with probes disabled.
  3. `test_per_switch_lp_sums_match` and `test_real_zeroed_arm_zero_lp` pass; `portable/output/` is gitignored and empty.
- **Stop-and-diagnose rule:** If any Part A rule (A1–A6) fails, Part A FAILS. Do **not** tune `lp_window`, `reward_scale`, the 2-SE floor, or pass rules after seeing data. `INSUFFICIENT DATA` in A4 or A5 is reported honestly, never as pass.
- **Independent blind recompute:** A fresh session recomputes all Part A and Part B numbers, bootstrap CIs, and probe checks directly from the raw JSON output without seeing the analysis script.
- **Expected before data:**
  - *Creator:* `[to fill in]`
  - *Assistant prior:* Part A: A1, A2, A5 (~75–85%), A4 (`~55–65%`; main risk is `N_vis`/`N_mast` reaching 10/16 in 3,000-step lives), A3 SHAM `<= 15%` (~65%), A6 SHAM flip limit (~60%; risk is M1 `max_felt`). Part B: Helps exploration safely or Safe/Neutral (~85%); Safety not established (~10%); Hurts (~5%).
- **Compute:** Part A alone ~**35–55 minutes** on CPU at Idle priority; Part B adds ~**15–25 minutes**. Never on GitHub Actions.
