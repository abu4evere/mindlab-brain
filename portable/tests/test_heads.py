"""Tests for the per-body progress heads (portable/core/heads.py, plan
v1.1, Task 1): the action-aware predictor and the action-blind predictor
that `LearningProgress` (Task 2) will compare on raw senses+needs, plus
the module-level `explained` fraction.

Follows `test_model.py`'s house style throughout:
- the gradient check (`test_gradcheck_both_heads`) uses `EPS = 1e-4`
  (not `nn.py`'s own `1e-6`; `test_model.py`'s docstring explains why a
  looser finite-difference step, not a looser gate, keeps a product-rule
  check like this one well-conditioned), `rel_err < 1e-5`, a floor only
  where both the analytic and numeric gradient are `< 1e-8`, and snapshots
  the analytic grads from one fresh pass *before* `numeric_grad` starts
  perturbing parameters one entry at a time;
- the two contrast tests (`test_action_head_learns_action_effect`,
  `test_no_action_effect_no_gap`) follow `test_learns_deterministic_map`'s
  R10 shape: a held-out batch of fresh samples never seen during training,
  a toy with a handful of actions and fixed random embeddings drawn from
  this test's own rng, `z ~ U(-1, 1)`.
"""

import numpy as np
import pytest

from portable.config import Config
from portable.core.heads import ProgressHeads, explained

EPS = 1e-4


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


# ----------------------------------------------------------------------
# explained()
# ----------------------------------------------------------------------


def test_explained_zero_sum():
    # Both errors (near-)zero: the sum is at or below the 1e-12 floor,
    # so there is nothing to explain either way -- 0.0, not NaN.
    assert explained(0.0, 0.0) == 0.0
    assert explained(1e-13, 0.0) == 0.0


def test_explained_bounds():
    # Ruling R3: symmetric and bounded in [-1, 1].
    assert explained(0.0, 0.0) == 0.0
    assert explained(0.0, 2.0) == 1.0  # action head perfect, blind head not
    assert explained(2.0, 0.0) == -1.0  # blind head perfect, action head not


def test_explained_ratio():
    # Both errors safely above the floor: the symmetric ratio.
    assert explained(0.5, 1.0) == pytest.approx(1.0 / 3.0)
    assert explained(1.0, 1.0) == pytest.approx(0.0)
    assert explained(0.0, 2.0) == pytest.approx(1.0)


def test_explained_antisymmetric_under_swap():
    # Swapping which head is "action" and which is "blind" flips the
    # sign: explained(a, b) == -explained(b, a).
    for a, b in [(0.3, 0.9), (1.0, 1.0), (0.0, 2.0), (2.0, 0.0), (0.7, 0.1)]:
        assert explained(a, b) == pytest.approx(-explained(b, a))


# ----------------------------------------------------------------------
# score() / learn() purity and bookkeeping
# ----------------------------------------------------------------------


def test_score_is_pure():
    """`score` changes neither head's parameters nor its output, called
    twice on the identical input."""

    cfg = Config()
    rng = np.random.default_rng(1)
    n_out = 3
    heads = ProgressHeads(n_out, cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.1
    a_emb = rng.standard_normal(cfg.d_a) * 0.1
    target = rng.standard_normal(n_out) * 0.1

    params_before = {
        "action": {k: v.copy() for k, v in heads.action.params.items()},
        "blind": {k: v.copy() for k, v in heads.blind.params.items()},
    }

    e1 = heads.score(z, a_emb, target)
    e2 = heads.score(z, a_emb, target)

    assert e1 == e2

    for k, v in heads.action.params.items():
        np.testing.assert_array_equal(v, params_before["action"][k])
    for k, v in heads.blind.params.items():
        np.testing.assert_array_equal(v, params_before["blind"][k])


def test_learn_matches_score_before_update_then_moves_params():
    """`learn`'s returned errors equal what `score` reports *before* the
    call (pre-update errors), and `learn` actually updates both heads'
    parameters."""

    cfg = Config()
    rng = np.random.default_rng(2)
    n_out = 3
    heads = ProgressHeads(n_out, cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.1
    a_emb = rng.standard_normal(cfg.d_a) * 0.1
    target = rng.standard_normal(n_out) * 0.1

    e_action_score, e_blind_score = heads.score(z, a_emb, target)

    action_params_before = {k: v.copy() for k, v in heads.action.params.items()}
    blind_params_before = {k: v.copy() for k, v in heads.blind.params.items()}

    e_action_learn, e_blind_learn = heads.learn(z, a_emb, target)

    assert e_action_learn == pytest.approx(e_action_score)
    assert e_blind_learn == pytest.approx(e_blind_score)

    assert any(
        not np.array_equal(v, action_params_before[k])
        for k, v in heads.action.params.items()
    )
    assert any(
        not np.array_equal(v, blind_params_before[k])
        for k, v in heads.blind.params.items()
    )


def test_shapes_validated():
    """`score` and `learn` validate every array's length, and reject a
    non-finite target."""

    cfg = Config()
    rng = np.random.default_rng(3)
    n_out = 2
    heads = ProgressHeads(n_out, cfg, rng)

    z = np.zeros(cfg.d_z)
    a_emb = np.zeros(cfg.d_a)
    target = np.zeros(n_out)

    with pytest.raises(ValueError):
        heads.score(np.zeros(cfg.d_z + 1), a_emb, target)
    with pytest.raises(ValueError):
        heads.score(z, np.zeros(cfg.d_a - 1), target)
    with pytest.raises(ValueError):
        heads.score(z, a_emb, np.zeros(n_out + 1))
    with pytest.raises(ValueError):
        bad_target = np.zeros(n_out)
        bad_target[0] = np.nan
        heads.score(z, a_emb, bad_target)
    with pytest.raises(ValueError):
        bad_target = np.zeros(n_out)
        bad_target[0] = np.inf
        heads.learn(z, a_emb, bad_target)
    with pytest.raises(ValueError):
        bad_z = np.zeros(cfg.d_z)
        bad_z[0] = np.nan
        heads.score(bad_z, a_emb, target)
    with pytest.raises(ValueError):
        bad_a = np.zeros(cfg.d_a)
        bad_a[0] = np.inf
        heads.learn(z, bad_a, target)

    # valid shapes do not raise
    heads.score(z, a_emb, target)
    heads.learn(z, a_emb, target)


# ----------------------------------------------------------------------
# contrast tests (R10 shape)
# ----------------------------------------------------------------------


def test_action_head_learns_action_effect():
    """Toy: target = z rolled by the action's index (deterministic,
    noise-free). After 5,000 learns on a training stream, the held-out
    action-aware error must be well below the held-out action-blind
    error -- the action head can see which roll happened, the blind head
    cannot.
    """

    cfg = Config()
    n_out = cfg.d_z  # the target is the rolled z itself
    n_actions = 3
    shifts = [0, 1, 2]

    data_rng = np.random.default_rng(0)
    a_embs = data_rng.standard_normal((n_actions, cfg.d_a)) / np.sqrt(cfg.d_a)

    def make_target(z: np.ndarray, a: int) -> np.ndarray:
        return np.roll(z, shifts[a])

    train = [
        (int(data_rng.integers(n_actions)), data_rng.uniform(-1.0, 1.0, size=cfg.d_z))
        for _ in range(5000)
    ]
    held_out = [
        (int(data_rng.integers(n_actions)), data_rng.uniform(-1.0, 1.0, size=cfg.d_z))
        for _ in range(500)
    ]

    heads = ProgressHeads(n_out, cfg, np.random.default_rng(1000))
    for a, z in train:
        heads.learn(z, a_embs[a], make_target(z, a))

    e_action_sum = 0.0
    e_blind_sum = 0.0
    for a, z in held_out:
        e_a, e_b = heads.score(z, a_embs[a], make_target(z, a))
        e_action_sum += e_a
        e_blind_sum += e_b
    e_action = e_action_sum / len(held_out)
    e_blind = e_blind_sum / len(held_out)

    assert e_action < 0.5 * e_blind, (
        f"action {e_action:.5f} not < 0.5x blind {e_blind:.5f} "
        f"(ratio {e_action / e_blind:.3f})"
    )


def test_no_action_effect_no_gap():
    """Toy: target = z plus a fixed-variance noise term entirely
    independent of the action taken. Neither head can see the noise, so
    both should settle at (about) the same held-out error -- the action
    head's extra `a_emb` pathway carries no information correlated with
    the target here, so it must not gain a spurious edge.
    """

    cfg = Config()
    n_out = cfg.d_z
    n_actions = 3
    noise_scale = 0.3

    data_rng = np.random.default_rng(2)
    a_embs = data_rng.standard_normal((n_actions, cfg.d_a)) / np.sqrt(cfg.d_a)

    def sample(rng: np.random.Generator):
        a = int(rng.integers(n_actions))
        z = rng.uniform(-1.0, 1.0, size=cfg.d_z)
        noise = rng.normal(0.0, noise_scale, size=cfg.d_z)
        target = z + noise  # independent of a
        return a, z, target

    train = [sample(data_rng) for _ in range(5000)]
    held_out = [sample(data_rng) for _ in range(500)]

    heads = ProgressHeads(n_out, cfg, np.random.default_rng(3000))
    for a, z, target in train:
        heads.learn(z, a_embs[a], target)

    e_action_sum = 0.0
    e_blind_sum = 0.0
    for a, z, target in held_out:
        e_a, e_b = heads.score(z, a_embs[a], target)
        e_action_sum += e_a
        e_blind_sum += e_b
    e_action = e_action_sum / len(held_out)
    e_blind = e_blind_sum / len(held_out)

    rel_gap = abs(e_action - e_blind) / e_blind
    assert rel_gap < 0.1, (
        f"|{e_action:.5f} - {e_blind:.5f}| / {e_blind:.5f} = {rel_gap:.3f} not < 0.1"
    )


# ----------------------------------------------------------------------
# gradient check
# ----------------------------------------------------------------------


def test_gradcheck_both_heads():
    """Gradient-checks the shipped `_grad_pass_action`/`_grad_pass_blind`
    -- the exact per-head losses `learn` backpropagates -- against central
    differences, for every parameter of both heads (Global Constraints:
    "every gradient hand-written and gradient-checked, relative error <
    1e-5")."""

    cfg = Config()
    rng = np.random.default_rng(9)
    n_out = 2
    heads = ProgressHeads(n_out, cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.3
    a_emb = rng.standard_normal(cfg.d_a) * 0.3
    target = rng.standard_normal(n_out) * 0.3

    def loss_action() -> float:
        return heads._grad_pass_action(z, a_emb, target)

    def loss_blind() -> float:
        return heads._grad_pass_blind(z, target)

    assert np.isfinite(loss_action())
    assert np.isfinite(loss_blind())

    def numeric_grad(arr: np.ndarray, loss_fn) -> np.ndarray:
        grad = np.zeros_like(arr, dtype=np.float64)
        it = np.nditer(arr, flags=["multi_index"])
        for _ in it:
            idx = it.multi_index
            orig = arr[idx]
            arr[idx] = orig + EPS
            f_plus = loss_fn()
            arr[idx] = orig - EPS
            f_minus = loss_fn()
            arr[idx] = orig
            grad[idx] = (f_plus - f_minus) / (2 * EPS)
        return grad

    def check(analytic: np.ndarray, numeric: np.ndarray, label: str) -> None:
        for a, n in zip(np.asarray(analytic).ravel(), np.asarray(numeric).ravel()):
            a, n = float(a), float(n)
            if abs(a) < 1e-8 and abs(n) < 1e-8:
                continue  # both negligible: central-difference float noise
            err = _rel_err(a, n)
            assert err < 1e-5, f"{label}: analytic={a} numeric={n} rel_err={err}"

    # Snapshot the analytic grads (a fresh pass, matching parameters as
    # they are right now) before `numeric_grad` starts mutating-and-
    # restoring them one entry at a time.
    loss_action()
    analytic_action = {k: v.copy() for k, v in heads.action.grads.items()}
    loss_blind()
    analytic_blind = {k: v.copy() for k, v in heads.blind.grads.items()}

    for name in heads.action.params:
        check(analytic_action[name], numeric_grad(heads.action.params[name], loss_action), name)
    for name in heads.blind.params:
        check(analytic_blind[name], numeric_grad(heads.blind.params[name], loss_blind), f"blind.{name}")
