# Sparse Dual-Speed Bayesian Context Bank (v20, 30 Dec 2026)

**Status: stopped at Practice Safety Gate (30 Dec 2026); counted race skipped, see the end. Plan, lines, and guesses above were never changed.**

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

---

## Practice Safety Gate Results (30 Dec 2026; counted race skipped)

### 1. CIFAR Practice (`eyes 900`, `dice 920–923`; `v20_practice_out.txt`)
- `named turned`: `bank_v20` `75.62 whole / 76.26 back / 62.48 new / 76.15 b10_30` (`trig 9.5, 20.9 s`) vs `long` `74.61 / 69.70 / 53.56` (`41.9 s`), `together` `74.89 / 69.52 / 63.66` (`68.5 s`), `scouts_only_v20` `74.16 / 66.76 / 64.82` (`trig 5.8, 10.6 s`).
- `named many`: `bank_v20` **`75.75 / 76.85 / 65.83 / 76.94`** (`trig 13.2, 39.7 s`) vs `long` `74.04 / 63.55 / 54.47` (`119.2 s`), `together` `74.17 / 63.44 / 57.15` (`157.9 s`), `scouts_only_v20` `74.09 / 65.52 / 65.15` (`trig 10.8, 18.1 s`).
- `self turned`: `bank_v20` `54.95 / 54.58 / 34.43` (`trig 28.8, 25.7 s`) vs `long` `53.75 / 48.21 / 32.39` (`78.5 s`); `scouts_only_v20` `53.82 / 44.38 / 38.64` (`trig 7.0, 11.5 s`).
- `self many`: `bank_v20` `54.20 / 54.16 / 35.46` (`trig 44.5, 46.1 s`) vs `long` `52.18 / 42.19 / 31.62` (`172.9 s`); `scouts_only_v20` `53.52 / 42.73 / 39.20` (`trig 12.0, 20.6 s`).
- `blind turned`: `bank_v20` `48.41 / 47.84 / 29.63` (`trig 28.2, 66.2 s`) vs `long` `46.69 / 40.86 / 28.67` (`80.0 s`); `scouts_only_v20` `46.23 / 36.86 / 32.41` (`trig 6.2, 29.5 s`).
- `blind many`: `bank_v20` `47.41 / 48.14 / 30.58` (`trig 51.2, 115.8 s`) vs `long` `44.14 / 37.27 / 27.93` (`180.7 s`); `scouts_only_v20` `45.95 / 36.41 / 33.98` (`trig 10.0, 51.3 s`).

### 2. INSECTS Practice (`abrupt_balanced`, `1190`)
- `long`: `77.33` (`177.3 s, prom 18`)
- `recent`: `78.12` (`26.3 s`)
- `scouts_only_v20`: **`78.65`** (`33.6 s`, `trig 16` — **`5.28×` faster than `long`!**)
- `bank_v20`: `78.44` (`69.5 s`, `prom 6, trig 233, k 7` — `2.55×` faster than `long` -> **`GATE_PASS: False`**).

### 3. Diagnosis & Plain-Words Summary
`bank_v20` passed every accuracy gate on CIFAR and INSECTS, but missed the `5.0×` INSECTS speed gate (`2.55×`) for one exact reason: `surprised` included `or (self.pi_route[K] >= 0.70)`. On smooth drift (`INSECTS`) and poor eyes (`self`/`blind`), `steady_scout`'s `pi_route[K]` stayed above `0.70`, firing `fast_scout` every cooldown (`233` times on INSECTS, `44–51` on `self`/`blind`), whereas `scouts_only_v20` (without `pi_route[K] >= 0.70`) triggered only `16` times on INSECTS and ran `5.28×` faster than `long`. Guess scorecard: Safety Gate (`85%`) failed on that single trigger line. `v21` fixes that one line cleanly.
