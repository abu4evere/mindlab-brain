"""The value function and semi-gradient TD(0) learning (plan v1, Task 6).

`Value` is the brain's only estimate of how good a situation code `z` is
for the body's needs, learned from real steps by temporal-difference
error (design v2, section 6). A later planner (Task 9) uses `v` to score
the end of a short imagined path.

The brain is never told that a life ended (Global Constraints: "Nothing
tells the agent that a life ended ... the agent has no `reset`"), so
there is no terminal flag anywhere in this file: `td_update` always
bootstraps off `v(z_next)` as if the situation simply continues. Whether
an imagined `z_next` near the end of a life should be trusted is Task
9's planner's problem, not this file's.

Semi-gradient TD(0) (Sutton & Barto, 2nd ed., section 9.3; controller
ruling R12): the TD target `r + gamma * v(z_next)` is held fixed when
computing the gradient -- `z_next` is only ever forwarded through the
network (by the ordinary, gradient-free `v` call), never backpropagated
through -- so the only gradient taken is that of `0.5 * delta**2` with
respect to the parameters used to compute `v(z)` alone. The constructor
signature, the `_grad_pass`/optimiser-step split, and the shape
validation all follow the same house style `model.py` (Task 5) uses, so
a gradient check can exercise exactly the code `td_update` ships.
"""

from __future__ import annotations

import numpy as np

from portable.config import Config
from portable.core.nn import MLP, Adam


class Value:
    """`v(z) -> float` (`MLP([d_z, hidden, 1])`, linear output) and
    `td_update(z, r, z_next) -> float`: one semi-gradient TD(0) `Adam`
    step per call, discount `cfg.gamma`, no terminal flag.

    `params`/`grads` alias the underlying `MLP`'s own dicts directly --
    one submodule, so (unlike `model.py`'s four `Linear`s) no prefixing
    is needed to keep names unique.
    """

    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg
        self.d_z = cfg.d_z

        self.net = MLP([cfg.d_z, cfg.hidden, 1], rng)
        self.params: dict[str, np.ndarray] = self.net.params
        self.grads: dict[str, np.ndarray] = self.net.grads

        self.opt = Adam([self.net], lr=cfg.lr)

    def zero_grad(self) -> None:
        self.net.zero_grad()

    # ------------------------------------------------------------------
    # shape validation
    # ------------------------------------------------------------------

    @staticmethod
    def _checked(name: str, arr: np.ndarray, length: int) -> np.ndarray:
        arr = np.asarray(arr, dtype=np.float64)
        if arr.shape != (length,):
            raise ValueError(f"{name} has shape {arr.shape}, expected ({length},)")
        return arr

    # ------------------------------------------------------------------
    # value
    # ------------------------------------------------------------------

    def v(self, z: np.ndarray) -> float:
        """The current value estimate of `z`. Pure: reads parameters,
        never writes gradients or parameters, so it is safe to call
        repeatedly (e.g. from an imagining planner, or to look up
        `v(z_next)` for a TD target) without disturbing anything
        `td_update` depends on.
        """

        z = self._checked("z", z, self.d_z)
        return float(self.net.forward(z)[0])

    # ------------------------------------------------------------------
    # learning
    # ------------------------------------------------------------------

    def _grad_pass(self, z: np.ndarray, target: float) -> float:
        """Zero the net's grads, forward `z`, backward `0.5 * delta**2`
        with `target` held fixed, and return `delta = target - v(z)` --
        computed from the forward pass just run (i.e. *before* any
        update). No optimiser step: `td_update` adds that. Kept separate
        so a gradient check can call this repeatedly under a parameter
        perturbed between calls, exactly as `model.py`'s `_grad_pass`
        does for the same reason.

        `target` is an ordinary Python float, already computed by the
        caller from a *previous*, gradient-free `v(z_next)` call -- there
        is no `z_next` parameter here at all, which is what makes the
        gradient this method backpropagates a semi-gradient: nothing in
        this method's inputs lets a gradient flow through `v(z_next)`.
        """

        self.zero_grad()
        pred = self.net.forward(z)[0]
        delta = target - pred
        # loss = 0.5 * delta**2 = 0.5 * (target - pred)**2
        # d(loss)/d(pred) = -(target - pred) = -delta
        self.net.backward(np.array([-delta], dtype=np.float64))
        return float(delta)

    def td_update(self, z: np.ndarray, r: float, z_next: np.ndarray) -> float:
        """One semi-gradient TD(0) step.

        `delta = r + gamma * v(z_next) - v(z)`, with `v(z_next)` computed
        by a plain, gradient-free `v` call and then held fixed as a
        target float -- so no gradient flows through it. One `Adam` step
        is taken on `0.5 * delta**2` with respect to `v(z)`'s parameters
        alone. Returns `delta` as computed *before* the update (same
        convention as `model.py`'s `learn`).

        No terminal flag: the brain is never told a life ended, so this
        always bootstraps off `v(z_next)` as if the situation continues.
        """

        z = self._checked("z", z, self.d_z)
        z_next = self._checked("z_next", z_next, self.d_z)
        r = float(r)
        if not np.isfinite(r):
            raise ValueError(f"r must be finite, got {r}")

        v_next = self.v(z_next)  # held fixed: never backpropagated through
        target = r + self.cfg.gamma * v_next

        delta = self._grad_pass(z, target)
        self.opt.step()
        return delta
