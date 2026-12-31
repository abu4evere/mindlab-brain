# Clean Salience-Gated Coherent Context Bank in Bob (v25, 31 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran.**

## Why
`v24` (`memory_outside_v24.md`) stopped honestly at its local `Line A` gate (`V24_LINE_A_PASS: False`: `K` jumped `2.0 -> 3.5` and `whole` `+26.36 -> +32.12`, but survival rose only `+4.3 pts` vs the `+8.0` bar). Our follow-up local check on practice seeds `800–801` (`evalB | hidden_four`) uncovered two exact bugs inside `v23`/`v24`:
1. **Stripped `lp.bonus`:** Passing `[0, 0, 0]` to `ag.scores()` stripped `FastAgent`'s native learning-progress curiosity, halving Phase-0 exploration (`46 -> 73` bites) and collapsing Phase-0 survival (`16.7% -> 40.0%`). Restoring `lp.bonus` lifted `v24_base` survival from `14.3%` to `31.5%` (`wh +40.60`).
2. **Asymmetric `ll[k] > -2.5` filter:** From a neutral prediction, good meals (`-0.345`) incur `ll = -5.0` (blocked!) while bad poison bites (`+0.205`) incur `ll = -2.1` (allowed!). Dropping it (keeping ONLY the principled posterior gate `pi_route_after[k] >= 0.50`) lifted `v24_base` survival from `14.3%` to `23.9%`.
3. **Both fixes together (`fix_both`):** `wh +38.39 | b20 +35.83 | n20 -5.00 | surv 34.1%` (`+14.5 pts` above `bank_v22`, `+24.1 pts` above `v23_gated`).

`v25` combines all four verified components cleanly and races them against the critical `v25_gating_clean` ablation (which fixes `lp.bonus` + drops `ll > -2.5` WITHOUT Window-Coherent Discovery or Surprise Scout) on **32 brand-new unused seeds (`940–971`)**.

## Exact Mechanisms (`CleanCoherentLearner`, `portable/studies/outside/bob_coherent_v25.py`)
1. **Domain-agnostic outcome-salience gating:** `salient_event = (||dneeds_true - mu_dn|| >= 0.08)` with slow EMA `mu_dn` (`0.99 / 0.01`); zero `w.ate` access.
2. **Clean posterior zero-contamination gate:** Route `pi_route` FIRST on `salient_event`, THEN call `ag.learn()` on bank expert `k` iff `(not salient_event) or (pi_route_after[k] >= 0.50) or (K == 1 and steady_scout is None)` — NO asymmetric `ll[k] > -2.5` filter!
3. **Restored native `lp.bonus` curiosity:** Return `scout_acts[0]` directly when `K == 1` (bank owns control), and pass `bonus[a] = b.lp.bonus(ag.region, a)` inside `ag.scores()` whenever `ag.learning and ag.region is not None`.
4. **Window-Coherent Promotion + Jensen Handover + Surprise Scout:** Full `(WIN_INFO=15, K)` window reference `max(mean_t(ll_bank_mix), max_k(mean_t(ll_k)))`, handover when `pi_bank_total < 0.40` or `(J_W >= 0.35 and mean_t(ll_steady) > cov_bank)`, and `relive="surprise"` for scouts (`steady_scout` & `fast_scout`).

## 6 Paired Arms (no probing, `evalB` autonomous Bob)
1. **`bank_v22`:** Unchanged `v22` baseline.
2. **`v23_gated`:** Unchanged `v23` `gated_no_probe` (old `lp=0`, `ll > -2.5`, pointwise `mean_t(max_k)`, `relive="even"`).
3. **`v25_gating_clean`:** Fixes `lp.bonus` + drops `ll > -2.5` ONLY (keeps `v23` pointwise `mean_t(max_k)` and `relive="even"` scout).
4. **`v25_coherent_only`:** `v25_gating_clean` + Window-Coherent Promotion + Jensen handover (`relive="even"` scout).
5. **`v25_full`:** `v25_gating_clean` + Window-Coherent Promotion + Jensen handover + `relive="surprise"` scout.
6. **`oracle`:** Privileged upper bound (true `phase_char`, one clean `FastAgent` per unique rule).

## Worlds & Pre-Registered Lines (`32 fresh unused seeds 940–971`)
Worlds: `hidden_two`, `hidden_four`, `distractor_four`, `visual_two` (`evalB` autonomous living).
- **Line A (Local 2-seed gate `800–801`, `evalB | hidden_four`):** `v25_full` achieves `survival_pct >= 28.0%`, `whole >= 35.0`, and `back_20 >= 30.0`.
- **Line 1 (Total 4-World Victory):** On BOTH `hidden_four` and `distractor_four`, `v25_full` clearly beats BOTH `bank_v22` and `v23_gated` on `survival_pct` AND `whole` (99% paired CI > 0), AND clearly beats `bank_v22` on `back_20` by `>= +20.0`.
- **Line 2 (Coherence + Surprise Scout Add Value Beyond Clean `v23` Fixes):** On `hidden_four` or `distractor_four`, `v25_full` clearly beats `v25_gating_clean` on `whole`, `back_20`, or `survival_pct` (if `v25_gating_clean` matches `v25_full`, report loudly that `lp.bonus` + clean posterior gate did the whole job!).
- **Line 3 (Preserves & Improves 2-World & Visual Wins):** On `hidden_two` and `visual_two`, `v25_full` closes `>= 75%` of the `v22 -> Oracle` `hidden_two` `back_20` gap, clearly beats `bank_v22` on `whole`, `back_20`, and `survival_pct`, and is not clearly worse than `v23_gated` on `whole` or `back_20`.

## Guesses (written 31 Dec 2026, before any `v25` life ran)
- Line A (`800–801` local): **90%**.
- Line 1 (total 4-world victory on 32 seeds `940–971`): **80%**.
- Line 2 (`v25_full` clearly beats `v25_gating_clean` in 4-world): **55%**.
- Line 3 (preserves/improves 2-world & visual wins, `>= 75%` gap closed): **85%**.

## What it cannot say
Still small models (`128` hidden units), still full `FastAgent` clones (`K_MAX = 7`, no shared trunk yet), still synthetic gridworlds and a single hunger need. Next step after `v25`: Option B (one shared Bob + tiny reversible context codes) to kill full-brain cloning.
