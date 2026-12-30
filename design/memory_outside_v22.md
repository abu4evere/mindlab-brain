# Prequential Bayesian Context Bank in Bob (`TwoHouses` & `FourFoodsHidden`, v22, 30 Dec 2026)

**Status: done and counted twice (30 Dec 2026); see the end. Plan, lines, and guesses above were never changed.**

## Why
`v21` (`3ba781d8f`) proved that `bank_v21` solves recurring drift and brand-new worlds simultaneously on supervised benchmarks using only causal predictive log-likelihood. Council Round 3 unanimously chose **Option 1** for `v22`: test whether `bank_v21`'s exact prequential Bayesian Context Bank + Sparse Dual-Scout transfers to a **label-free autonomous RL agent (Bob)** when the world flips hidden food rules behind **identical walls (`look=0`)** — zero visual cues, zero task labels, zero switch signals.

## Worlds (`portable/studies/outside/bob_bank_v22.py`; `portable/worlds/two_houses.py` untouched)
1. **`hidden_two`:** Exact `TwoHouses(look=0, size=7, each=2, life=600, hunger_rate=1/200, meal=0.35, bad=0.20)` with hidden schedule `HAHAHA` (`H`: X good `-0.35` / Y bad `+0.20`; `A`: Y good / X bad), stay lengths randomized `1,500–2,500` steps per seed (`~12,000` steps total), **identical walls `look=0` everywhere**.
2. **`hidden_four`:** `FourFoodsHidden(look=0)` (`n_senses=48` = 8 rays × 6 channels `[wall0, wall1, F0, F1, F2, F3]`, `size=7`, `each=1` -> 4 foods on board, exact same food density as `TwoHouses`), 4 balanced hidden rules (`H: {0,1} good`, `A: {2,3} good`, `B: {0,2} good`, `C: {1,3} good`), hidden schedule `HABHCABCHA`, stay lengths `1,500–2,500` steps (`~20,000` steps total), **identical walls `look=0` everywhere**.
3. **`visual_two`:** Exact `TwoHouses` with `HAHAHA` schedule where walls also change (`H: look=0, good=0`; `A: look=1, good=1`) — easy visual-cue non-regression arm.

## Algorithm (`BobBankLearner` wrapping real `FastAgent`s, ZERO edits to `portable/core` or `portable/fast`)
- **Stored contexts (`K_MAX = 7`):** Real `FastAgent(Config())` (`replay_size=5000, relive="here"`). Sleeping contexts run `act(obs)` with `learning=False` (pure forward pass advancing recurrent `h`, zero weight/Adam/replay/BPTT mutation).
- **Permanent `steady_scout`:** `FastAgent(Config(replay_size=500, replay_old_share=0.0, relive="even"))`, spawned after `20` informative events as an exact weight-clone of `bank[0]`, always trains every step.
- **Strictly causal `dneeds` log-likelihood (zero access to `world.ate` or food labels):**
  - Before `learn`, each active context predicts `_, dneeds_hat = bundle.model.predict(z, adapter.act_emb[a], head)`.
  - Gaussian LL: `ll_k = max(-0.5 * sum((dneeds_hat_k - dneeds_true)**2) / SIGMA**2, -5.0)` (`SIGMA = 0.10`).
- **Informative-outcome gate (general, zero food hardcoding):** `info_event = (max(max(ll) - min(ll), -ll_bank_mix) >= 0.25)`. Empty floor steps do not bleed `pi_route` or dilute surprise/promotion windows, while active `bank[k_star]` and `steady_scout` still learn movement/geometry every step.
- **On each `info_event`:**
  - Sticky-HMM update (`EPS = 0.05` per informative event): `prior = (1 - EPS) * pi_route + EPS / len(pi_route)`, `pi_route = softmax(log(max(prior, 1e-12)) + ll)`.
  - Occupancy `occ = 0.995 * occ + pi_route[:K]`, `age_events[k] += 1`.
  - Steady-LL sustained surprise (`steady_ll_slow` `0.95/0.05`, `steady_ll_fast` `0.70/0.30`): trigger `fast_scout` ONLY if `not fast_active`, `(n_info - last_fast_trig_info) >= 20`, `steady_ll_slow - steady_ll_fast >= SURPRISE_THR` for `3` consecutive informative events, AND `pi_route[k_star] < 0.85`.
  - `fast_scout`: clone `bank[k_star]` with `Config(replay_size=300, replay_old_share=0.0, lr=3e-3, relive="even")`, warm-seed its C++ replay buffer from the last `40` raw transitions, run `2` extra C++ replay batches (`pb_learn3`) per step for its first `100` steps (`<= 200` extra batches max), hold `0.0` predictive weight for its first `3` informative events (warmup gate), enter `pi_route` at mass `EPS = 0.05`, deactivate if `pi_route[k_star] > 0.90` for `10` informative events or `fast_info >= 25` and `pi_route[-1] < 0.30` or on promotion.
  - Promotion: beat-every-context gate (`mean_adv >= DELTA` vs `max(ll_bank_mix, max_k ll_k)`) over `N_CONSEC = 2` consecutive windows of `WIN_INFO = 15` informative events, with cooldown `PROM_COOLDOWN = 30` informative events; evict `argmin(occ)` among `age_events[k] >= 60` if `K == K_MAX = 7`; warm-seed promoted context with last `200` raw transitions.
- **Action choice (Eval B):** MAP context `k_act = int(np.argmax(pi_route))` chooses `a` via its native C++ `FastAgent.act(obs)`.

## Dual Evaluation & 7 Paired Arms
- **Eval A (Identical-Experience Streams, ChatGPT control):** Fixed exploration policy (food-seeking + 20% random moves) generates identical `(obs_t, a_t, obs_{t+1})` transitions for all 7 arms; score prequential `dneeds LL` before updating (`whole`, `back_20` = first 20 informative events after each returning flip, `new_20` = first 20 after each new flip).
- **Eval B (Autonomous Living Bob):** Each arm chooses its own actions; score good-minus-bad bite balance `(good - bad) / (good + bad) * 100` (`whole`, `back_20`, `new_20`), mean life length, and non-starvation survival `%`.
- **7 Arms:** `today_bob`, `recent_bob` (`replay_size=1000, relive="even"`), `scouts_only`, `no_trigger_bank`, `random_trigger` (matched to `bank_v22`'s empirical trigger count per seed), `bank_v22`, `oracle` (privileged world ID).

## Practice Rules & Gate (`seeds 800–807`, 8 seeds)
- Test `p1 = (DELTA=0.25, SURPRISE_THR=0.40)` vs `p2 = (DELTA=0.40, SURPRISE_THR=0.60)` on `hidden_two` and `hidden_four` (Eval A & Eval B). Pick the pair with higher mean `(Eval A back_20 LL + Eval B back_20 balance / 100)`.
- Gate: `bank_v22` must beat `today_bob` and `recent_bob` on `back_20` in BOTH Eval A (`dneeds LL`) and Eval B (bite balance) on `hidden_two` and `hidden_four`, with survival not worse than `today_bob` by `> 5%`.

## Counted Race (`seeds 820–851`, 32 paired Bobs) & Exact Pre-Registered Lines (99% bootstrap CI)
- **Line 1 ("Identical-Experience Memory Recovery" — Eval A):** On BOTH `hidden_two` AND `hidden_four`, `bank_v22` is clearly better than `today_bob`, `recent_bob`, AND `scouts_only` in prequential `dneeds LL` over `back_20` AND `whole`.
- **Line 2 ("Autonomous Living Bob Improves" — Eval B):** On BOTH `hidden_two` AND `hidden_four`, `bank_v22` is clearly better than `today_bob`, `recent_bob`, AND `scouts_only` in good-minus-bad bite balance over `back_20` AND `whole`, AND survival does NOT drop by `> 5%` vs `today_bob` or `recent_bob`.
- **Line 3 ("Trigger Beats Random-Trigger & Visual Non-Regression"):** On `hidden_four`, `bank_v22` is clearly better than `random_trigger` on `new_20` OR `whole` `dneeds LL` (Eval A), AND on `visual_two` (Eval B) `bank_v22` is NOT clearly worse than `no_trigger_bank` on `whole` bite balance.
- **Line 4 ("Oracle Recovery & Trigger Diagnostics"):** Report `%` of `(oracle - today_bob)` `back_20` gap recovered (target `>= 60%`) plus trigger precision/recall against privileged true flips.

## Guesses (written 30 Dec 2026, before any run)
- Practice gate passes: **85%**.
- Line 1 (Eval A Identical-Experience): **85%**.
- Line 2 (Eval B Autonomous Bob): **80%**.
- Line 3 (`random_trigger` & `visual_two`): **60%**.
- Oracle `back_20` recovery `>= 60%`: **75%**.

---

## Results (30 Dec 2026, Azure `mindlab-azure`, 32 seeds `820-851`)

### Practice (`8 seeds 800-807`, `portable/studies/outside/v22_practice_out.txt`)
- **`p1 (delta=0.25, surprise_thr=0.40)`:** `score=-0.9961`, `gate_ok=True` (**WINNER**).
  - `evalA | hidden_two`: `bank_v22 -1.161 / -1.477 / -3.083` vs `today_bob -2.207 / -3.062 / -4.154`, `recent_bob -1.537 / -3.622 / -3.700`.
  - `evalA | hidden_four`: `bank_v22 -1.754 / -2.245 / -2.505` vs `today_bob -2.217 / -2.708 / -2.879`, `recent_bob -1.720 / -2.777 / -2.626`.
  - `evalB | hidden_two`: `bank_v22 36.054 / -21.250 / -48.750` (`surv 21.9%`) vs `today_bob 8.290 / -30.312 / -71.250` (`12.2%`), `recent_bob 20.703 / -43.125 / -52.500` (`18.0%`).
  - `evalB | hidden_four`: `bank_v22 28.721 / -4.999 / -0.832` (`surv 23.2%`) vs `today_bob 5.234 / -8.957 / -17.918` (`8.7%`), `recent_bob 19.366 / -8.332 / -2.499` (`26.6%`).
- **`p2 (delta=0.40, surprise_thr=0.60)`:** `score=-1.0733`, `gate_ok=True`.
  - `evalA | hidden_two`: `bank_v22 -1.171 / -1.686 / -3.380`. `evalA | hidden_four`: `-1.767 / -2.351 / -2.540`.
  - `evalB | hidden_two`: `bank_v22 37.907 / -20.625 / -48.750` (`surv 25.1%`). `evalB | hidden_four`: `30.276 / -5.000 / -1.251` (`surv 26.4%`).

### Counted Race (`32 seeds 820-851`, `delta=0.25, thr=0.40`, `v22_race_out.txt` & `v22_second_out.txt`)

#### Eval A — Identical-Experience Streams (causal `dneeds` log-likelihood, higher is better)

| World | `today_bob` | `recent_bob` | `scouts_only` | `no_trigger_bank` | `random_trigger` | `bank_v22` | `oracle` |
|---|---|---|---|---|---|---|---|
| `hidden_two` (whole / back20 / new20) | `-2.203 / -3.028 / -4.149` | `-1.526 / -3.648 / -3.702` | `-1.402 / -3.259 / -3.321` | `-1.206 / -1.502 / -3.644` | `-1.184 / -1.529 / -3.615` | `-1.194 / -1.490 / -3.433` | `-0.918 / -0.873 / -2.975` |
| `hidden_four` (whole / back20 / new20) | `-2.222 / -2.566 / -2.918` | `-1.700 / -2.604 / -2.643` | `-1.674 / -2.517 / -2.561` | `-1.771 / -2.108 / -2.698` | `-1.769 / -2.090 / -2.658` | `-1.772 / -2.126 / -2.658` | `-1.257 / -1.190 / -2.555` |

- **`evalA | hidden_two` CIs & Diagnostics:**
  - `bank_v22 - today_bob`: whole `+1.009 [+0.967,+1.049] CLEAR` | back20 `+1.538 [+1.377,+1.674] CLEAR` | new20 `+0.716 [+0.553,+0.877] CLEAR`.
  - `bank_v22 - recent_bob`: whole `+0.332 [+0.306,+0.358] CLEAR` | back20 `+2.158 [+1.988,+2.307] CLEAR` | new20 `+0.270 [+0.137,+0.415] CLEAR`.
  - `bank_v22 - scouts_only`: whole `+0.208 [+0.183,+0.235] CLEAR` | back20 `+1.769 [+1.628,+1.893] CLEAR` | new20 `-0.112 [-0.281,+0.057] open`.
  - `bank_v22 - no_trigger_bank`: whole `+0.012 [-0.003,+0.029] open` | back20 `+0.012 [-0.070,+0.097] open` | new20 `+0.212 [+0.082,+0.336] CLEAR`.
  - `bank_v22 - random_trigger`: whole `-0.011 [-0.033,+0.016] open` | back20 `+0.039 [-0.029,+0.109] open` | new20 `+0.182 [+0.054,+0.313] CLEAR`.
  - Trigger `precision=0.14`, `recall=0.71` (`trig=56.5`, `prom=2.7`) | **Oracle `back20` recovery = `71.4%`**.
- **`evalA | hidden_four` CIs & Diagnostics:**
  - `bank_v22 - today_bob`: whole `+0.451 [+0.427,+0.476] CLEAR` | back20 `+0.440 [+0.359,+0.526] CLEAR` | new20 `+0.260 [+0.175,+0.348] CLEAR`.
  - `bank_v22 - recent_bob`: whole `-0.072 [-0.089,-0.055] WORSE` | back20 `+0.478 [+0.386,+0.570] CLEAR` | new20 `-0.015 [-0.097,+0.073] open`.
  - `bank_v22 - scouts_only`: whole `-0.097 [-0.111,-0.083] WORSE` | back20 `+0.390 [+0.307,+0.475] CLEAR` | new20 `-0.097 [-0.174,-0.018] WORSE`.
  - `bank_v22 - no_trigger_bank`: whole `-0.001 [-0.015,+0.014] open` | back20 `-0.018 [-0.062,+0.029] open` | new20 `+0.040 [-0.022,+0.095] open`.
  - `bank_v22 - random_trigger`: whole `-0.003 [-0.016,+0.011] open` | back20 `-0.036 [-0.090,+0.016] open` | new20 `-0.000 [-0.055,+0.053] open`.
  - Trigger `precision=0.12`, `recall=0.93` (`trig=159.9`, `prom=2.7`) | **Oracle `back20` recovery = `32.0%`**.

#### Eval B — Autonomous Living Bob (good-minus-bad bite balance & survival %)

| World | `today_bob` | `recent_bob` | `scouts_only` | `no_trigger_bank` | `random_trigger` | `bank_v22` | `oracle` |
|---|---|---|---|---|---|---|---|
| `hidden_two` (whole / back20 / new20 / surv) | `2.538 / -27.578 / -74.688 / 9.3%` | `20.517 / -41.641 / -64.062 / 18.2%` | `38.842 / -33.125 / -30.000 / 25.8%` | `40.298 / -20.156 / -41.875 / 30.0%` | `39.669 / -24.219 / -39.375 / 25.7%` | `38.915 / -20.156 / -37.500 / 28.5%` | `71.545 / 71.094 / 1.464 / 67.3%` |
| `hidden_four` (whole / back20 / new20 / surv) | `3.793 / -9.583 / -25.208 / 9.9%` | `19.956 / -12.240 / -7.084 / 26.0%` | `29.223 / -6.146 / -2.501 / 28.8%` | `29.274 / -7.083 / -3.958 / 26.9%` | `28.366 / -0.676 / -2.083 / 24.8%` | `28.389 / -4.947 / -7.500 / 25.6%` | `51.548 / 56.614 / 12.236 / 51.7%` |
| `visual_two` (whole / back20 / new20 / surv) | `22.560 / 2.246 / -56.875 / 20.9%` | `35.920 / -3.973 / -21.250 / 26.9%` | `42.347 / -10.234 / -16.875 / 28.6%` | `44.009 / 1.227 / -3.750 / 37.1%` | `42.161 / -2.734 / -8.125 / 30.0%` | `43.950 / 1.719 / -2.188 / 36.9%` | `71.609 / 68.828 / 1.701 / 75.9%` |

- **`evalB | hidden_two` CIs:**
  - `bank_v22 - today_bob`: whole `+36.377 [+31.724,+40.822] CLEAR` | back20 `+7.422 [-2.109,+17.032] open` | new20 `+37.188 [+19.375,+53.125] CLEAR`.
  - `bank_v22 - recent_bob`: whole `+18.397 [+15.021,+21.673] CLEAR` | back20 `+21.484 [+11.562,+30.704] CLEAR` | new20 `+26.562 [+12.811,+41.250] CLEAR`.
  - `bank_v22 - scouts_only`: whole `+0.073 open` | back20 `+12.969 [+4.921,+21.485] CLEAR` | new20 `-7.500 open`.
  - `bank_v22 - no_trigger_bank`: whole `-1.383 open` | back20 `+0.000 open` | new20 `+4.375 open`. `bank_v22 - random_trigger`: whole `-0.754 open` | back20 `+4.062 open` | new20 `+1.875 open`.
  - Trigger `precision=0.14`, `recall=0.86` | **Oracle `back20` recovery = `7.5%`**.
- **`evalB | hidden_four` CIs:**
  - `bank_v22 - today_bob`: whole `+24.596 [+21.759,+27.371] CLEAR` | back20 `+4.635 open` | new20 `+17.707 [+9.583,+25.624] CLEAR`.
  - `bank_v22 - recent_bob`: whole `+8.433 [+6.175,+10.802] CLEAR` | back20 `+7.292 open` | new20 `-0.416 open`.
  - `bank_v22 - no_trigger_bank`: whole `-0.885 open` | back20 `+2.135 open`. `bank_v22 - random_trigger`: whole `+0.023 open` | back20 `-4.272 open`.
  - Trigger `precision=0.14`, `recall=0.94` | **Oracle `back20` recovery = `7.0%`**.
- **`evalB | visual_two` CIs:**
  - `bank_v22 - today_bob`: whole `+21.390 [+15.777,+27.259] CLEAR` | back20 `-0.528 open` | new20 `+54.688 [+40.312,+68.750] CLEAR`.
  - `bank_v22 - recent_bob`: whole `+8.030 [+4.420,+11.382] CLEAR` | back20 `+5.692 open` | new20 `+19.062 [+2.188,+36.250] CLEAR`.
  - `bank_v22 - no_trigger_bank`: whole `-0.059 open` | back20 `+0.492 open`. `bank_v22 - random_trigger`: whole `+1.789 open` | back20 `+4.453 open`.
  - Trigger `precision=0.13`, `recall=0.87` | **Oracle `back20` recovery = `-0.8%`**.

### Pre-registered Line Verdicts & Blind Second Count
- **Blind Second Count (`bob_bank_v22_second.py` -> `v22_second_out.txt`):** `0.000` difference against `v22_race_out.txt` across all 5 `(eval, world)` tables and all 7 arms.
- **Line 1 (Eval A Identical-Experience):** **False** (passes `hidden_two` vs `today_bob`, `recent_bob`, `scouts_only`; fails `hidden_four` where `bank_v22` whole `-1.772` is `WORSE` than `recent_bob` `-1.700` and `scouts_only` `-1.674`).
- **Line 2 (Eval B Autonomous Bob):** **False** (passes `whole` vs `today_bob` & `recent_bob` in both worlds, and `back20` vs `recent_bob` in `hidden_two`, but `back20` vs `today_bob` in `hidden_two`/`hidden_four` and `back20` vs `recent_bob` in `hidden_four` are `open`, and `bank_v22` stays negative `-20.156` / `-4.947`).
- **Line 3 (Trigger > Random-Trigger & Visual Non-Regression):** **False** (`bank_v22` ties `random_trigger` and `no_trigger_bank` on `whole` and `back20` in every world; only `evalA hidden_two new20` is `+0.182 CLEAR`). Visual non-regression passed (`+21.390` over `today_bob`, `+8.030` over `recent_bob`).

### Guess Scorecard
- `evalA | hidden_two` `bank_v22` beats `today_bob` (`>= +0.15`) and `recent_bob` (`>= +0.08`) on `back_20`: **Right** (`+1.538` and `+2.158`).
- `evalA | hidden_four` `bank_v22` beats `today_bob` (`>= +0.10`) and `recent_bob` (`>= +0.05`) on `back_20`: **Right** (`+0.440` and `+0.478`), though it lost on `whole` vs `recent_bob` (`-0.072`).
- `evalB | hidden_two` `bank_v22` beats `today_bob` (`>= +15`) and `recent_bob` (`>= +10`) on `whole`: **Right** (`+36.377` and `+18.397`).
- `evalB | hidden_four` `bank_v22` beats `today_bob` (`>= +10`) and `recent_bob` (`>= +5`) on `whole`: **Right** (`+24.596` and `+8.433`).
- `bank_v22` beats `random_trigger` on `back_20` across both worlds (`>= +0.04` Eval A / `>= +4` Eval B): **Wrong** (`+0.039 / -0.036` Eval A; `+4.062 / -4.272` Eval B).
- `bank_v22` beats `no_trigger_bank` on `whole` (`>= +0.05` Eval A / `>= +4` Eval B): **Wrong** (`+0.012 / -0.001` Eval A; `-1.383 / -0.885` Eval B).
- `evalB | visual_two` non-regression (`>= 45`): **Close/Missed** (`43.950`, still clearly ahead of `today_bob` `+21.390` and `recent_bob` `+8.030`).
- Oracle `back_20` recovery `>= 60%`: **Mixed — Right on `evalA hidden_two` (`71.4%`), Wrong elsewhere (`32.0%` evalA hidden_four; `7.5% / 7.0% / -0.8%` evalB).**

### Plain-Words Summary
The Context Bank + dual-scout architecture transferred into Bob (`portable/fast/engine.py`) with **large, clear wins over `today_bob` and `recent_bob`** in `hidden_two` (`+1.009 / +0.332` whole-run likelihood in Eval A, `+36.38 / +18.40` bite balance and `28.5%` vs `9.3% / 18.2%` survival in Eval B) and `visual_two` (`+21.39 / +8.03` bite balance, `36.9%` survival), recovering `71.4%` of Oracle `back20` likelihood in `evalA | hidden_two`. **However, all three pre-registered Lines failed (`False`)**, revealing two real scientific bottlenecks:
1. **`no_trigger_bank` (`trig=0`) matched `bank_v22` (`trig=55–160`) everywhere except `evalA hidden_two new20` (`+0.212`), and `random_trigger` also tied `bank_v22`.** Passive Bayesian likelihood switching over the stored Context Bank already does almost all the context recovery on its own, while Bob's `surprise_thr=0.40` trigger fires with only `0.12–0.14` precision on noisy food/hunger transitions.
2. **In 4-world `hidden_four` (Eval A) and autonomous living (Eval B `back20`), switching/recovery is too slow and noisy**, leaving `bank_v22` behind `recent_bob` on `evalA hidden_four whole` (`-1.772` vs `-1.700`) and far behind `oracle` on `evalB back20` (`7.0%–7.5%` recovery).
