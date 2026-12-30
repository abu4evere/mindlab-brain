# Bayesian Soft-Switching Context Bank and Fast Scout (v18, 30 Dec 2026)

**Status: done and counted twice (30 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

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

---

## Results (30 Dec 2026, after runs finished and were counted twice)

### 1. Practice (CIFAR eyes `900`, dice `920–923`; INSECTS `abrupt_balanced` seed `1190`)
- **Rule A winner (CIFAR):** `p2` (`eps=0.02, delta=0.15`) won (`52.1439` vs `51.9378` for `p1`).
- **CIFAR Practice Gate:**
  - `bank_p2`: **PASS** (`named many back`: `75.22` vs `long 63.55` = `+11.67`, `safe_all=True`).
  - `lora_p2`: **PASS** (`named many back`: `75.88` vs `long 63.55` = `+12.33`, `safe_all=True`).
  - `heads_p1`: **FAIL** (`blind many`: `43.00` vs `long 44.14` = `-1.14 < -1.0`, `safe_all=False` — dropped before counted race).
- **INSECTS Practice (`abrupt_balanced`, seed `1190`):**
  - `long`: `77.33` (`154.8 s`, `18` prom), `recent`: `78.12` (`12.5 s`).
  - `bank_w400`: **`78.36`** (`22.6 s`, `13` prom) > `bank_w100`: `78.14` (`23.0 s`) -> `SCOUT_WIN=400` selected.
  - `lora_w400`: `78.03` (`24.4 s`, `15` prom) > `lora_w100`: `77.97` (`24.9 s`).

### 2. CIFAR Counted Race (eyes `0–7`, brand-new dice `600–607`, `eps=0.02, delta=0.15`)

| Eyes | World | Metric | `long` | `swapfair` | `swapfair_long` | `recent_best` | `recent_plain` | `bank` | `lora` |
|---|---|---|---|---|---|---|---|---|---|
| `named` | `turned` | whole | 75.75 | 75.97 | 75.79 | 74.49 | 74.30 | **76.24** | 75.89 |
| `named` | `turned` | back (10–100) | 70.26 | 70.18 | 70.37 | 65.73 | 59.68 | **76.70** | 76.66 |
| `named` | `turned` | back (10–30) | 55.83 | 56.51 | 56.16 | 52.66 | 44.04 | **76.62** | **76.62** |
| `named` | `turned` | new (10–100) | 56.89 | 53.37 | 57.03 | **64.15** | 57.02 | 56.15 | 49.08 |
| `named` | `turned` | sec / signs | 65.6 / 9.1 | 59.2 / 10.2 | 65.7 / 9.1 | 26.0 / 0 | 18.6 / 0 | 37.6 / 1.0 | 29.3 / 1.4 |
| `named` | `many` | whole | 75.01 | 74.87 | 74.84 | 74.04 | 73.65 | **75.57** | 74.96 |
| `named` | `many` | back (10–100) | 64.69 | 62.90 | 64.07 | 59.50 | 53.71 | 75.28 | **75.87** |
| `named` | `many` | back (10–30) | 42.85 | 42.05 | 42.83 | 39.28 | 34.88 | 74.13 | **74.86** |
| `named` | `many` | new (10–100) | 55.18 | 51.32 | 55.18 | **60.64** | 53.19 | 53.93 | 46.93 |
| `named` | `many` | sec / signs | 156.4 / 9.9 | 148.9 / 10.9 | 156.6 / 9.8 | 38.4 / 0 | 31.4 / 0 | 76.9 / 3.5 | 64.9 / 4.2 |
| `self` | `turned` | whole | 55.58 | 56.72 | 56.07 | 53.74 | 53.69 | **57.02** | 54.85 |
| `self` | `turned` | back (10–100) | 49.55 | 51.31 | 50.54 | 40.10 | 37.56 | **57.53** | 55.44 |
| `self` | `turned` | back (10–30) | 41.07 | 41.15 | 41.18 | 34.87 | 34.75 | **57.47** | 55.07 |
| `self` | `turned` | new (10–100) | 33.22 | 33.34 | 33.22 | **35.85** | 33.94 | 32.39 | 33.04 |
| `self` | `turned` | sec / signs | 75.7 / 12.9 | 65.6 / 13.4 | 75.7 / 12.8 | 30.0 / 0 | 21.0 / 0 | 45.0 / 2.5 | 32.5 / 1.6 |
| `self` | `many` | whole | 52.90 | 54.08 | 53.49 | 51.83 | 51.54 | **55.40** | 54.29 |
| `self` | `many` | back (10–100) | 42.88 | 43.33 | 44.10 | 32.72 | 30.54 | **56.40** | 54.92 |
| `self` | `many` | back (10–30) | 33.54 | 32.05 | 33.34 | 27.92 | 27.50 | **55.85** | 54.64 |
| `self` | `many` | new (10–100) | 32.03 | 31.60 | 31.89 | 32.32 | 30.25 | 32.24 | **32.82** |
| `self` | `many` | sec / signs | 169.2 / 13.9 | 158.4 / 14.4 | 167.1 / 12.6 | 41.8 / 0 | 35.0 / 0 | 92.6 / 7.4 | 69.2 / 5.2 |
| `blind` | `turned` | whole | 46.40 | 48.06 | 46.62 | 45.45 | 45.76 | **48.33** | 46.83 |
| `blind` | `turned` | back (10–100) | 42.16 | 43.59 | 42.59 | 33.72 | 33.05 | **48.56** | 46.96 |
| `blind` | `turned` | back (10–30) | 36.42 | 35.96 | 36.55 | 31.00 | 30.96 | **48.32** | 46.99 |
| `blind` | `turned` | new (10–100) | 28.72 | 28.91 | 28.72 | 28.51 | 28.61 | 27.04 | **29.17** |
| `blind` | `turned` | sec / signs | 76.9 / 15.2 | 65.6 / 20.2 | 77.7 / 15.5 | 31.8 / 0 | 21.1 / 0 | 46.2 / 3.1 | 32.3 / 1.8 |
| `blind` | `many` | whole | 43.63 | 45.48 | 44.57 | 43.53 | 43.43 | **47.26** | 45.82 |
| `blind` | `many` | back (10–100) | 36.18 | 36.95 | 37.01 | 27.95 | 26.98 | **48.25** | 46.33 |
| `blind` | `many` | back (10–30) | 29.81 | 28.21 | 29.61 | 25.18 | 25.00 | **48.19** | 46.02 |
| `blind` | `many` | new (10–100) | 27.58 | 27.97 | 27.86 | 27.39 | 26.30 | 27.60 | **28.92** |
| `blind` | `many` | sec / signs | 171.1 / 16.6 | 157.8 / 20.4 | 169.3 / 15.1 | 43.9 / 0 | 35.0 / 0 | 92.1 / 6.9 | 69.3 / 5.8 |

Key 99% bootstrap intervals (`bank - long` / `bank - swapfair` / `bank - recent_best`):
- `named turned`: `bank - long` whole `+0.49 [+0.06,+0.97]` CLEAR, back `+6.44 [+5.64,+7.20]` CLEAR, new `-0.74 [-2.89,+1.80]` open; `bank - recent_best` new `-8.00 [-9.89,-6.19]` WORSE.
- `named many`: `bank - long` whole `+0.56 [+0.15,+0.99]` CLEAR, back `+10.59 [+8.30,+12.95]` CLEAR, new `-1.25 [-2.04,-0.43]` WORSE; `bank - recent_best` new `-6.71 [-8.42,-5.29]` WORSE.
- `self turned`: `bank - long` whole `+1.44 [+0.35,+2.78]` CLEAR, back `+7.97 [+6.94,+8.95]` CLEAR, new `-0.83 [-3.89,+0.96]` open.
- `self many`: `bank - long` whole `+2.50 [+1.49,+3.43]` CLEAR, back `+13.52 [+11.19,+16.18]` CLEAR, new `+0.21 [-1.93,+1.89]` open.
- `blind turned`: `bank - long` whole `+1.93 [+0.67,+3.01]` CLEAR, back `+6.40 [+4.59,+8.42]` CLEAR, new `-1.69 [-2.81,-0.60]` WORSE.
- `blind many`: `bank - long` whole `+3.64 [+2.41,+4.44]` CLEAR, back `+12.07 [+11.27,+12.92]` CLEAR, new `+0.02 [-2.60,+2.28]` open.

### 3. INSECTS Look (`incremental_reoccurring_balanced`, 8 nets `1400–1407`, `scout_win=400`)

| Metric | `long` | `plain` | `recent` (1k) | `bank` | `lora` |
|---|---|---|---|---|---|
| whole | 80.37 | 78.19 | **80.82** | 80.67 | 80.43 |
| new | 77.15 | 75.98 | 78.33 | **78.36** | 78.06 |
| known | 81.85 | 79.21 | **81.96** | 81.73 | 81.52 |
| sec / life | 933.6 | 36.2 | 36.3 | **95.6 (9.8×)** | **102.6 (9.1×)** |
| promotions | 23.8 | 0.0 | 0.0 | 32.9 | 32.4 |

- `bank - long`: `whole +0.30` (`nets[+0.25,+0.37]`, `str[-0.20,+0.85]` open), **`new +1.21` (`nets[+1.06,+1.40]`, `str[+0.34,+2.09]` CLEAR)**, `known -0.12` (open).
- `bank - plain`: **CLEAR** across whole (`+2.48`), new (`+2.38`), and known (`+2.52`).
- `bank - recent`: `whole -0.15` (`nets[-0.20,-0.10]`, `str[-0.47,+0.29]` open), `new +0.03` (open), `known -0.23` (`nets[-0.33,-0.14]`, `str[-0.66,+0.62]` open).
- `without rows >= 20`: `whole`: `long=77.88`, `plain=75.50`, `recent=78.29`, `bank=78.10`, `lora=77.82`; `bank - long` `new +1.20` CLEAR.

### 4. Exact Lines & Blind Second Count
- **Blind second count (`context_v18_second.py`):** Every single mean across all 6 CIFAR cells (`v18_cifar_second_out.txt`) and both INSECTS cuts (`v18_insects_second_out.txt`) matched the primary outputs to `0.00` percentage points.
- **Line 1 (`bank` beats `long` on whole, back, AND new):** **False** on `named`, `self`, `blind` (and **False** for `lora`). Why: `bank` clearly beat `long` on **whole** in all 6 cells (`+0.49` to `+3.64`) and crushed `long` on **back** (`+6.40` to `+13.52`, and `+20.8` to `+31.3` in the first 10–30 steps), **but** trailed `long` slightly on **new** (`-1.25` `named many`, `-1.69` `blind turned`) while waiting for the 200-moment promotion gate.
- **Line 2 (`bank` beats `swapfair`, `swapfair_long`, `recent_best`):** **False** on `named`, `self`, `blind` (and **False** for `lora`). Why: `bank` clearly beat `swapfair` and `swapfair_long` on `back` (`+4.96` to `+13.07`) and on `whole` in `many` (`+0.71` to `+2.70`), and crushed `recent_best` on `whole` (`+1.54` to `+3.74`) and `back` (`+10.97` to `+23.68`), **but** lost to `recent_best` on `new` (`-8.00` / `-6.71` `named`, `-3.46` `self turned`).
- **Line 3 (`lora` within 1.0 of `bank`):** **False** (`named` passed: `-0.35` / `-0.61` whole, `-0.04` / `+0.59` back; **failed** on `self` and `blind` where freezing the trunk after 2 contexts cost `-1.11` to `-2.17` points).
- **Line 4 (`>= 5×` faster than `long`, beats `plain`/`long`, not worse than `recent` on INSECTS):** **False** for both `bank` (`9.8×` faster) and `lora` (`9.1×` faster). `bank` clearly beat `plain` (`+2.48`) and clearly beat `long` on `new` (`+1.21`), **but** `bank - long` on `whole` (`+0.30`) was open on 2,000-moment stretches and `bank - recent` (`-0.15`) was slightly negative over 8 nets.

### 5. Guess Scorecard
- Passing CIFAR practice gate (`bank` 85%, `lora` 70%, `heads` 35%): `bank` PASS, `lora` PASS, `heads` FAIL -> accurate.
- Lines 1–4 strict all-conjunction gates (`40–80%` guessed): all 4 returned **False** -> our guesses were over-optimistic on `new` (because `bank` only predicted with `bank[:K]` during the first 200 moments of a new world instead of letting `scout` predict once `scout` is clearly winning, and because `lora` froze the trunk on `self`/`blind`).

### 6. Plain-Words Summary
`bank` solved the **returning-world** problem: when an old world comes back, `bank` jumps to `74–77%` in the very first 10–30 steps (`+21` to `+31` points over `long`, and `+6.4` to `+13.5` over `10–100` steps), beats `long` on **whole run** in every single CIFAR eye/world cell, and runs **9.8× faster** than `long` on real INSECTS drift (`95.6 s` vs `933.6 s`) while beating `long` by `+1.21` on new insect seasons. Two clear fixes remain for `v19`: (1) let the mixture predict over `bank + scout` (or hand prediction to `scout` via Bayesian `pi[K]`) so **brand-new worlds** adapt as fast as `recent_best` instead of lagging during the 200-moment promotion gate; (2) check whether `bank` already works when **only inputs drift** (`looks` in `v4`–`v6`), and prepare the label-free transition-likelihood version for Bob.
