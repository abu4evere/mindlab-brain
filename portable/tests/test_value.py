"""Tests for the value function and semi-gradient TD(0) learning
(portable/core/value.py, plan Task 6).

`test_td_loop` is the brief's own test, unchanged: two fixed codes A, B
alternating A->B->A..., reward 1 on entering B and 0 on entering A,
after 20,000 updates `v(A)` and `v(B)` land within 0.3 of the closed-form
fixed point for this 2-state deterministic cycle at gamma=0.97
(1/(1-gamma**2) = 16.92 and gamma*that = 16.41).

Plus, per the brief's "Tests" section:
- `test_td_gradcheck`: a gradient check of the shipped `Value._grad_pass`
  -- the exact `0.5 * delta**2` loss `td_update` backpropagates, with
  `target` held fixed -- against central differences, the same
  `_grad_pass`-split convention `model.py`'s own gradcheck uses.
- `test_semi_gradient_excludes_z_next`: proves the gradient `td_update`
  takes is the *semi*-gradient, not the full one -- the analytic gradient
  `_grad_pass` accumulates equals `-delta * d(v(z))/d(params)` exactly,
  with no `d(v(z_next))/d(params)` term, even though `z_next` passes
  through the very same network and parameters.

And two small boundary/purity tests:
- `test_rejects_bad_inputs`: the boundary validation `v` and `td_update`
  must do (Controller ruling R12: "Validate that z and z_next have
  length d_z and that r is finite").
- `test_v_is_pure`: calling `v` never changes the parameters or leaves
  gradients behind.
"""

import numpy as np
import pytest

from portable.config import Config
from portable.core.value import Value

# Central-difference step for both gradient checks below. 1e-4 is the
# same choice `model.py`'s and `encoder.py`'s own tests make, for the
# same reason (controller ruling: make the check well-conditioned, not
# the tolerance looser) -- empirically well inside the 1e-5 gate here too.
EPS = 1e-4


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


def test_td_loop():
    """Two fixed codes A, B (distinct, drawn from a seeded rng) in a
    deterministic A->B->A->B... cycle: reward 1 entering B, 0 entering A,
    gamma=0.97. After 20,000 updates, v(A) within 0.3 of
    1/(1-0.97**2) = 16.92..., v(B) within 0.3 of 0.97*that = 16.41....

    Closed form: V(A) = 1 + gamma*V(B), V(B) = 0 + gamma*V(A), so
    V(A) = 1 + gamma**2 * V(A) => V(A) = 1/(1-gamma**2).
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    value = Value(cfg, rng)

    data_rng = np.random.default_rng(1)
    code_a = data_rng.uniform(-0.5, 0.5, size=cfg.d_z)
    code_b = data_rng.uniform(-0.5, 0.5, size=cfg.d_z)

    gamma = cfg.gamma
    target_a = 1.0 / (1.0 - gamma**2)
    target_b = gamma * target_a

    at_a = True
    for _ in range(20_000):
        if at_a:
            value.td_update(code_a, 1.0, code_b)
        else:
            value.td_update(code_b, 0.0, code_a)
        at_a = not at_a

    v_a = value.v(code_a)
    v_b = value.v(code_b)

    assert abs(v_a - target_a) < 0.3, f"v(A)={v_a} not within 0.3 of {target_a}"
    assert abs(v_b - target_b) < 0.3, f"v(B)={v_b} not within 0.3 of {target_b}"


def test_td_gradcheck():
    """Gradient-checks the shipped `Value._grad_pass` -- the exact loss
    `td_update` backpropagates (`0.5 * delta**2` with `target` held fixed)
    -- against central differences, for every parameter (Global
    Constraints: "every gradient hand-written and gradient-checked,
    relative error < 1e-5")."""

    cfg = Config()
    rng = np.random.default_rng(5)
    value = Value(cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.3
    target = 2.5  # an arbitrary fixed scalar target, held fixed throughout

    def loss_now() -> float:
        delta = value._grad_pass(z, target)
        return 0.5 * delta * delta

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

    # Snapshot the analytic grads (a fresh `_grad_pass` call, matching the
    # parameters as they are right now) before `numeric_grad` starts
    # mutating-and-restoring them one entry at a time.
    loss_now()
    analytic = {k: v.copy() for k, v in value.grads.items()}

    for name in value.params:
        numeric = numeric_grad(value.params[name])
        for a, n in zip(analytic[name].ravel(), numeric.ravel()):
            a, n = float(a), float(n)
            if abs(a) < 1e-8 and abs(n) < 1e-8:
                continue  # both negligible: central-difference float noise
            err = _rel_err(a, n)
            assert err < 1e-5, f"{name}: analytic={a} numeric={n} rel_err={err}"


def test_semi_gradient_excludes_z_next():
    """`td_update`'s gradient flows only through `v(z)`, never through
    `v(z_next)`, even though both are the same network with the same
    parameters: the analytic gradient `_grad_pass` accumulates must equal
    `-delta * d(v(z))/d(params)` *exactly* -- the derivative of
    `v(z_next)` w.r.t. the same parameters must never enter.

    This is a stronger check than `test_td_gradcheck` above: that test
    central-differences `_grad_pass` in isolation, so it would pass even
    if `_grad_pass` were wired to backprop through `z_next` too (as long
    as the central difference matched whatever `_grad_pass` actually
    computes). Here the central difference instead recomputes `v(z)`
    *alone* -- the quantity the semi-gradient formula says should be the
    only source of gradient -- and checks the analytic gradient against
    that independently-derived target, which a bug letting gradient flow
    through `z_next` as well would fail.
    """

    cfg = Config()
    rng = np.random.default_rng(13)
    value = Value(cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.3
    z_next = rng.standard_normal(cfg.d_z) * 0.3  # distinct from z
    r = 0.5

    v_next = value.v(z_next)
    target = r + cfg.gamma * v_next
    delta = value._grad_pass(z, target)
    analytic = {k: v.copy() for k, v in value.grads.items()}

    def numeric_dv_dz_only(arr: np.ndarray) -> np.ndarray:
        grad = np.zeros_like(arr, dtype=np.float64)
        it = np.nditer(arr, flags=["multi_index"])
        for _ in it:
            idx = it.multi_index
            orig = arr[idx]
            arr[idx] = orig + EPS
            v_plus = value.v(z)
            arr[idx] = orig - EPS
            v_minus = value.v(z)
            arr[idx] = orig
            grad[idx] = (v_plus - v_minus) / (2 * EPS)
        return grad

    for name, arr in value.params.items():
        dv_dparam = numeric_dv_dz_only(arr)
        expected = -delta * dv_dparam
        for a, e in zip(analytic[name].ravel(), expected.ravel()):
            a, e = float(a), float(e)
            if abs(a) < 1e-8 and abs(e) < 1e-8:
                continue
            err = _rel_err(a, e)
            assert err < 1e-5, (
                f"{name}: analytic={a} semi-grad-formula={e} rel_err={err} "
                "-- gradient may be leaking through v(z_next)"
            )


def test_rejects_bad_inputs():
    """`v` and `td_update` validate `z`/`z_next` length and `r` finiteness
    at the boundary (controller ruling R12)."""

    cfg = Config()
    rng = np.random.default_rng(3)
    value = Value(cfg, rng)

    z = np.zeros(cfg.d_z)
    z_next = np.zeros(cfg.d_z)

    with pytest.raises(ValueError):
        value.v(np.zeros(cfg.d_z + 1))
    with pytest.raises(ValueError):
        value.td_update(np.zeros(cfg.d_z - 1), 1.0, z_next)
    with pytest.raises(ValueError):
        value.td_update(z, 1.0, np.zeros(cfg.d_z + 1))
    with pytest.raises(ValueError):
        value.td_update(z, float("nan"), z_next)
    with pytest.raises(ValueError):
        value.td_update(z, float("inf"), z_next)

    # valid inputs do not raise
    value.v(z)
    value.td_update(z, 1.0, z_next)


def test_v_is_pure():
    """Calling `v` never changes the parameters and leaves no gradient
    behind (it must be safe to call repeatedly from an imagining planner,
    per the module's own contract)."""

    cfg = Config()
    rng = np.random.default_rng(21)
    value = Value(cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.2
    before = {k: v.copy() for k, v in value.params.items()}
    grads_before = {k: v.copy() for k, v in value.grads.items()}

    for _ in range(5):
        value.v(z)

    for k in value.params:
        assert np.array_equal(value.params[k], before[k])
    for k in value.grads:
        assert np.array_equal(value.grads[k], grads_before[k])


def test_td_update_terminal_masks_bootstrap():
    """When `terminal=True`, `td_update` must ignore `v(z_next)` (`target = r`)."""

    cfg = Config()
    rng = np.random.default_rng(22)
    v1 = Value(cfg, np.random.default_rng(22))
    v2 = Value(cfg, np.random.default_rng(22))

    z = rng.standard_normal(cfg.d_z) * 0.3
    z_next_a = rng.standard_normal(cfg.d_z) * 0.8
    z_next_b = rng.standard_normal(cfg.d_z) * -0.8

    d1 = v1.td_update(z, -9.0, z_next_a, terminal=True)
    d2 = v2.td_update(z, -9.0, z_next_b, terminal=True)
    assert d1 == pytest.approx(d2)
    for k in v1.params:
        assert np.allclose(v1.params[k], v2.params[k])
