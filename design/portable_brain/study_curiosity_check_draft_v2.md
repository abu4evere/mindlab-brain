# Curiosity v1.1 Check (REAL vs SHAM Button World) — Study Plan

**STATUS: DRAFT v2 — NOT FROZEN, NOT RUN.**
Revises [`study_curiosity_check_draft_v1.md`](file:///D:/mindlab/design/portable_brain/study_curiosity_check_draft_v1.md) (kept as history) for council review and the creator's sign-off before any code additions or study runs. Do not tag, do not run `check_curiosity` for study data until frozen.

**What changed from v1:**
1. **Separated Part A ("detects learnable control") from Part B ("improves behavior")** so signal validity and behavioral impact are judged independently and neither masks the other.
2. **Rewrote Rule 4 around within-life mastery** (Rule A4), moving across-life `lp_mean_per_life` to diagnostics because `ButtonWorld.reset()` re-deals button roles every life.
3. **Added matched button probes inside REAL** (Rule A5: controllable `switch` + `feeder` vs non-controllable `noise` + `nothing`, with `switch` and `feeder` also reported separately).
4. **Added a SHAM decision-flip limit** (Rule A6) to catch spurious action flips from non-decaying `max_felt` (ledger minor M1).

References:
- Design: [`design.md`](file:///D:/mindlab/design/portable_brain/design.md) §14 (items 1–8, including the gift audit in item 6 and amendments in items 7–8)
- Council round table: [`roundtable_curiosity_2026-12-20.md`](file:///D:/mindlab/design/portable_brain/roundtable_curiosity_2026-12-20.md)
- Harness: [`portable/checks.py`](file:///D:/mindlab/portable/checks.py) (`sham_body`, `check_curiosity`), merged on `D:\mindlab` master at commit `a72ea93a` (ledger refreshed `31a6339c`, 126 tests passing in 134.01s).

---

## 1. Plain-language question
Does Bob's curiosity v1.1 work in the assembled agent when nothing is written in for him? This check asks two separate questions:

- **Part A — Detects learnable control:** Does curiosity v1.1 fire on controllable actions, reject SHAM and uncontrollable/inert buttons, fade with within-life mastery, and reach decisions in REAL while staying tightly capped in SHAM?
- **Part B — Improves behavior:** Separate from signal validity, does turning curiosity on improve (or hurt) exploration coverage, meals, felt badness, and survival compared to curiosity zeroed?

---

## 2. Experimental setup (verified against merged code at `a72ea93a` / `31a6339c`)
- **Agent:** Assembled `portable.agent.Agent(Config(), np.random.default_rng(s))` with default `Config()` (`d_in=16`, `d_z=24`, `d_a=6`, `hidden=32`, `lr=1e-3`, `bptt=16`, `slow_rate=0.005`, `replay_size=5000`, `replay_batch=16`, `replay_old_share=0.5`, `depth=3`, `top_k=3`, `budget=60`, `lp_protos=8`, `lp_window=20`, `reward_scale=10.0`, `gamma=0.97`).
  - Parameter count: **6,777** shared core + **3,756** button-world bundle = **10,533** numbers (`agent.n_params()`).
  - Never reset across lives (`_run_curiosity_arm` reuses one `Agent` and one `Body` object per arm per seed).
- **World:** `ButtonWorld(n_buttons=5, n_lamps=6, life=3000, hunger_rate=1/300, meal=0.3)`. Button roles (1 `feeder`, 2 `switch`, 1 `noise`, 1 `nothing`) and lamp wirings are dealt anew on every `reset(land_seed)`.
- **Three paired arms** (same agent seed `s` and same sequence of land seeds `s * 100003 + k`):
  1. **REAL** (Part A & Part B): plain `ButtonWorld`, curiosity on.
  2. **SHAM** (Part A control): `sham_body(ButtonWorld(), np.random.default_rng([s, 9003]))`, curiosity on. `sham_body` validates `0 <= a < n_actions`, ignores `a`, and forwards a uniformly random action from its own RNG (`_SHAM_TAG = 9003`). Outcomes keep `ButtonWorld`'s marginal dynamics while destroying controllability; nothing marks SHAM as fake to Bob (gift audit, §14.6).
  3. **REAL-ZEROED** (Part B behavioral control): plain `ButtonWorld`, same seeds, curiosity zeroed (`lp.observe` and `lp.bonus` return `0.0`, with no change to `Agent` or `Config`).
- **Sample size & seeds:** **16 paired seeds `100..115`** (disjoint from unit-test seeds `0..4`, Task 3 review seeds `0..3`, and pilot seeds `901..904`), **`lives = 5`** per seed, **`max_steps = None`** (full `ButtonWorld` lives up to 3,000 steps each).
- **Shadow re-plan (zero side effects):** At every step, `check_curiosity` snapshots `agent.rng.bit_generator.state` before `agent.act(obs)`, then re-runs `portable.core.imagine.plan(...)` with `_zero_lp_bonus` on a cloned RNG with that exact pre-`act` state. Counts `decisions_changed` without mutating `agent.rng` or any agent weights.
- **Small harness additions built only after freeze (not yet coded):** Current `portable/checks.py` already has `sham_body`, `check_curiosity`, shadow re-plan, `lp_quarters`, and `visits_per_button`. Once this plan is frozen, the harness will add:
  - Read-only per-button role logging inside `check_curiosity` (reading `ButtonWorld.roles` after `reset` to record per-button `lp_sum`, `lp_pos_steps`, `decisions_changed`, and `visits` — never visible to `Agent`, gift audit intact).
  - The `REAL-ZEROED` arm runner.
  - Zero changes to `Agent`, `ProgressHeads`, `LearningProgress`, or `ButtonWorld`.

---

## 3. Pre-run zero & integrity checks (must all pass on frozen commit before any study data)
1. Full portable test suite passes: `cd D:\mindlab && python -m pytest portable/tests -q` (126/126 green, plus new post-freeze harness tests).
2. `test_sham_ignores_action`: two `sham_body` instances with the same wrapper seed give bit-identical `Obs` streams under different action sequences.
3. `test_check_curiosity_shadow_replan_no_side_effects`: `check_curiosity` REAL arm matches a direct `run_life` call on `steps`, `survived`, `meals`, `felt_mean`, `model_err`, and `lp_mean`.
4. `test_check_curiosity_zero_bonus_changes_zero_decisions`: when `LearningProgress.bonus` is zero, `decisions_changed == 0` in both REAL and SHAM.
5. Post-freeze harness checks: per-button `lp_sum` sums exactly to life `lp_sum`, and `REAL-ZEROED` produces `lp_sum == 0.0` and `decisions_changed == 0`.
6. Output directory `portable/output/` is gitignored and empty before the run; no study data is committed.

---

## 4. Part A — Primary Gate: Detects Learnable Control (REAL vs SHAM)
All bootstrap intervals are **95% percentile bootstrap CIs** over the **16 seeds** (10,000 resamples, `np.random.default_rng(0)`, 2.5th and 97.5th percentiles). All six rules must pass:

- **A1. REAL clearly above zero:**
  - 95% CI lower bound of mean `lp_sum` in REAL `> 0`, **and**
  - `lp_pos_steps > 0` in at least **14 of 16** REAL seeds.
- **A2. REAL beats SHAM:**
  - 95% CI lower bound of paired `(lp_mean_REAL - lp_mean_SHAM) > 0` (where `lp_mean = lp_sum / total_steps` per seed), **and**
  - `lp_mean_REAL > lp_mean_SHAM` in at least **14 of 16** paired seeds.
- **A3. SHAM stays near zero (residual leak & R7 check):**
  - Mean `lp_mean_SHAM <= 0.15 * mean(lp_mean_REAL)`.
  - Raw `lp_mean_SHAM`, `lp_pos_frac_SHAM`, and `max_felt_SHAM` are always reported beside it (never only the ratio).
- **A4. Within-life mastery in REAL:**
  - Evaluated within each qualifying REAL life (`steps >= 800`, giving `>= 200` steps per quarter). For each seed `s`, compute mean `early_peak = max(lp_quarters[0], lp_quarters[1])` and mean `late = lp_quarters[3]` over its qualifying lives.
  - Pass requires:
    1. *Non-vacuity:* at least **12 of 16** REAL seeds have at least one qualifying life with `early_peak > 0`;
    2. Across qualifying seeds, mean `late < 0.5 * mean(early_peak)`;
    3. Paired 95% CI upper bound of `(late - early_peak) < 0`.
  - *Note:* Across-life `lp_mean_per_life` (lives 1–5) is **diagnostic only**, because `ButtonWorld.reset()` re-deals button roles on every life.
- **A5. Matched button probes inside REAL:**
  - Using hidden button roles (`feeder` [1], `switch` [2], `noise` [1], `nothing` [1]) read by the harness only, compute per-visit learning progress `lp_per_visit = lp_sum / visits` per seed for controllable (`switch` + `feeder`) vs non-controllable (`noise` + `nothing`), and separately for `noise`, `nothing`, `switch`, and `feeder`.
  - Pass requires:
    1. Paired 95% CI lower bound of `(lp_per_visit_ctrl - lp_per_visit_nonctrl) > 0`, **and** `lp_per_visit_ctrl > lp_per_visit_nonctrl` in at least **14 of 16** REAL seeds;
    2. *Noisy-TV probe:* mean `lp_per_visit_noise <= 0.15 * mean(lp_per_visit_ctrl)`;
    3. *Inert-button probe:* mean `lp_per_visit_nothing <= 0.15 * mean(lp_per_visit_ctrl)`.
  - Always report `switch` (pure sense-only control) and `feeder` separately beside the combined controllable figure, plus raw per-role `visits` and `lp_sum`.
- **A6. Curiosity reaches decisions in REAL, capped in SHAM (M1 check):**
  - `decisions_changed > 0` (via pure shadow re-plan) in at least **14 of 16** REAL seeds;
  - **SHAM decision-flip limit:** mean `decisions_changed_frac_SHAM <= 0.05` (`<= 5%` of steps) **and** mean `decisions_changed_frac_SHAM <= 0.25 * mean(decisions_changed_frac_REAL)`, with paired 95% CI lower bound of `(decisions_changed_frac_REAL - decisions_changed_frac_SHAM) > 0`.
  - Raw `decisions_changed_frac` and `max_felt` in both arms are always reported beside it.

---

## 5. Part B — Separate Behavioral Verdict: Does Curiosity Improve (or Hurt) Behavior? (REAL vs REAL-ZEROED)
Part B is evaluated separately from Part A (signal validity in Part A does not depend on behavioral gain, and behavioral harm in Part B is never hidden behind a passing Part A).

- **Metrics (paired REAL minus REAL-ZEROED, 95% percentile bootstrap CIs over 16 seeds, 10,000 resamples, `default_rng(0)`):**
  - *Exploration coverage:* share of lives with all 5 buttons tried (`buttons_tried == 5`), mean distinct buttons tried per life, and share of 5-life seeds with `buttons_tried == 5`.
  - *Hunger & survival:* `felt_mean` (lower is better), `meals` per life, `survival_rate`, and `steps`.
- **Three mutually exclusive Part B verdicts:**
  1. **Improves behavior:** REAL beats REAL-ZEROED (95% CI excludes 0) on exploration coverage or on a body/survival metric (`felt_mean` lower, or `meals`/`survival_rate` higher) with no statistically clear harm to `felt_mean` or `survival_rate`.
  2. **Neutral (safe):** no clear improvement and no clear harm to `felt_mean` or `survival_rate`.
  3. **Hurts behavior:** REAL clearly worsens `felt_mean` (95% CI lower bound `> 0`) or `survival_rate` (95% CI upper bound `< 0`) — triggers a design review with the creator (never a silent hunger/curiosity trade-off rule, §14.3 & §14.6).
- *Context from Task 3 review (separate seeds `0..3`, 3 lives):* curiosity ON had mean steps `2542.5`, survival `0.833` (10/12), meals `129.00`, felt `0.1059` vs curiosity ZEROED `2099.3`, `0.667` (8/12), `108.17`, `0.1623` — curiosity did not drown out hunger.

---

## 6. Logged diagnostics, failure rules, blind recompute & compute
- **Diagnostics (logged, not pass/fail):** `first_signal_step_per_key`, `first_signal_visit_per_key`, `distinct_signal_keys`, across-life `lp_mean_per_life`, `max_felt`, per-role `visits` and `decisions_changed`, and qualifying-life counts for A4.
- **Stop-and-diagnose rule:** If any Part A rule (A1–A6) fails, the check FAILS. Do **not** tune `lp_window`, `reward_scale`, the 2-SE floor, or the pass rules after seeing data; diagnose the cause and bring options to the council and creator.
- **Independent blind recompute:** After the frozen run finishes, a fresh session recomputes all Part A and Part B numbers, bootstrap CIs, and SHAM/probe checks directly from the raw JSON output without seeing the analysis script.
- **Expected before data:**
  - *Creator:* `[to fill in]`
  - *Assistant prior:*
    - Part A: A1, A2, A5 (~75–85%), A4 within-life mastery (~70%), A3 SHAM <= 15% of REAL (~65%), A6 SHAM flip limit (~60%; main risk is non-decaying `max_felt` M1 after a rare false positive in SHAM).
    - Part B: Improves behavior or Neutral (~85%); Hurts behavior (~15%).
- **Compute:** 16 seeds × 3 arms × 5 lives × up to 3,000 steps ≈ 450k–720k steps at ~6.3 ms/step ≈ **45–75 minutes** on a single CPU core (run locally at Idle priority; never on GitHub Actions).
