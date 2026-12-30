# Steady-LL-Triggered Sparse Dual-Speed Bayesian Context Bank (v21, 30 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran.**

## Why
In `v20` Practice (`design/memory_outside_v20.md`), `bank_v20` passed every CIFAR and INSECTS accuracy condition (`78.44` on INSECTS `abrupt_balanced`, `75.75 / 76.85 / 65.83` on `named many`), but missed the `>= 5×` INSECTS speed gate (`2.55×`, `69.5 s` vs `long 177.3 s`) for ONE exact reason: its trigger included `or (self.pi_route[K] >= 0.70)`. That caused `233` triggers on INSECTS and `44–51` on `self`/`blind`. Meanwhile, `scouts_only_v20` (without `pi_route[K] >= 0.70`) triggered only `16` times on INSECTS (`33.6 s`, `5.28×` faster than `long`, `78.65` whole!) and `5.8–12.0` times on CIFAR.

## Exact 1-line trigger fix from `v20` -> `v21` (`portable/studies/outside/bank_v21.py`)
1. Remove `or (self.pi_route[K] >= 0.70)` completely.
2. Compute the sustained-surprise detector on `steady_scout`'s own predictive log-likelihood (`cur_steady_ll = ll_steady / len(y1)`, as recommended by DeepSeek in Council Round 2 and validated by `scouts_only_v20`):
   - `steady_ll_slow = 0.99 * steady_ll_slow + 0.01 * cur_steady_ll` (updated when `(not fast_ready) or pi_route[k_star] >= 0.50`).
   - `steady_ll_fast = 0.85 * steady_ll_fast + 0.15 * cur_steady_ll` (every step).
   - Trigger `fast_scout` ONLY when `not fast_active`, `(t - last_fast_trigger_t) >= 80`, `steady_ll_slow - steady_ll_fast >= 0.45` for `5` consecutive steps (`surprise_streak >= 5`), **AND** `pi_route[k_star] < 0.85` (no stored context already explains the stream).
All other mechanisms (`ReservoirBuffer(1000)`, maturity guards, calm re-anchor, Sticky-HMM `pi_route`, `m_steps=6` for `fast_steps <= 25`, split LR `1e-3 / 4e-3`, trunk anchor L2 `2e-3` + head L2 `1e-2`, 5-step warmup gate, `80`-step deactivation when `pi_route[-1] < 0.30`) are unchanged from `v20`.

## Practice Gate (run before Counted Race)
- **CIFAR practice (`eyes 900`, `dice 920–923`, all 3 eyes):** run `bank_v21` and compare against `outside_v19` (`long`, `recent_best`, `together`) and `outside_v20` (`scouts_only_v20`).
- **INSECTS practice (`abrupt_balanced`, `1190`, `scout_win=400`):** run `long`, `recent`, `bank_v21` side by side.
- **Gate (`GATE_PASS`):** `bank_v21` passes ONLY if:
  1. On CIFAR `named`, it beats `long` on `new` by `>= 2.0` in BOTH `turned` and `many`, AND beats `long` on `back` in `many` by `>= 5.0`;
  2. Across ALL 6 CIFAR `(eyes, world)` cells, it does NOT lose `> 1.0` vs `long` on `whole` OR on `new`;
  3. On INSECTS `abrupt_balanced (1190)` (the shorter 52k practice stream), it beats `long` on `whole` AND is at least **`4.0×` faster** than `long` measured in the same run (main 80k Line 4 remains strictly `>= 5.0×`).

## Counted Race & Exact Pre-Registered Lines (run ONLY if Practice Gate passes)
- **CIFAR Counted Race:** Eyes `0–7` (`named`, `self`, `blind`), **brand-new unused dice `700–707`**, worlds `turned` and `many`. Ways (`5`): `long`, `recent_best`, `together` (`long + recent_best`, `H=10`), `scouts_only_v21`, `bank_v21`. (`swapfair` was already beaten on `back` by `+5.0` to `+13.1` across all 3 eyes in `v18`.)
- **INSECTS Look (`incremental_reoccurring_balanced`, seeds `1400–1407`):** Explicitly labeled a look reusing `v18`'s exact `long`, `plain`, `recent` `.npz` files on `1400–1407`, plus fresh `recent_twice`, `scouts_only_v21`, and `bank_v21` on `1400–1407` (`6` ways total; `v16`'s `together` `81.39` cited for reference).
- **"Clear"** = 99% bootstrap interval (`0.5` to `99.5` percentile over `8` nets, and over `2,000`-moment stretches on INSECTS) that does not cross zero.
- **Line 1 ("Beats `long` across whole, back, AND new on CIFAR")** — per eye type: `bank_v21` clearly better than `long` on `whole`, `back (10–100)`, AND `new (10–100)` in BOTH `turned` and `many`.
- **Line 2 ("Beats `recent_best` on whole & back without losing on new on CIFAR")** — per eye type: clearly better than `recent_best` on `whole` and `back` in BOTH worlds, and NOT clearly worse than `recent_best` on `new` in EITHER world.
- **Line 3 ("Beats `together` (`long+recent_best`) and `scouts_only_v21` on CIFAR")** — per eye type: clearly better than `together` on `whole` and `back` in BOTH worlds (and NOT clearly worse on `new`), AND clearly better than `scouts_only_v21` on `whole` and `back` in BOTH worlds.
- **Line 4 ("Fast (`>= 5×`) and clearly beats `plain` & `long` and matches/beats `recent` on real INSECTS drift"):** at least **`5.0×` faster** than `long` (`933.6 s` -> `<= 186 s`), clearly better than `plain` AND `long` on `whole` (both `8` nets AND `2,000`-moment stretches), and NOT clearly worse than `recent(1,000)` on `whole` or `known` (report loudly if it clearly beats `recent(1,000)` or `recent_twice`!).

## Guesses (written 30 Dec 2026, before any run)
- Passing Practice Gate (`>= 4×` on `abrupt_balanced` + full CIFAR accuracy): **90%**.
- Line 1 (`long` whole/back/new): `named` **85%**, `self` **75%**, `blind` **60%**.
- Line 2 (`recent_best`): `named` **85%**, `self` **80%**, `blind` **70%**.
- Line 3 (`together` & `scouts_only_v21`): `named` **75%**, `self` **70%**, `blind` **65%**.
- Line 4 (INSECTS `>= 5×`, CLEAR over `plain` & `long`, not worse than `recent`): **70%** (clearly beating `recent`: **40%**).

## What it cannot say
Still small nets (`128` hidden units), still supervised labels `y` (though routing uses only prequential predictive log-likelihood, ready for Bob's transition likelihood next), still 8 shared CIFAR feature extractors (`0–7`), and INSECTS is still one temperature-sorted stream.
