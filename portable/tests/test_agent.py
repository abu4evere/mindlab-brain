"""Tests for the agent and the life loop (portable/agent.py,
portable/run.py, plan v1 Task 10; controller ruling R18 for exactly how
act/learn/attach/replay/run_life must work).

The plan's five named tests:
- `test_runs_two_lives_buttons` -- two lives of the button world, no
  exceptions, metrics finite.
- `test_tiny_bodies` -- a 1-sense, 1-action, 1-need dummy body runs 200
  steps (Review Focus 1: no empty argmax, no zero-size arrays).
- `test_second_body_keeps_core` -- attach a body with 3 senses/2 actions
  after one with 6/5: the shared core's weights are identical right
  after `attach`, and the new body gets a new adapter id (Review Focus 5).
- `test_param_count` -- `n_params()` is between 1,000 and 20,000 for the
  button world body.
- `test_core_imports_no_world` -- no module in `portable/core` or
  `portable/agent.py` imports `portable.worlds`.

Plus, per ruling R18's "Also":
- `test_state_persists_across_lives_no_reset` -- the agent never resets:
  state carries across two lives, and `attach` alone never touches it.
- `test_replay_through_old_body_adapter` -- replay through an old body's
  adapter works while a different body is attached.
- `test_learn_false_changes_no_params` -- `learn=False` changes no
  parameter, and leaves the replay buffer and the encoder's window/tape
  bounded at zero.

All tests use `max_steps` to keep this file's own run time well under
the ~60s budget (ruling R18); the measured time per step is reported
separately (not asserted here), in the Task 10 report.
"""

from __future__ import annotations

import re
from pathlib import Path

import numpy as np

from portable.agent import Agent
from portable.body import Obs
from portable.config import Config
from portable.run import run_life
from portable.worlds.buttons import ButtonWorld


class _DummyBody:
    """A minimal 1-sense, 1-action, 1-need body (Review Focus 1: "a body
    with 1 action or 1 sense -- the agent must still run"). Not a
    `portable.worlds` module -- defined right here, in a test file, so
    `portable/agent.py` has no reason to import anything beyond
    `portable/body.py`'s contract.
    """

    def __init__(self, life: int = 1000):
        self.n_senses = 1
        self.n_needs = 1
        self.n_actions = 1
        self.life = life
        self._step_count = 0
        self._hunger = 0.1
        self._sense = 0.0

    def reset(self, seed: int) -> Obs:
        rng = np.random.default_rng(seed)
        self._step_count = 0
        self._hunger = 0.1
        self._sense = float(rng.random())
        return Obs(
            senses=np.array([self._sense]), needs=np.array([self._hunger]), done=False
        )

    def step(self, a: int) -> Obs:
        self._step_count += 1
        self._hunger = min(1.0, self._hunger + 0.01)
        self._sense = 1.0 - self._sense
        done = self._step_count >= self.life
        return Obs(
            senses=np.array([self._sense]), needs=np.array([self._hunger]), done=done
        )


def _snapshot(modules):
    return [{k: v.copy() for k, v in m.params.items()} for m in modules]


def _all_unchanged(before, after) -> bool:
    for b, a in zip(before, after):
        for k in b:
            if not np.array_equal(b[k], a[k]):
                return False
    return True


def test_runs_two_lives_buttons():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(0))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    m1 = run_life(agent, body, seed=1, learn=True, max_steps=300)
    m2 = run_life(agent, body, seed=2, learn=True, max_steps=300)

    for m in (m1, m2):
        # The agent may die of hunger (obs.done from the body itself)
        # before max_steps, since it has not learned to feed itself in
        # only a few hundred steps -- that is a real outcome, not a bug,
        # so only an upper bound is asserted here.
        assert 0 < m["steps"] <= 300
        assert isinstance(m["survived"], bool)
        assert isinstance(m["meals"], int)
        assert np.isfinite(m["felt_mean"])
        assert np.isfinite(m["model_err"])
        assert np.isfinite(m["lp_mean"])


def test_tiny_bodies():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(1))
    body = _DummyBody(life=1000)

    m = run_life(agent, body, seed=0, learn=True, max_steps=200)

    assert m["steps"] == 200
    assert np.isfinite(m["felt_mean"])
    assert np.isfinite(m["model_err"])
    assert np.isfinite(m["lp_mean"])


def test_second_body_keeps_core():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(2))
    body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    id1 = agent.attach(body1)
    run_life(agent, body1, seed=1, learn=True, max_steps=100)

    core_modules = [agent.encoder.gru, agent.model, agent.baseline, agent.value]
    before = _snapshot(core_modules)

    body2 = _DummyBody(life=100)
    id2 = agent.attach(body2)

    after = _snapshot(core_modules)
    assert _all_unchanged(before, after), "attach() must not touch the shared core"
    assert id2 != id1
    assert agent._bundles[id2].adapter is not agent._bundles[id1].adapter


def test_param_count():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(3))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    agent.attach(body)

    n = agent.n_params()
    assert 1000 <= n <= 20000, f"n_params()={n} outside [1000, 20000]"


def test_core_imports_no_world():
    root = Path(__file__).resolve().parents[1]  # portable/
    files = sorted((root / "core").glob("*.py")) + [root / "agent.py"]
    pattern = re.compile(r"^\s*(from|import)\s+portable\.worlds\b", re.MULTILINE)

    offenders = []
    for f in files:
        text = f.read_text(encoding="utf-8")
        if pattern.search(text):
            offenders.append(str(f))

    assert not offenders, f"these modules import portable.worlds: {offenders}"


def test_state_persists_across_lives_no_reset():
    """`attach` alone must not touch h/h_slow/prev_action/prev_needs, and
    the agent exposes no reset of any kind (ruling R18)."""

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(4))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    assert not hasattr(agent, "reset")

    run_life(agent, body, seed=1, learn=True, max_steps=150)

    h_after_life1 = agent.h.copy()
    prev_needs_after_life1 = agent.prev_needs.copy()
    prev_action_after_life1 = agent.prev_action
    assert prev_action_after_life1 is not None
    assert not np.allclose(h_after_life1, 0.0)

    # attach() alone (same body, already attached) must leave every one
    # of these untouched.
    agent.attach(body)
    assert np.array_equal(agent.h, h_after_life1)
    assert np.array_equal(agent.prev_needs, prev_needs_after_life1)
    assert agent.prev_action == prev_action_after_life1

    # A second life with the same agent must carry this state forward
    # rather than start from a fresh zero/None one -- run_life has no way
    # to reset it even if it wanted to, since Agent exposes no such call.
    run_life(agent, body, seed=2, learn=True, max_steps=150)
    assert agent.prev_action is not None


def test_replay_through_old_body_adapter():
    """Replay must keep training an old body's own NeedHead (through that
    body's own adapter, via a pure `encoder.peek`) while a different body
    is attached. A wrong-body adapter used by mistake would raise (the
    two bodies have different sense/need widths), so this test also
    exercises that `_replay_update` picks the sampled step's own bundle.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(5))
    body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)  # 6 senses, 1 need
    body2 = _DummyBody(life=500)  # 1 sense, 1 need

    run_life(agent, body1, seed=1, learn=True, max_steps=20)
    id1 = agent.attach(body1)
    bundle1 = agent._bundles[id1]
    head_before = {k: v.copy() for k, v in bundle1.head.params.items()}

    run_life(agent, body2, seed=2, learn=True, max_steps=20)

    head_after = bundle1.head.params
    changed = any(not np.array_equal(head_before[k], head_after[k]) for k in head_before)
    assert changed, "body1's own NeedHead should keep learning through replay while body2 is attached"


def test_learn_false_changes_no_params():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(6))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    agent.attach(body)
    bundle = agent._bundles[agent._attached_id]
    core_modules = [agent.encoder.gru, agent.model, agent.baseline, agent.value]
    body_modules = [bundle.adapter, bundle.head, bundle.baseline_head]

    before = _snapshot(core_modules + body_modules)
    m = run_life(agent, body, seed=1, learn=False, max_steps=300)
    after = _snapshot(core_modules + body_modules)

    assert _all_unchanged(before, after), "learn=False must change no parameter"
    assert len(agent.replay) == 0
    assert len(agent.encoder._window) == 0
    assert len(agent.encoder.gru.tape) == 0
    assert np.isnan(m["model_err"])
    assert m["lp_mean"] == 0.0
