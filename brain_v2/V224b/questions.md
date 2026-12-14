# V2-24b: Bob against an off-the-shelf library agent (FROZEN)

**Frozen 14 Dec 2026, the creator's "yes go ahead freeze it and start".** Tag `V224b-frozen`.

After the round-table `roundtable_v224b_2026-12-14.md` (2 rounds; GPT, Gemini, DeepSeek; Grok out of free tier).
Libraries installed at the creator's word: stable-baselines3 2.9.2, sb3-contrib 2.9.2, gymnasium 1.4.0 (PC and the
Uzbekistan PC). Any change goes into `amendment.md` before data.

## Question
V2-24's rivals were built by us. Does an agent nobody can say we built, a standard library agent with its default
settings and about 12,000 times Bob's numbers, learn to prepare for winter in Bob's world?

## The rival (untouched, off the shelf)
- `sb3_contrib.RecurrentPPO("MlpLstmPolicy", env)` with every library default: lr 3e-4, n_steps 128, batch 128, 10
  epochs, gamma 0.99, GAE 0.95, clip 0.2, ent_coef 0, vf 0.5, grad clip 0.5, normalised advantages; separate actor and
  critic LSTM(1354, 256), 64-64 tanh heads: **3,342,982 numbers** (Bob: 281). No tuning, no custom network.
- Observation: V2-24's, flattened: Bob's 5-channel map plus the agent's own cell (6 x 15 x 15) and the 4 body levels
  (1,354 numbers, all in [0, 1]). No extra inputs (observation parity with Bob).
- World: V2-24's `Env` (the C++ engine's world) as a Gymnasium environment; one episode = one life; the same reflexes
  (applied after the agent's choice) and the same drive reward. The end of life at step 3,000 is `terminated` (a true end;
  Bob and V2-24's agents also value it 0). The LSTM state starts at zero in every life, in training and in tests.

## Arms and phases (as V2-24)
- **Primary arm: gamma 0.99 (the default), seeds 1-8.** Home on V2-24's home lands until Bob's fresh-land home survival
  (lands 910001-050) reaches 0.9, checked at 4M and every 1M after, at most 10M. Then, forked from that home brain, 1M
  steps in W and 1M in U (V2-24's plateau rule up to 5M; the primary reads 1M).
- **Secondary arm: gamma 0.995** (the only change), seeds 1-8, run after the primary if compute allows; never fewer seeds
  in the primary to make room for it.
- Tests: V2-24's (W, U, AO, WO on V2-17's lands, 50 lives, learning off, sampled actions).

## Primary
On the 0.99 arm, V2-24's measures: fill-up = W onset energy (trained in W, 1M) minus home-only, and the season signature
W minus U; one-sided, both must hold (p <= 0.025 each), and the fill-up mean >= +10. "The library agent prepares" only if
all hold.
**Home-competence gate (pre-registered):** if the default rival does not reach home survival 0.9 by 10M on most seeds
(fewer than 5 of 8), the preparation result is reported as **inconclusive** ("home-incompetent under library defaults"),
never as "it cannot prepare".

## Secondaries
Bob (V2-23 ONE, W tests) minus the rival on survival past the last winter and onset energy; the 0.995 arm with the same
measures; home survival and steps to the criterion; the override rate (how often the reflexes replaced the agent's
choice), by phase and seed; the policy entropy over training (a collapse under ent_coef 0 is reported as a default
failure mode).

## Named limits, decided in advance
- The library learns from the action it chose, not the one the reflexes let through (it cannot see the override).
- Bob's childhood had a scripted parent until 2.4M steps; the rival learns from scratch (as V2-24's did). The comparison
  is between **complete developmental systems** (architecture plus upbringing), not bare architectures; a Bob without the
  parent would be a later study.
- The flattened MLP has no spatial bias; Bob has a planner over the map. That is part of what is compared.
- Default gamma 0.99 sees little of a reward 200 steps away (0.99^200 = 0.13); the 0.995 arm addresses it.

## What a result would support
- Bob prepares and a home-competent rival does not: Bob's developmental system shows learned anticipation that an untuned,
  standard, ~3.3M-number recurrent RL agent does not acquire in this world under the same body, reflexes, reward and
  budget. Not that no tuned RL agent could.
- The rival prepares: reported plainly; Bob's advantage is then his size and data efficiency, not the ability itself.

## Expected (the assistant, before data)
The rival reaches the home gate: 30%. It prepares (if home-competent): 15%. Bob beats it on survival past the last
winter: 85%.

## Compute
Measured: 24.7 ms per training step on one CPU thread, so about 80 hours per seed. The primary (8 seeds) takes about
3-4 days on the Uzbekistan PC; the 0.995 arm about as long again. Never on GitHub Actions; not on the clouds (they stop
18 Dec). Checks before data: the Gymnasium wrapper equals V2-24's `Env` step for step; the reflexes, reward and ends of
life as V2-24; LSTM reset per life; a tiny job end to end. The analysis committed before data; the blind recompute.
