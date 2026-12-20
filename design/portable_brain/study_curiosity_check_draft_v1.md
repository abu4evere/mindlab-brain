# Curiosity v1.1 Check (REAL vs SHAM Button World) — Study Plan

**STATUS: DRAFT v1 — NOT FROZEN, NOT RUN.**
Written for council review (ChatGPT, Gemini, DeepSeek, Grok) and the creator's sign-off (or sleep-mode freeze) before any data is produced. Do not tag, do not run `check_curiosity` for study data until frozen.

References:
- Design: [`design.md`](file:///D:/mindlab/design/portable_brain/design.md) §14 (items 1–8, including the gift audit in item 6 and amendments in items 7–8)
- Council round table: [`roundtable_curiosity_2026-12-20.md`](file:///D:/mindlab/design/portable_brain/roundtable_curiosity_2026-12-20.md)
- Harness: [`portable/checks.py`](file:///D:/mindlab/portable/checks.py) (`sham_body`, `check_curiosity`), merged on `D:\mindlab` master at commit `a72ea93a` (ledger refreshed `31a6339c`, 126 tests passing in 134.01s).

---

## 1. Plain-language question
Does Bob's curiosity v1.1 actually work in the assembled agent when nothing is written in for him?
Specifically:
1. When Bob's buttons actually control his lamps and hunger (**REAL**), does he earn clear learning progress that fades after he masters a situation?
2. When his button presses are replaced by random presses (**SHAM**), does his curiosity stay near zero—even with the documented ~35% blind-decline residual leak (design §14.8) and non-decaying `max_felt` (ledger minor M1)?
3. Does he try every button, and does curiosity actually change some of his decisions without drowning out hunger?

---

## 2. Experimental setup (verified against merged code)
- **Agent:** Assembled `portable.agent.Agent(Config(), np.random.default_rng(s))` with default `Config()` (`d_in=16`, `d_z=24`, `d_a=6`, `hidden=32`, `lr=1e-3`, `bptt=16`, `slow_rate=0.005`, `replay_size=5000`, `replay_batch=16`, `replay_old_share=0.5`, `depth=3`, `top_k=3`, `budget=60`, `lp_protos=8`, `lp_window=20`, `reward_scale=10.0`, `gamma=0.97`).
  - Parameter count: **6,777** shared core + **3,756** button-world bundle = **10,533** numbers (`agent.n_params()`).
  - Never reset across lives (`run_life` / `_run_curiosity_arm` reuses one `Agent` and one `Body` object per arm per seed).
- **World:** `ButtonWorld(n_buttons=5, n_lamps=6, life=3000, hunger_rate=1/300, meal=0.3)`. Button roles (1 feeder, 2 switches, 1 noise, 1 nothing) and lamp wirings are dealt anew on every `reset(land_seed)`.
- **Paired arms (same agent seed `s` and same sequence of land seeds `s * 100003 + k`):**
  - **REAL:** plain `ButtonWorld`.
  - **SHAM:** `sham_body(ButtonWorld(), np.random.default_rng([s, 9003]))`. Validates `0 <= a < n_actions`, ignores `a`, and forwards a uniformly random action from its own RNG (`_SHAM_TAG = 9003`). Outcomes keep `ButtonWorld`'s exact marginal dynamics while destroying controllability. Nothing marks SHAM as fake to Bob (gift audit, §14.6).
- **Sample size & seeds:** **16 paired seeds `100..115`** (disjoint from unit-test seeds `0..4`, Task 3 review seeds `0..3`, and pilot seeds `901..904`), **`lives = 5`** per seed, **`max_steps = None`** (full `ButtonWorld` lives up to 3,000 steps each).
- **Shadow re-plan (zero side effects):** At every step, `check_curiosity` snapshots `agent.rng.bit_generator.state` before `agent.act(obs)`, then re-runs `portable.core.imagine.plan(...)` with `_zero_lp_bonus` on a cloned RNG with that exact pre-`act` state. Counts `decisions_changed` without mutating `agent.rng` or any agent weights.

---

## 3. Pre-run zero & integrity checks (must all pass on frozen commit before any study data)
1. Full portable test suite passes: `cd D:\mindlab && python -m pytest portable/tests -q` (126/126 green).
2. `test_sham_ignores_action`: two `sham_body` instances with the same wrapper seed give bit-identical `Obs` streams under different action sequences.
3. `test_check_curiosity_shadow_replan_no_side_effects`: `check_curiosity` REAL arm matches a direct `run_life` call on `steps`, `survived`, `meals`, `felt_mean`, `model_err`, and `lp_mean`.
4. `test_check_curiosity_zero_bonus_changes_zero_decisions`: when `LearningProgress.bonus` is zero, `decisions_changed == 0` in both REAL and SHAM.
5. Output directory `portable/output/` is gitignored and empty before the run; no study data is committed.

---

## 4. Pass rules (written before any data)
All bootstrap intervals are **95% percentile bootstrap CIs** over the **16 seeds** (10,000 resamples, `np.random.default_rng(0)`, 2.5th and 97.5th percentiles). All six rules must pass:

1. **REAL clearly above zero:**
   - 95% CI lower bound of mean `lp_sum` in REAL `> 0`, **and**
   - `lp_pos_steps > 0` in at least **14 of 16** REAL seeds.
2. **REAL beats SHAM:**
   - 95% CI lower bound of the paired difference `lp_mean_REAL - lp_mean_SHAM > 0` (where `lp_mean = lp_sum / total_steps` per seed), **and**
   - `lp_mean_REAL > lp_mean_SHAM` in at least **14 of 16** paired seeds.
3. **SHAM stays near zero (residual leak & M1 check):**
   - Mean `lp_mean_SHAM <= 0.15 * mean(lp_mean_REAL)`.
   - Raw `lp_mean_SHAM`, `lp_pos_frac_SHAM`, and `max_felt_SHAM` are always reported beside it (never only the ratio).
4. **Curiosity falls after mastery in REAL:**
   - *Across lives:* mean `lp_mean` in life 5 `< 0.5 *` mean `lp_mean` in life 1, with the paired 95% CI upper bound of `(lp_mean_life5 - lp_mean_life1) < 0`.
   - *Within long lives:* across REAL lives lasting `>= 800` steps, mean Q4 `lp_quarters[3]` `< 0.5 *` mean `max(lp_quarters[0], lp_quarters[1])`.
5. **Every button tried:**
   - `buttons_tried == 5` across the 5-life run in at least **14 of 16** REAL seeds. (Also report per-life `visits_per_button`.)
6. **Curiosity changes decisions:**
   - `decisions_changed > 0` (by the pure shadow re-plan) in at least **14 of 16** REAL seeds.
   - Report `decisions_changed_frac` in both REAL and SHAM (explicitly watching whether M1's non-decaying `max_felt` causes spurious decision flips in SHAM).

---

## 5. Secondaries & diagnostics (logged, not pass/fail)
- `first_signal_step_per_key` and `first_signal_visit_per_key` (time-to-first-progress per `(region, action)` key).
- `distinct_signal_keys` and `max_felt` per seed and per life.
- Body/survival metrics (`felt_mean`, `meals`, `survival_rate`, `steps`) in REAL vs SHAM.
  - *Context from Task 3 review (separate seeds `0..3`, 3 lives):* curiosity ON had mean steps `2542.5`, survival `0.833` (10/12), meals `129.00`, felt `0.1059` vs curiosity ZEROED `2099.3`, `0.667` (8/12), `108.17`, `0.1623` — curiosity did not drown out hunger.

---

## 6. Failure, recompute & compute rules
- **Stop-and-diagnose rule:** If any of the 6 pass rules fails, the check FAILS. Do **not** tune `lp_window`, `reward_scale`, the 2-SE floor, or the pass rules after seeing data; diagnose the cause and bring options to the council and creator.
- **Independent blind recompute:** After the frozen run finishes, a fresh session recomputes all primary numbers, bootstrap CIs, and SHAM checks directly from the raw JSON output without seeing the analysis script.
- **Expected before data:**
  - *Creator:* `[to fill in]`
  - *Assistant prior:* Rules 1, 2, 5, 6 pass (~75–85%); Rule 3 (SHAM <= 15% of REAL) ~65% (main risk: blind-decline residual + non-decaying `max_felt` M1); Rule 4 (decay after mastery) ~60% (ButtonWorld re-deals button roles every life, so across-life decay depends on whether the shared core's `ProgressHeads` or `Adapter` still learn fast enough in life 5 to trigger new progress).
- **Compute:** 16 seeds × 2 arms × 5 lives × up to 3,000 steps ≈ 300k–480k steps at ~6.3 ms/step ≈ **30–50 minutes** on a single CPU core (run locally at Idle priority; never on GitHub Actions).

---

## 7. Open questions for council & creator before freezing
1. **Across-life vs within-life mastery (Rule 4):** Because `ButtonWorld.reset()` re-deals button roles every life, Bob must re-discover which button is the feeder in life 5. Should Rule 4 test *within-life* decay on a single 3,000-step life (or fixed-role lives), or keep 5 re-dealt lives and expect `lp_mean` to drop as the adapter/encoder stabilize?
2. **Third arm (curiosity-zeroed)?** Should we add a 3rd arm (REAL with curiosity zeroed) to measure the hunger/survival effect on the same 16 seeds, or keep this check strictly REAL vs SHAM as §14.5 specifies?
