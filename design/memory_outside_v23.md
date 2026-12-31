# Salience-Gated Context Bank & Decision-Relevant Active Recall in Bob (v23, 30 Dec 2026)

**Status: done and counted twice (31 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

## Why
1. **`v22` exposed a 71.4% -> 7.5% Knowledge–Action Chasm:** In `hidden_two`, `bank_v22` recovered **71.4%** of Oracle's returning-world log-likelihood on identical streams (`evalA`), yet recovered only **7.5%** of Oracle's returning-world bite balance (`-20.16` vs `+71.09`) when Bob acted autonomously (`evalB`), and all three pre-registered Lines failed (`False`).
2. **Local 3-seed diagnostic (`hidden_two`, practice seeds `800–802`) found 3 exact causes:**
   - **93.4% of routing updates (`29,036 / 31,087`) and 83.2% of triggers (`144 / 173`) happened on EMPTY walking steps** (`dneeds = +0.005`, zero information about food rules), drowning real food outcomes (`2,051`).
   - **`steady_scout` hijacked 68% of returning `back_20` bites (`163/240`; 86% in `no_trigger_bank`)**, pulling `k_act` off the right bank expert on empty walking steps between bites (`k:2->6`).
   - **Premature Phase-0 clones:** `3` promotions happened in the first `477` steps of Phase 0 before the world ever flipped once (`K=6` half-baked experts in a 2-world game).
3. **Council Round 4 (`memory_outside_v23_council.md`):** DeepSeek and ChatGPT (`6.2 Sol High`) unanimously chose **Option A**: fix the empty-step dilution via **domain-agnostic outcome-salience gating**, and test **Decision-Relevant Active Recall (DRAR)** — probing only when resolving uncertainty between remembered experts actually changes Bob's best survival action — against generic exploration and ungated info-gain probing under irrelevant sensory distractors.

## Worlds (`portable/studies/outside/bob_drar_v23.py`; `portable/worlds/two_houses.py` untouched)
1. **`hidden_two`:** Exact `TwoHouses(look=0, size=7, each=2, life=600, hunger_rate=1/200, meal=0.35, bad=0.20)`, hidden schedule `HAHAHA`, randomized stay lengths `1,500–2,500` steps per seed (`~12,000` steps).
2. **`hidden_four`:** `FourFoodsHidden(look=0)` (`n_senses=48`, 8 rays × 6 channels `[wall0, wall1, F0, F1, F2, F3]`), 4 hidden rules `H:(0,1)`, `A:(2,3)`, `B:(0,2)`, `C:(1,3)`, hidden schedule `HABHCABCHA`, stay lengths `1,500–2,500` (`~20,000` steps).
3. **`distractor_four`:** `DistractorFourFoods(look=0)` (`n_senses=56`, 8 rays × 7 channels `[wall0, wall1, F0, F1, F2, F3, beacon]`). Same 4 foods and hidden rules `HABHCABCHA` as `hidden_four`, PLUS 2 harmless `beacon` tiles on the `7×7` grid. Stepping on a beacon has **ZERO effect on `hunger` (`needs`)**, relocates the beacon, and flashes the wall channels (`wall0` or `wall1` set to `1.0` on all 8 rays for 1 step) with polarity (`wall0` vs `wall1`) flipping independently every `300–500` steps — creating high **irrelevant sensory surprise (`dsenses`)** with zero survival relevance.
4. **`visual_two`:** Exact `TwoHouses` with matching wall cues (`look=0` for `H`, `look=1` for `A`), `HAHAHA`, stay lengths `1,500–2,500`.

## Core Mechanism (`SalienceGatedLearner` — shared identically by arms 2–6)
1. **Domain-Agnostic Outcome-Salience Gating (ZERO `w.ate` access):**
   - Maintain slow EMA `mu_dn` (`0.99 * mu_dn + 0.01 * dneeds_true`) of bodily change `dneeds_true`.
   - `salient_event = (||dneeds_true - mu_dn|| >= 0.08)` (empty walking steps give `dneeds = +0.005`, norm `≈ 0.000`; real food outcomes give `|dneeds - mu_dn| ≈ 0.20–0.35`).
   - `pi_route`, `occ`, `age_info`, `steady_ll_slow/fast`, `fast_scout` triggers, and promotion windows update **ONLY** on `salient_event`.
2. **Zero Pre-Switch Contamination:**
   - During `act()`, `ag.learning = True` is set only for `k_star` (when `pi_bank_total >= 0.40` and `pi_route[k_star] >= 0.50`, or during `K == 1 and steady_scout is None` warmup) and for scouts.
   - In `learn()`, **FIRST** compute `ll` and update `pi_route` on `salient_event`; **THEN** call `ag.learn(...)` on bank expert `k` ONLY if `(not salient_event) or (pi_route_after[k] >= 0.50 and ll[k] > -2.5)` (otherwise clear `ag._pending = None`, protecting the old expert from learning on a contradicting flip bite).
3. **Bank-First Routing + Matured Phase-0 Promotion + `prev_action` Sync:**
   - `steady_scout` spawns only after `info_count >= 50` salient events (`~400–600` steps).
   - `PROM_COOLDOWN = 40`, `WIN_INFO = 15`, `N_CONSEC = 2`, `MIN_OCC_AGE = 60`, `K_MAX = 7`.
   - Control stays with the Context Bank whenever `pi_bank_total = sum(pi_route[:K]) >= 0.40`; scouts act only when the bank is rejected (`pi_bank_total < 0.40`).
   - After selecting `a_chosen`, sync `ag.prev_action = a_chosen` across all active bank/scout experts so every GRU sees the true executed action.

## 7 Paired Arms (identical bank core for arms 2–6; only `act()` differs)
1. **`bank_v22`:** Exact unchanged `v22` baseline (`delta=0.25, surprise_thr=0.40`).
2. **`gated_no_probe`:** `SalienceGatedLearner` using Bayes-expected survival Q-values `a = argmax_a sum_k w_k Q_k(s, a)`, where `Q_k(s, a) = ag_k.scores(ag_k.z, needs, [0, 0, 0])` and `w_k = pi_route[k] / pi_bank_total` (no probing).
3. **`random_probe`:** `gated_no_probe` plus uniform random action override with probability matched to `drar_probe`'s per-world probe rate on the same seed.
4. **`count_explore`:** `gated_no_probe` plus UCB count-based bonus `c_ucb / sqrt(N(region, a) + 1)` over Bob's `(region, a)` visitation counts (`c_ucb` tuned in favor of `count_explore` on practice seeds `800–807`).
5. **`info_gain_probe`:** `gated_no_probe` plus ungated epistemic disagreement bonus across stored bank experts on BOTH survival Q-values AND sensory dynamics: `score(a) = Q_bar_w(s, a) + beta_ig * (Std_w(Q_k(s, a)) + alpha_s * Std_w(dsenses_k(s, a)))` (no EVPI decision-relevance gate).
6. **`drar_probe`:** **Decision-Relevant Active Recall (DRAR)** — computes `EVPI(s) = sum_k w_k max_a Q_k(s, a) - max_a sum_k w_k Q_k(s, a)`. Probes ONLY when `K >= 2`, `pi_bank_total >= 0.40`, and `EVPI(s) >= tau_evpi`, choosing `a = argmax_a [ Q_bar_w(s, a) + beta_drar * Std_w(Q_k(s, a)) ]` (purely bodily survival value `Q_k`, zero sensory distractor pull).
7. **`oracle`:** Privileged upper bound (true `phase_char`, one clean `FastAgent` per unique rule).

## Practice (`800–807`) & Counted Race (`860–891`, 32 brand-new unused seeds)
- **Line A local gate (`800–802`, before Azure):** `evalB | hidden_two` on `bank_v22`, `gated_no_probe`, `drar_probe`, `oracle`.
- **Practice (`800–807`, Azure):** Selects `(tau_evpi, beta_drar)` for `drar_probe`, `(beta_ig, alpha_s)` in favor of `info_gain_probe`, and `c_ucb` in favor of `count_explore`.
- **Counted Race (`860–891`, 32 seeds, Azure):** All 7 arms across `evalB` (`hidden_two`, `hidden_four`, `distractor_four`, `visual_two`) + `evalA` (`hidden_two`), followed by blind second count (`bob_drar_v23_second.py`).

## Exact Pre-Registered Lines ("CLEAR" = 99% paired bootstrap CI over 32 seeds excluding 0)
- **Line A (Local/Practice Gate before Counted Race):** `gated_no_probe` cuts `empty_routing_pct` from `93.4%` to `<20%`, raises `bank_act_pct` to `>=65%`, and beats `bank_v22` on `evalB | hidden_two back_20` on practice seeds `800–802`.
- **Line 1 (Closes `v22` Knowledge–Action Chasm):** `drar_probe` and `gated_no_probe` both clearly beat `bank_v22` on `evalB | hidden_two back_20` and `back_200s`, AND `drar_probe` closes `>= 50%` of the `(oracle - bank_v22)` `back_20` gap in `hidden_two`.
- **Line 2 (DRAR Beats No-Probe & Generic Exploration in `hidden_four`):** On `evalB | hidden_four`, `drar_probe` clearly beats `gated_no_probe`, `random_probe`, AND `count_explore` on `back_200s` (or `back_20`), without dropping `survival_pct` by `> 5.0` pts.
- **Line 3 (DRAR Beats Plain Info-Gain Under Distractors & Non-Regression on `visual_two`):** On `evalB | distractor_four`, `drar_probe` clearly beats `info_gain_probe`, `random_probe`, AND `count_explore` on `back_200s` (and visits beacons strictly less than `info_gain_probe`), AND on `evalB | visual_two`, `drar_probe` is not clearly worse than `gated_no_probe` on `whole` or `back_20`.
- **Line 4 (No Eval A Regression):** On `evalA | hidden_two`, `gated_no_probe` and `drar_probe` keep `>= 70%` Oracle `back_20` recovery and are not clearly worse than `bank_v22` on `whole` or `back_20`.

## Guesses (written 30 Dec 2026, before any life ran)
- Line A passes locally (`800–802`): **90%**.
- Line 1 (closes `>= 50%` of Oracle `hidden_two` gap): **80%**.
- Line 2 (`drar_probe` beats `gated_no_probe`, `random_probe`, `count_explore` on `hidden_four`): **60%**.
- Line 3 (`drar_probe` beats `info_gain_probe` on `distractor_four` & non-regression on `visual_two`): **65%**.
- Line 4 (`evalA hidden_two >= 70%` Oracle recovery): **85%**.

## What it cannot say
Still small MLPs/world models (`128` hidden units), still full `FastAgent` clones (`K_MAX = 7`, no shared trunk across modes yet), still small synthetic gridworlds and a single hunger need. If `Line 1–3` pass, Option B (one shared trunk + tiny reversible context codes) becomes the next step to eliminate full-brain cloning.

---

## Results (31 Dec 2026, Azure `mindlab-azure`, 32 fresh seeds `860–891`)

### Practice (`8 seeds 800–807`, `v23_practice_out.txt`)
- **`PRACTICE_WINNERS:`** `tau_evpi=0.05`, `beta_drar=1.0`, `beta_ig=1.0`, `alpha_s=1.0`, `c_ucb=1.0`.
- **Line A local gate (`800–802`, `evalB | hidden_two`):** **`LINE_A_PASS: True`** (`gated_no_probe` cut empty updates from `93.2%` to `0.0%`, raised bank control from `15.3%` to `93.6%`, `prom=1.0`, `back20 -9.17 -> +61.67` vs Oracle `+77.50`).

### Counted Race (`32 seeds 860–891`, `v23_race_out.txt`, `v23_show_out.txt`, `v23_second_out.txt`)

#### `evalB | hidden_two` (autonomous Bob, bite balance & survival)
| Arm | `whole` | `back_20` | `back_200s` | `new_20` | `survival` | `empty_upd` | `bank_act` | `probes` |
|---|---|---|---|---|---|---|---|---|
| `bank_v22` | `38.86` | `-20.70` | `-38.91` | `-44.06` | `27.0%` | `93.0%` | `14.9%` | `0.0` |
| `gated_no_probe` | `60.61` | **`53.67`** | `33.96` | `-27.29` | `45.9%` | `7.2%` | `90.3%` | `0.0` |
| `random_probe` | `62.47` | `52.26` | `29.60` | `-23.23` | `48.1%` | `6.3%` | `90.9%` | `75.1` |
| `count_explore` | **`63.71`** | `53.30` | `36.56` | `-26.78` | `49.1%` | `6.5%` | `91.7%` | `564.8` |
| `info_gain_probe` | `63.14` | `52.19` | **`39.27`** | **`-20.10`** | **`49.7%`** | `6.4%` | `89.7%` | `666.1` |
| `drar_probe` | `61.96` | `51.16` | `34.96` | `-22.51` | `48.9%` | `6.9%` | `90.7%` | `100.9` |
| `oracle` | `69.96` | `70.16` | `66.67` | `4.06` | `71.4%` | `0.0%` | `100.0%` | `0.0` |

- `drar_probe - bank_v22`: `wh +23.10 [+15.78,+29.30] CLEAR` | `b20 +71.86 [+60.65,+81.88] CLEAR` | `b200 +73.87 [+59.07,+86.84] CLEAR`.
- **Oracle `back_20` gap closed: `79.1%`** (`bank_v22 -20.70 -> drar_probe +51.16` vs `oracle +70.16`).
- All differences among `drar_probe`, `gated_no_probe`, `random_probe`, `count_explore`, and `info_gain_probe` were `open` (99% CIs crossed 0).

#### `evalB | hidden_four` (autonomous Bob, 4 hidden rules)
| Arm | `whole` | `back_20` | `back_200s` | `new_20` | `survival` | `empty_upd` | `bank_act` | `probes` |
|---|---|---|---|---|---|---|---|---|
| `bank_v22` | `28.09` | `-1.72` | `-7.19` | `-6.04` | **`25.8%`** | `93.1%` | `11.8%` | `0.0` |
| `gated_no_probe` | `29.00` | `23.52` | `10.11` | `-7.60` | `17.4%` | `1.0%` | `83.3%` | `0.0` |
| `random_probe` | `30.23` | `24.04` | `12.33` | `-6.46` | `20.8%` | `1.0%` | `81.2%` | `413.4` |
| `count_explore` | **`31.15`** | **`24.75`** | `15.31` | **`0.00`** | `19.8%` | `1.0%` | `81.7%` | `598.9` |
| `info_gain_probe` | `28.30` | `21.24` | `13.47` | `-8.09` | `16.3%` | `1.3%` | `82.2%` | `1849.2` |
| `drar_probe` | `29.72` | `24.62` | **`15.93`** | `-8.12` | `19.3%` | `1.1%` | `81.1%` | `588.3` |
| `oracle` | `49.71` | `53.18` | `50.14` | `6.77` | `53.4%` | `0.0%` | `100.0%` | `0.0` |

- `drar_probe - bank_v22`: `wh +1.63 open` | `b20 +26.34 [+18.76,+32.90] CLEAR` | `b200 +23.12 [+10.83,+33.63] CLEAR`.
- `drar_probe` vs `gated_no_probe` (`b200 +5.82`), `random_probe` (`+3.61`), `count_explore` (`+0.62`), and `info_gain_probe` (`+2.47`) were all `open`.

#### `evalB | distractor_four` (4 hidden rules + flashing harmless beacons)
| Arm | `whole` | `back_20` | `back_200s` | `new_20` | `survival` | `empty_upd` | `bank_act` | `probes` | `beacons` |
|---|---|---|---|---|---|---|---|---|---|
| `bank_v22` | `23.38` | `1.23` | `-4.15` | **`-2.08`** | **`20.8%`** | `93.5%` | `12.0%` | `0.0` | `468.5` |
| `gated_no_probe` | `23.23` | `19.75` | `3.93` | `-3.22` | `10.3%` | `1.8%` | `86.2%` | `0.0` | `357.8` |
| `random_probe` | `21.97` | `17.47` | `1.11` | `-5.79` | `13.3%` | `2.1%` | `86.5%` | `595.4` | `396.9` |
| `count_explore` | `22.77` | `16.84` | **`14.09`** | `-3.00` | `9.8%` | `2.0%` | `86.2%` | `574.3` | `366.0` |
| `info_gain_probe` | `22.82` | `17.37` | `3.11` | `-3.24` | `10.1%` | `1.6%` | `88.0%` | `2255.4` | `347.2` |
| `drar_probe` | **`23.70`** | **`20.44`** | `11.98` | `-6.80` | `10.2%` | `2.4%` | `87.6%` | `809.9` | **`335.3`** |
| `oracle` | `44.37` | `46.20` | `46.70` | `6.77` | `46.6%` | `0.0%` | `100.0%` | `0.0` | `528.1` |

- `drar_probe - bank_v22`: `wh +0.32 open` | `b20 +19.20 [+13.16,+25.56] CLEAR` | `b200 +16.14 [+6.05,+26.01] CLEAR`.
- `drar_probe` visited fewer beacons than `info_gain_probe` (`335.3 < 347.2`) and triggered **2.8× fewer probes** (`809.9` vs `2255.4`). Point estimates favored `drar_probe` on `b200` over `info_gain_probe` (`+8.87 open`), `gated_no_probe` (`+8.06 open`), and `random_probe` (`+10.87 open`), while `count_explore` edged ahead (`-2.11 open`).

#### `evalB | visual_two` (matching wall cues sanity world)
| Arm | `whole` | `back_20` | `back_200s` | `new_20` | `survival` | `empty_upd` | `bank_act` | `probes` |
|---|---|---|---|---|---|---|---|---|
| `bank_v22` | `41.54` | `-1.88` | `-16.62` | **`-13.12`** | `32.8%` | `93.9%` | `16.3%` | `0.0` |
| `gated_no_probe` | `55.54` | `44.82` | `16.12` | `-25.17` | `36.5%` | `7.4%` | `90.2%` | `0.0` |
| `random_probe` | `54.43` | `43.92` | `16.90` | `-24.23` | **`41.3%`** | `6.9%` | `89.8%` | `132.8` |
| `count_explore` | **`60.39`** | `45.30` | `19.24` | `-13.62` | `40.2%` | `6.3%` | `90.6%` | `576.7` |
| `info_gain_probe` | `56.38` | `46.06` | `17.26` | `-21.42` | `39.1%` | `6.8%` | `89.7%` | `1161.0` |
| `drar_probe` | `57.77` | **`46.99`** | **`25.54`** | `-19.86` | `39.3%` | `6.8%` | `89.7%` | `187.8` |
| `oracle` | `69.44` | `71.72` | `70.94` | `10.94` | `74.6%` | `0.0%` | `100.0%` | `0.0` |

- `drar_probe - bank_v22`: `wh +16.23 [+4.88,+24.91] CLEAR` | `b20 +48.87 [+36.32,+59.14] CLEAR` | `b200 +42.17 [+25.54,+57.77] CLEAR`.

#### `evalA | hidden_two` (identical-experience causal `dneeds` log-likelihood)
- `bank_v22`: `-1.190 wh / -1.480 b20 / -3.348 n20`.
- All 5 salience-gated arms (`gated_no_probe`, `random_probe`, `count_explore`, `info_gain_probe`, `drar_probe`): **`-1.003 wh / -1.302 b20 / -3.370 n20`** (`+0.187 [+0.164,+0.210] CLEAR` whole, `+0.178 [+0.098,+0.263] CLEAR` `b20` over `bank_v22`; **`81.3%` Oracle `back_20` recovery**).
- `oracle`: `-0.928 wh / -0.904 b20 / -3.007 n20`.

### Pre-Registered Line Verdicts & Blind Second Count
- **Blind Second Count (`bob_drar_v23_second.py` -> `v23_second_out.txt`):** `0.00` (`0.000` Eval A) exact match against `v23_show_out.txt` across all 5 `(eval, world)` tables and all 7 arms. *(Note: `v23_race_out.txt` crashed only inside the final `cmd_show()` formatting print due to `v22.ci99` returning 3 elements instead of 4; all 1,120 JSON runs had already finished and saved. `cmd_show()` was fixed and re-run as `v23_show_out.txt`.)*
- **Line A (Local Gate `800–802`):** **True**.
- **Line 1 (Closes `v22` Chasm):** **True** (**`79.1%`** of Oracle `hidden_two` `back_20` gap closed; both `drar_probe` and `gated_no_probe` clearly beat `bank_v22` on `back_20` and `back_200s`).
- **Line 2 (`DRAR >` rivals in `hidden_four`):** **False** (all 99% CIs vs `gated_no_probe`, `random_probe`, and `count_explore` stayed `open`; `drar_probe` tied `count_explore` on `b200`).
- **Line 3 (`DRAR > info_gain_probe` under distractors & visual non-regression):** **False** (`drar_probe` passed visual non-regression and visited fewer beacons than `info_gain_probe` with 2.8× fewer probes, and led `info_gain_probe` by `+8.87` on `b200`, but all 99% CIs stayed `open` and `count_explore` scored `+14.09` vs `+11.98`).
- **Line 4 (No Eval A regression):** **True** (`81.3%` Oracle `back_20` recovery, `+0.187` whole and `+0.178` `back_20` `CLEAR` over `bank_v22`).

### Guess Scorecard
- Line A (`90%`): **True**.
- Line 1 (`80%`): **True** (`79.1%` gap closed!).
- Line 2 (`60%`): **False** (salience gating alone drove the win; probing CIs stayed `open`).
- Line 3 (`65%`): **False** (fewer beacons and `+8.87` point lead over `info_gain_probe`, but CIs stayed `open` and `count_explore` slightly led `b200`).
- Line 4 (`85%`): **True** (`81.3%` Oracle recovery, clearly beating `bank_v22`).

### Plain-Words Summary
**Outcome-salience gating + zero pre-switch contamination was a massive, double-counted breakthrough in Bob.** It cut empty-step routing updates from **`93.0%–93.9%`** down to **`1.0%–7.4%`**, lifted bank usage from **`11.8%–16.3%`** to **`81.1%–90.7%`**, **closed `79.1%` of the `v22 -> Oracle` returning-world chasm** in `hidden_two` (`-20.70 -> +51.16 / +53.67`, survival `27.0% -> 48.9%`), jumped `evalA hidden_two` to **`81.3%` Oracle recovery** (`+0.187 CLEAR` over `bank_v22`), and jumped `back_20` sharply across **`hidden_four` (`-1.72 -> +24.62`), `distractor_four` (`+1.23 -> +20.44`), and `visual_two` (`-1.88 -> +46.99`)**.
**What did NOT pass (reported loudly):**
1. **`DRAR` active probing did NOT clearly beat `gated_no_probe`, `random_probe`, `count_explore`, or `info_gain_probe`** (`Lines 2 & 3 False`) — passive salience-gated Bayes-expected Q planning captured nearly all the gain, and `count_explore` (`+14.09`) slightly beat `drar_probe` (`+11.98`) on `distractor_four b200` (though `drar_probe` needed **2.8× fewer probes** than `info_gain_probe` and beat it by `+8.87` point estimate).
2. **4-world survival DROPPED despite huge `back_20` gains:** In `hidden_four` (`25.8% -> 17.4%–19.3%`) and `distractor_four` (`20.8% -> 10.2%–10.3%`), all salience-gated arms starved more often than `bank_v22` (vs Oracle `53.4%` / `46.6%`). Our leading hypothesis: the bank/scout split or zero-contamination freeze slowed adaptation on novel 4-food phases (`distractor_four n20 -6.80` vs `bank_v22 -2.08`).
