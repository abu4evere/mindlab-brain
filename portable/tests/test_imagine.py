"""Tests for the short imagination planner (portable/core/imagine.py, plan
Task 9).

Every test below uses small, hand-made stand-ins for `ActionModel` and
`Value` (a `.predict`/`.v` duck type each, per the brief: "use duck-typed
stand-ins ... so the tests are exact and fast"), never the real, learned
`model.py`/`value.py` -- so every number here is exact, not a trained
approximation.

The brief's three named tests:
- `test_finds_two_step_combo` -- action 1 then action 0 feeds (big need
  relief two steps out); action 0 alone does nothing. The chosen first
  action must be 1, which only a depth->=2 look-ahead can see (depth 1
  alone scores both actions at 0).
- `test_budget` -- `n_actions = 17` at the default `Config` (`depth=3,
  top_k=3, budget=60`): without the budget cutoff, expanding all three
  frontier nodes at the second level alone would cost `3 * 17 = 51` more
  calls on top of the first `17`, i.e. 68 -- over budget. `calls` must
  never exceed `cfg.budget`.
- `test_single_action` -- `n_actions = 1` still runs end to end (Review
  Focus 1: "a body with 1 action ... the agent must still run, no empty
  argmax over empty sets") and returns action `0`.

Plus, per the task's own instructions, four more:
- `test_deeper_path_beats_immediate_dead_end` -- action 0 gives a small
  *immediate* relief but then dead-ends (no further relief, ever); action
  1 gives no immediate relief but sets up a much bigger relief one step
  later. The better-looking first step (action 0) must lose to the
  deeper path (action 1), proving the planner compares *path* scores, not
  just the first step's.
- `test_ties_broken_by_rng` -- two actions with an exactly tied score
  (identical, inert effect, so the tie holds at every depth): across many
  seeds both actions get chosen at least once, and the same seed run
  twice always picks the same one.
- `test_value_and_lp_bonus_both_affect_choice` -- two actions with
  identical, zero relief, so the raw reward term alone cannot distinguish
  them: (a) a `Value` that favours one action's resulting code flips the
  choice to it; (b) with `Value` equal everywhere, an `lp_bonus` that
  favours the other action flips the choice back.
- `test_budget_below_n_actions_still_works` -- `n_actions = 100 >
  cfg.budget = 10`: `plan` must still run (the rng-chosen-subset branch),
  spend exactly the budget (depth 1 alone already exhausts it, so no
  deeper level runs), and return a chosen action inside `[0, n_actions)`.
"""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from portable.config import Config
from portable.core.imagine import plan


class _TableModel:
    """A deterministic `ActionModel.predict` stand-in, built from a table
    of `(state code, action) -> (next state code, dneeds)`. States are
    told apart by exact `z`-equality (every test here is noise-free and
    deterministic); actions are told apart by matching `a_emb` against the
    nearest row of the fixed `act_emb` matrix the test constructed -- this
    is the test's own bookkeeping to build the table, not something the
    planner or the model ever does with an action's identity.

    Any `(state, action)` pair missing from the table falls back to
    `default` (identity `z`, zero `dneeds`) -- a dead end, used for the
    "nothing more happens here" branches below.
    """

    def __init__(self, act_emb: np.ndarray, n_needs: int, table: dict):
        self.act_emb = act_emb
        self.n_needs = n_needs
        self.table = table

    def _action_index(self, a_emb: np.ndarray) -> int:
        diffs = np.sum((self.act_emb - a_emb) ** 2, axis=1)
        return int(np.argmin(diffs))

    def predict(self, z: np.ndarray, a_emb: np.ndarray):
        a = self._action_index(a_emb)
        key = (z.tobytes(), a)
        if key in self.table:
            z_next, dneeds = self.table[key]
            return z_next.copy(), dneeds.copy()
        return z.copy(), np.zeros(self.n_needs)


class _DictValue:
    """A `Value.v` stand-in: looks `z` up by exact bytes in a dict, `0.0`
    for anything not listed."""

    def __init__(self, values: dict | None = None):
        self.values = values or {}

    def v(self, z: np.ndarray) -> float:
        return self.values.get(z.tobytes(), 0.0)


def _zero_lp_bonus(a: int) -> float:
    return 0.0


def _two_action_emb(cfg: Config) -> np.ndarray:
    """Two distinct, fixed action embeddings (arbitrary rows, just far
    enough apart that nearest-row matching in `_TableModel` is exact)."""

    emb = np.zeros((2, cfg.d_a))
    emb[0, 0] = 1.0
    emb[1, min(1, cfg.d_a - 1)] = 1.0
    return emb


def test_finds_two_step_combo():
    """Action 1 then action 0 feeds (needs 1.0 -> 0.0, a reward-scale*1.0
    = 10 relief one step after priming); action 0 alone, from the start,
    does nothing. Only a look-ahead of depth >= 2 can see this, since both
    actions score 0 at depth 1 alone. The chosen first action must be 1.
    """

    cfg = Config()
    n_needs = 1
    act_emb = _two_action_emb(cfg)

    z_start = np.zeros(cfg.d_z)
    z_primed = np.full(cfg.d_z, 1.0)
    z_fed = np.full(cfg.d_z, 2.0)
    zero = np.zeros(n_needs)

    table = {
        (z_start.tobytes(), 0): (z_start, zero),  # action 0 alone: nothing
        (z_start.tobytes(), 1): (z_primed, zero),  # action 1: primes
        (z_primed.tobytes(), 0): (z_fed, np.array([-1.0])),  # action 0: feeds
        (z_primed.tobytes(), 1): (z_primed, zero),  # action 1 again: no extra
        (z_fed.tobytes(), 0): (z_fed, zero),
        (z_fed.tobytes(), 1): (z_fed, zero),
    }
    model = _TableModel(act_emb, n_needs, table)
    value = _DictValue()
    needs = np.array([1.0])
    rng = np.random.default_rng(0)

    chosen, calls = plan(z_start, 2, act_emb, model, value, needs, _zero_lp_bonus, cfg, rng)

    assert chosen == 1
    assert calls <= cfg.budget


def test_budget():
    """`n_actions = 17` at the default `Config`: `calls` must never exceed
    `cfg.budget` (60), even though an unbudgeted second level (`top_k=3`
    frontier nodes each trying all 17 actions = 51 more calls on top of
    the first 17 = 68) would overshoot it."""

    cfg = Config()
    n_actions = 17
    rng = np.random.default_rng(1)
    act_emb = rng.standard_normal((n_actions, cfg.d_a))

    class _TrivialModel:
        def predict(self, z, a_emb):
            return z.copy(), np.zeros(1)

    model = _TrivialModel()
    value = _DictValue()
    needs = np.array([0.5])
    z = np.zeros(cfg.d_z)

    chosen, calls = plan(z, n_actions, act_emb, model, value, needs, _zero_lp_bonus, cfg, rng)

    assert calls <= cfg.budget
    assert 0 <= chosen < n_actions


def test_single_action():
    """`n_actions = 1` still runs end to end and returns action 0 (Review
    Focus 1: no empty argmax, no zero-size arrays)."""

    cfg = Config()
    rng = np.random.default_rng(2)
    act_emb = rng.standard_normal((1, cfg.d_a))

    class _TrivialModel:
        def predict(self, z, a_emb):
            return z.copy(), np.zeros(1)

    model = _TrivialModel()
    value = _DictValue()
    needs = np.array([0.2])
    z = np.zeros(cfg.d_z)

    chosen, calls = plan(z, 1, act_emb, model, value, needs, _zero_lp_bonus, cfg, rng)

    assert chosen == 0
    assert calls >= 1
    assert calls <= cfg.budget


def test_deeper_path_beats_immediate_dead_end():
    """Action 0 gives a small immediate relief (needs 1.0 -> 0.9) then
    dead-ends forever (no further relief, from either action, ever).
    Action 1 gives no immediate relief but sets up a much bigger relief
    one step later (needs 1.0 -> 0.0). The better-looking first step
    (action 0, reward 1.9 at depth 1) must lose to the deeper path
    (action 1, discounted reward 9.7 at depth 2): the planner must be
    comparing whole-path scores, not stopping at the first step.
    """

    cfg = Config()
    n_needs = 1
    act_emb = _two_action_emb(cfg)

    z_start = np.zeros(cfg.d_z)
    z_shiny = np.full(cfg.d_z, 3.0)  # action 0's immediate-but-dead-end code
    z_setup = np.full(cfg.d_z, 4.0)  # action 1's set-up code
    z_fed = np.full(cfg.d_z, 5.0)
    zero = np.zeros(n_needs)

    table = {
        (z_start.tobytes(), 0): (z_shiny, np.array([-0.1])),  # small, immediate
        (z_start.tobytes(), 1): (z_setup, zero),  # nothing yet
        (z_shiny.tobytes(), 0): (z_shiny, zero),  # dead end
        (z_shiny.tobytes(), 1): (z_shiny, zero),  # dead end
        (z_setup.tobytes(), 0): (z_fed, np.array([-1.0])),  # the big payoff
        (z_setup.tobytes(), 1): (z_setup, zero),  # no extra
        (z_fed.tobytes(), 0): (z_fed, zero),
        (z_fed.tobytes(), 1): (z_fed, zero),
    }
    model = _TableModel(act_emb, n_needs, table)
    value = _DictValue()  # 0.0 everywhere: this is purely about reward depth
    needs = np.array([1.0])
    rng = np.random.default_rng(3)

    chosen, calls = plan(z_start, 2, act_emb, model, value, needs, _zero_lp_bonus, cfg, rng)

    assert chosen == 1
    assert calls <= cfg.budget


def test_ties_broken_by_rng():
    """Two actions with an identical, inert effect (same resulting code,
    no need relief) tie exactly at every depth: `lp_bonus` and `v` both
    being the same for both actions' outcomes makes the two first
    actions' best scores bit-for-bit equal, so only `rng` can distinguish
    them. Across many seeds both actions must get chosen at least once
    (ruling out a hidden preference for action 0 or action 1), and the
    same seed run twice must always pick the same one (determinism)."""

    cfg = Config()
    rng_setup = np.random.default_rng(4)
    act_emb = rng_setup.standard_normal((2, cfg.d_a))

    class _InertModel:
        def predict(self, z, a_emb):
            return z.copy(), np.zeros(1)

    model = _InertModel()
    value = _DictValue()
    needs = np.array([0.5])
    z = np.zeros(cfg.d_z)

    seen = set()
    for seed in range(40):
        chosen, _ = plan(
            z, 2, act_emb, model, value, needs, _zero_lp_bonus, cfg, np.random.default_rng(seed)
        )
        seen.add(chosen)
    assert seen == {0, 1}, f"expected both tied actions to be chosen across seeds, got {seen}"

    a1, _ = plan(z, 2, act_emb, model, value, needs, _zero_lp_bonus, cfg, np.random.default_rng(6))
    a2, _ = plan(z, 2, act_emb, model, value, needs, _zero_lp_bonus, cfg, np.random.default_rng(6))
    assert a1 == a2, "the same seed must deterministically pick the same tied action"


def test_value_and_lp_bonus_both_affect_choice():
    """Two actions with identical, zero relief, so the reward term alone
    never distinguishes them -- any choice must come from `v` or
    `lp_bonus`.

    (a) `Value` favouring action 1's resulting code (by 5.0) must flip the
    choice to action 1, with a zero `lp_bonus`.
    (b) With `Value` equal (zero) everywhere, an `lp_bonus` favouring
    action 0 (by 5.0) must flip the choice back to action 0.
    """

    cfg = Config()
    n_needs = 1
    act_emb = _two_action_emb(cfg)

    z_start = np.zeros(cfg.d_z)
    z_a = np.full(cfg.d_z, 1.0)
    z_b = np.full(cfg.d_z, 2.0)
    zero = np.zeros(n_needs)

    table = {
        (z_start.tobytes(), 0): (z_a, zero),
        (z_start.tobytes(), 1): (z_b, zero),
        (z_a.tobytes(), 0): (z_a, zero),
        (z_a.tobytes(), 1): (z_a, zero),
        (z_b.tobytes(), 0): (z_b, zero),
        (z_b.tobytes(), 1): (z_b, zero),
    }
    model = _TableModel(act_emb, n_needs, table)
    needs = np.array([0.3])

    # (a) value favours action 1's resulting code.
    value_favours_b = _DictValue({z_a.tobytes(): 0.0, z_b.tobytes(): 5.0})
    chosen_a, _ = plan(
        z_start, 2, act_emb, model, value_favours_b, needs, _zero_lp_bonus, cfg,
        np.random.default_rng(7),
    )
    assert chosen_a == 1

    # (b) value equal everywhere now; lp_bonus favours action 0 instead.
    value_equal = _DictValue()

    def lp_bonus_favours_0(a: int) -> float:
        return 5.0 if a == 0 else 0.0

    chosen_b, _ = plan(
        z_start, 2, act_emb, model, value_equal, needs, lp_bonus_favours_0, cfg,
        np.random.default_rng(8),
    )
    assert chosen_b == 0


def test_budget_below_n_actions_still_works():
    """`n_actions = 100 > cfg.budget = 10`: `plan` must run via the
    rng-chosen-subset branch, spend exactly the budget (depth 1 alone
    already exhausts it, so no deeper level can run), and return a chosen
    action inside `[0, n_actions)`."""

    cfg = dataclasses.replace(Config(), budget=10)
    n_actions = 100
    rng = np.random.default_rng(9)
    act_emb = rng.standard_normal((n_actions, cfg.d_a))

    class _TrivialModel:
        def predict(self, z, a_emb):
            return z.copy(), np.zeros(1)

    model = _TrivialModel()
    value = _DictValue()
    needs = np.array([0.4])
    z = np.zeros(cfg.d_z)

    chosen, calls = plan(z, n_actions, act_emb, model, value, needs, _zero_lp_bonus, cfg, rng)

    assert calls == cfg.budget
    assert 0 <= chosen < n_actions


def test_rejects_invalid_inputs():
    """The two boundary checks `plan` itself does (controller ruling R16):
    `n_actions >= 1`, and `act_emb.shape[0] == n_actions`."""

    cfg = Config()
    rng = np.random.default_rng(10)

    class _TrivialModel:
        def predict(self, z, a_emb):
            return z.copy(), np.zeros(1)

    model = _TrivialModel()
    value = _DictValue()
    needs = np.array([0.1])
    z = np.zeros(cfg.d_z)

    with pytest.raises(ValueError):
        plan(z, 0, np.zeros((0, cfg.d_a)), model, value, needs, _zero_lp_bonus, cfg, rng)
    with pytest.raises(ValueError):
        plan(z, 2, np.zeros((3, cfg.d_a)), model, value, needs, _zero_lp_bonus, cfg, rng)


def test_rejects_nonpositive_config_fields():
    """Before-freeze minor 5c (final review): `cfg.budget == 0` used to
    reach `max()` of an empty sequence deep inside `plan` (an opaque
    `ValueError` pointing nowhere near the actual problem); `top_k < 1`
    and `depth < 1` are just as nonsensical. All three must raise a
    clear `ValueError` up front, before any model call.
    """

    cfg_ok = Config()
    rng = np.random.default_rng(11)
    act_emb = rng.standard_normal((2, cfg_ok.d_a))

    class _TrivialModel:
        def predict(self, z, a_emb):
            return z.copy(), np.zeros(1)

    model = _TrivialModel()
    value = _DictValue()
    needs = np.array([0.1])
    z = np.zeros(cfg_ok.d_z)

    for field, bad in (("budget", 0), ("top_k", 0), ("depth", 0)):
        cfg_bad = dataclasses.replace(cfg_ok, **{field: bad})
        with pytest.raises(ValueError):
            plan(z, 2, act_emb, model, value, needs, _zero_lp_bonus, cfg_bad, rng)
