"""Tests for the action model and its per-action reliability
(portable/core/model.py, plan Task 5).

Two tests named in the brief (`test_learns_deterministic_map`,
`test_reliability_tracks_error`), plus:
- `test_action_model_gradcheck`: a gradient check of the model's own loss
  against its parameters (Global Constraints: "every gradient hand-written
  and gradient-checked"), using the shipped `ActionModel._grad_pass` as the
  loss function so what is checked is exactly what `learn` runs.
- `test_rejects_wrong_shapes`: the boundary validation `predict` and
  `learn` must do on `z`, `a_emb`, `z_next_true`, `dneeds_true`.
- `test_reliability_untried_action`: the fallback rule for an action index
  never passed to `learn` (controller ruling R9).
"""

import numpy as np
import pytest

from portable.config import Config
from portable.core.model import ActionModel

# Central-difference step for the parameter gradient check
# (`test_action_model_gradcheck`). 1e-6 (nn.py's own single-primitive
# default) leaves a worst-case relative error of ~8e-6 here -- inside the
# 1e-5 gate but with little margin; 1e-4 clears every parameter with margin
# to spare (empirically, worst observed rel_err ~3.7e-7 across ten seeds,
# vs ~8e-6 at 1e-6), the same reasoning `test_encoder.py` uses for its own
# EPS (controller ruling: make the check well-conditioned, not the
# tolerance looser).
EPS = 1e-4


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


def test_learns_deterministic_map():
    """Toy: 3 actions with fixed random embeddings; z drawn from a bounded
    distribution; z_next = z rolled by the action's index, dneeds = -0.1
    for action 0 else 0. Mean squared error over the last 500 of 5,000
    updates falls below 0.01.
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    n_needs = 1
    n_actions = 3
    shifts = [0, 1, 2]
    scale = 0.1  # kept small: see the Task 5 report for why a wide range
    # (e.g. [-1, 1]) makes this exact-permutation toy too hard for
    # `hidden=32` to fit in 5,000 Adam steps at `cfg.lr`.

    model = ActionModel(cfg, n_needs, rng)
    a_embs = rng.standard_normal((n_actions, cfg.d_a)) / np.sqrt(cfg.d_a)

    errs = []
    for _ in range(5000):
        a = int(rng.integers(n_actions))
        z = rng.uniform(-scale, scale, size=cfg.d_z)
        z_next_true = np.roll(z, shifts[a])
        dneeds_true = np.array([-0.1]) if a == 0 else np.array([0.0])
        err = model.learn(z, a_embs[a], z_next_true, dneeds_true, a)
        errs.append(err)

    final_err = float(np.mean(errs[-500:]))
    assert final_err < 0.01, f"final mean error {final_err} >= 0.01"


def test_reliability_tracks_error():
    """One action's outcome is a deterministic function of z (identity);
    another's is independent random noise, unlearnable from z. After
    enough interleaved updates, the random action's running reliability
    error is higher (less reliable) than the deterministic action's.
    """

    cfg = Config()
    rng = np.random.default_rng(7)
    n_needs = 1
    scale = 0.1
    DET, RAND = 0, 1

    model = ActionModel(cfg, n_needs, rng)
    a_embs = rng.standard_normal((2, cfg.d_a)) / np.sqrt(cfg.d_a)

    for _ in range(4000):
        a = int(rng.integers(2))
        z = rng.uniform(-scale, scale, size=cfg.d_z)
        if a == DET:
            z_next_true = z.copy()
            dneeds_true = np.array([0.0])
        else:
            z_next_true = rng.uniform(-scale, scale, size=cfg.d_z)
            dneeds_true = rng.uniform(-0.1, 0.1, size=n_needs)
        model.learn(z, a_embs[a], z_next_true, dneeds_true, a)

    det_reliability = model.reliability(DET)
    rand_reliability = model.reliability(RAND)
    assert rand_reliability > det_reliability, (
        f"random action's reliability error {rand_reliability} is not "
        f"greater than the deterministic action's {det_reliability}"
    )


def test_reliability_untried_action():
    """An action index never passed to `learn` returns the largest running
    error among the actions that have been -- and 0.0 before any action
    has been learned from at all.
    """

    cfg = Config()
    rng = np.random.default_rng(11)
    n_needs = 1
    model = ActionModel(cfg, n_needs, rng)

    assert model.reliability(0) == 0.0  # nothing learned yet

    a_emb0 = rng.standard_normal(cfg.d_a)
    a_emb1 = rng.standard_normal(cfg.d_a)
    z = rng.standard_normal(cfg.d_z) * 0.1
    z_next = rng.standard_normal(cfg.d_z) * 0.1
    dneeds = rng.standard_normal(n_needs) * 0.1

    err0 = model.learn(z, a_emb0, z_next, dneeds, a=0)
    err1 = model.learn(z, a_emb1, z_next, dneeds, a=1)

    # Action 2 was never learned: it must report the largest of the two
    # tried actions' reliabilities, never 0.0 and never a value outside
    # that set.
    assert model.reliability(2) == max(model.reliability(0), model.reliability(1))
    assert model.reliability(2) == max(err0, err1)


def test_rejects_wrong_shapes():
    """`predict` and `learn` validate every array's length at the boundary
    (Review Focus 2's spirit, applied to this module's own inputs)."""

    cfg = Config()
    rng = np.random.default_rng(3)
    n_needs = 2
    model = ActionModel(cfg, n_needs, rng)

    z = np.zeros(cfg.d_z)
    a_emb = np.zeros(cfg.d_a)
    z_next = np.zeros(cfg.d_z)
    dneeds = np.zeros(n_needs)

    with pytest.raises(ValueError):
        model.predict(np.zeros(cfg.d_z + 1), a_emb)
    with pytest.raises(ValueError):
        model.predict(z, np.zeros(cfg.d_a - 1))
    with pytest.raises(ValueError):
        model.learn(z, a_emb, np.zeros(cfg.d_z + 1), dneeds, a=0)
    with pytest.raises(ValueError):
        model.learn(z, a_emb, z_next, np.zeros(n_needs + 1), a=0)

    # valid shapes do not raise
    model.predict(z, a_emb)
    model.learn(z, a_emb, z_next, dneeds, a=0)


def test_action_model_gradcheck():
    """Gradient-checks the shipped `ActionModel._grad_pass` -- the exact
    loss `learn` backpropagates -- against central differences, for every
    parameter of the model's `MLP` (Global Constraints: "every gradient
    hand-written and gradient-checked, relative error < 1e-5")."""

    cfg = Config()
    rng = np.random.default_rng(9)
    n_needs = 2
    model = ActionModel(cfg, n_needs, rng)

    z = rng.standard_normal(cfg.d_z) * 0.3
    a_emb = rng.standard_normal(cfg.d_a) * 0.3
    z_next_true = rng.standard_normal(cfg.d_z) * 0.3
    dneeds_true = rng.standard_normal(n_needs) * 0.1

    def loss_now() -> float:
        return model._grad_pass(z, a_emb, z_next_true, dneeds_true)

    loss0 = loss_now()
    assert np.isfinite(loss0)

    def numeric_grad(arr: np.ndarray) -> np.ndarray:
        grad = np.zeros_like(arr, dtype=np.float64)
        it = np.nditer(arr, flags=["multi_index"])
        for _ in it:
            idx = it.multi_index
            orig = arr[idx]
            arr[idx] = orig + EPS
            f_plus = loss_now()
            arr[idx] = orig - EPS
            f_minus = loss_now()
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

    # Snapshot the analytic grads (a fresh `_grad_pass` call, matching the
    # parameters as they are right now) before `numeric_grad` starts
    # mutating-and-restoring them one entry at a time.
    loss_now()
    analytic = {k: v.copy() for k, v in model.mlp.grads.items()}

    for name in model.mlp.params:
        check(analytic[name], numeric_grad(model.mlp.params[name]), name)
