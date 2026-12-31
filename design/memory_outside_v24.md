# Window-Coherent Context Discovery & Surprise Scout in Bob (v24, 31 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran. Council Round 5 consulted (`memory_outside_v24_council.md`).**

## Why
1. **`v23` double-counted breakthrough (`f99834afa`, 32 seeds `860–891`):** Outcome-salience gating + zero pre-switch contamination closed **`79.1%`** of the `v22 -> Oracle` `back_20` chasm in `hidden_two` (`-20.70 -> +53.67` `gated_no_probe`, `+51.16` `drar_probe` vs Oracle `+70.16`, `Line 1 True`), hit **`81.3%` Oracle** in `evalA | hidden_two` (`+0.187 CLEAR`, `Line 4 True`), and lifted `back_20` by `+19` to `+72` points in every world. `DRAR` active probing did not clearly beat `gated_no_probe` or `count_explore` (`Lines 2–3 False`, paused for `v24`).
2. **The 4-world survival collapse:** In `hidden_four`, survival fell from **`25.8%`** (`bank_v22`) to **`17.4%`** (`gated_no_probe`); in `distractor_four`, from **`20.8%`** to **`10.3%`** (vs Oracle `53.4%` / `46.6%`).
3. **Our 2-seed local diagnostic (`diag_v23_four.py`, practice seeds `800–801`, `hidden_four`) proved TWO exact causes:**
   - **Jensen's Hindsight Illusion (`+0.41` to `+0.94` nats!):** On overlapping brand-new rules `B={0,2}` and `C={1,3}`, `v23` compared the scout against `mean_t(max_k ll_k(t))` (`ref_ll = max(ll_bank_mix, ll_bank_best)`). That let old experts `H={0,1}` and `A={2,3}` swap credit step-by-step to impersonate `B` and `C` (`Jensen gap J_W = mean_t(max_k) - max_k(mean_t) = +0.41..+0.94` nats on `B`/`C` vs `+0.07..+0.34` on `H`/`A`). As a result, **`B` and `C` were NEVER promoted (`K` stuck at `2` for all 20,000 steps!)**, collapsing `B`/`C` survival to `0%–25%` while crushing `H`/`A` (`+56..+75` bal in seed 800).
   - **Scout Evidence Starvation (`st = -2.61..-2.98`):** `steady_scout` replayed `500` mostly-empty steps with `relive="even"` (`32–103` salient bites per 2,000-step phase), keeping its food likelihood washed out near zero.
4. **Council Round 5 (`memory_outside_v24_council.md`):** DeepSeek and ChatGPT (`6.2 Sol High`) unanimously advised **curing the 4-world survival collapse BEFORE pivoting to Option B (shared trunk)** and pausing `DRAR`, recommending a clean **2×2 factorial test** decoupling selective context inference from plasticity.

## Exact `v24` Mechanism (`CoherentBankLearner`, `portable/studies/outside/bob_coherent_v24.py`)
Zero `w.ate` access, zero task labels, zero active probing (pure Bayes-expected survival Q-values from `v23` `gated_no_probe`):
1. **Window-Coherent Promotion Reference (kills Jensen's Hindsight Illusion):**
   - Over each window of `WIN_INFO = 15` salient events, record the full `(WIN_INFO, K)` matrix of per-expert salient log-likelihoods `ll_k(t)` alongside `ll_steady(t)` and `ll_bank_mix(t)`.
   - Compare the scout against **`ref_coh = max(mean_t(ll_bank_mix), max_k(mean_t(ll_k)))`** — the best **single coherent** stored expert over the whole window, NEVER `mean_t(max_k ll_k(t))`!
   - Also trigger promotion on `delta = 0.25` for `N_CONSEC = 2` consecutive windows (matching `v23`), resetting the window buffer if `K` changes mid-window.
2. **Surprise-Prioritized Recent Scout (kills Scout Evidence Starvation):**
   - Use `Config(replay_size=500, replay_old_share=0.0, relive="surprise")` for `steady_scout` (and `relive="surprise"` for `fast_scout`) so sparse food outcomes are replayed instead of drowned out by empty walking steps.
3. **Jensen-Gap / Coherent-Coverage Handover:**
   - Maintain a rolling window (`W_COV = 10` salient events) of `(ll_k, ll_steady)`.
   - Compute coherent best bank mean `cov_bank = max_k(mean_t ll_k)` and Jensen split **`J_W = mean_t(max_k ll_k) - cov_bank`**.
   - Delegate action control to `steady_scout` when EITHER `pi_bank_total < 0.40` OR **`(J_W >= 0.35 and mean_t(ll_steady) > cov_bank)`** (stored experts are splitting credit on an overlapping novel world and the scout already predicts coherently better!).

## 2×2 Factorial Design (6 Paired Arms, Council Round 5 Compliant, No Probing)
1. **`bank_v22`:** Unchanged `v22` baseline.
2. **`v23_gated`:** Unchanged `v23` `gated_no_probe` (pointwise `mean_t(max_k)` + `relive="even"` scout).
3. **`coherent_only`:** Window-Coherent Promotion + Jensen handover, keeping `v23`'s `relive="even"` scout.
4. **`surprise_scout_only`:** `relive="surprise"` scout, keeping `v23`'s pointwise `mean_t(max_k)` promotion.
5. **`v24_coherent_bank`:** BOTH — Window-Coherent Promotion + Surprise Scout + Jensen handover.
6. **`oracle`:** Privileged upper bound (true `phase_char`, one clean `FastAgent` per unique rule).

## Worlds & Pre-Registered Lines (`32 fresh unused seeds 900–931` on Azure after approval)
Worlds: `hidden_two`, `hidden_four`, `distractor_four`, `visual_two` (`evalB` autonomous living).
- **Line A (Local 2-seed gate `800–801`, `evalB | hidden_four`):** `v24_coherent_bank` discovers `K >= 3.5` mean experts (vs `v23_gated` `K=2.0`), lifts `hidden_four` survival by `>= +8.0` pts over `v23_gated`, and beats `v23_gated` on `whole`.
- **Line 1 (Cures 4-World Survival Collapse Without Losing `back_20`):** On BOTH `hidden_four` and `distractor_four`, `v24_coherent_bank` clearly beats `v23_gated` on `survival_pct` AND `whole` (99% paired CI > 0), restores survival to within `2.0` pts of `bank_v22` (or above), and keeps `back_20 >= bank_v22 + 15.0` CLEAR.
- **Line 2 (2×2 Factorial — Both Pieces Matter):** On `hidden_four` and `distractor_four`, `v24_coherent_bank` clearly beats `coherent_only` AND `surprise_scout_only` on `whole` or `survival_pct` (if one single factor matches `v24_coherent_bank`, report loudly which single piece did the work!).
- **Line 3 (Preserves `v23` 2-World & Visual Wins):** On `hidden_two` and `visual_two`, `v24_coherent_bank` is NOT clearly worse than `v23_gated` on `whole` or `back_20` (and stays within `5.0` pts non-inferiority margin) and closes `>= 70%` of the `v22 -> Oracle` `hidden_two` `back_20` gap.

## Guesses (written 31 Dec 2026, before any life ran)
- Line A (`800–801` local): **75%**.
- Line 1 (cures 4-world survival collapse on 32 seeds `900–931`): **70%**.
- Line 2 (both pieces strictly needed vs single-factor ablations): **50%**.
- Line 3 (preserves `v23` 2-world & visual wins): **85%**.

## What it cannot say
Still small models (`128` hidden units), still full `FastAgent` clones (`K_MAX = 7`, no shared trunk yet), still synthetic gridworlds. Once `v24` resolves the 4-world stability–plasticity law cleanly, Option B (one shared trunk + tiny reversible context codes) becomes `v25`.
