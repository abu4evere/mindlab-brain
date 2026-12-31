# Clean Salience-Gated Coherent Context Bank in Bob (v25, 31 Dec 2026)

**Status: done and counted twice (31 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

## Why
`v24` (`memory_outside_v24.md`) stopped honestly at its local `Line A` gate (`V24_LINE_A_PASS: False`: `K` jumped `2.0 -> 3.5` and `whole` `+26.36 -> +32.12`, but survival rose only `+4.3 pts` vs the `+8.0` bar). Our follow-up local check on practice seeds `800–801` (`evalB | hidden_four`) uncovered two exact bugs inside `v23`/`v24`:
1. **Stripped `lp.bonus`:** Passing `[0, 0, 0]` to `ag.scores()` stripped `FastAgent`'s native learning-progress curiosity, halving Phase-0 exploration (`46 -> 73` bites) and collapsing Phase-0 survival (`16.7% -> 40.0%`). Restoring `lp.bonus` lifted `v24_base` survival from `14.3%` to `31.5%` (`wh +40.60`).
2. **Asymmetric `ll[k] > -2.5` filter:** From a neutral prediction, good meals (`-0.345`) incur `ll = -5.0` (blocked!) while bad poison bites (`+0.205`) incur `ll = -2.1` (allowed!). Dropping it (keeping ONLY the principled posterior gate `pi_route_after[k] >= 0.50`) lifted `v24_base` survival from `14.3%` to `23.9%`.
3. **Both fixes together (`fix_both`):** `wh +38.39 | b20 +35.83 | n20 -5.00 | surv 34.1%` (`+14.5 pts` above `bank_v22`, `+24.1 pts` above `v23_gated`).

`v25` combines all four verified components cleanly and races them against the critical `v25_gating_clean` ablation (which fixes `lp.bonus` + drops `ll > -2.5` WITHOUT Window-Coherent Discovery or Surprise Scout) on **32 brand-new unused seeds (`940–971`)**.

## Exact Mechanisms (`CleanCoherentLearner`, `portable/studies/outside/bob_coherent_v25.py`)
1. **Domain-agnostic outcome-salience gating:** `salient_event = (||dneeds_true - mu_dn|| >= 0.08)` with slow EMA `mu_dn` (`0.99 / 0.01`); zero `w.ate` access.
2. **Clean posterior zero-contamination gate:** Route `pi_route` FIRST on `salient_event`, THEN call `ag.learn()` on bank expert `k` iff `(not salient_event) or (pi_route_after[k] >= 0.50) or (K == 1 and steady_scout is None)` — NO asymmetric `ll[k] > -2.5` filter!
3. **Restored native `lp.bonus` curiosity:** Return `scout_acts[0]` directly when `K == 1` (bank owns control), and pass `bonus[a] = b.lp.bonus(ag.region, a)` inside `ag.scores()` whenever `ag.learning and ag.region is not None`.
4. **Window-Coherent Promotion + Jensen Handover + Surprise Scout:** Full `(WIN_INFO=15, K)` window reference `max(mean_t(ll_bank_mix), max_k(mean_t(ll_k)))`, handover when `pi_bank_total < 0.40` or `(J_W >= 0.35 and mean_t(ll_steady) > cov_bank)`, and `relive="surprise"` for scouts (`steady_scout` & `fast_scout`).

## 6 Paired Arms (no probing, `evalB` autonomous Bob)
1. **`bank_v22`:** Unchanged `v22` baseline.
2. **`v23_gated`:** Unchanged `v23` `gated_no_probe` (old `lp=0`, `ll > -2.5`, pointwise `mean_t(max_k)`, `relive="even"`).
3. **`v25_gating_clean`:** Fixes `lp.bonus` + drops `ll > -2.5` ONLY (keeps `v23` pointwise `mean_t(max_k)` and `relive="even"` scout).
4. **`v25_coherent_only`:** `v25_gating_clean` + Window-Coherent Promotion + Jensen handover (`relive="even"` scout).
5. **`v25_full`:** `v25_gating_clean` + Window-Coherent Promotion + Jensen handover + `relive="surprise"` scout.
6. **`oracle`:** Privileged upper bound (true `phase_char`, one clean `FastAgent` per unique rule).

## Worlds & Pre-Registered Lines (`32 fresh unused seeds 940–971`)
Worlds: `hidden_two`, `hidden_four`, `distractor_four`, `visual_two` (`evalB` autonomous living).
- **Line A (Local 2-seed gate `800–801`, `evalB | hidden_four`):** `v25_full` achieves `survival_pct >= 28.0%`, `whole >= 35.0`, and `back_20 >= 30.0`.
- **Line 1 (Total 4-World Victory):** On BOTH `hidden_four` and `distractor_four`, `v25_full` clearly beats BOTH `bank_v22` and `v23_gated` on `survival_pct` AND `whole` (99% paired CI > 0), AND clearly beats `bank_v22` on `back_20` by `>= +20.0`.
- **Line 2 (Coherence + Surprise Scout Add Value Beyond Clean `v23` Fixes):** On `hidden_four` or `distractor_four`, `v25_full` clearly beats `v25_gating_clean` on `whole`, `back_20`, or `survival_pct` (if `v25_gating_clean` matches `v25_full`, report loudly that `lp.bonus` + clean posterior gate did the whole job!).
- **Line 3 (Preserves & Improves 2-World & Visual Wins):** On `hidden_two` and `visual_two`, `v25_full` closes `>= 75%` of the `v22 -> Oracle` `hidden_two` `back_20` gap, clearly beats `bank_v22` on `whole`, `back_20`, and `survival_pct`, and is not clearly worse than `v23_gated` on `whole` or `back_20`.

## Guesses (written 31 Dec 2026, before any `v25` life ran)
- Line A (`800–801` local): **90%**.
- Line 1 (total 4-world victory on 32 seeds `940–971`): **80%**.
- Line 2 (`v25_full` clearly beats `v25_gating_clean` in 4-world): **55%**.
- Line 3 (preserves/improves 2-world & visual wins, `>= 75%` gap closed): **85%**.

## What it cannot say
Still small models (`128` hidden units), still full `FastAgent` clones (`K_MAX = 7`, no shared trunk yet), still synthetic gridworlds and a single hunger need. Next step after `v25`: Option B (one shared Bob + tiny reversible context codes) to kill full-brain cloning.

---

## Results (31 Dec 2026, Azure `mindlab-azure`, 32 fresh seeds `940–971`)

### Line A Local Gate (`800–801`, `evalB | hidden_four`)
- `bank_v22`: `wh +28.46 | b20 -2.50 | n20 +3.33 | surv 19.6% | K=3.5`
- `v23_gated`: `wh +26.36 | b20 +25.00 | n20 -16.66 | surv 10.0% | K=2.0`
- `v25_gating_clean`: `wh +36.26 | b20 +35.00 | n20 -10.00 | surv 21.1% | K=2.0`
- `v25_full`: `wh +38.39 | b20 +35.84 | n20 -5.00 | surv 34.1% | K=2.5` (**`V25_LINE_A_PASS: True`**)
- `oracle`: `wh +51.82 | b20 +53.33 | n20 +3.33 | surv 52.4% | K=4.0`

### Counted Race (`32 fresh seeds 940–971`, `evalB`, `v25_race_out.txt` & `v25_second_out.txt`)

| World | Arm | `whole` | `back_20` | `new_20` | `survival` | `K` |
|---|---|---|---|---|---|---|
| `hidden_two` | `bank_v22` | `38.39` | `-19.38` | `-42.19` | `25.5%` | `4.2` |
| `hidden_two` | `v23_gated` | `60.95` | `51.07` | `-26.42` | `50.7%` | `2.1` |
| `hidden_two` | **`v25_gating_clean`** | **`65.63`** | **`58.28`** | `-26.88` | **`61.0%`** | `2.0` |
| `hidden_two` | `v25_coherent_only` / `v25_full` | `64.33` | `46.48` | `-26.25` | `58.9%` | `2.0` |
| `hidden_two` | `oracle` | `71.10` | `72.81` | `1.41` | `67.9%` | `2.0` |
| `hidden_four` | `bank_v22` | `27.38` | `-3.23` | `-6.98` | `23.5%` | `4.2` |
| `hidden_four` | `v23_gated` | `30.32` | **`26.95`** | `-2.67` | `15.3%` | `2.1` |
| `hidden_four` | `v25_gating_clean` | `32.12` | `22.50` | `-11.67` | `27.6%` | `2.0` |
| `hidden_four` | **`v25_coherent_only` / `v25_full`** | **`35.16`** | `25.36` | `-11.98` | **`31.4%`** | **`3.2`** |
| `hidden_four` | `oracle` | `50.84` | `51.67` | `8.96` | `53.7%` | `4.0` |
| `distractor_four` | `bank_v22` | `22.26` | `-3.96` | `-5.42` | `19.8%` | `4.5` |
| `distractor_four` | `v23_gated` | `22.16` | **`19.52`** | `-5.10` | `10.0%` | `2.0` |
| `distractor_four` | `v25_gating_clean` | `24.28` | `16.81` | `-9.25` | `20.2%` | `2.1` |
| `distractor_four` | **`v25_coherent_only` / `v25_full`** | **`25.87`** | `18.89` | `-6.75` | **`20.4%`** | **`2.9`** |
| `distractor_four` | `oracle` | `43.87` | `47.33` | `9.48` | `47.5%` | `4.0` |
| `visual_two` | `bank_v22` | `42.75` | `-0.62` | `-4.69` | `34.9%` | `5.2` |
| `visual_two` | `v23_gated` | `56.15` | `44.30` | `-18.44` | `39.1%` | `2.1` |
| `visual_two` | **`v25_gating_clean`** | **`58.57`** | **`46.17`** | `-24.06` | **`50.7%`** | `2.0` |
| `visual_two` | `v25_coherent_only` / `v25_full` | `57.59` | `41.02` | `-25.94` | `46.8%` | `2.0` |
| `visual_two` | `oracle` | `69.42` | `69.84` | `7.81` | `67.8%` | `2.0` |

Key 99% paired bootstrap CIs (`v25_full - rival`):
- `hidden_two`: vs `bank_v22` `wh +25.94 [+21.68,+29.98] CLEAR | sv +33.4 [+26.3,+39.8] CLEAR | b20 +65.86 [+57.19,+74.38] CLEAR`; vs `v23_gated` `wh +3.38 open | sv +8.2 open | b20 -4.59 open`; vs `v25_gating_clean` `b20 -11.80 [-17.11,-6.64] WORSE` (`v25_gating_clean` closed **`84.2%`** of `v22->Oracle` `b20` gap; `v25_full` closed **`71.4%`**).
- `hidden_four`: vs `bank_v22` `wh +7.78 [+4.84,+10.64] CLEAR | sv +7.8 [+2.6,+13.2] CLEAR | b20 +28.59 [+20.88,+36.14] CLEAR`; vs `v23_gated` `wh +4.84 [+1.68,+7.78] CLEAR | sv +16.1 [+10.5,+22.2] CLEAR | b20 -1.58 open`; vs `v25_gating_clean` `wh +3.04 [+0.70,+5.20] CLEAR | sv +3.8 [-0.2,+7.8] open | b20 +2.87 open`.
- `distractor_four`: vs `bank_v22` `wh +3.60 open | sv +0.7 open | b20 +22.85 [+15.30,+30.23] CLEAR`; vs `v23_gated` `wh +3.70 open | sv +10.4 [+6.1,+14.9] CLEAR | b20 -0.63 open`.
- `visual_two`: vs `bank_v22` `wh +14.84 CLEAR | sv +11.9 CLEAR | b20 +41.64 CLEAR`; vs `v25_gating_clean` `b20 -5.16 [-10.23,-0.70] WORSE`.
- Note: `v25_full` and `v25_coherent_only` produced identical scores (`+0.00` everywhere), showing that `relive="surprise"` vs `"even"` on the scout made zero difference once `steady_scout` ran on `Config(replay_size=500, replay_old_share=0.0)` — **100% of `v25_full`'s 4-world gain over `v25_gating_clean` came from Window-Coherent Promotion + Jensen handover**.

### Pre-Registered Line Verdicts & Blind Second Count
- **Blind Second Count (`bob_coherent_v25_second.py` -> `v25_second_out.txt`):** `0.00` exact match against `v25_race_out.txt` across all 4 worlds and all 6 arms.
- **Line 1 (Total 4-World Victory):** **False** (passed cleanly on `hidden_four`: `v25_full` `CLEAR` over BOTH `bank_v22` and `v23_gated` on `survival_pct` `+7.8 / +16.1` and `whole` `+7.78 / +4.84`, and `b20 +28.59 CLEAR` over `bank_v22`; missed on `distractor_four` where `v25_full` vs `bank_v22` `whole +3.60 [-0.37,+7.12]` and `sv +0.7 [-4.0,+5.6]` stayed `open`).
- **Line 2 (Coherence + Surprise Scout > Clean `v23` Fixes):** **True** (`v25_full` clearly beat `v25_gating_clean` on `hidden_four whole` by `+3.04 [+0.70,+5.20] CLEAR` and discovered `K=3.2` / `2.9` experts vs `2.0` / `2.1`).
- **Line 3 (Preserves & Improves 2-World & Visual Wins):** **False** (`v25_full` closed **`71.4%`** of Oracle `hidden_two` `back_20` vs the `>= 75%` bar, whereas `v25_gating_clean` hit **`84.2%`** and `61.0%` survival!).

### Guess Scorecard
- Line A (`90%`): **True**.
- Line 1 (`80%`): **False** (passed `hidden_four` completely; `distractor_four` `whole`/`surv` vs `bank_v22` stayed `open`).
- Line 2 (`55%`): **True** (`+3.04 CLEAR` on `hidden_four whole`, `K=3.2` vs `2.0`).
- Line 3 (`85%`): **False** (`71.4%` vs `75%` for `v25_full`, because Jensen handover cost `-11.80` on `hidden_two b20` vs `v25_gating_clean`'s `84.2%`!).

### Plain-Words Summary
`v25` cured the 4-world survival collapse and gave us two clean, complementary discoveries across 32 fresh seeds (`940–971`):
1. **`v25_gating_clean`** (salience gating + clean posterior gate + restored `lp.bonus`) hit **`65.63 wh / +58.28 b20 / 61.0% surv`** in `hidden_two` (**`84.2%` of Oracle `b20`**!) and **`58.57 wh / +46.17 b20 / 50.7% surv`** in `visual_two`, while already restoring 4-world survival (`27.6%` / `20.2%`, `+12.3 / +10.2 pts` over `v23_gated`).
2. **Adding Window-Coherent Promotion + Jensen Handover (`v25_full`)** unlocked 4-world rule discovery (`K=3.2` vs `2.0`), lifting `hidden_four` to **`35.16 whole` (`+3.04 CLEAR` over `v25_gating_clean`, `+7.78 CLEAR` over `bank_v22`) and `31.4%` survival (`+16.1 CLEAR` over `v23_gated`)** — at the cost of a `-11.80` `b20` drop in 2-world `hidden_two` due to occasional false Jensen handovers.
