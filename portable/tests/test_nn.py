"""Gradient checks for the neural primitives (portable/core/nn.py, Task 3).

Every analytic gradient is checked against a central-difference numeric
gradient of a scalar loss. The loss is always a linear functional of the
module's output with a fixed random coefficient vector `dy` (or `g_t` per
step for the GRU): `L = sum(dy * y)`, so `dL/dy == dy` exactly, matching the
`backward(dy)` / `backward_through_time(dh_list)` convention precisely. If
`backward` has a bug (wrong transpose, wrong gate, missing term), the
analytic gradient it returns will disagree with the numeric one regardless
of `L` being linear in the output -- what is being checked is `backward`
itself, not the trivial linearity of `L`.
"""

import numpy as np

from portable.core.nn import GRU, MLP, Adam, Linear, n_params

EPS = 1e-6


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


def _numeric_grad_inplace(arr: np.ndarray, loss_fn, eps: float = EPS) -> np.ndarray:
    """Central-difference gradient of `loss_fn()` w.r.t. every entry of
    `arr`, perturbing `arr` in place (so `loss_fn` must read the live value,
    e.g. by closing over the same array object). Restores `arr` exactly.
    """

    grad = np.zeros_like(arr, dtype=np.float64)
    it = np.nditer(arr, flags=["multi_index"])
    for _ in it:
        idx = it.multi_index
        orig = arr[idx]
        arr[idx] = orig + eps
        f_plus = loss_fn()
        arr[idx] = orig - eps
        f_minus = loss_fn()
        arr[idx] = orig
        grad[idx] = (f_plus - f_minus) / (2 * eps)
    return grad


def _assert_allclose_rel(analytic: np.ndarray, numeric: np.ndarray, label: str):
    analytic = np.asarray(analytic, dtype=np.float64)
    numeric = np.asarray(numeric, dtype=np.float64)
    assert analytic.shape == numeric.shape, label
    for a, n in zip(analytic.ravel(), numeric.ravel()):
        err = _rel_err(float(a), float(n))
        assert err < 1e-5, f"{label}: analytic={a} numeric={n} rel_err={err}"


def test_linear_gradcheck():
    rng = np.random.default_rng(0)
    lin = Linear(4, 3, rng)
    x = rng.standard_normal(4)
    dy = rng.standard_normal(3)

    lin.zero_grad()
    lin.forward(x)
    dx = lin.backward(dy)

    def loss():
        return float(np.dot(dy, lin.forward(x)))

    _assert_allclose_rel(dx, _numeric_grad_inplace(x, loss), "dx")
    for name in ("W", "b"):
        _assert_allclose_rel(
            lin.grads[name], _numeric_grad_inplace(lin.params[name], loss), name
        )


def test_mlp_gradcheck():
    rng = np.random.default_rng(1)
    mlp = MLP([4, 5, 3, 2], rng)
    x = rng.standard_normal(4)
    dy = rng.standard_normal(2)

    mlp.zero_grad()
    mlp.forward(x)
    dx = mlp.backward(dy)

    def loss():
        return float(np.dot(dy, mlp.forward(x)))

    _assert_allclose_rel(dx, _numeric_grad_inplace(x, loss), "dx")
    for name in mlp.params:
        _assert_allclose_rel(
            mlp.grads[name], _numeric_grad_inplace(mlp.params[name], loss), name
        )


def test_gru_bptt_gradcheck():
    rng = np.random.default_rng(2)
    n_in, n_h, n_steps = 3, 4, 5
    gru = GRU(n_in, n_h, rng)
    x_list = [rng.standard_normal(n_in) for _ in range(n_steps)]
    g_list = [rng.standard_normal(n_h) for _ in range(n_steps)]
    h0 = rng.standard_normal(n_h)

    def run_forward():
        gru.clear_tape()
        h = h0
        hs = []
        for x in x_list:
            h = gru.step(x, h)
            hs.append(h)
        return hs

    hs = run_forward()
    gru.zero_grad()
    dx_list = gru.backward_through_time(g_list)

    def loss():
        hs = run_forward()
        return float(sum(np.dot(g, h) for g, h in zip(g_list, hs)))

    assert len(dx_list) == n_steps
    for t in range(n_steps):
        _assert_allclose_rel(
            dx_list[t], _numeric_grad_inplace(x_list[t], loss), f"dx[{t}]"
        )

    for name in gru.params:
        _assert_allclose_rel(
            gru.grads[name], _numeric_grad_inplace(gru.params[name], loss), name
        )


def test_adam_reduces_quadratic():
    rng = np.random.default_rng(3)
    lin = Linear(5, 3, rng)
    x = rng.standard_normal(5)
    y_target = rng.standard_normal(3)
    adam = Adam([lin], lr=0.05)

    loss = None
    for _ in range(2000):
        lin.zero_grad()
        pred = lin.forward(x)
        diff = pred - y_target
        loss = float(np.dot(diff, diff))
        lin.backward(2.0 * diff)
        adam.step()

    assert loss < 1e-6


def test_zero_grad_clears_accumulated_grads():
    rng = np.random.default_rng(4)
    lin = Linear(3, 2, rng)
    lin.forward(rng.standard_normal(3))
    lin.backward(rng.standard_normal(2))
    assert np.any(lin.grads["W"] != 0.0)
    lin.zero_grad()
    for g in lin.grads.values():
        assert np.all(g == 0.0)


def test_n_params_counts_every_array():
    rng = np.random.default_rng(5)
    lin = Linear(4, 3, rng)  # 4*3 + 3 = 15
    mlp = MLP([4, 5, 2], rng)  # (4*5+5) + (5*2+2) = 25 + 12 = 37
    gru = GRU(3, 4, rng)  # 9 matrices/vectors: 3*(3*4) + 3*(4*4) + 3*4 = 36+48+12=96
    assert n_params([lin]) == 15
    assert n_params([mlp]) == 37
    assert n_params([gru]) == 96
    assert n_params([lin, mlp, gru]) == 15 + 37 + 96
