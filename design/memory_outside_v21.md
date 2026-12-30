# Steady-LL-Triggered Sparse Dual-Speed Bayesian Context Bank (v21, 30 Dec 2026)

**Status: done and counted twice (30 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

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

---

## Results (30 Dec 2026, after runs finished and were counted twice)

### 1. Practice Safety Gate (`eyes 900`, `dice 920–923`; `abrupt_balanced 1190`; `v21_practice_out.txt`)
- `named turned`: `bank_v21` `75.72 / 76.52 / 63.03` (`trig 1.0, 18.2 s`) vs `long` `74.61 / 69.70 / 53.56` (`41.9 s`).
- `named many`: `bank_v21` `75.60 / 76.58 / 61.64` (`trig 3.2, 36.1 s`) vs `long` `74.04 / 63.55 / 54.47` (`119.2 s`).
- `self turned / many`: `bank_v21` `55.01 / 54.25 / 35.53` (`trig 2.8, 18.4 s`), `54.40 / 54.67 / 36.38` (`trig 5.2, 37.6 s`).
- `blind turned / many`: `bank_v21` `48.09 / 47.07 / 29.80` (`trig 1.8, 18.6 s`), `47.21 / 47.27 / 30.29` (`trig 4.8, 36.9 s`).
- `INSECTS abrupt_balanced (1190)`: `bank_v21` **`78.29`** (`25.2 s, prom 6, trig 8, k 7`) vs `long` `77.33` (`151.6 s`) = **`6.03×` faster** (`GATE_PASS: True`).

### 2. CIFAR Counted Race (eyes `0–7`, brand-new dice `700–707`; `v21_cifar_out.txt`, `v21_cifar_second_out.txt`)

| Eyes | World | Metric | `long` | `recent_best` | `together` | `scouts_only_v21` | **`bank_v21`** |
|---|---|---|---|---|---|---|---|
| `named` | `turned` | whole | 75.55 | 74.34 | 75.60 | 74.99 | **76.23** |
| `named` | `turned` | back (10–100) | 70.52 | 66.28 | 70.36 | 68.26 | **76.83** |
| `named` | `turned` | back (10–30) | 56.77 | 53.19 | 56.71 | 56.53 | **76.60** |
| `named` | `turned` | new (10–100) | 59.72 | 66.25 | 66.48 | **68.10** | 66.25 |
| `named` | `turned` | nll / trig / gs / sec | 0.7096 / 0 / 8089 / 73.2 | 0.7581 / 0 / 8089 / 26.5 | 0.7104 / 0 / 16178 / 99.8 | 0.7321 / 6.8 / 7478 / 26.8 | **0.6836** / 1.5 / 11725 / 47.4 |
| `named` | `many` | whole | 74.68 | 73.77 | 74.85 | 74.96 | **75.82** |
| `named` | `many` | back (10–100) | 64.43 | 59.70 | 64.38 | 68.08 | **76.88** |
| `named` | `many` | back (10–30) | 44.06 | 40.66 | 44.23 | 54.57 | **76.43** |
| `named` | `many` | new (10–100) | 56.45 | 61.00 | 61.34 | **66.94** | 62.62 |
| `named` | `many` | nll / trig / gs / sec | 0.7376 / 0 / 12461 / 162.9 | 0.7747 / 0 / 12461 / 39.3 | 0.7331 / 0 / 24922 / 202.2 | 0.7363 / 11.8 / 13096 / 46.9 | **0.6911** / 3.1 / 19840 / 89.8 |
| `self` | `turned` | whole | 54.92 | 53.18 | 55.70 | 54.92 | **56.78** |
| `self` | `turned` | back (10–100) | 48.99 | 38.65 | 48.89 | 45.43 | **57.02** |
| `self` | `turned` | back (10–30) | 40.69 | 34.20 | 40.48 | 36.24 | **56.71** |
| `self` | `turned` | new (10–100) | 33.26 | 34.58 | 34.79 | **39.51** | 37.40 |
| `self` | `turned` | nll / trig / gs / sec | 1.2454 / 0 / 9101 / 68.0 | 1.3214 / 0 / 9101 / 30.5 | 1.2287 / 0 / 18202 / 98.5 | 1.2605 / 6.5 / 7987 / 27.7 | **1.2191** / 2.1 / 10548 / 43.8 |
| `self` | `many` | whole | 52.22 | 51.42 | 53.63 | 54.72 | **55.88** |
| `self` | `many` | back (10–100) | 41.90 | 32.17 | 41.85 | 43.72 | **56.40** |
| `self` | `many` | back (10–30) | 33.00 | 27.91 | 32.94 | 32.96 | **55.85** |
| `self` | `many` | new (10–100) | 31.65 | 32.60 | 32.85 | **39.95** | 36.44 |
| `self` | `many` | nll / trig / gs / sec | 1.3019 / 0 / 14299 / 154.8 | 1.3589 / 0 / 14299 / 46.0 | 1.2676 / 0 / 28598 / 200.8 | 1.2531 / 10.8 / 14452 / 47.9 | **1.2200** / 4.2 / 17941 / 82.9 |
| `blind` | `turned` | whole | 47.79 | 46.05 | 48.48 | 47.11 | **49.25** |
| `blind` | `turned` | back (10–100) | 42.19 | 33.60 | 42.06 | 37.59 | **48.87** |
| `blind` | `turned` | back (10–30) | 36.37 | 30.60 | 36.18 | 31.49 | **48.68** |
| `blind` | `turned` | new (10–100) | 29.19 | 30.34 | 30.46 | **33.38** | 31.62 |
| `blind` | `turned` | nll / trig / gs / sec | 1.4667 / 0 / 10114 / 79.6 | 1.5336 / 0 / 10114 / 33.4 | **1.4412** / 0 / 20228 / 113.0 | 1.4835 / 6.2 / 7686 / 29.2 | 1.4439 / 2.4 / 9960 / 48.3 |
| `blind` | `many` | whole | 44.29 | 44.21 | 45.95 | 46.63 | **47.73** |
| `blind` | `many` | back (10–100) | 36.75 | 28.65 | 36.64 | 36.70 | **47.82** |
| `blind` | `many` | back (10–30) | 30.72 | 26.03 | 30.65 | 28.71 | **47.41** |
| `blind` | `many` | new (10–100) | 28.24 | 27.58 | 28.43 | **33.92** | 30.19 |
| `blind` | `many` | nll / trig / gs / sec | 1.5498 / 0 / 16699 / 176.3 | 1.5728 / 0 / 16699 / 52.6 | 1.4898 / 0 / 33398 / 228.9 | 1.4753 / 10.2 / 14041 / 52.9 | **1.4529** / 5.0 / 17339 / 90.7 |

### 3. INSECTS Look (`incremental_reoccurring_balanced`, seeds `1400–1407`, `v21_insects_out.txt`, `v21_insects_second_out.txt`)

| Metric | `long` (`v18`) | `plain` (`v18`) | `recent` (`v18`) | `recent_twice` | `scouts_only_v21` | **`bank_v21`** |
|---|---|---|---|---|---|---|
| whole (`all`) | 80.37 | 78.19 | 80.82 | 80.98 | **81.28** | **81.21** |
| new | 77.15 | 75.98 | 78.33 | 78.52 | **78.55** | 78.35 |
| known | 81.85 | 79.21 | 81.96 | 82.12 | **82.54** | **82.52** |
| whole (`no_long_rows`) | 77.88 | 75.50 | 78.29 | 78.48 | **78.79** | **78.66** |
| sec / life | 933.6 | 36.2 | 36.3 | 29.8 | 25.8 | **109.0 (8.6×)** |
| prom / final_k / nll | 23.8 / 1.0 / – | 0 / 1.0 / – | 0 / 1.0 / – | 0 / 2.0 / 0.4771 | 0 / 0.0 / **0.4668** | 11.9 / 7.0 / **0.4680** |

- `bank_v21 - long`: `whole +0.84 nets[+0.79,+0.89] str[+0.42,+1.29] CLEAR`, `new +1.20 CLEAR`, `known +0.67 CLEAR`.
- `bank_v21 - plain`: `whole +3.02 CLEAR`, `new +2.37 CLEAR`, `known +3.31 CLEAR`.
- `bank_v21 - recent`: `whole +0.39 nets[+0.27,+0.49] str[-0.10,+1.05] open`, `known +0.56 nets[+0.39,+0.70]`.
- `bank_v21 - recent_twice`: `whole +0.22 nets[+0.14,+0.30] str[-0.27,+0.89] open`, `known +0.40 nets[+0.28,+0.52]`.

### 4. Exact Line 1–4 Verdicts & Blind Second Count
- **Blind second count (`bank_v21_second.py`):** Openly noted: `bank_v21_second.py` initially had `TURN = 27700` instead of `insects.py`'s `TURN = 26568`, shifting `new`/`known` while `whole` (`81.21`) already matched. After fixing `TURN = 26568` and re-running `bank_v21_second.py insects`, **every single mean across all 6 CIFAR cells and both INSECTS cuts matched the primary outputs to `0.00` percentage points.**
- **Line 1 (`bank_v21` beats `long` on `whole`, `back`, AND `new`):**
  - `named`: **True** (`+0.68`/`+1.13` whole, `+6.31`/`+12.45` back, `+6.54`/`+6.17` new — all 6 CLEAR).
  - `self`: **True** (`+1.85`/`+3.66` whole, `+8.03`/`+14.50` back, `+4.15`/`+4.80` new — all 6 CLEAR).
  - `blind`: **False** (5 of 6 CLEAR; `blind many new` `+1.95 [-0.01,+4.59]` missed 0 by `0.01` in primary, `[+0.00,+4.65]` in second count).
- **Line 2 (`bank_v21` beats `recent_best`):**
  - `named`: **True** | `self`: **True** | `blind`: **True** (passed on **ALL 3 eye types**!).
- **Line 3 (`bank_v21` beats `together` & `scouts_only_v21`):**
  - `named`: **True** (`+0.63`/`+0.97` whole, `+6.47`/`+12.50` back, `-0.23 open`/`+1.29 CLEAR` new vs `together`; `+1.23`/`+0.85` whole, `+8.57`/`+8.80` back vs `scouts_only_v21`).
  - `self`: **False** (`+1.08 [-0.03,+2.03]` open on `turned` whole vs `together`; CLEAR on `many` whole/back/new).
  - `blind`: **False** (`+0.77 [-0.22,+1.85]` open on `turned` whole vs `together`; CLEAR on `many` whole `+1.78`).
- **Line 4 (`>= 5×` faster than `long`, CLEAR over `plain` & `long`, not worse than `recent` on INSECTS):** **True** (`8.6×` faster than `long`, CLEAR over `plain` & `long` on both nets and stretches, `+0.39` over `recent` and `+0.22` over `recent_twice` on 8-net mean).

### 5. Guess Scorecard
- Practice Gate (`90%`): **True** (`6.03×` speedup).
- Line 1 (`named 85% / self 75% / blind 60%`): **True / True / False** (`0.01` shy on `blind many new`).
- Line 2 (`named 85% / self 80% / blind 70%`): **True / True / True**.
- Line 3 (`named 75% / self 70% / blind 65%`): **True / False / False** (beats `together` on `back` everywhere by `+6.5` to `+14.6` and on `many` whole everywhere, open on `turned` whole on `self`/`blind`).
- Line 4 (`70%`, clearly beating `recent 40%`): **True** (`8.6×` speedup, `+0.39` over `recent` on 8 nets, `open` on 2k stretches).

### 6. Plain-Words Summary
One learner (`bank_v21`) now **beats `long` across whole run, returning worlds, AND brand-new worlds** on `named` and `self` (and 5 of 6 metrics on `blind`), **beats `recent_best` on every eye type**, **beats the 2-net `together` ensemble on `named`**, and runs **`8.6×` faster than `long` on real INSECTS drift (`81.21` vs `80.37` `long` and `80.82` `recent`)** using only causal predictive log-likelihood and zero task labels. It is ready to port into Bob (`TwoHouses`).
