# Shared-Trunk Reversible Context Codes in Living Bob (`v27`, 31 Dec 2026)

**Status: pre-registered, not yet run (31 Dec 2026).**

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
