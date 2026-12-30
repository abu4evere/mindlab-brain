# Prequential Bayesian Context Bank in Bob (`TwoHouses` & `FourFoodsHidden`, v22, 30 Dec 2026)

**Status: plan, lines, guesses, code, and second count written and committed before any life ran. Council consulted (`memory_outside_v22_council.md`).**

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
