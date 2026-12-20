# Portable Brain v1.1 (curiosity) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Bob's curiosity (learning progress) work in the assembled agent, as decided in design §14: progress in
how much of the next raw outcome Bob's own action explains, measured Oudeyer-style over 20-visit blocks, sized by the
body's own factor, with a felt pull toward untried actions and no forced behaviour.

**Architecture:** A per-body pair of small predictors (`ProgressHeads`: one action-aware, multiplicative; one
action-blind) predicts the next raw senses and need changes from the pre-action code. Each real step both are scored
on the same transition before learning; the explained share g = (e_blind − e_action) / e_blind feeds a rewritten
`LearningProgress`. The code-space action-blind `ActionModel` and its heads are removed from the agent (they existed
only for curiosity). A `sham_body` wrapper and a `check_curiosity` harness prepare the frozen REAL-vs-SHAM check.

**Tech Stack:** Python 3.12+, NumPy only (float64, hand-written gradients), pytest. CPU only.

**Spec:** `D:/mindlab/design/portable_brain/design.md` §14 (with its gift audit, item 6), §13, and the v1 design above
them. Builds on merged v1 code in `D:/mindlab/portable/`.

## Global Constraints
- Everything in v1's Global Constraints still binds (NumPy only; gradients hand-written and checked at relative error
  < 1e-5; the core never imports worlds or branches on an action, sense or need by position or name; nothing tells
  the agent a life, land or body changed; determinism from passed rngs; one global `Config`).
- Gift audit (§14 item 6): nothing chooses or forces an action for Bob; no meaning of any sense, button or need is
  written; no rule ties curiosity to hunger; no running statistic of Bob's own rewards sets curiosity's size.
- Curiosity's only numbers: block length `cfg.lp_window = 20` visits, noise floor 2 standard errors, size factor
  `cfg.reward_scale` (10, reused from the body).
- Mind Lab rule: build only; the REAL-vs-SHAM check produces data only after its own frozen plan.

## Review Focus
1. **Pure noise in one sense channel or in the need changes** — curiosity stays 0 (no warm-up leak). Pinned in Task 2.
2. **e_blind = 0 (a perfectly predictable outcome, e.g. a body whose senses never change)** — g must be 0, not NaN.
   Pinned in Tasks 1 and 2.
3. **A body whose actions change nothing (SHAM)** — curiosity ~0 in the assembled agent. Pinned in Task 4.
4. **Switching bodies** — each body keeps its own heads, progress table and felt maximum; the untried pull in a new
   body starts at 0. Pinned in Task 3.
5. **A very long life** — per-key history bounded (at most 2 x lp_window values per key). Pinned in Task 2.

---

## File structure
```
portable/config.py            # lp_window 200 -> 20; remove lp_fast, lp_slow (Task 2)
portable/core/heads.py        # ProgressHeads (Task 1, new)
portable/core/progress.py     # LearningProgress rewritten (Task 2)
portable/agent.py             # bundle gets ProgressHeads; baseline removed; curiosity wiring (Task 3)
portable/checks.py            # sham_body, check_curiosity (Task 4)
portable/tests/test_heads.py, test_progress.py, test_agent.py, test_checks.py
```
Run all tests: `cd D:/mindlab && python -m pytest portable/tests -q` (103 pass before this plan).

---

### Task 1: ProgressHeads

**Files:** Create `portable/core/heads.py`, `portable/tests/test_heads.py`

**Interfaces:**
- Consumes: `nn.Linear`, `nn.MLP`, `nn.Adam`, `Config`.
- Produces: `class ProgressHeads(n_out: int, cfg, rng)` where `n_out = n_senses + n_needs`;
  `score(z, a_emb, target) -> tuple[float, float]` = (e_action, e_blind), each the mean over the `n_out` outputs of
  the squared error, pure (no state change); `learn(z, a_emb, target) -> tuple[float, float]` = the same two errors
  before the update, then one Adam step for each head; `explained(e_action, e_blind) -> float` (module function) =
  `(e_blind − e_action) / e_blind` if `e_blind > 1e-12` else `0.0`.
  The action head is multiplicative as R11: f = (W_z z + b_z) * (W_a a_emb + b_a), out = W_o f + W_s [z; a_emb] + b
  (F = cfg.hidden). The blind head is `MLP([d_z, hidden, n_out])` on z alone. Each head has its own Adam(cfg.lr).

- [ ] **Step 1: Failing tests** — `test_gradcheck_both_heads` (rel err < 1e-5, floor only where both |grads| < 1e-8,
  on the shipped gradient pass); `test_action_head_learns_action_effect` (toy: target = roll of z by action, plus
  noise-free; after 5,000 learns on fresh samples, held-out e_action < 0.5 x e_blind); `test_no_action_effect_no_gap`
  (toy: target independent of action; held-out |e_action − e_blind| / e_blind < 0.1); `test_explained_zero_blind`
  (`explained(0.0, 0.0) == 0.0`, `explained(0.0, 1e-13) == 0.0`); `test_score_is_pure`; `test_shapes_validated`
  (ValueError on wrong sizes or non-finite target).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_heads.py -q` — FAIL.
- [ ] **Step 3: Implement** `ProgressHeads` and `explained` in `portable/core/heads.py`.
- [ ] **Step 4: Run** — PASS; full suite once.
- [ ] **Step 5: Commit** `git commit -m "portable: progress heads (action-aware vs blind, raw targets)"`

### Task 2: LearningProgress v1.1

**Files:** Modify `portable/core/progress.py`, `portable/config.py`; rewrite `portable/tests/test_progress.py`.

**Interfaces:**
- Consumes: `explained` from Task 1.
- Produces: `LearningProgress(cfg, n_actions, rng)` keeps `region(z_slow) -> int` unchanged.
  `observe(region, a, e_action, e_blind) -> float` (same signature as v1) now computes, per (region, a) key:
  1. g = explained(e_action, e_blind); append (g, e_action) to the key's history (bounded at 2 x W, W = cfg.lp_window).
  2. Every W visits a block closes; keep `best_block` = the highest mean g of any closed block, and the mean
     e_action of the latest closed block.
  3. With at least 2 x W visits: recent = the last W values of g; reference = the best closed block that ended at or
     before the start of `recent` (so they never overlap); progress = mean(recent g) − reference mean; it counts only
     if mean(recent e_action) < the mean e_action of the block just before `recent`, and progress > 2 x
     sqrt(var(recent g)/W + var(reference g)/W) (sample variances, ddof = 1).
  4. Returns `cfg.reward_scale * progress` when it counts, else 0.0; stores it as the key's last signal and updates
     the body's `max_felt` (the largest signal returned so far).
  `bonus(region, a) -> float`: the key's last signal if the key has any visit, else `max_felt` (0.0 before any signal)
  — the felt pull toward an untried action (§14 item 4); never forces anything.
  Config: `lp_window: int = 20`; delete `lp_fast` and `lp_slow` (and every use).

- [ ] **Step 1: Failing tests** (no burn-in anywhere; streams of (e_action, e_blind) built in the test):
  `test_noise_gives_none` (20 seeds, 3,000 visits, e_action and e_blind i.i.d. from the same distribution: every
  seed's total signal == 0.0 or mean < 1e-3); `test_uncontrollable_gives_none` (20 seeds, both errors fall together
  with independent noise, ratio constant: mean < 1e-3); `test_learnable_gives_progress_then_fades` (e_action falls
  relative to e_blind over ~400 visits then flattens: peak > 0.1, and the mean over the last 1,000 visits < 10% of
  the peak); `test_no_credit_for_relearning` (gap rises, collapses, rises back to the old level: second-rise peak
  < 10% of the first); `test_regression_of_blind_earns_nothing` (e_blind rises while e_action is flat: 0);
  `test_bonus_untried_is_max_felt` (0.0 before any signal; after a signal s on one key, an unvisited key's bonus
  == max_felt); `test_history_bounded` (100,000 visits on one key: stored length <= 2 x W);
  `test_region_unchanged` (the v1 region tests kept).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_progress.py -q` — FAIL.
- [ ] **Step 3: Implement** in `progress.py`; remove `_EmaState`; update the module docstring (cite design §14).
- [ ] **Step 4: Run** — PASS; full suite (other modules referring to lp_fast/lp_slow must be updated).
- [ ] **Step 5: Commit** `git commit -m "portable: learning progress v1.1 (explained share, 20-visit blocks)"`

### Task 3: Agent wiring

**Files:** Modify `portable/agent.py`, `portable/tests/test_agent.py`

**Interfaces:**
- Consumes: Tasks 1-2.
- Produces: `_BodyBundle` gains `heads: ProgressHeads(n_senses + n_needs)`; loses `baseline_head`; `Agent` loses
  `self.baseline`. In `learn(obs_before, a, obs_after)`, replacing the baseline's role:
  target = concat(obs_after.senses, obs_after.needs − obs_before.needs);
  (e_a, e_b) = bundle.heads.learn(z, adapter.act_emb[a], target) (scored before the update, R18's z = the pre-action
  code from `act`); lp_sig = bundle.lp.observe(region, a, e_a, e_b); the rest of R18 unchanged (reward = body relief
  + lp_sig; replay add; replay updates no longer train any baseline; the heads learn only from real steps).
  In `act`, the planner's `lp_bonus(a)` = `bundle.lp.bonus(region, a)` (only when learning, as before).
  `run_life` metrics unchanged in name; `model_err` stays the code model's error.

- [ ] **Step 1: Failing tests:** update `test_core_param_count` to the new count (computed from n_params, stated in
  the report); `test_bundle_has_heads_no_baseline`; `test_curiosity_fires_in_button_world` (fixed seeds 0 and 1,
  one ButtonWorld, 3,000 learning steps: at least one step with lp_sig > 0 — the integration check the final review
  asked for); `test_untried_bonus_reaches_planner` (with a stub LP whose bonus is huge for one action, `act` picks
  it; with learning off, no bonus); `test_switch_bodies_keeps_separate_progress` (two bodies: each bundle has its
  own heads and LP; the new body's max_felt starts at 0). All existing agent tests stay green.
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_agent.py -q` — FAIL.
- [ ] **Step 3: Implement.**
- [ ] **Step 4: Run** — PASS; full suite; report the time per learning step.
- [ ] **Step 5: Commit** `git commit -m "portable: agent curiosity v1.1 wiring (progress heads, felt pull)"`

### Task 4: SHAM wrapper and the curiosity check harness

**Files:** Modify `portable/checks.py`, `portable/tests/test_checks.py`

**Interfaces:**
- Consumes: Task 3's agent, `run_life`.
- Produces: `sham_body(body, rng) -> Body`: same sizes; `step(a)` forwards a uniformly random action drawn from the
  wrapper's own rng instead of `a` (so outcomes keep their distribution but do not depend on Bob's choice);
  `check_curiosity(seeds, lives, max_steps=None, out=None) -> dict`: per seed, a fresh agent in one REAL ButtonWorld
  and a fresh agent (same seed) in one SHAM ButtonWorld, same land seeds (`_life_seed`); records per arm: summed and
  per-life lp signal, the fraction of steps with lp_sig > 0, distinct (region, action) keys with any signal, visits
  per button, steps to first positive signal per key, and the number of steps where the planner's choice with
  `lp_bonus` differs from its choice with zero bonus (shadow re-plan, no effect on the run). JSON-ready.

- [ ] **Step 1: Failing tests:** `test_sham_ignores_action` (two sham wrappers with the same wrapper seed and land
  seed give identical obs streams under different action sequences); `test_sham_contract` (sizes, check_obs);
  `test_check_curiosity_smoke` (2 seeds, 1 life, max_steps 100: finite, JSON-serialisable, both arms present).
- [ ] **Step 2: Run** `python -m pytest portable/tests/test_checks.py -q` — FAIL.
- [ ] **Step 3: Implement.** No study data is produced or committed (`portable/output/` stays ignored).
- [ ] **Step 4: Run** — PASS; full suite.
- [ ] **Step 5: Commit** `git commit -m "portable: sham body and curiosity check harness"`

---

## After this plan (not tasks here)
The REAL-vs-SHAM curiosity check is drafted with its pass rules written before data (council, then frozen; the
creator delegated the decision on 20 Dec 2026), run, blind-recomputed, and only then the button-world study.
