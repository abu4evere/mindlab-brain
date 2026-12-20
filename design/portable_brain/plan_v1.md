# Portable Brain v1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the first portable core of Bob's brain (adapter, recurrent encoder with a slow reference copy, action
model, value, short imagination, episodic replay, learning progress) behind a plug-in body contract, plus the button
world and the checks, so the button-world study can be frozen and run.

**Architecture:** A brain (`portable/core/`) that only ever sees a body's three runtime-sized streams (senses, needs,
anonymous actions) through `portable/body.py`'s contract; worlds (`portable/worlds/`) implement the contract and are
never imported by the core. One `Agent` object persists across lives and bodies; the life loop (`portable/run.py`)
never tells it that a life or world changed.

**Tech Stack:** Python 3.12+, NumPy only (float64, hand-written gradients), pytest. CPU only.

**Spec:** `D:/mindlab/design/portable_brain/design.md` (v2 with §10-§12). Read it first.

## Global Constraints
- NumPy only; no torch/jax; every gradient hand-written and gradient-checked (relative error < 1e-5).
- The core never imports from `portable/worlds/`; it never branches on an action index, a sense channel or a need by
  position or name; sizes come only from the body's `n_senses`, `n_needs`, `n_actions`.
- Needs arrive as badness in [0, 1]; felt badness = sum of squares (design §10); reward = 10 * (D_t - D_{t+1}), as
  today's Bob, plus learning progress.
- Nothing tells the agent that a life ended, a land changed or a body changed (design §3.5); the run loop handles
  `done`; the agent has no `reset`.
- Replay costs real steps: a fixed number of replay updates per real step; the world never pauses (design §10).
- Determinism: every random draw comes from a `np.random.Generator` passed in; same seed -> same numbers.
- One global settings object (`portable/config.py`), chosen later by a pilot on the button world only (design §10).
- The core's learned numbers total a few thousand (report the count in a test).
- Mind Lab rules: code before the study's freeze is build only; no study data before a frozen plan and the creator's
  sign-off.

## Review Focus
1. **A body with 1 action or 1 sense** — the agent must still run (no zero-size arrays, no argmax over empty sets).
   Pinned in Task 10.
2. **Needs outside [0, 1] or NaN from a buggy world** — the contract must reject them with a clear error, not learn
   from garbage. Pinned in Task 1.
3. **A sense that never changes (constant) or pure noise** — the encoder must not blow up (no division by a zero
   variance) and learning progress must stay near 0 for noise. Pinned in Tasks 4 and 7.
4. **A very long life (no `done` for 100k steps)** — memory use must stay bounded (replay buffer and BPTT window
   capped). Pinned in Task 8.
5. **Moving the same agent to a second body with different sizes** — it must get a fresh adapter and keep its core
   weights unchanged at the moment of the switch. Pinned in Task 10.

---

## File structure
```
portable/
  __init__.py
  config.py            # one global settings dataclass (Task 1)
  body.py              # the contract: Obs, Body protocol, check_obs, felt (Task 1)
  worlds/__init__.py
  worlds/buttons.py    # the button world (Task 2)
  core/__init__.py
  core/nn.py           # Linear, MLP, GRU (+ BPTT), Adam; gradient checks (Task 3)
  core/encoder.py      # Adapter, Encoder with slow reference copy (Task 4)
  core/model.py        # ActionModel with per-action reliability (Task 5)
  core/value.py        # Value, TD learning (Task 6)
  core/progress.py     # LearningProgress with prototypes (Task 7)
  core/replay.py       # Episodic buffer with priority (Task 8)
  core/imagine.py      # short look-ahead planner (Task 9)
  agent.py             # Agent: act + learn, bodies and adapters (Task 10)
  run.py               # life loop and metrics (Task 10)
  checks.py            # portability checks and the settings pilot harness (Task 11)
  tests/test_*.py
```
Run all tests with: `cd D:/mindlab && python -m pytest portable/tests -q`.

---

### Task 1: The contract and settings

**Files:** Create `portable/__init__.py`, `portable/config.py`, `portable/body.py`, `portable/tests/test_body.py`

**Interfaces:**
- Produces: `Obs = NamedTuple(senses: np.ndarray, needs: np.ndarray, done: bool)`;
  `class Body(Protocol)` with attributes `n_senses: int`, `n_needs: int`, `n_actions: int` and methods
  `reset(seed: int) -> Obs`, `step(a: int) -> Obs`;
  `check_obs(obs: Obs, body: Body) -> Obs` (raises `ValueError` on wrong shapes, NaN/inf, needs outside [0, 1]);
  `felt(needs: np.ndarray) -> float` (sum of squares);
  `@dataclass(frozen=True) class Config` with fields `d_in=16, d_z=24, d_a=6, hidden=32, lr=1e-3, bptt=16,
  slow_rate=0.005, replay_size=5000, replay_batch=16, replay_old_share=0.5, depth=3, top_k=3, budget=60,
  lp_slow=0.002, lp_fast=0.02, lp_protos=8, lp_window=200, reward_scale=10.0, gamma=0.97` and `CONFIG = Config()`.

- [ ] **Step 1: Write the failing tests** — `test_felt_sum_of_squares` (`felt(np.array([0.5, 0.0])) == 0.25`);
  `test_check_obs_rejects_bad_needs` (needs `[1.2]` -> ValueError; `[np.nan]` -> ValueError; wrong senses length ->
  ValueError); `test_check_obs_passes_good` (returns the same Obs).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_body.py -q` — expected FAIL (module missing).
- [ ] **Step 3: Implement** the contract and `Config` as listed.
- [ ] **Step 4: Run** the same command — expected PASS.
- [ ] **Step 5: Commit** `git add portable && git commit -m "portable: body contract, felt, global config"`

### Task 2: The button world

**Files:** Create `portable/worlds/__init__.py`, `portable/worlds/buttons.py`, `portable/tests/test_buttons.py`

**Interfaces:**
- Consumes: `Obs`, `Body` (Task 1).
- Produces: `class ButtonWorld(Body)` with `__init__(self, n_buttons=5, n_lamps=6, life=3000, hunger_rate=1/300,
  meal=0.3)`; `reset(seed)` deals a new land; `step(a)`.

Physics (all dealt anew from `np.random.default_rng([seed, 235])` at `reset`): `n_lamps` binary lamps are the senses
(float 0/1); one need, hunger, starts at 0.3 and rises by `hunger_rate` each step; a life ends (`done`) when hunger
reaches 1.0 or at `life` steps. Each button is dealt one role: **feeder** (lowers hunger by `meal` only if its
**enabling lamp** is on, then turns that lamp off), **switch** (toggles one lamp; one switch toggles the feeder's
enabling lamp), **noise** (toggles a random lamp), **nothing**. With 5 buttons: 1 feeder, 2 switches, 1 noise,
1 nothing; button identities and lamp assignments are permuted per land, so meanings cannot carry over.

- [ ] **Step 1: Write the failing tests** — `test_same_seed_same_land` (two `reset(7)` give identical roles and
  trajectories under the same actions); `test_lands_differ` (roles differ for seeds 1 and 2);
  `test_hunger_rises_and_life_ends` (pressing "nothing" only: `done` at the step hunger reaches 1.0, i.e. step 210
  from 0.3 at 1/300); `test_feeder_needs_lamp` (feeder with its lamp off: hunger unchanged except the rise; switch the
  lamp on, then feeder: hunger drops by 0.3); `test_obs_passes_contract` (every Obs passes `check_obs`).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_buttons.py -q` — FAIL.
- [ ] **Step 3: Implement** `ButtonWorld` with the physics above (expose `roles` for tests only).
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: the button world"`

### Task 3: Neural primitives with hand-written gradients

**Files:** Create `portable/core/__init__.py`, `portable/core/nn.py`, `portable/tests/test_nn.py`

**Interfaces:**
- Produces: `class Linear(n_in, n_out, rng)` with `forward(x) -> y`, `backward(dy) -> dx` (accumulates `.grads`);
  `class MLP(sizes: list[int], rng)` (tanh hidden, linear out) same API; `class GRU(n_in, n_h, rng)` with
  `step(x, h) -> h_new` keeping a tape, `backward_through_time(dh_list) -> dx_list` over the taped steps, `clear_tape()`;
  every module has `params: dict[str, np.ndarray]`, `grads: dict[str, np.ndarray]`, `zero_grad()`;
  `class Adam(modules, lr)` with `step()`; `def n_params(modules) -> int`.

- [ ] **Step 1: Write the failing tests** — `test_linear_gradcheck`, `test_mlp_gradcheck`, `test_gru_bptt_gradcheck`
  (5 steps, random inputs): numerical vs analytic gradients, relative error < 1e-5 for every parameter;
  `test_adam_reduces_quadratic` (minimises `||W x - y||^2` to < 1e-6 in 2,000 steps).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_nn.py -q` — FAIL.
- [ ] **Step 3: Implement** the modules (float64; GRU gates: update, reset, candidate, as Cho et al. 2014).
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: nn primitives with gradient checks"`

### Task 4: Adapter and encoder with a slow reference copy

**Files:** Create `portable/core/encoder.py`, `portable/tests/test_encoder.py`

**Interfaces:**
- Consumes: `Linear`, `MLP`, `GRU`, `Adam` (Task 3); `Config` (Task 1).
- Produces: `class Adapter(n_senses, n_actions, cfg, rng)` — `inp: Linear(n_senses -> d_in)`,
  `act_emb: np.ndarray (n_actions, d_a)` (learned); `class Encoder(n_needs, cfg, rng)` — `gru: GRU(d_in + d_a + n_needs
  -> d_z)`, `step(adapter, senses, prev_action, dneeds, h) -> h_new`, `slow: dict` (a copy of the GRU and the adapter's
  `inp`, updated by `update_slow(rate)` as `slow = (1 - rate) * slow + rate * fast`), `code_slow(adapter, senses,
  prev_action, dneeds, h_slow) -> h_slow_new` (the stable code used by memory and learning progress); a decoder
  `MLP(d_z -> hidden -> n_senses + n_needs)` trained to predict the next adapted senses and need changes
  (design §10: no self-referential target).

- [ ] **Step 1: Write the failing tests** — `test_shapes` (d_z output for a body of 3 senses, 2 actions, 1 need);
  `test_slow_lags_fast` (after one `update_slow(0.005)` the slow weights moved exactly 0.5% of the way);
  `test_constant_sense_is_safe` (a sense that is always 0.7 for 1,000 steps: no NaN, finite loss);
  `test_learns_to_predict_alternation` (senses alternate [1,0],[0,1]: decoder prediction error falls below 0.05
  within 3,000 steps).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_encoder.py -q` — FAIL.
- [ ] **Step 3: Implement** with truncated BPTT over `cfg.bptt` steps.
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: adapter and recurrent encoder with slow copy"`

### Task 5: The action model and its reliability

**Files:** Create `portable/core/model.py`, `portable/tests/test_model.py`

**Interfaces:**
- Consumes: `MLP`, `Adam`; the codes from Task 4.
- Produces: `class ActionModel(cfg, n_needs, rng)` — `predict(z, a_emb) -> (z_next, dneeds)`;
  `learn(z, a_emb, z_next_true, dneeds_true) -> float` (squared error before the update);
  `reliability(a: int) -> float` (running mean of its error for that action, rate 0.02; actions are tracked by index
  only as table keys, never given meaning).

- [ ] **Step 1: Write the failing tests** — `test_learns_deterministic_map` (toy: z_next = z rolled by a, dneeds = -0.1
  for action 0 else 0: error < 0.01 after 5,000 updates); `test_reliability_tracks_error` (an action whose outcome is
  random keeps a higher reliability error than a deterministic one).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_model.py -q` — FAIL.
- [ ] **Step 3: Implement** `ActionModel` as `MLP([d_z + d_a, hidden, d_z + n_needs])`.
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: action model with per-action reliability"`

### Task 6: The value

**Files:** Create `portable/core/value.py`, `portable/tests/test_value.py`

**Interfaces:**
- Produces: `class Value(cfg, rng)` — `v(z) -> float` (`MLP([d_z, hidden, 1])`), `td_update(z, r, z_next) -> float`
  (semi-gradient TD(0), discount `cfg.gamma`; no terminal flag: the brain is never told a life ended).

- [ ] **Step 1: Write the failing test** — `test_td_loop` (two fixed codes A, B alternating A->B->A..., reward 1 on
  entering B and 0 on entering A, gamma 0.97: after 20,000 updates v(A) is within 0.3 of 1/(1-0.97^2) = 16.92 and
  v(B) within 0.3 of 0.97 * 16.92 = 16.41).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_value.py -q` — FAIL.
- [ ] **Step 3: Implement** semi-gradient TD(0).
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: value with TD(0)"`

### Task 7: Learning progress

**Files:** Create `portable/core/progress.py`, `portable/tests/test_progress.py`

**Interfaces:**
- Produces: `class LearningProgress(cfg, n_actions, rng)` — `region(z_slow) -> int` (nearest of `cfg.lp_protos`
  prototypes, learned online by moving the winner 1% toward the code); `observe(region, a, err_model,
  err_baseline) -> float` returns the progress signal = max(0, slow_err - fast_err) of the model minus the same for the
  action-blind baseline (both errors measured before the update), counted only when sustained (positive in at least
  60% of the last `cfg.lp_window` observations of that region and action); `best` error per (region, action) kept so a
  rise and fall again earns nothing.

- [ ] **Step 1: Write the failing tests** — `test_learnable_gives_progress_then_fades` (a falling error stream gives a
  positive signal early and < 10% of the peak after it flattens); `test_noise_gives_none` (error drawn i.i.d.: mean
  signal < 1e-3); `test_uncontrollable_change_gives_none` (model and baseline errors fall together: signal ~0);
  `test_no_credit_for_relearning` (error falls, jumps back up, falls again to the old best: the second fall earns
  < 10% of the first).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_progress.py -q` — FAIL.
- [ ] **Step 3: Implement** as specified.
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: learning progress (controllable, sustained, no relearning credit)"`

### Task 8: Episodic memory and replay

**Files:** Create `portable/core/replay.py`, `portable/tests/test_replay.py`

**Interfaces:**
- Produces: `class Replay(cfg, rng)` — `add(step: dict, priority: float)` storing raw senses, action, needs, next senses,
  next needs (and a body id); bounded at `cfg.replay_size`, evicting the lowest-priority old entry; `sample(n) ->
  list[dict]` with `cfg.replay_old_share` from the whole store by priority and the rest from the most recent 500.

- [ ] **Step 1: Write the failing tests** — `test_strong_event_survives` (one priority-10 step among 20,000 priority-1
  steps is still stored); `test_bounded` (after 100,000 adds `len == replay_size`); `test_mix` (over 1,000 samples the
  recent share is 0.5 within 0.05).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_replay.py -q` — FAIL.
- [ ] **Step 3: Implement**.
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: bounded episodic replay with priority"`

### Task 9: Imagination

**Files:** Create `portable/core/imagine.py`, `portable/tests/test_imagine.py`

**Interfaces:**
- Consumes: `ActionModel.predict`, `Value.v`, `felt`, a `lp_bonus(region, a) -> float` callable.
- Produces: `plan(z, n_actions, act_emb, model, value, needs, lp_bonus, cfg, rng) -> (int, int)` returning the chosen
  first action and the number of model calls; try every action once, expand the best `cfg.top_k` to depth
  `cfg.depth`, score = sum of predicted relief (`reward_scale * (felt(n) - felt(n'))`) + lp bonus + `gamma^d * v(end)`;
  never more than `cfg.budget` model calls; ties broken by `rng`.

- [ ] **Step 1: Write the failing tests** — `test_finds_two_step_combo` (a hand-made model where action 1 then action 0
  feeds and action 0 alone does nothing: first action chosen is 1); `test_budget` (calls <= `cfg.budget` for
  `n_actions` = 17); `test_single_action` (n_actions = 1 returns 0).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_imagine.py -q` — FAIL.
- [ ] **Step 3: Implement** a pruned look-ahead (beam) as specified.
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: short imagination with a compute budget"`

### Task 10: The agent and the life loop

**Files:** Create `portable/agent.py`, `portable/run.py`, `portable/tests/test_agent.py`

**Interfaces:**
- Consumes: everything above.
- Produces: `class Agent(cfg, rng)` — `attach(body) -> int` (a body id; a new body gets a fresh `Adapter`, an old one
  gets its own back; core weights untouched); `act(obs) -> int`; `learn(obs_before, a, obs_after)` (encoder/decoder
  step, model, value with reward `reward_scale*(felt_before - felt_after)` plus learning progress, replay add, then
  `cfg.replay_batch` replay updates including replay through the stored body's own adapter, then `update_slow`);
  `n_params() -> int`.
  `run_life(agent, body, seed, learn=True, max_steps=None) -> dict` with `steps`, `survived` (reached `life` without
  hunger 1.0), `felt_mean`, `meals` (count of need drops), `model_err`, `lp_mean`.

- [ ] **Step 1: Write the failing tests** — `test_runs_two_lives_buttons` (two lives of the button world, no
  exceptions, metrics finite); `test_tiny_bodies` (a 1-sense, 1-action, 1-need dummy body runs 200 steps);
  `test_second_body_keeps_core` (attach a body with 3 senses/2 actions after one with 6/5: core weights identical
  right after `attach`, a new adapter id); `test_param_count` (`n_params()` between 1,000 and 20,000 for the button
  world body); `test_core_imports_no_world` (no module in `portable/core` or `portable/agent.py` imports
  `portable.worlds`).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_agent.py -q` — FAIL.
- [ ] **Step 3: Implement** `Agent` and `run_life`.
- [ ] **Step 4: Run** — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: agent and life loop"`

### Task 11: Portability checks and the settings pilot harness

**Files:** Create `portable/checks.py`, `portable/tests/test_checks.py`

**Interfaces:**
- Consumes: `Agent`, `run_life`, `ButtonWorld`.
- Produces: `scramble_body(body, rng) -> Body` (a wrapper that permutes action ids and sense channels at reset);
  `noise_body(body, rng) -> Body` (adds one uncontrollable random sense); `check_scramble(seeds, lives) -> dict`
  (learning curves of plain vs scrambled agents, mean meals per life per block of lives); `check_noise(...) -> dict`
  (learning-progress share earned on the noise sense); `pilot(settings_grid, seeds, lives) -> dict` (button world only,
  separate seeds 901-904, ranks settings by mean meals in the last 20% of lives — the rule the study's freeze will fix).

- [ ] **Step 1: Write the failing tests** — `test_scramble_wrapper_is_permutation` (the scrambled body's obs is a fixed
  permutation of the plain body's under the matching permuted actions); `test_noise_sense_is_independent` (its values
  do not depend on actions).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_checks.py -q` — FAIL.
- [ ] **Step 3: Implement** the wrappers, checks and pilot harness (outputs JSON under `portable/output/`).
- [ ] **Step 4: Run** the whole suite `python -m pytest portable/tests -q` — PASS.
- [ ] **Step 5: Commit** `git commit -m "portable: portability checks and pilot harness"`

---

## After this plan (not tasks here)
The button-world study (design §6.1) is drafted, councilled, frozen with the creator's sign-off, and run with the
gates above; then hidden state, new combination, A->B->A (baseline), Snake, newborn in two worlds — each its own plan
and frozen study.
