# Dual-Speed Bayesian Context Bank + Reservoir Memory & Smooth-Drift Mixing (v19, 30 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran. Council consulted (`memory_outside_v19_council.md`).**

## Why
`v18` (`80a2f411d`) proved that a Sticky-HMM Bayesian Context Bank (`bank`) breaks open returning worlds (`+6.4` to `+13.5` over `long` on `back 10–100`, `+20.8` to `+31.3` on `back 10–30`, beating `long` on `whole` in all 6 CIFAR cells, `9.8×` faster on INSECTS), while frozen-trunk `lora` lost `-1.1` to `-2.2` on `self`/`blind`. Diagnostic logs from `v18` pinpointed two exact remaining failure modes:
1. **Brand-new worlds (`new` 10–100 steps on CIFAR):** `recent_best` (`64.15` / `60.64` on `named`) jumps `+20` points in one tick via `300` extra gradient steps on its `20`-moment window, but crashes on `blind` (`31.6% -> 17.4%`) from overfitting `10` noisy moments. Meanwhile `bank`'s single scout took `1` Adam step/tick at `lr=1e-3` on a window half-polluted by the old world, and `fresh_adam` re-anchoring dipped `blind turned`.
2. **Smooth real drift & duplicate promotions (INSECTS & CIFAR `self`/`blind`):** Each stored context in `v18` only kept `CTX_BUF = 200` FIFO (`5×` smaller than `recent`'s `1,000` and half of `scout_win = 400`), starving stored contexts and causing `32.9` promotions (`~26` evictions) on INSECTS and duplicate promotions (`124/159`) on CIFAR `self`/`blind`.

## Prior work (no component is claimed as new)
- Sticky-HMM / Bayesian context switching: Hamilton 1989; *MOSAIC* (Haruno, Wolpert & Kawato 2001); *COIN* (Heald et al. 2021/2023); *MBCD* (Alegre et al. 2021).
- Fast/slow paired learners & forgetting-factor Bayesian model averaging: Bach & Maloof 2008; Kulhavý & Kraus 1996 / Hedge.
- Uniform reservoir & hybrid replay: Vitter 1985; Rolnick et al. 2019.
- Anchor L2 regularization (L2-SP): Kirkpatrick et al. 2017.

## Exact Architecture & Stepwise Ablation Ladder (`portable/studies/outside/bank_v19.py`)
Independent `bank` only (`K_MAX = 7` stored `(d_in, 128, 10)` Adam nets, sleeping nets + Adam 100% frozen):
1. **`bank_v18`:** `v18` baseline (`200` FIFO, `1` steady scout, `eps=0.02, delta=0.15`, Sticky-HMM `pi_route` prediction).
2. **`bank_res`:** `bank_v18` + `ReservoirBuffer(1000)` per stored context + calm `steady_scout` re-anchor (`fresh_adam=False`) + maturity cooldown (`PROM_COOLDOWN = max(150, 2 * scout_win // NEW)`, `WIN_STEPS = max(50, scout_win // (2 * NEW))`) + **beat-every-context** promotion gate (`mean_scout_ll - max(mean_bank_mix_ll, max_k mean_bank_k_ll) >= delta`).
3. **`bank_hyb`:** identical to `bank_res`, except each stored context uses `HybridBuffer(500 FIFO + 500 Reservoir)` (testing ChatGPT's smooth-drift buffer hypothesis).
4. **`bank_dual`:** `bank_res` + **Dual-Speed `FastScout`** (independent net copy):
   - Triggered when `not fast_active` and `seen >= 200` and (`bank_ll_slow - bank_ll_fast >= 0.45` OR `pi_route[steady] >= 0.50`), where `bank_ll_slow` (`0.99/0.01`) updates only when `pi_route[k_star] >= 0.50` and `bank_ll_fast` (`0.75/0.25`) updates every step.
   - On trigger: clone `bank[k_star]` saving `anchor_P` with fresh Adam; reset clean `fast_buf(cap=200)` seeded with only the last `8` stream moments (`4` steps).
   - Multi-step regularized updates: `m_steps = 8` (`fast_steps <= 30`), `2` (`31..80`), `1` (`> 80`), with `lr_trunk=1e-3`, `lr_head=4e-3`, trunk anchor L2 `wd_trunk=2e-3 * (P - anchor_P)`, head weight L2 decay `wd_head=1e-2 * U`.
   - **5-step warmup gate:** for `fast_steps < 5`, `fast_scout` gets `0.0` predictive weight. At `fast_steps == 5`, it enters `pi_route` with initial mass `eps` (and `log_w` at `max(log_w) + log(eps)`).
   - Deactivates if `pi_route[k_star] > 0.90` for `30` steps or on promotion; can re-trigger after `fast_steps >= 40` if `fast_ll_slow - fast_ll_fast >= 0.45`.
   - Promotion promotes whichever scout has higher window mean LL, seeding the new context's buffer with `fast_buf` if `fast_scout` won or `last_200` if `steady_scout` won.
5. **`bank_full`:** `bank_dual` + **Discounted Prequential Prediction** (`H_pred = 10` moments: `log_w = fade * log_w + ll`, `fade = 0.5**(len(y1)/H_pred)`, `pi_pred = softmax(log_w)` used ONLY for `probs(x)`, while Sticky-HMM `pi_route` continues governing context freezing & buffer commits).
6. **`bank_full20`:** same as `bank_full` with `H_pred = 20` moments.
7. **`bank_full_hyb`:** same as `bank_full` (`H_pred = 10`) with `HybridBuffer(500 FIFO + 500 Reservoir)`.
8. **`scouts_only` (ChatGPT control):** identical dual scouts (`steady + fast`, `H_pred = 10`, surprise trigger `steady_ll_slow - steady_ll_fast >= 0.45`), **`K_MAX = 0`** (zero persistent bank contexts).

## Practice Rules & Safety Gate (before any counted race)
- **CIFAR practice:** eyes `900`, dice `920–923`, all 3 eyes (`named`, `self`, `blind`), both worlds (`turned`, `many`), testing `long`, `swapfair`, `recent_best`, `together` (`long+recent_best`, `H=10`), `scouts_only`, and all 7 bank variants.
- **INSECTS practice:** `abrupt_balanced`, seed `1190`, `scout_win=400`, testing `long`, `recent`, `scouts_only`, and all 7 bank variants.
- **Rule A (Single Unified Winner):** Among `{bank_res, bank_hyb, bank_dual, bank_full, bank_full20, bank_full_hyb}` passing the Safety Gate, pick the ONE unified candidate with the highest `0.5 * cifar_mean + 0.5 * insects_abrupt_whole`, where `cifar_mean` is the mean of `(whole + back + new) / 3` over all 6 `(eyes, world)` cells.
- **Safety Gate:** A candidate passes ONLY if:
  1. On CIFAR `named`, it beats `long` on `new` by `>= 2.0` in BOTH `turned` and `many`, AND beats `long` on `back` in `many` by `>= 5.0`;
  2. Across ALL 6 CIFAR `(eyes, world)` cells, it does NOT lose `> 1.0` vs `long` on `whole` OR on `new`;
  3. On INSECTS `abrupt_balanced` (`1190`), it beats `long` on `whole` AND is at least `5×` faster than `long`.

## Counted Race & Exact Pre-Registered Lines
- **CIFAR Race:** Eyes `0–7` (`named`, `self`, `blind`), **brand-new unused dice `700–707`**, worlds `turned` and `many`. Ways: `long`, `swapfair`, `recent_best`, `together` (`long + recent_best`, `H=10`), `scouts_only`, and the single winning `bank_v19` candidate.
- **INSECTS Look (`incremental_reoccurring_balanced`, fresh net seeds `1500–1507`):** Ways: `long`, `plain`, `recent`, `recent_twice`, `together` (`long + recent`, `H=10`), `scouts_only`, and the same winning `bank_v19` candidate.
- Also report parameter count, buffer memory, total gradient updates, wall-clock seconds, prequential log-loss (`preq_nll`), and accuracy.
- **Line 1 ("Beats `long` across whole, back, AND new on CIFAR")** — per eye type: `bank_v19` clearly better (`99%` bootstrap CI > 0) than `long` on `whole`, `back (10–100)`, AND `new (10–100)` in BOTH `turned` and `many`.
- **Line 2 ("Beats `swapfair` and `recent_best` on CIFAR")** — per eye type: clearly better than `swapfair` on `whole` and `back` in BOTH worlds, clearly better than `recent_best` on `whole` and `back` in BOTH worlds, and NOT clearly worse than `recent_best` on `new` in EITHER world.
- **Line 3 ("Beats `together` (`long+recent_best`) and `scouts_only` on CIFAR")** — per eye type: clearly better than `together` on `whole` and `back` in BOTH worlds (and NOT clearly worse on `new`), AND clearly better than `scouts_only` on `whole` and `back` in BOTH worlds.
- **Line 4 ("Fast and clearly beats `long` AND `recent(1,000)` on real INSECTS drift"):** at least `5×` faster than `long`, clearly better than `plain`, `long`, AND `recent(1,000)` on `whole` (both 8 nets AND 2,000-moment stretches). Also report comparison against `recent_twice` and `together`.

## Guesses (written 30 Dec 2026, before any run)
- Passing Practice Safety Gate: `bank_full` / `bank_full20` / `bank_full_hyb`: **80%**; `bank_dual`: **75%**; `bank_res`: **10%**.
- Line 1 (`long` whole/back/new): `named` **80%**, `self` **60%**, `blind` **35%**.
- Line 2 (`swapfair` & `recent_best`): `named` **70%**, `self` **65%**, `blind` **50%**.
- Line 3 (`together` & `scouts_only`): `named` **65%**, `self` **60%**, `blind` **55%**.
- Line 4 (INSECTS `>=5×` faster & clearly beats `long` + `recent` on nets & stretches): **55%**.

## What it cannot say
Still small nets (`128` hidden units), still supervised labels `y` (though routing uses only prequential predictive log-likelihood, ready for Bob's transition likelihood next), still 8 shared CIFAR feature extractors (`0–7`), and INSECTS is still one temperature-sorted stream.
