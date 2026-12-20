"""The action model and its per-action reliability (plan v1, Task 5).

`ActionModel` is the brain's only place that learns what an anonymous
action does: given the encoder's code `z` (Task 4) and an action's
embedding `a_emb`, it predicts the next code and the change in needs, and
learns from the error of that single prediction after every real step
(design v2, section 5, part 3: "Learning what each action does and what
things mean to the body both live here"). A later planner (Task 9) uses
`predict` to imagine, and `reliability` to know how far to trust each
action's imagined outcome.

The model itself (`MLP([d_z + d_a, hidden, d_z + n_needs])`) never sees an
action index -- only `z` and `a_emb`, both continuous and of fixed,
body-independent width (Global Constraints: never branch on an action
index, a sense channel or a need by position). `reliability` is tracked
per action index, but the index there is only a key into a lookup table,
never a value the model's forward or backward computation touches
(controller ruling R8).
"""

from __future__ import annotations

import numpy as np

from portable.config import Config
from portable.core.nn import MLP, Adam


class ActionModel:
    """Predicts `(z_next, dneeds)` from `(z, a_emb)` and tracks a running
    prediction-error estimate ("reliability") separately for each action
    index seen so far.
    """

    def __init__(self, cfg: Config, n_needs: int, rng: np.random.Generator):
        self.cfg = cfg
        self.n_needs = n_needs
        self.d_z = cfg.d_z
        self.d_a = cfg.d_a

        self.mlp = MLP([cfg.d_z + cfg.d_a, cfg.hidden, cfg.d_z + n_needs], rng)
        self.opt = Adam([self.mlp], lr=cfg.lr)

        # Per-action running error (controller ruling R9): keyed by the
        # action index handed to `learn`, used only as a table key.
        self._reliability: dict[int, float] = {}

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
    # prediction
    # ------------------------------------------------------------------

    def predict(self, z: np.ndarray, a_emb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The model's current belief about the next code and the change
        in needs, from `z` and the action's embedding alone. Reads
        parameters but never writes gradients or parameters, so it is safe
        to call repeatedly (e.g. from an imagining planner) without
        disturbing anything `learn` depends on.
        """

        z = self._checked("z", z, self.d_z)
        a_emb = self._checked("a_emb", a_emb, self.d_a)

        out = self.mlp.forward(np.concatenate([z, a_emb]))
        z_next = out[: self.d_z]
        dneeds = out[self.d_z :]
        return z_next, dneeds

    # ------------------------------------------------------------------
    # learning
    # ------------------------------------------------------------------

    def _grad_pass(
        self,
        z: np.ndarray,
        a_emb: np.ndarray,
        z_next_true: np.ndarray,
        dneeds_true: np.ndarray,
    ) -> float:
        """Zero the MLP's grads, forward this single example, backward the
        mean-squared loss, and return the squared error -- the mean over
        the `d_z + n_needs` outputs of `(pred - true)**2`, computed from
        the forward pass just run (i.e. *before* any update). No optimiser
        step: `learn` adds that. Kept separate so a gradient check can call
        this repeatedly under a parameter perturbed between calls, exactly
        as `encoder.py`'s `_window_grads` does for the same reason.
        """

        x = np.concatenate([z, a_emb])
        target = np.concatenate([z_next_true, dneeds_true])

        self.mlp.zero_grad()
        pred = self.mlp.forward(x)
        diff = pred - target
        err = float(np.dot(diff, diff)) / diff.size

        d_pred = (2.0 / diff.size) * diff
        self.mlp.backward(d_pred)

        return err

    def learn(
        self,
        z: np.ndarray,
        a_emb: np.ndarray,
        z_next_true: np.ndarray,
        dneeds_true: np.ndarray,
        a: int,
    ) -> float:
        """One Adam step toward this single real transition (`z`, `a_emb`
        taken, `z_next_true`, `dneeds_true` observed), and one update of
        `a`'s running reliability. Returns the squared error computed
        *before* the update (controller ruling R9).

        `a` is the action's index, used only as a key into the reliability
        table (ruling R8) -- it plays no part in the model's forward or
        backward computation, which already ran on `z` and `a_emb` alone.
        """

        z = self._checked("z", z, self.d_z)
        a_emb = self._checked("a_emb", a_emb, self.d_a)
        z_next_true = self._checked("z_next_true", z_next_true, self.d_z)
        dneeds_true = self._checked("dneeds_true", dneeds_true, self.n_needs)

        err = self._grad_pass(z, a_emb, z_next_true, dneeds_true)
        self.opt.step()

        prev = self._reliability.get(a)
        self._reliability[a] = err if prev is None else 0.98 * prev + 0.02 * err

        return err

    def reliability(self, a: int) -> float:
        """The running prediction-error estimate for action `a` (lower is
        more reliable). An action never passed to `learn` returns the
        largest running error among the actions that have been (0.0 if
        none have), so an untried action is never mistaken for a trusted
        one.
        """

        r = self._reliability.get(a)
        if r is not None:
            return r
        if not self._reliability:
            return 0.0
        return max(self._reliability.values())
