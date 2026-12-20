# Curiosity v1.1 Check (REAL vs SHAM Button World) — Study Plan

**STATUS: DRAFT v3 — NOT FROZEN, NOT RUN.**
Design revision only, superseding [`study_curiosity_check_draft_v2.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_draft_v2.md) and [`study_curiosity_check_draft_v1.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_draft_v1.md) (both kept as history). Do not change code, freeze/tag, or run `check_curiosity` for study data until frozen.

**What changed from v2:**
1. **A4 (Within-life mastery vs fading bonus):** Replaced early-quarter max picking with fixed per-switch visit windows (`W_init` 1..20, `W_early` 41..120, `W_late` 161..200, min `V >= 200` visits) within each reshuffled life. Added an explicit sparse-data guard (`INSUFFICIENT DATA`) and a **raw lamp-error mastery prerequisite** (`e_late <= 0.5 * e_init`, `e_late <= 0.05`, and both late 20-visit sub-blocks `<= 0.05`) checked *before* testing whether curiosity drops. Across-life decay stays diagnostic only.
2. **A5 (Matched snapshot probes vs descriptive visits):** Kept naturally chosen visits as a descriptive breakdown only. Added a controlled **matched snapshot probe** on a fixed schedule (`step = 1`, then `step in {100, 200, ..., 2900}`) using deep-copied `ButtonWorld` and `ProgressHeads` scored pre-update and discarded. Reported deterministic `switch` separately from `feeder` and required `switch` to stand on its own. Added a `noise`-trigger manipulation check (`5/36 ≈ 0.1389` Bayes lamp-MSE floor) before treating `noise` as non-controllable.
3. **Independent Part A / Part B claims & pre-specified Part B downside limits:** Part A (REAL vs SHAM) stands on its own; Part B (REAL vs REAL-ZEROED) is a separate test with explicit acceptable downside bounds on survival, meals, and felt badness, and is **not** a condition for running or passing Part A.

References:
- Design: [`design.md`](file:///D:/mindlab/design/portable_brain/design.md) §14 (items 1–8, including the gift audit in item 6 and amendments in items 7–8)
- Council round table: [`roundtable_curiosity_2026-12-20.md`](file:///D:/mindlab/design/portable_brain/roundtable_curiosity_2026-12-20.md)
- Merged harness: [`portable/checks.py`](file:///D:/mindlab/portable/checks.py) at `D:\mindlab` master commit `a72ea93a` (ledger refreshed `31a6339c`, 126 tests passing in 134.01s).

---

## 1. Plain-language questions (split claims, independent execution)
- **Part A — Detects learnable control (REAL vs SHAM):** Does curiosity v1.1 fire on controllable actions, reject SHAM and uncontrollable/inert buttons, fade after verified within-life lamp-switch mastery, and reach decisions in REAL while staying tightly capped in SHAM? **Part A is frozen and run on its own; Part B is NOT a condition for running or judging Part A.**
- **Part B — Improves exploration safely (REAL vs REAL-ZEROED):** Separate behavioral test — does turning curiosity on help exploration without hurting meals or survival beyond pre-specified acceptable downside limits?

---

## 2. Experimental setup & feasibility of matched snapshot probes
- **Agent:** Assembled `portable.agent.Agent(Config(), np.random.default_rng(s))` with default `Config()` (`d_in=16`, `d_z=24`, `d_a=6`, `hidden=32`, `lr=1e-3`, `bptt=16`, `slow_rate=0.005`, `replay_size=5000`, `replay_batch=16`, `replay_old_share=0.5`, `depth=3`, `top_k=3`, `budget=60`, `lp_protos=8`, `lp_window=20`, `reward_scale=10.0`, `gamma=0.97`).
  - Parameter count: **6,777** shared core + **3,756** button-world bundle = **10,533** numbers (`agent.n_params()`).
  - Never reset across lives (`_run_curiosity_arm` reuses one `Agent` and one `Body` object per arm per seed).
- **World:** `ButtonWorld(n_buttons=5, n_lamps=6, life=3000, hunger_rate=1/300, meal=0.3)`. Five reshuffled lives per seed (`lives = 5`, `max_steps = None`), 16 paired seeds `100..115`, land seeds `s * 100003 + k`. Button roles (1 `feeder`, 2 `switch`, 1 `noise`, 1 `nothing`) and lamp wirings are dealt anew on every `reset(land_seed)`.
- **Arms:**
  - **REAL** (Part A & Part B): plain `ButtonWorld`, curiosity on.
  - **SHAM** (Part A control): `sham_body(ButtonWorld(), np.random.default_rng([s, 9003]))`, curiosity on. Forwards a uniformly random action from its own RNG (`_SHAM_TAG = 9003`) instead of `a`; nothing marks SHAM as fake to Bob (gift audit, §14.6).
  - **REAL-ZEROED** (Part B behavioral control): plain `ButtonWorld`, same seeds, curiosity zeroed (`lp.observe` and `lp.bonus` return `0.0`, with no change to `Agent` or `Config`).
- **Shadow re-plan (zero side effects):** At every step, `check_curiosity` snapshots `agent.rng.bit_generator.state` before `agent.act(obs)`, then re-runs `plan(...)` with `_zero_lp_bonus` on a cloned RNG with that exact pre-`act` state.

### Feasibility of matched snapshot probes (verified from merged code)
- **Can matched snapshot probes be done cleanly?** **Yes.** `ButtonWorld` state (`roles`, `lamp_of`, `enabling_lamp`, `_lamps`, `_hunger`, `_step_count`, `_done`, `_rng`) and `ProgressHeads` (`action`, `blind`) are pure Python/NumPy objects that deep-copy cleanly (`copy.deepcopy`), and `ProgressHeads.score()` is pure (forward-only, zero weight, gradient, Adam, or RNG mutation).
- **Exact procedure (post-freeze):** On a fixed schedule (`step = 1` before learning on the new land, then `step in {100, 200, ..., 2900}` while alive), right after `agent.act(obs)` and before `body.step(a)`/`agent.learn()`:
  1. Deep-copy `body` and `bundle.heads`.
  2. For each button `b in 0..4`, step a fresh copy of that `body` snapshot with `b` to obtain `obs_b`.
  3. Score `heads_copy.score(agent.z, bundle.adapter.act_emb[b], target_b)` pre-update, where `target_b = concat(obs_b.senses, obs_b.needs - obs.needs)`, recording full-target `(e_action, e_blind)`, lamp-only `(e_action_lamps, e_blind_lamps)`, and `explained`.
  4. Discard all copies so the probes never train Bob, mutate RNG, or alter the live trajectory.
- **Technical boundary:** Single-step matched snapshots cleanly score pre-update head errors and `explained` on identical states, but do *not* emit live 20-visit `LearningProgress.observe()` signals. Live `lp_sig` by role is logged separately on naturally chosen visits as a **descriptive breakdown only**, never substituted for matched probes.

### Why `noise` needs a trigger-verification check
In [`portable/worlds/buttons.py`](file:///D:/mindlab/portable/worlds/buttons.py#L159-L161), pressing `noise` flips **1 uniformly random lamp out of 6** on 100% of presses (`sum(|L_next - L|) == 1`). Creating a random flip is not controlling *which* lamp flips, yet it is an action-contingent stochastic event: a Bayes-optimal action-aware predictor can learn the mean shift `E[L_next[i] | L, noise] = (5/6)L[i] + (1/6)(1 - L[i])`, whose irreducible Bayes lamp-MSE floor is **`(n_lamps - 1) / n_lamps^2 = 5/36 ≈ 0.1389`** (vs `1/6 ≈ 0.1667` for predicting unchanged lamps, and `0.0` for deterministic `switch` or `nothing`). Rule A5 therefore verifies that `noise` actually triggers 1-lamp flips uniformly across lamps and that `e_action_lamps(noise)` stays near/above that `5/36` floor.

---

## 3. Exact Pass Rules — Part A (REAL vs SHAM: Detects Learnable Control)
All bootstrap intervals are **95% percentile bootstrap CIs** over the **16 seeds** (10,000 resamples, `np.random.default_rng(0)`, 2.5th and 97.5th percentiles). All six rules must pass:

- **A1. REAL clearly above zero:**
  - 95% CI lower bound of mean `lp_sum_REAL > 0`, **and**
  - `lp_pos_steps > 0` in at least **14 of 16** REAL seeds.
- **A2. REAL beats SHAM:**
  - 95% CI lower bound of paired `(lp_mean_REAL - lp_mean_SHAM) > 0` (`lp_mean = lp_sum / total_steps`), **and**
  - `lp_mean_REAL > lp_mean_SHAM` in at least **14 of 16** paired seeds.
- **A3. SHAM stays near zero (residual leak & R7 check):**
  - `mean(lp_mean_SHAM) <= 0.15 * mean(lp_mean_REAL)`.
  - Raw `lp_mean_SHAM`, `lp_pos_frac_SHAM`, and `max_felt_SHAM` are always reported beside it.
- **A4. Within-life lamp-switch mastery THEN curiosity fade (REAL):**
  - Keep all 5 reshuffled lives. Within each life separately, track repeated visits `v = 1, 2, ..., V` to each individual deterministic lamp switch (`role == "switch"`).
  - **Fixed windows up front (no early-quarter max picking):**
    - `W_init`: visits `1..20`
    - `W_early`: visits `41..120` (80 visits, opening right after `2 * lp_window = 40`)
    - `W_late`: visits `161..200` (40 visits, split into two 20-visit sub-blocks `161..180` and `181..200`)
  - **Minimum visits:** `V >= 200` visits to the same lamp switch within the same life.
  - **Step 1 — Sparse-data guard:** If fewer than **10 of 16** REAL seeds have at least one `(life, switch_button)` reaching `V >= 200`, A4 verdict is **`INSUFFICIENT DATA`** (never mastery, never pass).
  - **Step 2 — Mastery prerequisite (checked BEFORE testing bonus fade):** On each `V >= 200` `(life, switch_button)`, compute pre-update raw lamp MSE `e_action_lamps` (over the 6 lamp channels). A switch is **mastered** iff:
    1. `e_late <= 0.5 * e_init` (raw lamp MSE improved by `>= 50%` from `W_init` to `W_late`), **and**
    2. `e_late <= 0.05` **and** both 20-visit sub-blocks inside `W_late` (`161..180` and `181..200`) have mean `e_action_lamps <= 0.05`.
    - If `>= 10/16` seeds reach `V >= 200`, but fewer than **10 of 16** seeds have at least one **mastered** switch with `lp_early > 0`, A4 verdict is **`FAIL`** (no verified lamp mastery / no early curiosity on mastered switches).
  - **Step 3 — Curiosity fade after verified mastery (evaluated ONLY on mastered switches):** Averaged per seed across its mastered switches:
    - `mean(lp_late) < 0.5 * mean(lp_early)` for `lp_sig` (with `lp_bonus` reported beside and checked for the same `< 0.5` drop), **and**
    - Paired 95% CI upper bound of `(lp_late - lp_early) < 0` across qualifying mastered seeds.
  - Across-life `lp_mean_per_life` (lives 1–5) is **diagnostic only**.
- **A5. Matched snapshot probes inside REAL (deterministic `switch` standalone; `noise` verified):**
  - Fixed schedule per REAL life: `step = 1` (pre-learning baseline) and `step in {100, 200, ..., 2900}` while alive. Late probe window = snapshots at `step >= 1000` (non-vacuity: `>= 12/16` REAL seeds have `>= 1` life reaching `step >= 1000`, else `INSUFFICIENT DATA`).
  - **Deterministic `switch` stands on its own (separate from `feeder`):**
    1. Late `e_action_lamps(switch)`: mean across seeds `< 0.05`, **and** improves over `step = 1` baseline (paired 95% CI upper bound of `late - step1 < 0`).
    2. Late action-vs-blind advantage on `switch`: paired 95% CI lower bound of `(e_blind_lamps(switch) - e_action_lamps(switch)) > 0`, **and** `explained(switch) > 0` (95% CI lower bound `> 0`, positive in `>= 14/16` REAL seeds).
  - **`noise` trigger verification & `switch` vs `noise` contrast (same late snapshots):**
    1. *Manipulation check:* `noise` flips exactly 1 lamp on `100%` of probe transitions (with lamp-index distribution reported, confirming random trigger rather than fixed-lamp control) **and** mean `e_action_lamps(noise) >= 0.10` (stays near/above Bayes floor `5/36 ≈ 0.1389`).
    2. `e_action_lamps(switch) < e_action_lamps(noise)` (paired 95% CI upper bound `< 0`, holds in `>= 14/16` seeds).
    3. `explained(switch) > explained(noise)` (paired 95% CI lower bound `> 0`, holds in `>= 14/16` seeds).
  - **Reported separately (not bundled into `switch`):** `feeder` (overall and split by `enabling_lamp == 1` vs `0`), `nothing` (deterministic zero-change floor `0.0`), and naturally chosen visits (`visits`, `lp_sum`, `lp_per_visit`, `lp_pos_steps`, late-life `lp`) by role as a **descriptive breakdown only**.
- **A6. Curiosity reaches decisions in REAL, capped in SHAM (M1 check):**
  - `decisions_changed > 0` in at least **14 of 16** REAL seeds;
  - **SHAM decision-flip limit:** `mean(decisions_changed_frac_SHAM) <= 0.05` (`<= 5%` of steps) **and** `mean(decisions_changed_frac_SHAM) <= 0.25 * mean(decisions_changed_frac_REAL)`, with paired 95% CI lower bound of `(decisions_changed_frac_REAL - decisions_changed_frac_SHAM) > 0`. Raw `decisions_changed_frac` and `max_felt` in both arms always reported beside.

---

## 4. Exact Pass & Downside Rules — Part B (REAL vs REAL-ZEROED)
Separate behavioral test; **not** a condition for running or passing Part A. Paired 95% percentile bootstrap CIs (`REAL - REAL-ZEROED`, 16 seeds, 10,000 resamples, `default_rng(0)`).

- **Exploration metrics:** share of lives with all 5 buttons tried (`buttons_tried == 5`), mean distinct buttons tried per life, and share of 5-life seeds with `buttons_tried == 5`.
- **Pre-specified acceptable downside bounds (non-inferiority limits set before data):**
  1. `survival_rate`: 95% CI lower bound of `(survival_REAL - survival_ZEROED) >= -0.05` (at most 5 percentage points drop).
  2. `mean_meals`: 95% CI lower bound of `(meals_REAL - meals_ZEROED) / mean(meals_ZEROED) >= -0.10` (at most 10% drop relative to ZEROED; raw difference also reported).
  3. `mean_felt`: 95% CI upper bound of `(felt_REAL - felt_ZEROED) <= +0.02` (at most `+0.02` increase on `[0, 1]` badness scale).
- **Part B verdicts:**
  - **Helps exploration safely:** REAL beats REAL-ZEROED (95% CI lower bound `> 0`) on at least one exploration metric **and** stays within all three downside bounds.
  - **Safe / Neutral:** Stays within all three downside bounds, with no statistically clear exploration gain.
  - **Hurts meals or survival (exceeds acceptable downside):** Violates any of the three downside bounds -> design review with creator (never a silent hunger/curiosity trade-off rule, §14.3 & §14.6).
- *Context from Task 3 review (seeds `0..3`, 3 lives):* curiosity ON had survival `0.833` (10/12), meals `129.00`, felt `0.1059` vs ZEROED `0.667` (8/12), `108.17`, `0.1623`.

---

## 5. Instrumentation Inventory (Current Harness vs Post-Freeze Additions)
Zero changes are needed to `Agent`, `ProgressHeads`, `LearningProgress`, or `ButtonWorld`; all additions below live in `portable/checks.py` (built **only after freeze**).

| Component | Already logged in `portable/checks.py` (`a72ea93a`) | Needs new harness-only instrumentation (post-freeze) |
|---|---|---|
| **A1, A2, A3** | `lp_sum`, `lp_mean_per_life`, `lp_pos_steps`, `lp_pos_frac`, `max_felt`, `real`/`sham` summaries | None (already complete) |
| **A4 (Within-life switch mastery)** | `lp_quarters` (life-level quarters only) | Per-switch visit tracking (`body.roles`, pre-update raw lamp MSE `e_action_lamps`, `lp_sig`, `lp_bonus`, fixed windows `1..20`, `41..120`, `161..200`, sub-blocks `161..180` & `181..200`, visit count `V`) |
| **A5 (Matched snapshot probes)** | None | Fixed-schedule snapshot runner (`step = 1` + every `100` steps, `copy.deepcopy(body)` & `copy.deepcopy(bundle.heads)`, pre-update `e_action`/`e_blind`/`e_action_lamps`/`e_blind_lamps`/`explained`, lamp flip count & index for `noise` check, `enabling_lamp` state for `feeder` split, discard copies) + `test_matched_probes_zero_side_effects` |
| **A5 (Descriptive visits)** | `visits_per_button` (index-only, not by role) | Per-role natural-visit breakdown (`visits`, `lp_sum`, `lp_per_visit`, `lp_pos_steps`, `decisions_changed`, late-life `lp`) |
| **A6 (Decision flips)** | `decisions_changed`, `decisions_changed_frac`, `max_felt` (both REAL and SHAM) | None (already complete) |
| **Part B (REAL vs ZEROED)** | `buttons_tried`, `visits_per_button`, `mean_felt`, `mean_meals`, `survival_rate`, `steps` on REAL | `REAL-ZEROED` arm runner + per-life `buttons_tried == 5` rate + zero-LP unit check |
| **Diagnostics** | `first_signal_step_per_key`, `first_signal_visit_per_key`, `distinct_signal_keys`, `lp_mean_per_life` | Qualifying-life counts for A4 |

---

## 6. Pre-run checks, failure rules, blind recompute & compute
- **Pre-run checks (on frozen commit):** 126 existing portable tests + post-freeze harness tests (`test_matched_probes_zero_side_effects`, `test_per_switch_lp_sums_match`, `test_real_zeroed_arm_zero_lp`). `portable/output/` gitignored and clean.
- **Stop-and-diagnose rule:** If any Part A rule (A1–A6) fails, the check FAILS. Do **not** tune `lp_window`, `reward_scale`, the 2-SE floor, or pass rules after seeing data. `INSUFFICIENT DATA` in A4 or A5 is reported honestly as insufficient data, never as pass.
- **Independent blind recompute:** A fresh session recomputes all Part A and Part B numbers, bootstrap CIs, and probe checks directly from the raw JSON output without seeing the analysis script.
- **Expected before data:**
  - *Creator:* `[to fill in]`
  - *Assistant prior:* Part A: A1, A2, A5 (~75–85%), A4 within-life switch mastery (~55–65%; main risk is whether enough seeds hit `V >= 200` on a single switch in a 3,000-step life), A3 SHAM `<= 15%` (~65%), A6 SHAM flip limit (~60%; risk is M1 `max_felt`). Part B: Helps exploration safely or Safe/Neutral (~85%); exceeds downside (~15%).
- **Compute:** Part A alone (2 arms × 16 seeds × 5 lives + cheap snapshot probes) ~**35–55 minutes** on CPU at Idle priority; Part B adds ~**15–25 minutes** for `REAL-ZEROED`. Never on GitHub Actions.
