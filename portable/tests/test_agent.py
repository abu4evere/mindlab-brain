"""Tests for the agent and the life loop (portable/agent.py,
portable/run.py, plan v1 Task 10; controller ruling R18 for exactly how
act/learn/attach/replay/run_life must work; ruling R21, Task 10 fix
round 1, for the needs-shape fix below).

The plan's five named tests:
- `test_runs_two_lives_buttons` -- two lives of the button world, no
  exceptions, metrics finite.
- `test_tiny_bodies` -- a 1-sense, 1-action, 1-need body runs 200 steps
  (Review Focus 1: no empty argmax, no zero-size arrays).
- `test_second_body_keeps_core` -- attach a 3-sense/2-action/2-need body
  after a 6-sense/5-action/1-need one (the plan's own sizes, strengthened
  in fix round 1 after review found the original version's 1/1/1 dummy
  body could not have caught either the prev_action or the prev_needs
  bug below): the shared core's weights, `h`, `h_slow` and `prev_action`
  are identical right after `attach`, and the new body gets a new
  adapter id (Review Focus 5); then act/learn actually run on it.
- `test_param_count` -- `n_params()` is between 1,000 and 20,000 for the
  button world body.
- `test_core_imports_no_world` -- no module in `portable/core` or
  `portable/agent.py` imports `portable.worlds`, checked by parsing each
  file's AST (fix round 1: a regex only caught the statement-level
  spellings, not `from portable import worlds`, a relative import, or an
  import split across parentheses).

Plus, per ruling R18's "Also":
- `test_state_persists_across_lives_no_reset` -- the agent never resets:
  state carries across two lives, and `attach` alone never touches it.
- `test_replay_through_old_body_adapter` -- replay through an old body's
  adapter works while a different body is attached.
- `test_learn_false_changes_no_params` -- `learn=False` changes no
  parameter (fix round 1: strengthened to also cover the encoder's slow
  copy, every adapter's slow copy, the learning-progress prototypes and
  both heads' reliability tables, and to run the non-learning life right
  after a learning one, not from a freshly-constructed agent).

Plus, per the Task 10 fix round 1 controller message:
- `test_switch_bodies_both_directions` -- 6/1/5 -> 3/2/2 -> back to the
  first body object, several act/learn steps each way, no exceptions,
  finite metrics; replay through both bodies' bundles keeps working.
- `test_core_param_count` -- the shared core's own parameter count is
  pinned at the defaults, separate from any body's bundle.
- `test_act_before_attach_raises` / `test_learn_while_not_learning_raises`
  -- the two new clear-error guards (minors 1 and 6).

All tests use `max_steps` to keep this file's own run time well under
the ~60s budget (ruling R18); the measured time per step is reported
separately (not asserted here), in the Task 10 report.
"""

from __future__ import annotations

import ast
from pathlib import Path

import numpy as np
import pytest

from portable.agent import Agent
from portable.body import Obs
from portable.config import Config
from portable.core import nn as nn_mod
from portable.run import run_life
from portable.worlds.buttons import ButtonWorld


class _SizedBody:
    """A generic small body of any configured size, for testing
    attach/act/learn with shapes the real `portable.worlds` modules
    don't happen to offer (not a `portable.worlds` module itself --
    defined right here, in a test file, so `portable/agent.py` has no
    reason to import anything beyond `portable/body.py`'s contract).

    Needs drift up at a fixed rate each step with no way to lower them
    (so `survived` is always `False` for this body -- fine, since these
    tests are about shapes and bookkeeping, not behaviour); senses are
    deterministic noise from the body's own `rng`, reseeded by `reset`.
    """

    def __init__(
        self,
        n_senses: int,
        n_needs: int,
        n_actions: int,
        life: int = 1000,
        hunger_rate: float = 0.01,
    ):
        self.n_senses = n_senses
        self.n_needs = n_needs
        self.n_actions = n_actions
        self.life = life
        self.hunger_rate = hunger_rate
        self._rng: np.random.Generator | None = None
        self._needs = np.full(n_needs, 0.1)
        self._step_count = 0

    def reset(self, seed: int) -> Obs:
        self._rng = np.random.default_rng(seed)
        self._needs = np.full(self.n_needs, 0.1)
        self._step_count = 0
        senses = self._rng.random(self.n_senses)
        return Obs(senses=senses, needs=self._needs.copy(), done=False)

    def step(self, a: int) -> Obs:
        self._step_count += 1
        self._needs = np.clip(self._needs + self.hunger_rate, 0.0, 1.0)
        senses = self._rng.random(self.n_senses)
        done = self._step_count >= self.life
        return Obs(senses=senses, needs=self._needs.copy(), done=done)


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
    body = _SizedBody(n_senses=1, n_needs=1, n_actions=1, life=1000)

    m = run_life(agent, body, seed=0, learn=True, max_steps=200)

    assert m["steps"] == 200
    assert np.isfinite(m["felt_mean"])
    assert np.isfinite(m["model_err"])
    assert np.isfinite(m["lp_mean"])


def test_second_body_keeps_core():
    """Fix round 1: strengthened from the original 1/1/1 dummy body to
    the plan's own sizes (3 senses/2 actions, and -- the part the review
    found missing -- 2 needs, different from body1's 1), and extended to
    actually call act/learn on the new body, which is exactly what
    reproduces the prev_needs shape bug (ruling R21) and the prev_action
    out-of-range bug (Task 10's own fix) if either regresses.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(2))
    body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)  # 6 senses, 1 need, 5 actions

    id1 = agent.attach(body1)
    run_life(agent, body1, seed=1, learn=True, max_steps=100)

    core_modules = [agent.encoder.gru, agent.model, agent.baseline, agent.value]
    before_core = _snapshot(core_modules)
    h_before = agent.h.copy()
    h_slow_before = agent.h_slow.copy()
    prev_action_before = agent.prev_action

    body2 = _SizedBody(n_senses=3, n_needs=2, n_actions=2, life=200)
    id2 = agent.attach(body2)

    after_core = _snapshot(core_modules)
    assert _all_unchanged(before_core, after_core), "attach() must not touch the shared core"
    assert np.array_equal(agent.h, h_before)
    assert np.array_equal(agent.h_slow, h_slow_before)
    assert agent.prev_action == prev_action_before
    assert id2 != id1
    assert agent._bundles[id2].adapter is not agent._bundles[id1].adapter

    # Now actually drive the new body for a few steps -- 1 need -> 2
    # needs, and body1's last action index may be out of range for
    # body2's 2 actions, both at once, on the very first of these calls.
    obs = body2.reset(seed=5)
    for _ in range(5):
        a = agent.act(obs)
        obs2 = body2.step(a)
        agent.learn(obs, a, obs2)
        obs = obs2
        if obs2.done:
            break


def test_param_count():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(3))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    agent.attach(body)

    n = agent.n_params()
    assert 1000 <= n <= 20000, f"n_params()={n} outside [1000, 20000]"


def test_core_param_count():
    """The shared core's own parameter count, pinned at the `Config()`
    defaults, separate from any body's bundle (Task 10 fix round 1,
    minor 5). Matches the Task 10 report's measured breakdown: gru 3,384
    + model 2,560 + baseline 2,560 + value 833 = 9,337.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(42))

    core_n = nn_mod.n_params([agent.encoder.gru, agent.model, agent.baseline, agent.value])
    assert core_n == 9337


def _imports_portable_worlds(file_path: Path, containing_package: str) -> bool:
    """True if `file_path` (whose own package is `containing_package`,
    e.g. "portable.core" for a file in `portable/core/`, or "portable"
    for `portable/agent.py` itself) contains a statement-level import of
    `portable.worlds` or anything inside it, in any spelling: plain
    `import portable.worlds[...]`, `from portable.worlds import ...`,
    `from portable import worlds`, or a relative import of either
    (`from . import worlds`, `from .. import worlds`, `from
    ..worlds import buttons`, resolved against `containing_package`).
    Parses the file's AST (fix round 1, minor 4) rather than a regex, so
    a split-across-parentheses or otherwise unusually formatted import
    is still caught.
    """

    tree = ast.parse(file_path.read_text(encoding="utf-8"), filename=str(file_path))
    parts = containing_package.split(".") if containing_package else []

    def resolved_prefix(level: int, module: str | None) -> str:
        if level == 0:
            return module or ""
        n = len(parts) - (level - 1)
        base_parts = parts[: n] if n >= 0 else []
        base = ".".join(base_parts)
        if module:
            return f"{base}.{module}" if base else module
        return base

    def hits(candidate: str) -> bool:
        return candidate == "portable.worlds" or candidate.startswith("portable.worlds.")

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if hits(alias.name):
                    return True
        elif isinstance(node, ast.ImportFrom):
            prefix = resolved_prefix(node.level, node.module)
            if prefix and hits(prefix):
                return True
            for alias in node.names:
                if alias.name == "*":
                    continue
                candidate = f"{prefix}.{alias.name}" if prefix else alias.name
                if hits(candidate):
                    return True
    return False


def test_core_imports_no_world():
    root = Path(__file__).resolve().parents[1]  # portable/
    targets = [(f, "portable.core") for f in sorted((root / "core").glob("*.py"))]
    targets.append((root / "agent.py", "portable"))

    offenders = [str(f) for f, pkg in targets if _imports_portable_worlds(f, pkg)]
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
    two bodies have different sense widths), so this test also exercises
    that `_replay_update` picks the sampled step's own bundle.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(5))
    body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)  # 6 senses, 1 need
    body2 = _SizedBody(n_senses=1, n_needs=1, n_actions=1, life=500)

    run_life(agent, body1, seed=1, learn=True, max_steps=20)
    id1 = agent.attach(body1)
    bundle1 = agent._bundles[id1]
    head_before = {k: v.copy() for k, v in bundle1.head.params.items()}

    run_life(agent, body2, seed=2, learn=True, max_steps=20)

    head_after = bundle1.head.params
    changed = any(not np.array_equal(head_before[k], head_after[k]) for k in head_before)
    assert changed, "body1's own NeedHead should keep learning through replay while body2 is attached"


def test_switch_bodies_both_directions():
    """6/1/5 -> 3/2/2 -> back to the first body *object* (Task 10 fix
    round 1 controller message): several act/learn steps each way, no
    exceptions, finite metrics from a further life on each body
    afterward. Replay through both bodies' bundles keeps working --
    exercised implicitly by every `learn()` call's `cfg.replay_batch`
    replay updates, which by the third leg are sampling from a buffer
    holding both bodies' steps.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(7))
    body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)  # 6 senses, 1 need, 5 actions
    body2 = _SizedBody(n_senses=3, n_needs=2, n_actions=2, life=500)

    def _drive(body, seed, n_steps):
        agent.attach(body)
        obs = body.reset(seed)
        for i in range(n_steps):
            a = agent.act(obs)
            obs2 = body.step(a)
            agent.learn(obs, a, obs2)
            obs = obs2
            if obs2.done:
                obs = body.reset(seed + 1000 + i)

    _drive(body1, seed=1, n_steps=20)
    _drive(body2, seed=2, n_steps=20)
    _drive(body1, seed=3, n_steps=20)  # back to the first body object

    assert len(agent.replay) > 0

    m1 = run_life(agent, body1, seed=10, learn=True, max_steps=50)
    m2 = run_life(agent, body2, seed=11, learn=True, max_steps=50)

    for m in (m1, m2):
        assert m["steps"] > 0
        assert np.isfinite(m["felt_mean"])
        assert np.isfinite(m["model_err"])
        assert np.isfinite(m["lp_mean"])


def test_learn_false_changes_no_params():
    """Fix round 1 (minor 3): strengthened to also snapshot
    `encoder.slow`, every adapter's `slow_inp`, the learning-progress
    prototypes and both heads' reliability tables, and to run the
    non-learning life right after a learning one on the same agent and
    body, not from a freshly-constructed agent -- so this is a genuine
    "learning turned off" check, not just "an untouched agent stays
    untouched".
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(6))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    run_life(agent, body, seed=1, learn=True, max_steps=150)

    bundle = agent._bundles[agent._attached_id]
    core_modules = [agent.encoder.gru, agent.model, agent.baseline, agent.value]
    body_modules = [bundle.adapter, bundle.head, bundle.baseline_head]

    before_params = _snapshot(core_modules + body_modules)
    before_slow_gru = {k: v.copy() for k, v in agent.encoder.slow["gru"].items()}
    before_slow_inp = {k: v.copy() for k, v in bundle.adapter.slow_inp.items()}
    before_protos = [None if p is None else p.copy() for p in bundle.lp._protos]
    before_reliability = dict(bundle.head._reliability)
    before_baseline_reliability = dict(bundle.baseline_head._reliability)
    replay_len_before = len(agent.replay)

    m = run_life(agent, body, seed=2, learn=False, max_steps=300)

    after_params = _snapshot(core_modules + body_modules)
    after_slow_gru = agent.encoder.slow["gru"]
    after_slow_inp = bundle.adapter.slow_inp
    after_protos = bundle.lp._protos
    after_reliability = bundle.head._reliability
    after_baseline_reliability = bundle.baseline_head._reliability

    assert _all_unchanged(before_params, after_params), "learn=False must change no parameter"
    for k in before_slow_gru:
        assert np.array_equal(before_slow_gru[k], after_slow_gru[k]), "encoder.slow must not move"
    for k in before_slow_inp:
        assert np.array_equal(before_slow_inp[k], after_slow_inp[k]), "adapter.slow_inp must not move"
    assert len(before_protos) == len(after_protos)
    for bp, ap in zip(before_protos, after_protos):
        if bp is None:
            assert ap is None
        else:
            assert np.array_equal(bp, ap)
    assert before_reliability == after_reliability
    assert before_baseline_reliability == after_baseline_reliability
    assert len(agent.replay) == replay_len_before

    assert len(agent.encoder._window) == 0
    assert len(agent.encoder.gru.tape) == 0
    assert np.isnan(m["model_err"])
    assert m["lp_mean"] == 0.0


def test_act_before_attach_raises():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(8))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    obs = body.reset(seed=0)

    with pytest.raises(RuntimeError):
        agent.act(obs)


def test_learn_while_not_learning_raises():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(9))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    agent.attach(body)
    obs = body.reset(seed=0)
    agent.learning = False
    a = agent.act(obs)
    obs2 = body.step(a)

    with pytest.raises(RuntimeError):
        agent.learn(obs, a, obs2)
