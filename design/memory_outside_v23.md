# Salience-Gated Context Bank & Decision-Relevant Active Recall in Bob (v23, 30 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran. Council Round 4 consulted (`memory_outside_v23_council.md`).**

## Why
1. **`v22` exposed a 71.4% -> 7.5% Knowledge–Action Chasm:** In `hidden_two`, `bank_v22` recovered **71.4%** of Oracle's returning-world log-likelihood on identical streams (`evalA`), yet recovered only **7.5%** of Oracle's returning-world bite balance (`-20.16` vs `+71.09`) when Bob acted autonomously (`evalB`), and all three pre-registered Lines failed (`False`).
2. **Local 3-seed diagnostic (`hidden_two`, practice seeds `800–802`) found 3 exact causes:**
   - **93.4% of routing updates (`29,036 / 31,087`) and 83.2% of triggers (`144 / 173`) happened on EMPTY walking steps** (`dneeds = +0.005`, zero information about food rules), drowning real food outcomes (`2,051`).
   - **`steady_scout` hijacked 68% of returning `back_20` bites (`163/240`; 86% in `no_trigger_bank`)**, pulling `k_act` off the right bank expert on empty walking steps between bites (`k:2->6`).
   - **Premature Phase-0 clones:** `3` promotions happened in the first `477` steps of Phase 0 before the world ever flipped once (`K=6` half-baked experts in a 2-world game).
3. **Council Round 4 (`memory_outside_v23_council.md`):** DeepSeek and ChatGPT (`6.2 Sol High`) unanimously chose **Option A**: fix the empty-step dilution via **domain-agnostic outcome-salience gating**, and test **Decision-Relevant Active Recall (DRAR)** — probing only when resolving uncertainty between remembered experts actually changes Bob's best survival action — against generic exploration and ungated info-gain probing under irrelevant sensory distractors.

## Worlds (`portable/studies/outside/bob_drar_v23.py`; `portable/worlds/two_houses.py` untouched)
1. **`hidden_two`:** Exact `TwoHouses(look=0, size=7, each=2, life=600, hunger_rate=1/200, meal=0.35, bad=0.20)`, hidden schedule `HAHAHA`, randomized stay lengths `1,500–2,500` steps per seed (`~12,000` steps).
2. **`hidden_four`:** `FourFoodsHidden(look=0)` (`n_senses=48`, 8 rays × 6 channels `[wall0, wall1, F0, F1, F2, F3]`), 4 hidden rules `H:(0,1)`, `A:(2,3)`, `B:(0,2)`, `C:(1,3)`, hidden schedule `HABHCABCHA`, stay lengths `1,500–2,500` (`~20,000` steps).
3. **`distractor_four`:** `DistractorFourFoods(look=0)` (`n_senses=56`, 8 rays × 7 channels `[wall0, wall1, F0, F1, F2, F3, beacon]`). Same 4 foods and hidden rules `HABHCABCHA` as `hidden_four`, PLUS 2 harmless `beacon` tiles on the `7×7` grid. Stepping on a beacon has **ZERO effect on `hunger` (`needs`)**, relocates the beacon, and flashes the wall channels (`wall0` or `wall1` set to `1.0` on all 8 rays for 1 step) with polarity (`wall0` vs `wall1`) flipping independently every `300–500` steps — creating high **irrelevant sensory surprise (`dsenses`)** with zero survival relevance.
4. **`visual_two`:** Exact `TwoHouses` with matching wall cues (`look=0` for `H`, `look=1` for `A`), `HAHAHA`, stay lengths `1,500–2,500`.

## Core Mechanism (`SalienceGatedLearner` — shared identically by arms 2–6)
1. **Domain-Agnostic Outcome-Salience Gating (ZERO `w.ate` access):**
   - Maintain slow EMA `mu_dn` (`0.99 * mu_dn + 0.01 * dneeds_true`) of bodily change `dneeds_true`.
   - `salient_event = (||dneeds_true - mu_dn|| >= 0.08)` (empty walking steps give `dneeds = +0.005`, norm `≈ 0.000`; real food outcomes give `|dneeds - mu_dn| ≈ 0.20–0.35`).
   - `pi_route`, `occ`, `age_info`, `steady_ll_slow/fast`, `fast_scout` triggers, and promotion windows update **ONLY** on `salient_event`.
2. **Zero Pre-Switch Contamination:**
   - During `act()`, `ag.learning = True` is set only for `k_star` (when `pi_bank_total >= 0.40` and `pi_route[k_star] >= 0.50`, or during `K == 1 and steady_scout is None` warmup) and for scouts.
   - In `learn()`, **FIRST** compute `ll` and update `pi_route` on `salient_event`; **THEN** call `ag.learn(...)` on bank expert `k` ONLY if `(not salient_event) or (pi_route_after[k] >= 0.50 and ll[k] > -2.5)` (otherwise clear `ag._pending = None`, protecting the old expert from learning on a contradicting flip bite).
3. **Bank-First Routing + Matured Phase-0 Promotion + `prev_action` Sync:**
   - `steady_scout` spawns only after `info_count >= 50` salient events (`~400–600` steps).
   - `PROM_COOLDOWN = 40`, `WIN_INFO = 15`, `N_CONSEC = 2`, `MIN_OCC_AGE = 60`, `K_MAX = 7`.
   - Control stays with the Context Bank whenever `pi_bank_total = sum(pi_route[:K]) >= 0.40`; scouts act only when the bank is rejected (`pi_bank_total < 0.40`).
   - After selecting `a_chosen`, sync `ag.prev_action = a_chosen` across all active bank/scout experts so every GRU sees the true executed action.

## 7 Paired Arms (identical bank core for arms 2–6; only `act()` differs)
1. **`bank_v22`:** Exact unchanged `v22` baseline (`delta=0.25, surprise_thr=0.40`).
2. **`gated_no_probe`:** `SalienceGatedLearner` using Bayes-expected survival Q-values `a = argmax_a sum_k w_k Q_k(s, a)`, where `Q_k(s, a) = ag_k.scores(ag_k.z, needs, [0, 0, 0])` and `w_k = pi_route[k] / pi_bank_total` (no probing).
3. **`random_probe`:** `gated_no_probe` plus uniform random action override with probability matched to `drar_probe`'s per-world probe rate on the same seed.
4. **`count_explore`:** `gated_no_probe` plus UCB count-based bonus `c_ucb / sqrt(N(region, a) + 1)` over Bob's `(region, a)` visitation counts (`c_ucb` tuned in favor of `count_explore` on practice seeds `800–807`).
5. **`info_gain_probe`:** `gated_no_probe` plus ungated epistemic disagreement bonus across stored bank experts on BOTH survival Q-values AND sensory dynamics: `score(a) = Q_bar_w(s, a) + beta_ig * (Std_w(Q_k(s, a)) + alpha_s * Std_w(dsenses_k(s, a)))` (no EVPI decision-relevance gate).
6. **`drar_probe`:** **Decision-Relevant Active Recall (DRAR)** — computes `EVPI(s) = sum_k w_k max_a Q_k(s, a) - max_a sum_k w_k Q_k(s, a)`. Probes ONLY when `K >= 2`, `pi_bank_total >= 0.40`, and `EVPI(s) >= tau_evpi`, choosing `a = argmax_a [ Q_bar_w(s, a) + beta_drar * Std_w(Q_k(s, a)) ]` (purely bodily survival value `Q_k`, zero sensory distractor pull).
7. **`oracle`:** Privileged upper bound (true `phase_char`, one clean `FastAgent` per unique rule).

## Practice (`800–807`) & Counted Race (`860–891`, 32 brand-new unused seeds)
- **Line A local gate (`800–802`, before Azure):** `evalB | hidden_two` on `bank_v22`, `gated_no_probe`, `drar_probe`, `oracle`.
- **Practice (`800–807`, Azure):** Selects `(tau_evpi, beta_drar)` for `drar_probe`, `(beta_ig, alpha_s)` in favor of `info_gain_probe`, and `c_ucb` in favor of `count_explore`.
- **Counted Race (`860–891`, 32 seeds, Azure):** All 7 arms across `evalB` (`hidden_two`, `hidden_four`, `distractor_four`, `visual_two`) + `evalA` (`hidden_two`), followed by blind second count (`bob_drar_v23_second.py`).

## Exact Pre-Registered Lines ("CLEAR" = 99% paired bootstrap CI over 32 seeds excluding 0)
- **Line A (Local/Practice Gate before Counted Race):** `gated_no_probe` cuts `empty_routing_pct` from `93.4%` to `<20%`, raises `bank_act_pct` to `>=65%`, and beats `bank_v22` on `evalB | hidden_two back_20` on practice seeds `800–802`.
- **Line 1 (Closes `v22` Knowledge–Action Chasm):** `drar_probe` and `gated_no_probe` both clearly beat `bank_v22` on `evalB | hidden_two back_20` and `back_200s`, AND `drar_probe` closes `>= 50%` of the `(oracle - bank_v22)` `back_20` gap in `hidden_two`.
- **Line 2 (DRAR Beats No-Probe & Generic Exploration in `hidden_four`):** On `evalB | hidden_four`, `drar_probe` clearly beats `gated_no_probe`, `random_probe`, AND `count_explore` on `back_200s` (or `back_20`), without dropping `survival_pct` by `> 5.0` pts.
- **Line 3 (DRAR Beats Plain Info-Gain Under Distractors & Non-Regression on `visual_two`):** On `evalB | distractor_four`, `drar_probe` clearly beats `info_gain_probe`, `random_probe`, AND `count_explore` on `back_200s` (and visits beacons strictly less than `info_gain_probe`), AND on `evalB | visual_two`, `drar_probe` is not clearly worse than `gated_no_probe` on `whole` or `back_20`.
- **Line 4 (No Eval A Regression):** On `evalA | hidden_two`, `gated_no_probe` and `drar_probe` keep `>= 70%` Oracle `back_20` recovery and are not clearly worse than `bank_v22` on `whole` or `back_20`.

## Guesses (written 30 Dec 2026, before any life ran)
- Line A passes locally (`800–802`): **90%**.
- Line 1 (closes `>= 50%` of Oracle `hidden_two` gap): **80%**.
- Line 2 (`drar_probe` beats `gated_no_probe`, `random_probe`, `count_explore` on `hidden_four`): **60%**.
- Line 3 (`drar_probe` beats `info_gain_probe` on `distractor_four` & non-regression on `visual_two`): **65%**.
- Line 4 (`evalA hidden_two >= 70%` Oracle recovery): **85%**.

## What it cannot say
Still small MLPs/world models (`128` hidden units), still full `FastAgent` clones (`K_MAX = 7`, no shared trunk across modes yet), still small synthetic gridworlds and a single hunger need. If `Line 1–3` pass, Option B (one shared trunk + tiny reversible context codes) becomes the next step to eliminate full-brain cloning.
