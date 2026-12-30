# Bayesian Soft-Switching Context Bank and Fast Scout (v18, 30 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran. Council consulted (`memory_outside_v18_council.md`).**

## Why
1. **`v17` changed the picture on poor features.** Once we fixed the `0.7` threshold bug in `swapfair` (separate shelved nets, zero extra lessons), `swapfair` clearly beat `long` on both `self` (`56.76` vs `55.13`) and `blind` (`48.34` vs `46.70` turned; `45.74` vs `43.54` many), because `long` has to re-train one shared set of weights through noisy false alarms.
2. **Patching `long`'s block-flip detector failed practice.** `active`, `cut`, and `soft` over-triggered (`122` to `441` signs on CIFAR, `899` on INSECTS) and lost accuracy. Even a perfect replay recipe still destroys World B to rebuild World A on every switch, scans all history ($O(N^2)$, 24× slower on INSECTS), and lags ~5 points in brand-new worlds.
3. **Council Round 1 (`memory_outside_v18_council.md`):** DeepSeek and ChatGPT (Claude hit a login wall) independently warned of the same #1 trap: **representation drift in a shared trunk corrupts sleeping contexts' likelihoods and causes spurious spawning.** ChatGPT recommended testing an **independent Bayesian bank + permanent fast scout** first; DeepSeek recommended **shared trunk + rank-8 LoRA + heads** with trunk stabilization. We test both side by side (plus a `heads`-only ablation).

## Prior work (search summaries and `PRIOR_WORK.md`; none of the parts are claimed as new)
- **Sticky-HMM / Bayesian context switching & responsibility-weighted updates:** Hamilton 1989; Haruno, Wolpert & Kawato 2001 (*MOSAIC*); Collins & Koechlin 2012; Gershman et al. 2017; Heald et al. 2021/2023 (*COIN*); Alegre et al. 2021 (*MBCD*); Erden et al. 2025; Bach & Maloof 2008 (*Paired Learners*).
- **Parameter-efficient modular adapters & frozen trunk:** Hensch 2005 (critical period); Kessler et al. 2022 (*OWL*); Hu et al. 2021 (*LoRA*); recent task-free continual learning mixture-of-LoRA / BayesLoRA literature (search summaries).
- **What we test here:** One fast, bounded, replay-scan-free online learner—using ONLY prequential predictive log-likelihood (so it later transfers to label-free RL in Bob)—raced directly against `long`, `swapfair`, `swapfair_long`, and `recent` across CIFAR (`named`, `self`, `blind`) and INSECTS.

## Architecture & Algorithm (`portable/studies/outside/context_v18.py`)
Max `K_MAX = 7` stored contexts + `1` permanent fast scout (`8` total):

1. **Three candidate architectures:**
   - **`bank`:** Independent small nets `(d_in, 128, 10)` Adam (`lr = 1e-3`). Sleeping contexts are 100% frozen (weights AND Adam moments `M, V, t`).
   - **`lora`:** One shared trunk `(W, b)` + per-context rank-8 input LoRA `(A_k, B_k)` (`A_k ~ N(0, 0.01)`, `B_k = 0`), hidden bias offset `db_k`, and output head `(U_k, c_k)` (~4,490 params per context on CIFAR vs 34,186 for a full net — 87% smaller per context). Shared trunk learns only via `Ctx 0` while `len(bank) == 1` (never updated by `scout`), and **freezes permanently** once `len(bank) >= 2` (zero trunk drift).
   - **`heads`:** Minimal ablation — same frozen trunk after first promotion, output head `(U_k, c_k)` only (1,290 params per context — 96% smaller).

2. **Sticky-HMM Bayesian routing (strictly causal, zero leakage):**
   - Predict before seeing `y1`: mixture `sum_k pi[k] * probs_k(x)`.
   - After seeing `y1`, compute per-model step log-likelihood `ll_k = sum log(max(p_k(y1 | x1), 0.01))`.
   - Sticky transition prior: `prior = (1 - eps) * pi + eps / (K + 1)`.
   - Posterior: `pi = softmax(log(max(prior, 1e-12)) + ll)`.
   - Track occupancy `occ[k] = 0.9995 * occ[k] + pi[k]` for each stored context.

3. **Separation of Fast Adaptation vs. Memory Allocation:**
   - **Stored contexts (`0..K-1`):** Each has a tiny private rolling ring buffer (`CTX_BUF = 200` moments). Only the winning stored context `k_star = argmax(pi[:K])` updates—and ONLY when `pi[k_star] >= 0.50`. All other stored contexts (and all stored contexts when `pi[k_star] < 0.50`) are completely frozen (including Adam states). A 10-step delayed staging queue commits a past moment to `bank[k_old]`'s buffer ONLY if `k_star == k_old` and `pi[k_star] >= 0.80` 10 steps later (preventing post-switch contamination).
   - **Permanent Scout (index `K`, spawned at `seen == 200` as a clone of `bank[0]`):** Always trains every step on `(x1, y1)` + 32 samples from its tiny rolling window (`SCOUT_WIN = 20` on CIFAR; practice tests `100` vs `400` on INSECTS). Re-anchors to `clone(bank[k_star])` (fresh Adam, keeping its own recent ring buffer) if `pi[k_star] > 0.90` AND `ema_adv < 0` for 50 consecutive steps.
   - **Promotion gate (consecutive-window victory):** Every `WIN_LEN = 100` moments (50 steps), compute `mean_adv = mean(ll_scout - ll_bank_mix)` (nats/moment) and `mean_scout_ll`. Count a winning window ONLY if `mean_adv >= delta` AND `mean_scout_ll > -log(n_classes) + 0.20` (above chance floor by 0.20 nats, where `n_classes = 10` for CIFAR and `6` for INSECTS). Promote `scout` into the bank after `N_CONSEC = 2` consecutive winning windows (`200` moments = `100` steps). Seed the new context's `CTX_BUF` with the last 200 stream moments. If bank is at `K_MAX = 7`, evict `argmin(occ)` among contexts older than 500 steps (skip promotion if none).

## Practice rules & gates (before any race)
- **CIFAR practice (eyes `900`, dice `920–923`):** Test `p1 = (eps=0.01, delta=0.10)` and `p2 = (eps=0.02, delta=0.15)` on `bank` and `lora`, plus `heads` at `p1`. Pick the single `(eps, delta)` pair with highest mean accuracy of `bank` across all 6 `(eyes, world)` cells (mean of `whole`, `back`, `new`).
- **INSECTS practice (`abrupt_balanced`, seed `1190`):** Test `SCOUT_WIN` in `(100, 400)` on `bank` and `lora`, picking the higher `whole` accuracy.
- **Practice Gate (for taking `bank`, `lora`, `heads` to the counted race):** A candidate passes if on `named` eyes it beats `long` by `>= 2.0` on `back` in `many` OR `>= 2.0` on `new` in both `turned` and `many`, while NOT losing `> 1.0` vs `long` on `whole` in any of the 6 `(eyes, world)` cells.

## Counted race & exact lines
- **CIFAR race:** Eyes `0–7` (`named`, `self`, `blind`), **brand-new unused dice `600–607`**, worlds `turned` and `many`. Rivals: `long`, `swapfair` (`margin=0.0`), `swapfair_long` (`margin=0.0`), `recent_best` (`20`/`10` with `long`'s signs), `recent_plain` (`20`/`10`, zero extra lessons), beside passing candidates from `bank`, `lora`, `heads`.
- **INSECTS look (`incremental_reoccurring_balanced`, fresh net seeds `1400–1407`; explicitly labeled a look since the CSV stream was seen in v12/v16):** `long`, `plain`, `recent` (1,000), `bank`, `lora` (with wall-clock seconds and promotion counts).
- **"Clear"** = 99% bootstrap interval (0.5 to 99.5 percentile over 8 nets) that does not cross zero.
- **Line 1 ("Beats `long` across whole, back, and new on CIFAR")** — per eye type and candidate: clearly better than `long` on `whole`, `back`, AND `new` in BOTH `turned` and `many`.
- **Line 2 ("Beats fair `swap` and `recent_best` on CIFAR")** — per eye type and candidate: clearly better than `swapfair` and `swapfair_long` on `whole` and `back` in both worlds, clearly better than `recent_best` on `whole` and `back`, and NOT clearly worse than `recent_best` on `new` in either world.
- **Line 3 ("Shared trunk + LoRA stays within 1 point of full independent bank")** — per eye type: `lora` is not clearly worse than `bank` by more than `1.0` point on `whole` or `back` in either world.
- **Line 4 ("Fast and matches/beats `recent` on real INSECTS drift")** — per candidate: at least **5× faster** than `long`, clearly better than `plain` and `long` on `whole`, and NOT clearly worse than `recent` (1,000) on `whole` or `known again` (both over 8 nets and over 2,000-moment stretches). Also report loudly if it clearly beats `recent`.

## Guesses (written 30 Dec 2026, before any run)
- Passing CIFAR practice gate: `bank` **85%**, `lora` **70%**, `heads` **35%**.
- Line 1 (`bank` beats `long` everywhere): `named` **80%**, `self` **70%**, `blind` **50%**.
- Line 2 (`bank` beats `swapfair`/`swapfair_long`/`recent_best`): `named` **65%**, `self` **55%**, `blind` **40%**.
- Line 3 (`lora` within 1.0 of `bank`): `named` **75%**, `self` **50%**, `blind` **40%**.
- Line 4 (INSECTS, `>=5×` faster than `long` and matches/beats `recent`): `bank` **60%**, `lora` **45%**.

## What it cannot say
Still small nets (128 hidden units), still supervised labels `y` (though routing uses only predictive log-likelihood, ready for Bob's transition likelihood next), still 8 shared CIFAR feature extractors (`0–7`), and INSECTS is still one temperature-sorted stream.
