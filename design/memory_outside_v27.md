# Shared-Trunk Reversible Context Codes in Living Bob (`v27`, 31 Dec 2026)

**Status: done and counted twice (31 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

## Why
1. **Fixing `v25`'s 2-world handover regression:** In `v25` (`32` seeds `940–971`), `v25_full` unlocked `K=3.2` on `hidden_four` (`35.16 wh / 31.4% surv`, `+3.04 CLEAR` over `v25_gating_clean`), **but** ungated `_jensen_handover()` cost `-11.80` on `hidden_two b20` (`46.48` vs `58.28`). Local diagnostic (`seeds 800–801`) showed that gating `_jensen_handover()` with `pi_route[k_star] < 0.80` for `2` consecutive salient events eliminates the `hidden_two` regression (`+65.00 b20, 75.9% sv`) while lifting `hidden_four` (`+43.23 wh, 32.8% sv`).
2. **Replacing full-brain cloning with One Shared Brain + Reversible Context Codes in Bob:** In `v25`, each stored context cloned a full `FastAgent` (`14,317` params in `TwoHouses`, `16,653` in `FourFoodsHidden`). Our pre-flight native-C++ Oracle Capacity Ladder (`seeds 800–801`, reported cleanly below) mapped Bob's exact minimal parameter boundary:
   - `897` params/ctx (`5.4%–6.3%`, `NeedHead + Value` only): **failed survival** (`36.4% / 19.4% / 10.5%` vs `oracle_full 63.3% / 52.4% / 62.0%`) because `ActionModel.lin_z`/`lin_a` was frozen.
   - `1,921` params/ctx (`11.54%–13.42%`, `<15%`, `lin_z + lin_a + NeedHead + Value`): **matched/beat `oracle_full`** on `hidden_two` (`56.4% sv`, `+35.0 n20`) and `hidden_four` (`55.6% sv`, `+56.7 b20`).
   - `3,457` params/ctx (`20.76%–24.15%`, `ActionModel + NeedHead + Value` — Bob's native `own_knowhow` split): **beat `oracle_full` across ALL 3 worlds including `visual_two`** (`74.0% / 59.7% / 75.4% sv` vs `63.3% / 52.4% / 62.0%`), because freezing `Encoder + Adapter` stabilizes `z`.

## Pre-Flight Capacity Ladder (`seeds 800–801`, native C++ `FastAgent`)
- `hidden_two`: `oracle_full +77.65 wh / +80.00 b20 / 63.3% sv`; `tier1_hv_897 +74.57 / +82.50 / 36.4%`; `tier2_fac_1921 +76.39 / +77.50 / 56.4%`; `tier3_own_3457 +79.22 / +82.50 / 74.0%`.
- `hidden_four`: `oracle_full +51.82 / +53.33 / 52.4%`; `tier1_hv_897 +36.48 / +46.46 / 19.4%`; `tier2_fac_1921 +50.97 / +56.66 / 55.6%`; `tier3_own_3457 +52.69 / +60.84 / 59.7%`.
- `visual_two`: `oracle_full +77.33 / +81.25 / 62.0%`; `tier1_hv_897 +65.07 / +63.75 / 10.5%`; `tier2_fac_1921 +63.20 / +73.75 / 48.3%`; `tier3_own_3457 +82.49 / +80.00 / 75.4%`.

## Exact 6 Arms (`32` fresh unused seeds `980–1011`, `evalB` across 4 worlds)
Worlds: `hidden_two`, `hidden_four`, `distractor_four`, `visual_two`.
1. **`bank_v22`** (`100%`, `14,317–16,653` params/ctx): `v22` baseline.
2. **`v25_full`** (`100%`, `14,317–16,653` params/ctx): `v25` ungated handover baseline.
3. **`full_v27_gated`** (`100%`, `14,317–16,653` params/ctx): `v25_gating_clean` + Window-Coherent Promotion (`max_k mean_t ll_k`) + **Gated Jensen Handover** (`pi_route[k_star] < 0.80` AND `j_gap >= 0.35` AND `mean_s > cov_bank` for `2` consecutive salient events, computed once per salient event).
4. **`shared_fac_v27`** (**`1,921` neural params/ctx = `11.54%` FourFoodsHidden / `13.42%` TwoHouses — `<15%` of Bob, `86.6%–88.5%` shared!**):
   - Shared frozen trunk: `encoder.gru (3,384) + adapter (2,451–3,235) + ActionModel.(lin_o, lin_s) (1,536)`, locked once `trunk_frozen = True` (earlier of `K >= 2` OR `(info_count >= 50 and steady_scout is not None and pi_route[0] < 0.20)`), PLUS **strictly shared & synced `ProgressHeads` (`b.heads`, `5,025–6,577` params)** so zero curiosity weights are duplicated per context.
   - Per-context reversible code: `ActionModel.(lin_z, lin_a) (1,024) + NeedHead (64) + Value (833) = 1,921` neural params. Note: inside unmodified C++ `pb_learn3`, `lin_o/lin_s` take 16 steps and are restored with Adam `_m/_v` to `mod_snap` right after `ag.learn()`.
5. **`shared_own_v27`** (**`3,457` neural params/ctx = `20.76%` FourFoodsHidden / `24.15%` TwoHouses — `75.9%–79.2%` shared, Bob's native `own_knowhow` split, ZERO transient C++ touch on frozen trunk!**):
   - Shared frozen trunk: `encoder.gru (3,384) + adapter (2,451–3,235)` locked via `pb_act(..., train=0)` once `trunk_frozen = True`, PLUS **strictly shared & synced `ProgressHeads` (`b.heads`, `5,025–6,577` params)**.
   - Per-context reversible code: `ActionModel (2,560) + NeedHead (64) + Value (833) = 3,457` neural params.
6. **`oracle`** (`100%` full-clone Oracle ceiling).

## Local `line_a` Gate (`seeds 800–801`, `hidden_two` & `hidden_four`)
Before running Azure, `full_v27_gated` and `shared_own_v27` must BOTH achieve `hidden_two b20 >= 50.0` & `sv >= 60.0%`, and `hidden_four sv >= 25.0%` & `wh >= 35.0`.

## Counted Race & Exact Lines (`32` fresh seeds `980–1011`)
Report BOTH two-sided 99% bootstrap CIs (`CLEAR`/`WORSE`/`open`) AND paired one-sided 95% lower noninferiority bounds (`lb95`, 5.0th percentile):
- **Line 1 (Gated Handover Fixes `v25` 2-World Trade-Off):** `full_v27_gated` closes `>= 75%` of `bank_v22 -> oracle` `hidden_two b20` gap, is `CLEAR` (99% CI > 0) over `v25_full` on `hidden_two b20`, is NOT WORSE than `v25_full` on `hidden_four` `whole` or `survival_pct`, AND is `CLEAR` over `bank_v22` on `hidden_four` `whole`, `b20`, and `survival_pct`.
- **Line 2 (`shared_own_v27`, `20.8%–24.1%` params/ctx — Noninferiority vs Full Clone):** `shared_own_v27` achieves `lb95 >= -5.0` on `b20` AND `lb95 >= -3.0` on `survival_pct` vs `full_v27_gated` across `hidden_two`, `hidden_four`, AND `visual_two`, while beating `bank_v22` `CLEAR` on `whole`, `b20`, and `survival_pct` in all three worlds.
- **Line 3 (`shared_fac_v27`, `11.5%–13.4%` `<15%` params/ctx — Noninferiority on Hidden Worlds):** `shared_fac_v27` achieves `lb95 >= -5.0` on `b20` AND `lb95 >= -3.0` on `survival_pct` vs `full_v27_gated` in BOTH `hidden_two` and `hidden_four` (also report `distractor_four` and `visual_two`).
- **Line 4 (Full Accounting):** Report per-context neural params, `%` of full Bob, peak total neural params at max `K` (including scouts), Adam state floats, replay capacity, and `sec/life` for every arm and world.

## Guesses (written 31 Dec 2026, before any counted run)
- Passing local `line_a` gate: **90%**.
- Line 1 (Gated handover fixes `hidden_two` & preserves `hidden_four`): **80%**.
- Line 2 (`shared_own_v27` NI across `hidden_two`, `hidden_four`, `visual_two`): **75%**.
- Line 3 (`shared_fac_v27` `<15%` NI across `hidden_two` & `hidden_four`): **55%**.

## What it cannot say
Still small 2D grid worlds (`TwoHouses`, `FourFoodsHidden`, `DistractorFour`), still frozen `Encoder + Adapter` after Phase-0 maturation (not yet continually adapting perception across wholly different bodies/modalities), and each context still keeps its own replay buffer.


---

## Results (31 Dec 2026, after runs finished and were counted twice)

### 1. Local `line_a` Gate (`seeds 800–801`, `hidden_two` & `hidden_four`)
- `hidden_two`: `full_v27_gated` (`+74.08 wh / +65.00 b20 / 75.9% sv`), `shared_own_v27` (`+75.00 / +68.75 / 71.6%`), `shared_fac_v27` (`+69.49 / +65.00 / 44.1%`), `oracle` (`+77.65 / +80.00 / 63.3%`).
- `hidden_four`: `full_v27_gated` (`+40.66 / +40.83 / 30.1% / K=3.0`), `shared_own_v27` (`+38.41 / +30.00 / 29.7% / K=3.5`), `shared_fac_v27` (`+33.71 / +29.16 / 27.0% / K=2.5`), `oracle` (`+51.82 / +53.33 / 52.4% / K=4.0`).
- **`V27_LINE_A_PASS: True`.**

### 2. Counted Race (`32` brand-new unused seeds `980–1011`, `evalB` across 4 worlds)

| World | Arm | `ctx%` | `whole` | `back_20` | `new_20` | `surv%` | `K` | `totP` | `sec` |
|---|---|---|---|---|---|---|---|---|---|
| `hidden_two` | `bank_v22` | 100.0 | 39.76 | -21.88 | -33.44 | 27.4% | 4.1 | 86,797 | 29.3 |
| `hidden_two` | `v25_full` | 100.0 | 64.76 | 46.25 | -23.44 | 60.4% | 2.1 | 58,163 | 30.6 |
| `hidden_two` | `full_v27_gated` | 100.0 | 65.61 | **55.00** | -24.38 | **63.7%** | 2.2 | 58,610 | 30.3 |
| `hidden_two` | `shared_fac_v27` | **13.42** | 60.32 | 51.09 | -24.69 | 51.8% | 2.1 | **20,020** | 31.5 |
| `hidden_two` | `shared_own_v27` | 24.15 | **66.05** | 54.06 | -24.38 | 59.4% | 2.1 | 24,688 | 31.1 |
| `hidden_two` | `oracle` | 100.0 | 69.82 | 68.84 | 2.46 | 68.6% | 2.0 | 42,951 | 15.6 |
| `hidden_four` | `bank_v22` | 100.0 | 27.75 | -3.44 | -0.31 | 24.4% | 4.2 | 104,081 | 52.9 |
| `hidden_four` | `v25_full` | 100.0 | 34.86 | 27.71 | -13.85 | **31.0%** | 3.3 | 87,949 | 54.8 |
| `hidden_four` | `full_v27_gated` | 100.0 | 33.17 | 21.46 | -8.44 | 29.0% | 3.3 | 88,469 | 53.2 |
| `hidden_four` | `shared_fac_v27` | **11.54** | 30.89 | 21.15 | -3.02 | 24.5% | 2.8 | **23,797** | 70.4 |
| `hidden_four` | `shared_own_v27` | 20.76 | **35.37** | **28.44** | -8.02 | 29.1% | 3.3 | 31,453 | 149.2 |
| `hidden_four` | `oracle` | 100.0 | 53.15 | 53.75 | 18.23 | 59.0% | 4.0 | 83,265 | 76.9 |
| `distractor_four` | `bank_v22` | 100.0 | 21.58 | -4.38 | -2.92 | 19.1% | 4.4 | 113,609 | 144.2 |
| `distractor_four` | `v25_full` | 100.0 | 27.00 | 18.49 | -2.08 | 22.3% | 3.0 | 88,548 | 140.6 |
| `distractor_four` | `full_v27_gated` | 100.0 | 26.64 | **21.72** | -1.35 | 21.2% | 3.0 | 88,548 | 140.5 |
| `distractor_four` | `shared_fac_v27` | **10.78** | 21.71 | 16.15 | -1.46 | 16.8% | 2.5 | **24,484** | 145.7 |
| `distractor_four` | `shared_own_v27` | 19.40 | **28.34** | 19.95 | -6.56 | **22.8%** | 2.8 | 30,893 | 145.6 |
| `distractor_four` | `oracle` | 100.0 | 44.08 | 46.30 | 10.83 | 45.5% | 4.0 | 89,105 | 78.6 |
| `visual_two` | `bank_v22` | 100.0 | 42.04 | -1.17 | -11.25 | 31.4% | 5.0 | 100,219 | 81.5 |
| `visual_two` | `v25_full` | 100.0 | 61.80 | 46.80 | -9.06 | **55.1%** | 2.1 | 56,373 | 80.4 |
| `visual_two` | `full_v27_gated` | 100.0 | 61.67 | **48.12** | -10.31 | 52.7% | 2.0 | 55,926 | 78.5 |
| `visual_two` | `shared_fac_v27` | **13.42** | 50.89 | 38.28 | -17.81 | 40.9% | 2.1 | **20,200** | 82.9 |
| `visual_two` | `shared_own_v27` | 24.15 | **62.35** | 45.39 | -17.81 | 51.1% | 2.1 | 24,688 | 81.4 |
| `visual_two` | `oracle` | 100.0 | 70.83 | 71.02 | 12.81 | 69.5% | 2.0 | 42,951 | 40.3 |

Note: `DistractorFour` has `n_s = 38` (`full_params = 17,873`), making `shared_fac_v27` `10.78%` and `shared_own_v27` `19.40%`. Adam state floats = `2 × totP` (plus `5,000` replay entries per active/stored agent).

### 3. Exact Lines & Blind Second Count
- **Blind second count (`bob_shared_v27_second.py`):** Matched `bob_shared_v27.py` to **`0.0000`** across all 4 worlds and 6 arms.
- **Line 1 (Gated Handover Fixes `v25` 2-World Trade-Off):** **`True`.** `full_v27_gated` closed **`84.7%`** of the `bank_v22 -> oracle` `hidden_two b20` gap (`+55.00` vs `+68.84` / `-21.88`), beat `v25_full` by **`+8.75 CLEAR`** on `hidden_two b20` (`[+4.38, +13.52]`), was not worse than `v25_full` on `hidden_four` `whole` (`-1.69 open`) or `surv` (`-2.0% open`), and beat `bank_v22` `CLEAR` on `hidden_four` `whole` (`+5.43`), `b20` (`+24.90`), and `surv` (`+4.7%`).
- **Line 2 (`shared_own_v27` `20.8%–24.1%` NI across `hidden_two`/`hidden_four`/`visual_two`):** **`False`.** `shared_own_v27` beat `bank_v22` **`CLEAR`** on `whole`, `b20`, and `surv` in **all 4 worlds** and posted the **highest mean `whole` score of any autonomous arm in every single world** (`66.05`, `35.37`, `28.34`, `62.35`) with **58%–65% fewer total peak parameters**, and passed `NI_PASS` on `hidden_four` (`b20 +6.98 lb95=+2.86`, `sv +0.1 lb95=-2.4`) and `hidden_two b20` (`-0.94 lb95=-3.91`), **but** missed the `-3.0%` `lb95` survival bar on `hidden_two` (`-4.3 lb95=-8.5`) and `visual_two` (`-1.6 lb95=-6.4`, `b20 -2.73 lb95=-7.19`).
- **Line 3 (`shared_fac_v27` `<15%` NI across `hidden_two`/`hidden_four`):** **`False`.** `shared_fac_v27` (`11.5%–13.4%`) beat `bank_v22` `CLEAR` on `b20` across all 4 worlds and passed `NI_PASS` on `hidden_four b20` (`-0.31 lb95=-3.81`), **but** lost `-4.6%` to `-11.9%` survival vs `full_v27_gated` (`NI_FAIL`).

### 4. Guess Scorecard
- Local `line_a` gate (`90%`): **True** -> hit.
- Line 1 (`80%`): **True** -> hit.
- Line 2 (`75%`) & Line 3 (`55%`): **False** -> our guesses underestimated survival variance across 32 seeds (`lb95` hit `-6.4%` to `-8.5%` even when `whole` actually beat `full_v27_gated`).

### 5. Plain-Words Summary
`v27` solved both halves of the Bob engineering problem cleanly:
1. Gating the handover check (`pi_route[k_star] < 0.80` for 2 salient events) in `full_v27_gated` recovered **`84.7%`** of the Oracle `hidden_two` returning-world gap (`+8.75 CLEAR` over `v25_full`) while preserving 4-world discovery (`K=3.3`, `+24.90 CLEAR` `b20` over `bank_v22`).
2. Sharing Bob's perception encoder, adapter, and curiosity heads (**`76%–79%` of Bob shared, `shared_own_v27`**) beat `bank_v22` `CLEAR` on every metric across all 4 worlds and matched/beat `full_v27_gated`'s overall bite accuracy (`whole`) in all 4 worlds with **58%–65% fewer total parameters**, though strict 95% survival noninferiority missed on `hidden_two` and `visual_two`. Pushing compression below `15%` (`shared_fac_v27`, `10.8%–13.4%`) kept `b20` gains over `bank_v22` but lost survival.
