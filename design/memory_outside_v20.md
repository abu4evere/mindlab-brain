# Sparse Dual-Speed Bayesian Context Bank (v20, 30 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran.**

## Why
In `v19` Practice (`design/memory_outside_v19.md`), `bank_dual` (`ReservoirBuffer(1000)` + maturity guards + Dual-Speed `FastScout`, Sticky-HMM `pi_route`) beat `long` on **all 18 of 18 CIFAR metrics** (`+9.73` / `+10.33` on `named new`, `+5.66` / `+4.96` on `self new`, `+2.10` / `+3.66` on `blind new`, zero crash on `blind`) and beat `together` (`long+recent_best`) on `many`, while `bank_res` ran `5.3×` faster than `long` on INSECTS.
However, `bank_dual` missed the `>= 5×` INSECTS speed gate (`2.4×`, `138.9 s` vs `long 327.8 s`) for one exact reason: its 1-step `alpha = 0.25` surprise trigger fired `55–113` times on CIFAR and `~300` times on INSECTS from 2-moment mini-batch noise.

## What changed from `v19` `bank_dual` (ONLY the noisy `FastScout` trigger & burst cap)
`ReservoirBuffer(1000)`, maturity guards, calm re-anchor (`fresh_adam=False`), and Sticky-HMM `pi_route` are unchanged. Six targeted fixes replace the noisy trigger in `SparseDualBankLearner` (`portable/studies/outside/bank_v20.py`):
1. Smooth `bank_ll_fast` EMA with `alpha = 0.15` (was `0.25`).
2. Require **`5` consecutive steps** of sustained surprise (`bank_ll_slow - bank_ll_fast >= 0.45` for `5` steps OR `pi_route[steady] >= 0.70` for `5` steps).
3. **`80`-step trigger cooldown** (`self.t - self.last_fast_trigger_t >= 80`).
4. Seed `fast_buf(cap=200)` with `recent_clean(cap=12)` (last `6` steps).
5. Cap burst at **`m_steps = 6` for `fast_steps <= 25`** (`150` extra steps max per event, half of `recent_best`'s `300`), then `1` step/tick.
6. Deactivate `fast_scout` if `pi_route[k_star] > 0.90` for `30` steps, OR `fast_steps >= 80` and `pi_route[-1] < 0.30`, OR on promotion. Re-trigger while active only if `fast_steps >= 80`, cooldown `>= 80`, and `fast_surprise_streak >= 5` (`alpha = 0.15`).
The identical sparse trigger is applied to `scouts_only_v20` (`k_max = 0`).

## Practice Safety Gate (run before Counted Race)
- **CIFAR practice (`eyes 900`, `dice 920–923`, all 3 eyes):** run `bank_v20` and `scouts_only_v20` and compare against `v19`'s `long`, `swapfair`, `recent_best`, `together` on the same `920–923` seeds.
- **INSECTS practice (`abrupt_balanced`, `1190`, `scout_win=400`):** run `long`, `recent`, `scouts_only_v20`, `bank_v20` side by side.
- **Gate (`GATE_PASS`):** `bank_v20` passes ONLY if:
  1. On CIFAR `named`, it beats `long` on `new` by `>= 2.0` in BOTH `turned` and `many`, AND beats `long` on `back` in `many` by `>= 5.0`;
  2. Across ALL 6 CIFAR `(eyes, world)` cells, it does NOT lose `> 1.0` vs `long` on `whole` OR on `new`;
  3. On INSECTS `abrupt_balanced (1190)`, it beats `long` on `whole` AND is at least **`5.0×` faster** than `long` measured in the same run.

## Counted Race & Exact Pre-Registered Lines (run ONLY if Practice Gate passes)
- **CIFAR Counted Race:** Eyes `0–7` (`named`, `self`, `blind`), **brand-new unused dice `700–707`**, worlds `turned` and `many`. Ways: `long`, `swapfair`, `recent_best`, `together` (`long + recent_best`, `H=10`), `scouts_only_v20`, `bank_v20`.
- **INSECTS Look (`incremental_reoccurring_balanced`, seeds `1400–1407`):** Explicitly labeled a look reusing `v18`'s exact `long`, `plain`, `recent` `.npz` files on `1400–1407` (saving 33 min of redundant `long` runs on the same CSV stream), plus fresh `recent_twice`, `scouts_only_v20`, and `bank_v20` on `1400–1407`.
- **"Clear"** = 99% bootstrap interval (0.5 to 99.5 percentile over 8 nets) that does not cross zero (and on INSECTS, over 2,000-moment stretches too).
- **Line 1 ("Beats `long` across whole, back, AND new on CIFAR")** — per eye type: `bank_v20` clearly better than `long` on `whole`, `back (10–100)`, AND `new (10–100)` in BOTH `turned` and `many`.
- **Line 2 ("Beats `swapfair` and `recent_best` on CIFAR")** — per eye type: clearly better than `swapfair` on `whole` and `back` in BOTH worlds, clearly better than `recent_best` on `whole` and `back` in BOTH worlds, and NOT clearly worse than `recent_best` on `new` in EITHER world.
- **Line 3 ("Beats `together` (`long+recent_best`) and `scouts_only_v20` on CIFAR")** — per eye type: clearly better than `together` on `whole` and `back` in BOTH worlds (and NOT clearly worse on `new`), AND clearly better than `scouts_only_v20` on `whole` and `back` in BOTH worlds.
- **Line 4 ("Fast and clearly beats `plain` & `long` and matches/beats `recent` on INSECTS"):** at least **`5×` faster** than `long` (`933.6 s` -> `<= 186 s`), clearly better than `plain` AND `long` on `whole` (both nets & stretches), and NOT clearly worse than `recent(1,000)` on `whole` or `known` (report loudly if it clearly beats `recent(1,000)` or `recent_twice`!).

## Guesses (written 30 Dec 2026, before any run)
- Passing Practice Safety Gate (`>= 5×` speedup + full CIFAR accuracy): **85%**.
- Line 1 (`long` whole/back/new): `named` **85%**, `self` **70%**, `blind` **50%**.
- Line 2 (`swapfair` & `recent_best`): `named` **80%**, `self` **75%**, `blind` **60%**.
- Line 3 (`together` & `scouts_only_v20`): `named` **75%**, `self` **65%**, `blind` **60%**.
- Line 4 (INSECTS `>= 5×` faster, CLEAR over `plain` & `long`, not worse than `recent`): **70%** (clearly beating `recent`: **40%**).

## What it cannot say
Still small nets (`128` hidden units), still supervised labels `y` (though routing uses only prequential predictive log-likelihood, ready for Bob's transition likelihood next), still 8 shared CIFAR feature extractors (`0–7`), and INSECTS is still one temperature-sorted stream.
