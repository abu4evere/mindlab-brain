# Shared Brain + Tiny Reversible Context Codes (`v26`, 31 Dec 2026)

**Status: pre-registered, not yet run (31 Dec 2026).**

## Why
1. **Reviewer objection to `v21`:** In `v21`, `bank_v21` cloned up to `K = 7` full independent networks (`34,186` params/mode on CIFAR) plus 2 full-net scouts. A reviewer can object that `bank_v21` is an ensemble of `K` separate brains with linear weight growth rather than one continual-learning brain.
2. **Why `v18` LoRA lagged on new worlds:** In `v18`, `lora` (`4,490` params/mode = `13.1%`) matched `bank` on `named` returning accuracy (`76.66% / 75.87%` vs `76.70% / 75.28%`), proving the shared trunk already held sufficient visual features, **but** lagged `-7.0` points on `new` worlds (lacking `v21`'s sparse fast scout + `res1000` + higher adapter/head LR) and lagged `-1.5` to `-2.2` points on `self`/`blind` (because the trunk froze permanently after Phase 0).
3. **What `v26` tests (Council Round 6, `memory_outside_v26_council.md`):**
   - Can **one shared trunk + tiny reversible context codes** (`<15%` extra parameters per mode on **both** CIFAR and INSECTS) match `bank_v21` within strict paired one-sided 95% noninferiority bounds AND beat `long`, `recent_best`, and `together`?
   - Can a **slowly rehearsed continual shared trunk** (`shared_lora_r` / `shared_compact_r`) keep adapting its shared representation across `self`/`blind` features without damaging sleeping contexts on a strictly held-out per-context audit set?

## Prior work (`PRIOR_WORK.md`; none of the parts are claimed as new)
- **Sticky-HMM / Bayesian context switching:** Hamilton 1989; Haruno, Wolpert & Kawato 2001 (*MOSAIC*); Gershman et al. 2017; Heald et al. 2021 (*COIN*); Alegre et al. 2021 (*MBCD*).
- **Parameter-efficient modular adapters & continual learning:** Hu et al. 2021 (*LoRA*); Perez et al. 2018 (*FiLM*); Kessler et al. 2022 (*OWL*); mixture-of-LoRA / BayesLoRA continual learning.

## Parameterizations & Exact Parameter Budgets
Base MLP `(d_in -> 128 ReLU -> 10)` has **`34,186`** total params on CIFAR (`d_in=256`) and **`5,642`** total params on INSECTS (`d_in=33`):

1. **`shared_compact` (`FiLM + Rank-4 Head Delta`, `<15%` on BOTH CIFAR and INSECTS):**
   - Shared trunk: `(W[d_in,128], b[128], U0[128,10], c0[10])` (`34,186` CIFAR / `5,642` INSECTS).
   - Per-context code: hidden FiLM `(dg[128], db[128])` initialized at `0` (`h = ReLU(z) * (1 + dg) + db` or pre-ReLU `(1 + dg) * (x @ W + b) + db`), rank-4 head delta `(Ph[128,4], Qh[4,10])` (`Ph ~ N(0, 0.02)`, `Qh = 0`), bias delta `dc[10] = 0`:
     `s = h @ (U0 + Ph @ Qh) + (c0 + dc)`.
   - Note: A 5-cycle class permutation `U_perm - U0` has exact mathematical rank `<= 4`.
   - **Per-context params:** `128 + 128 + 512 + 40 + 10 =` **`818` params/ctx** (**`2.39%`** of CIFAR full net, **`14.50%`** of INSECTS full net — `<15%` on BOTH).

2. **`shared_film` (`FiLM + Full Head`, practice comparison):**
   - Shared trunk: `(W[d_in,128], b[128])`.
   - Per-context code: `(dg[128], db[128], U[128,10], c[10])`.
   - **Per-context params:** **`1,546` params/ctx** (**`4.52%`** CIFAR, `27.40%` INSECTS).

3. **`shared_lora` (`Rank-8 Input LoRA + FiLM + Full Head`):**
   - Shared trunk: `(W[d_in,128], b[128])`.
   - Per-context code: `(A[d_in,8], B[8,128], dg[128], db[128], U[128,10], c[10])` with `A ~ N(0, 0.02)`, `B = 0`, `dg = 0`, `db = 0`.
   - **Per-context params:** **`4,618` params/ctx** on CIFAR (**`13.51%`** `<15%`); **`2,834` params/ctx** on INSECTS (`50.23%`, explicitly >15% on 33-dim INSECTS and reported alongside `<15%` `shared_compact`).

## Shared-Trunk Lifecycle, Fast Scout & Rehearsal
- **Control plane:** Exact `v21` (`SteadyTriggerBankLearner`): `eps=0.02`, `delta=0.15`, `scout_win=20` (CIFAR) / `400` (INSECTS), `res1000` context buffers, `DELAY=10`, `K_MAX=7`, `steady_ll` trigger (`SURPRISE_THR=0.45`, `SURPRISE_STREAK=5`, `TRIGGER_COOLDOWN=80`, `pi_route[k_star] < 0.85`), burst `FAST_BURST_STEPS=25`, `FAST_BURST_M=6`, `WARMUP_STEPS=5`, `reanchor_streak >= 50`, promotion `WIN_STEPS=50`, `N_CONSEC=2`.
- **Learning rates (fixed before practice):**
  - Mature trunk (`K == 1` and not frozen): `lr=1e-3`.
  - Stored context & steady scout: `lr_adapter=2e-3`, `lr_head=1e-3` (for `CompactContext`, `Ph, Qh, dc` also use `lr_head=2e-3`).
  - Fast scout (`learn_reg`): `lr_adapter=3e-3`, `lr_head=4e-3`, `wd_adapter=2e-3`, `wd_head=1e-2` anchored to source context `anchor_P`.
- **Trunk maturation freeze:** `trunk_frozen` flips `True` on the earlier of `(K >= 2)` OR `(seen >= 1000 and steady_scout is not None and pi_route[0] < 0.20)`. Before `trunk_frozen`, `bank[0]` trains the shared trunk with its context delta frozen at zero; scouts NEVER update the trunk. Once `trunk_frozen` flips `True`, `bank[0]` unlocks its context code too.
  - **Frozen arms (`*_f`):** Shared trunk is bit-exact frozen forever after `trunk_frozen`.
  - **Rehearsed arms (`*_r`):** Per-step updates never update the trunk. Every `REHEARSE_EVERY` steps when `K >= 2` and `>= 2` stored contexts have `buf.n >= 32`, draw `m=16` samples from each eligible context's `res1000` buffer, average trunk gradients equally (`1 / n_elig`), take 1 slow Adam step on `shared_trunk` (`lr_trunk`), and 1 tiny alignment Adam step (`lr_align`) on each eligible context's code.
  - **Independent sleeping-context audit (`audit_buf`):** Every 4th delayed-clean moment (`DELAY=10`, `pi >= 0.80`) goes into a disjoint `64`-moment `audit_buf` (never sampled for training or rehearsal) until full. Before and after each trunk rehearsal step, compute mean NLL of every sleeping context (`k != k_star`) on its `audit_buf`, tracking `worst_ctx_audit_dnll` and `mean_audit_dnll`.

## Practice Rules & Gates (before counted race)
- **CIFAR practice (`eyes 900`, `dice 920–923`):** Test `shared_compact_f`, `shared_film_f`, `shared_lora_f`, `shared_lora_f_coh` (Window-Coherent Promotion `max_k mean_t ll_k` ablation), `shared_lora_r1` (`every=64, lr_trunk=1e-4, lr_align=2e-4`), `shared_lora_r2` (`every=128, lr_trunk=3e-5, lr_align=1e-4`) vs `bank_v21` and `long`.
- **INSECTS practice (`abrupt_balanced`, seed `1190`):** Test `long`, `recent`, `bank_v21`, `shared_compact_f`, `shared_compact_r1`, `shared_compact_r2`, `shared_lora_f`.
- **Pre-registered selection rules:**
  1. Choose rehearsed schedule (`r1` vs `r2`) with higher mean CIFAR `whole` across the 6 practice cells among schedules with `worst_ctx_audit_dnll <= 0.05` nats (fallback `r2` if both exceed `0.05`).
  2. Adopt Window-Coherent Promotion ONLY if `shared_lora_f_coh` beats `shared_lora_f` by `>= +0.5` mean across all 6 cells without losing `> 0.5` in any cell; otherwise keep exact `v21` promotion.
- **Practice Gate (`GATE_PASS`):** At least one `<15%`-budget arm (`shared_compact_f`, `shared_lora_f`, `shared_lora_r`) stays within `2.0` pp of `bank_v21` on `named` `whole` & `back` in both `turned` and `many`, beats `long` on `named many back` by `>= 5.0` pp, AND on INSECTS `1190` `shared_compact_f` (`14.5%`) beats `long` with speedup `>= 4.0x`.

## Counted Race & Exact Lines
- **CIFAR Counted Race:** Eyes `0–7` (`named`, `self`, `blind`), **brand-new unused dice `750–757`**, `turned` & `many`. Arms (7): `long`, `recent_best`, `together` (offline from `long` + `recent_best`), `bank_v21`, `shared_compact_f`, `shared_lora_f`, `shared_lora_r`.
- **INSECTS Look (`incremental_reoccurring_balanced`, fresh net seeds `1500–1507` — explicitly labeled a look since the CSV stream is fixed):** Arms (7): `long`, `plain`, `recent`, `bank_v21`, `shared_compact_f`, `shared_compact_r`, `shared_lora_f`.
- **Statistics:** Report BOTH two-sided 99% bootstrap CIs (`0.5–99.5` percentile: `CLEAR`/`WORSE`/`open`) AND paired one-sided 95% lower noninferiority bounds (`5.0` percentile vs `bank_v21`), plus full parameter, Adam state, scout, buffer, audit `dNLL`, and runtime accounting.
- **Line 1 (CIFAR `<15%` Retention & Acquisition Noninferiority vs `bank_v21`):** On `named` eyes, at least one `<15%` arm (`shared_compact_f`, `shared_lora_f`, `shared_lora_r`) achieves paired one-sided 95% lower bound `>= -1.0` pp vs `bank_v21` on `whole` and `back`, and `>= -2.0` pp on `new`, in both `turned` and `many`. (Also report `self` and `blind`.)
- **Line 2 (CIFAR `<15%` Beats Rivals):** That same `<15%` arm is CLEAR (99% CI > 0) over `long` on `whole`, `back`, `new`, CLEAR over `recent_best` on `whole` and `back` (not WORSE on `new`), and CLEAR over `together` on `whole` and `back` (not WORSE on `new`) on `named` in both worlds.
- **Line 3 (Continual Rehearsed Trunk Plasticity):** `shared_lora_r` is CLEAR (99% CI > 0) over `shared_lora_f` on `whole` in at least one poor-feature cell (`self` or `blind`), keeps `worst_ctx_audit_dnll <= 0.05` nats, and is NOT WORSE than `shared_lora_f` on `named` `whole` or `back`.
- **Line 4 (INSECTS `<15%` Speed & Noninferiority):** `shared_compact_f` or `shared_compact_r` (`14.5%` params/ctx) runs `>= 5.0x` faster than `long`, is CLEAR over `plain` and `long` on `whole` (both 8 nets and 2,000-moment stretches), NOT WORSE than `recent`, and has paired one-sided 95% lower bound `>= -1.0` pp vs `bank_v21` on `whole` and `known`.

## Guesses (written 31 Dec 2026, before any run)
- Passing practice gate: **85%**.
- Line 1 (`named` noninferiority vs `bank_v21`): `shared_lora_f`/`r` **75%**, `shared_compact_f` **55%**; on `self`/`blind`: `shared_lora_r` **45%**, `shared_lora_f` **30%**.
- Line 2 (`named` beats `long`, `recent_best`, `together`): **75%**.
- Line 3 (`shared_lora_r` clearly beats `shared_lora_f` on `self`/`blind` with audit `<= 0.05`): **50%**.
- Line 4 (INSECTS `<15%` `shared_compact_*`): **60%**.

## What it cannot say
Still small 1-hidden-layer MLPs (128 hidden units), still supervised labels `y`, still 8 shared CIFAR feature extractors (`0–7`), and INSECTS is one temperature-sorted stream.
