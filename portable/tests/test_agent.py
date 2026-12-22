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

Plus, per the portable-brain v1.1 plan, Task 3 (curiosity wiring; design
section 14): `agent.baseline` (the action-blind `ActionModel` that existed
only for v1's curiosity) and each bundle's `baseline_head` are gone,
replaced by a per-body `ProgressHeads` pair and the rewritten
`LearningProgress`:
- `test_bundle_has_heads_no_baseline` -- the agent has no `baseline`
  attribute and a fresh bundle has `heads` (a `ProgressHeads`), not
  `baseline_head`.
- `test_curiosity_fires_in_button_world` -- the integration check the
  final review asked for: over 3,000 learning steps of one ButtonWorld,
  for two fixed seeds, at least one step's learning-progress signal
  (`agent.last_lp_sig`) is `> 0`. Per controller ruling R2, a failure here
  after an honest implementation is reported as a design finding
  (`DONE_WITH_CONCERNS`), never tuned away.
- `test_untried_bonus_reaches_planner` -- with a stub `LearningProgress`
  whose `bonus` is huge for one action, `act` picks that action; with
  `learning` off, the stub's `bonus`/`region` are never even called.
- `test_switch_bodies_keeps_separate_progress` -- two bodies: each bundle
  has its own `heads` and `lp`, and the second body's `lp.max_felt`
  starts at 0 regardless of what the first body felt.

All tests use `max_steps` to keep this file's own run time well under
the ~60s budget (ruling R18); the measured time per step is reported
separately (not asserted here), in the Task 10 report (and, for Task
3's wiring, the Task 3 report).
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
from portable.core.heads import ProgressHeads
from portable.core.progress import LearningProgress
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

    core_modules = [agent.encoder.gru, agent.model, agent.value]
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
    minor 5). Portable-brain v1.1, Task 3: `agent.baseline` (the
    action-blind `ActionModel` that existed only for v1's curiosity) is
    gone, so the core is just gru 3,384 + model 2,560 + value 833 = 6,777
    (was 9,337 with the baseline's own 2,560 included).
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(42))

    core_n = nn_mod.n_params([agent.encoder.gru, agent.model, agent.value])
    assert core_n == 6777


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
    prototypes and the need head's reliability table, and to run the
    non-learning life right after a learning one on the same agent and
    body, not from a freshly-constructed agent -- so this is a genuine
    "learning turned off" check, not just "an untouched agent stays
    untouched". Portable-brain v1.1, Task 3: `bundle.baseline_head` is
    gone; `bundle.heads` (the two `ProgressHeads` predictors) is snapshotted
    in its place, and `lp.max_felt` is checked alongside the prototypes
    since curiosity now also lives on `lp`.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(6))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    run_life(agent, body, seed=1, learn=True, max_steps=150)

    bundle = agent._bundles[agent._attached_id]
    core_modules = [agent.encoder.gru, agent.model, agent.value]
    body_modules = [bundle.adapter, bundle.head, bundle.heads.action, bundle.heads.blind]

    before_params = _snapshot(core_modules + body_modules)
    before_slow_gru = {k: v.copy() for k, v in agent.encoder.slow["gru"].items()}
    before_slow_inp = {k: v.copy() for k, v in bundle.adapter.slow_inp.items()}
    before_protos = [None if p is None else p.copy() for p in bundle.lp._protos]
    before_reliability = dict(bundle.head._reliability)
    before_max_felt = bundle.lp.max_felt
    replay_len_before = len(agent.replay)

    m = run_life(agent, body, seed=2, learn=False, max_steps=300)

    after_params = _snapshot(core_modules + body_modules)
    after_slow_gru = agent.encoder.slow["gru"]
    after_slow_inp = bundle.adapter.slow_inp
    after_protos = bundle.lp._protos
    after_reliability = bundle.head._reliability
    after_max_felt = bundle.lp.max_felt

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
    assert before_max_felt == after_max_felt
    assert len(agent.replay) == replay_len_before

    assert len(agent.encoder._window) == 0
    assert len(agent.encoder.gru.tape) == 0
    assert np.isnan(m["model_err"])
    assert m["lp_mean"] == 0.0


def test_agent_determinism_with_body_switch():
    """Finding I5a (final review): two fresh agents built and driven the
    same way, including one switch to a second body object and back to
    the first, must give identical `run_life` metric dicts and identical
    core weights at the end -- the determinism the global constraint
    promises ("every random draw comes from a `np.random.Generator`
    passed in; same seed -> same numbers") at the whole-agent level, not
    just inside one module.
    """

    def _build_and_run():
        cfg = Config()
        agent = Agent(cfg, np.random.default_rng(100))
        body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
        body2 = _SizedBody(n_senses=3, n_needs=2, n_actions=2, life=500)

        m1 = run_life(agent, body1, seed=1, learn=True, max_steps=80)
        m2 = run_life(agent, body2, seed=2, learn=True, max_steps=80)  # switch
        m3 = run_life(agent, body1, seed=3, learn=True, max_steps=80)  # switch back
        return agent, (m1, m2, m3)

    agent_a, metrics_a = _build_and_run()
    agent_b, metrics_b = _build_and_run()

    assert metrics_a == metrics_b, "identical runs must give bit-identical run_life metrics"

    core_a = [agent_a.encoder.gru, agent_a.model, agent_a.value]
    core_b = [agent_b.encoder.gru, agent_b.model, agent_b.value]
    for mod_a, mod_b in zip(core_a, core_b):
        for k in mod_a.params:
            assert np.array_equal(mod_a.params[k], mod_b.params[k]), (
                f"core module parameter {k!r} diverged between identical runs"
            )

    bundle_a = agent_a._bundles[agent_a._attached_id]
    bundle_b = agent_b._bundles[agent_b._attached_id]
    for k in bundle_a.adapter.params:
        assert np.array_equal(bundle_a.adapter.params[k], bundle_b.adapter.params[k])
    for k in bundle_a.heads.action.params:
        assert np.array_equal(bundle_a.heads.action.params[k], bundle_b.heads.action.params[k])
    for k in bundle_a.heads.blind.params:
        assert np.array_equal(bundle_a.heads.blind.params[k], bundle_b.heads.blind.params[k])
    assert bundle_a.lp.max_felt == bundle_b.lp.max_felt


def test_learn_z_after_matches_next_act_h():
    """Finding I5b (final review), the time-pairing property: after
    `a = agent.act(obs)`, `obs2 = body.step(a)`, `agent.learn(obs, a,
    obs2)`, the `z_after` that `learn` computed (exposed via the
    `agent.last_z_after` test hook, see `Agent.__init__`'s docstring)
    must equal the `h` that the very next `agent.act(obs2)` call
    produces -- both are the same encoder equations over the same
    inputs (`obs2.senses`, action `a`, the same `dneeds`, starting from
    the same `h`) under the same fast weights, since nothing between
    the two calls trains the encoder.

    Checked at the top of each loop iteration (that iteration's own
    `act(obs)` call *is* "the next act" for the previous iteration's
    `learn`), never by calling `act` twice on the same observation,
    which would double-step the encoder's window and recurrent state.
    Skipped across a life boundary (a `body.reset` after `done`), since
    the agent is never told a life ended (global constraint: "the agent
    has no reset") and the next observation there is a fresh reset, not
    the `obs2` `learn` just used -- the pairing only holds within one
    continuous trajectory.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(13))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    agent.attach(body)

    obs = body.reset(seed=0)
    pending_z_after = None
    checks_done = 0
    for _ in range(30):
        a = agent.act(obs)
        if pending_z_after is not None:
            assert np.array_equal(pending_z_after, agent.h), (
                "learn()'s z_after must equal the h the next act(obs2) call produces"
            )
            checks_done += 1

        obs2 = body.step(a)
        agent.learn(obs, a, obs2)
        pending_z_after = agent.last_z_after

        obs = obs2
        if obs2.done:
            obs = body.reset(seed=1)
            pending_z_after = None  # a fresh reset's obs is not obs2

    assert checks_done >= 20, f"only {checks_done} pairing checks actually ran"


def test_act_before_attach_raises():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(8))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    obs = body.reset(seed=0)

    with pytest.raises(RuntimeError):
        agent.act(obs)


def test_replay_update_missing_bundle_raises():
    """Finding M5 (final review): `Agent._replay_update` used to return
    silently when a sampled step's body id had no bundle; it must now
    raise a clear `RuntimeError` instead, so a malformed or corrupted
    replay step is never swallowed in silence.
    """

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(12))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    agent.attach(body)

    obs = body.reset(seed=0)
    needs = np.asarray(obs.needs, dtype=np.float64)
    fake_step = {
        "senses": np.asarray(obs.senses, dtype=np.float64),
        "prev_action": None,
        "dneeds_in": np.zeros_like(needs),
        "h_prev": agent.h.copy(),
        "action": 0,
        "needs": needs,
        "next_senses": np.asarray(obs.senses, dtype=np.float64),
        "next_needs": needs,
        "body": -999,  # no bundle was ever created for this id
    }

    with pytest.raises(RuntimeError):
        agent._replay_update(fake_step)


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


# ----------------------------------------------------------------------
# Portable-brain v1.1, Task 3: curiosity wiring (progress heads, felt pull)
# ----------------------------------------------------------------------


def test_bundle_has_heads_no_baseline():
    """`Agent` no longer has a `baseline` (the action-blind `ActionModel`
    that existed only for v1's curiosity), and a fresh body bundle has
    `heads` (a `ProgressHeads`), not `baseline_head`."""

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(20))
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    agent.attach(body)

    assert not hasattr(agent, "baseline")

    bundle = agent._bundles[agent._attached_id]
    assert not hasattr(bundle, "baseline_head")
    assert isinstance(bundle.heads, ProgressHeads)
    assert isinstance(bundle.lp, LearningProgress)
    # n_out = n_senses + n_needs for this body (6 + 1).
    assert bundle.heads.n_out == body.n_senses + body.n_needs


def test_curiosity_fires_in_button_world():
    """The integration check the final review asked for: over 3,000
    learning steps of one ButtonWorld, for two fixed seeds, at least one
    step's learning-progress signal (`agent.last_lp_sig`) must be > 0.

    Controller ruling R2: if this fails after an honest implementation,
    report `DONE_WITH_CONCERNS` with the measured numbers (steps with
    lp_sig > 0, visits per (region, action), and how many keys reached
    40 visits) -- a design finding, never something to tune away.
    """

    for seed in (0, 1):
        cfg = Config()
        agent = Agent(cfg, np.random.default_rng(seed))
        body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
        agent.attach(body)

        obs = body.reset(seed=seed)
        steps_with_signal = 0
        max_signal = 0.0
        signal_keys: set[tuple[int, int]] = set()
        visit_counts: dict[tuple[int, int], int] = {}

        for i in range(3000):
            a = agent.act(obs)
            region = agent.region
            obs2 = body.step(a)
            agent.learn(obs, a, obs2)
            lp_sig = agent.last_lp_sig

            if region is not None:
                key = (region, a)
                visit_counts[key] = visit_counts.get(key, 0) + 1
                if lp_sig > 0.0:
                    steps_with_signal += 1
                    max_signal = max(max_signal, lp_sig)
                    signal_keys.add(key)

            obs = obs2
            if obs2.done:
                obs = body.reset(seed=seed + 1000 + i)

        keys_at_40 = sum(1 for v in visit_counts.values() if v >= 40)
        assert steps_with_signal > 0, (
            f"seed {seed}: no step had lp_sig > 0 over 3000 steps "
            f"(keys reaching >= 40 visits: {keys_at_40}/{len(visit_counts)}, "
            f"max visit count: {max(visit_counts.values()) if visit_counts else 0})"
        )
        assert max_signal > 0.0
        assert len(signal_keys) >= 1


class _StubLP:
    """A minimal stand-in for `LearningProgress` with the same two
    methods `act` calls (`region`, `bonus`): a fixed region and a bonus
    that is huge for one chosen action, zero otherwise. Records every
    `bonus` call so a test can check whether the planner ever asked for
    one at all (never, when the agent is not learning)."""

    def __init__(self, favored_action: int, bonus_value: float):
        self.favored_action = favored_action
        self.bonus_value = bonus_value
        self.region_calls = 0
        self.bonus_calls: list[tuple[int, int]] = []

    def region(self, z_slow: np.ndarray) -> int:
        self.region_calls += 1
        return 0

    def bonus(self, region: int, a: int) -> float:
        self.bonus_calls.append((region, a))
        return self.bonus_value if a == self.favored_action else 0.0


def test_untried_bonus_reaches_planner():
    """With a stub `LearningProgress` whose `bonus` is huge for one
    action, `act` picks that action (the bonus reaches the planner
    through `lp_bonus`, exactly as ruling R18/the Task 3 brief specify).
    With `learning` off, the stub's `region`/`bonus` are never even
    called -- curiosity is skipped outright, not merely zeroed."""

    cfg = Config()
    body = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    favored = 3

    agent = Agent(cfg, np.random.default_rng(21))
    agent.attach(body)
    bundle = agent._bundles[agent._attached_id]
    stub = _StubLP(favored_action=favored, bonus_value=1e6)
    bundle.lp = stub

    obs = body.reset(seed=0)
    a = agent.act(obs)
    assert a == favored
    assert stub.region_calls >= 1
    assert stub.bonus_calls, "the planner never asked the stub for a bonus"

    agent2 = Agent(cfg, np.random.default_rng(22))
    agent2.attach(body)
    bundle2 = agent2._bundles[agent2._attached_id]
    stub2 = _StubLP(favored_action=favored, bonus_value=1e6)
    bundle2.lp = stub2
    agent2.learning = False

    obs2 = body.reset(seed=1)
    agent2.act(obs2)
    assert stub2.region_calls == 0
    assert stub2.bonus_calls == []


def test_switch_bodies_keeps_separate_progress():
    """Each body bundle has its own `heads` and `lp`, never shared with
    another body (Review Focus 4): switching to a second body gets a
    fresh `ProgressHeads`/`LearningProgress` pair, and the new body's
    `lp.max_felt` starts at 0 regardless of what the first body felt."""

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(23))
    body1 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
    body2 = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)

    id1 = agent.attach(body1)
    run_life(agent, body1, seed=1, learn=True, max_steps=400)
    bundle1 = agent._bundles[id1]

    id2 = agent.attach(body2)
    bundle2 = agent._bundles[id2]

    assert id2 != id1
    assert bundle2.heads is not bundle1.heads
    assert bundle2.lp is not bundle1.lp
    assert bundle1.lp.max_felt > 0.0
    assert bundle2.lp.max_felt == 0.0

    # Drive the second body a little; its own max_felt may rise, but
    # the first body's bundle (and its max_felt) must stay untouched.
    first_max_felt = bundle1.lp.max_felt
    run_life(agent, body2, seed=2, learn=True, max_steps=200)
    assert bundle1.lp.max_felt == first_max_felt
    assert agent._bundles[id1] is bundle1


def test_terminal_mask_fires_on_death_not_truncation():
    """`Agent.learn` must mark `terminal=True` in replay only on bodily
    failure (`obs2.done and max(needs) >= 1.0 - 1e-9`), not on time-limit
    truncation, while keeping `h`, `z`, and `replay` continuous across lives."""

    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(31))
    body = _SizedBody(n_senses=3, n_needs=1, n_actions=2, life=2)
    agent.attach(body)

    # Life 1: time-limit truncation (done=True, need < 1.0) -> terminal=False
    obs = body.reset(0)
    for _ in range(2):
        a = agent.act(obs)
        obs2 = body.step(a)
        agent.learn(obs, a, obs2)
        obs = obs2
    assert obs.done is True and float(np.max(obs.needs)) < 1.0 - 1e-9
    assert agent.replay._recent[-1]["step"]["terminal"] is False

    # Life 2: bodily failure (done=True, need == 1.0) -> terminal=True
    from portable.body import Obs
    obs_prev = body.reset(1)
    _ = agent.act(obs_prev)
    obs_dead = Obs(senses=obs_prev.senses, needs=np.array([1.0]), done=True)
    agent.learn(obs_prev, 0, obs_dead)
    assert agent.replay._recent[-1]["step"]["terminal"] is True
