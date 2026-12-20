"""Neural primitives with hand-written gradients (plan v1, Task 3).

NumPy only, float64 throughout, no autograd framework: every `backward`
below is a manual implementation of the chain rule, checked against central
differences in `portable/tests/test_nn.py` (relative error < 1e-5 per
parameter). Every random draw takes an explicit `np.random.Generator`
(Global Constraints: determinism).

Modules (`Linear`, `MLP`, `GRU`) share one small shape of API:
- `params: dict[str, np.ndarray]` and a matching `grads: dict[str, np.ndarray]`
  of the same shapes, zeroed by `zero_grad()`;
- a forward call that caches what `backward` needs, and a `backward` that
  *accumulates* into `self.grads` (so callers must `zero_grad()` first if
  they want a clean step) and returns the gradient w.r.t. the input.

`Adam` optimises a list of such modules in place. `n_params` reports the
total learned numbers across a list of modules (Global Constraints: "the
core's learned numbers total a few thousand").
"""

from __future__ import annotations

import numpy as np


def _sigmoid(a: np.ndarray) -> np.ndarray:
    # Numerically stable logistic, split so neither branch overflows.
    out = np.empty_like(a, dtype=np.float64)
    pos = a >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-a[pos]))
    exp_a = np.exp(a[~pos])
    out[~pos] = exp_a / (1.0 + exp_a)
    return out


class Linear:
    """y = x @ W + b. `x` may be a 1-D vector (n_in,) or a 2-D batch
    (batch, n_in); `y` has the matching shape with n_in replaced by n_out.
    """

    def __init__(self, n_in: int, n_out: int, rng: np.random.Generator):
        self.n_in = n_in
        self.n_out = n_out
        scale = np.sqrt(2.0 / max(1, n_in + n_out))
        self.params: dict[str, np.ndarray] = {
            "W": rng.standard_normal((n_in, n_out)).astype(np.float64) * scale,
            "b": np.zeros(n_out, dtype=np.float64),
        }
        self.grads: dict[str, np.ndarray] = {
            k: np.zeros_like(v) for k, v in self.params.items()
        }
        self._x = None

    def forward(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=np.float64)
        self._x = x
        return x @ self.params["W"] + self.params["b"]

    def backward(self, dy: np.ndarray) -> np.ndarray:
        x = self._x
        dy = np.asarray(dy, dtype=np.float64)
        if x.ndim == 1:
            self.grads["W"] += np.outer(x, dy)
            self.grads["b"] += dy
        else:
            self.grads["W"] += x.T @ dy
            self.grads["b"] += dy.sum(axis=0)
        return dy @ self.params["W"].T

    def zero_grad(self) -> None:
        for g in self.grads.values():
            g[...] = 0.0


class MLP:
    """A stack of `Linear` layers, tanh on every hidden layer's output,
    linear (no activation) on the last. `sizes` is `[n_in, h1, ..., n_out]`
    with `len(sizes) >= 2`.
    """

    def __init__(self, sizes: list[int], rng: np.random.Generator):
        if len(sizes) < 2:
            raise ValueError("MLP needs at least an input and an output size")
        self.sizes = list(sizes)
        self.layers = [
            Linear(sizes[i], sizes[i + 1], rng) for i in range(len(sizes) - 1)
        ]
        self.params: dict[str, np.ndarray] = {}
        self.grads: dict[str, np.ndarray] = {}
        for i, layer in enumerate(self.layers):
            for name, p in layer.params.items():
                self.params[f"{i}.{name}"] = p
            for name, g in layer.grads.items():
                self.grads[f"{i}.{name}"] = g
        self._acts: list[np.ndarray] = []

    def forward(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=np.float64)
        self._acts = [x]
        h = x
        last = len(self.layers) - 1
        for i, layer in enumerate(self.layers):
            z = layer.forward(h)
            if i < last:
                h = np.tanh(z)
                self._acts.append(h)
            else:
                h = z
        return h

    def backward(self, dy: np.ndarray) -> np.ndarray:
        dz = np.asarray(dy, dtype=np.float64)
        last = len(self.layers) - 1
        for i in range(last, -1, -1):
            if i < last:
                a = self._acts[i + 1]  # tanh output of layer i
                dz = dz * (1.0 - a * a)
            dz = self.layers[i].backward(dz)
        return dz

    def zero_grad(self) -> None:
        for layer in self.layers:
            layer.zero_grad()


class GRU:
    """A single-layer GRU cell (Cho et al. 2014, the original formulation):

        r_t = sigmoid(W_r x_t + U_r h_{t-1} + b_r)          # reset gate
        z_t = sigmoid(W_z x_t + U_z h_{t-1} + b_z)          # update gate
        n_t = tanh(W_n x_t + U_n (r_t * h_{t-1}) + b_n)     # candidate
        h_t = (1 - z_t) * h_{t-1} + z_t * n_t

    Note this is the *opposite* convention from PyTorch's `nn.GRU`, which
    writes `h_t = (1 - z_t) * n_t + z_t * h_{t-1}` (there `z=1` keeps the
    old state; here, as in Cho et al. 2014, `z=1` fully adopts the
    candidate). Both are standard; this file uses the original paper's.

    `step(x, h)` appends one entry to a tape; `backward_through_time`
    consumes the whole tape and clears nothing by itself -- call
    `clear_tape()` when starting a new sequence (plan v1, Review Focus 4:
    callers must cap how long a tape is kept, e.g. a bounded BPTT window).
    """

    def __init__(self, n_in: int, n_h: int, rng: np.random.Generator):
        self.n_in = n_in
        self.n_h = n_h
        scale_x = 1.0 / np.sqrt(max(1, n_in))
        scale_h = 1.0 / np.sqrt(max(1, n_h))

        def mat(rows, cols, scale):
            return rng.standard_normal((rows, cols)).astype(np.float64) * scale

        self.params: dict[str, np.ndarray] = {
            "W_z": mat(n_in, n_h, scale_x),
            "U_z": mat(n_h, n_h, scale_h),
            "b_z": np.zeros(n_h, dtype=np.float64),
            "W_r": mat(n_in, n_h, scale_x),
            "U_r": mat(n_h, n_h, scale_h),
            "b_r": np.zeros(n_h, dtype=np.float64),
            "W_n": mat(n_in, n_h, scale_x),
            "U_n": mat(n_h, n_h, scale_h),
            "b_n": np.zeros(n_h, dtype=np.float64),
        }
        self.grads: dict[str, np.ndarray] = {
            k: np.zeros_like(v) for k, v in self.params.items()
        }
        self.tape: list[dict] = []

    def step(self, x: np.ndarray, h: np.ndarray) -> np.ndarray:
        x = np.asarray(x, dtype=np.float64)
        h = np.asarray(h, dtype=np.float64)
        p = self.params

        a_r = x @ p["W_r"] + h @ p["U_r"] + p["b_r"]
        r = _sigmoid(a_r)
        a_z = x @ p["W_z"] + h @ p["U_z"] + p["b_z"]
        z = _sigmoid(a_z)
        a_n = x @ p["W_n"] + (r * h) @ p["U_n"] + p["b_n"]
        n = np.tanh(a_n)
        h_new = (1.0 - z) * h + z * n

        self.tape.append({"x": x, "h": h, "r": r, "z": z, "n": n})
        return h_new

    def clear_tape(self) -> None:
        self.tape = []

    def zero_grad(self) -> None:
        for g in self.grads.values():
            g[...] = 0.0

    def backward_through_time(self, dh_list: list[np.ndarray]) -> list[np.ndarray]:
        if len(dh_list) != len(self.tape):
            raise ValueError(
                f"dh_list has {len(dh_list)} entries, tape has {len(self.tape)}"
            )
        p = self.params
        dx_list: list[np.ndarray] = [None] * len(self.tape)  # type: ignore[list-item]
        dh_carry = np.zeros(self.n_h, dtype=np.float64)

        for t in range(len(self.tape) - 1, -1, -1):
            entry = self.tape[t]
            x, h, r, z, n = entry["x"], entry["h"], entry["r"], entry["z"], entry["n"]

            dh_total = np.asarray(dh_list[t], dtype=np.float64) + dh_carry
            dn = dh_total * z
            dz = dh_total * (n - h)
            dh_prev = dh_total * (1.0 - z)

            # candidate n = tanh(W_n x + U_n (r*h) + b_n)
            da_n = dn * (1.0 - n * n)
            self.grads["W_n"] += np.outer(x, da_n)
            self.grads["U_n"] += np.outer(r * h, da_n)
            self.grads["b_n"] += da_n
            dx_n = da_n @ p["W_n"].T
            d_rh = da_n @ p["U_n"].T
            dr = d_rh * h
            dh_prev = dh_prev + d_rh * r

            # update gate z = sigmoid(W_z x + U_z h + b_z)
            da_z = dz * z * (1.0 - z)
            self.grads["W_z"] += np.outer(x, da_z)
            self.grads["U_z"] += np.outer(h, da_z)
            self.grads["b_z"] += da_z
            dx_z = da_z @ p["W_z"].T
            dh_prev = dh_prev + da_z @ p["U_z"].T

            # reset gate r = sigmoid(W_r x + U_r h + b_r)
            da_r = dr * r * (1.0 - r)
            self.grads["W_r"] += np.outer(x, da_r)
            self.grads["U_r"] += np.outer(h, da_r)
            self.grads["b_r"] += da_r
            dx_r = da_r @ p["W_r"].T
            dh_prev = dh_prev + da_r @ p["U_r"].T

            dx_list[t] = dx_n + dx_z + dx_r
            dh_carry = dh_prev

        return dx_list


class Adam:
    """Adam (Kingma & Ba 2014) over a fixed list of modules, each with a
    `params`/`grads` dict pair. Standard defaults (beta1=0.9, beta2=0.999,
    eps=1e-8); `lr` is the only knob the settings pilot (design v2 S10)
    needs to touch.
    """

    def __init__(
        self,
        modules: list,
        lr: float,
        beta1: float = 0.9,
        beta2: float = 0.999,
        eps: float = 1e-8,
    ):
        self.modules = list(modules)
        self.lr = lr
        self.beta1 = beta1
        self.beta2 = beta2
        self.eps = eps
        self.t = 0
        self._m: dict[tuple[int, str], np.ndarray] = {}
        self._v: dict[tuple[int, str], np.ndarray] = {}
        for mi, module in enumerate(self.modules):
            for name, param in module.params.items():
                key = (mi, name)
                self._m[key] = np.zeros_like(param, dtype=np.float64)
                self._v[key] = np.zeros_like(param, dtype=np.float64)

    def step(self) -> None:
        self.t += 1
        b1, b2, eps = self.beta1, self.beta2, self.eps
        bias1 = 1.0 - b1**self.t
        bias2 = 1.0 - b2**self.t
        for mi, module in enumerate(self.modules):
            for name, param in module.params.items():
                key = (mi, name)
                g = module.grads[name]
                m = self._m[key]
                v = self._v[key]
                m *= b1
                m += (1.0 - b1) * g
                v *= b2
                v += (1.0 - b2) * (g * g)
                m_hat = m / bias1
                v_hat = v / bias2
                param -= self.lr * m_hat / (np.sqrt(v_hat) + eps)


def n_params(modules: list) -> int:
    """Total count of learned numbers across `modules` (each entries of its
    `params` dict counted by `.size`).
    """

    return sum(int(p.size) for module in modules for p in module.params.values())
