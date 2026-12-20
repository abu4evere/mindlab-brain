"""The action model and its per-action reliability (plan v1, Task 5).

`ActionModel` is the brain's only place that learns what an anonymous
action does: given the encoder's code `z` (Task 4) and an action's
embedding `a_emb`, it predicts the next code and the change in needs, and
learns from the error of that single prediction after every real step
(design v2, section 5, part 3: "Learning what each action does and what
things mean to the body both live here"). A later planner (Task 9) uses
`predict` to imagine, and `reliability` to know how far to trust each
action's imagined outcome.

Fix round 2 (controller ruling R11): the model's form is multiplicative,
not a plain concatenate-then-MLP. A `z`/`a_emb` concatenation fed through
`tanh` layers has no `z`-times-`a_emb` term at all -- `tanh` is odd, so its
Taylor expansion has no even-order (and so no cross) term, and a linear
layer on the concatenation is linear in each input separately. Such a
network cannot represent an effect that depends on *both* the situation
and which action was taken (round 1's `xfail`'d trained/action-blind ratio
of ~1.00 was exactly that: the model learned nothing `a_emb`-specific at
all). `f = (W_z z + b_z) * (W_a a_emb + b_a)` (Oh et al. 2015's
action-conditional factoring) makes that product the model's *first*
operation, so every later layer sees a genuinely situation-by-action
quantity, not two independent linear paths.

The model still never sees an action index -- only the continuous `z` and
`a_emb`, both of fixed, body-independent width (Global Constraints: never
branch on an action index, a sense channel or a need by position).
`reliability` is tracked per action index, but the index there is only a
key into a lookup table, never a value the model's forward or backward
computation touches (controller ruling R8).
"""

from __future__ import annotations

import numpy as np

from portable.config import Config
from portable.core.nn import Adam, Linear


class ActionModel:
    """Predicts `(z_next, dneeds)` from `(z, a_emb)` through a
    multiplicative, action-conditional form:

        f   = (W_z z + b_z) * (W_a a_emb + b_a)     # elementwise, F = cfg.hidden factors
        out = W_o f + W_s [z; a_emb] + b_o          # out has length d_z + n_needs

    built from four `Linear` pieces (`lin_z: d_z -> F`, `lin_a: d_a -> F`,
    `lin_o: F -> d_z + n_needs`, `lin_s: d_z + d_a -> d_z + n_needs`); the
    formula's single bias `b_o` is realised as the sum of `lin_o`'s and
    `lin_s`'s own biases (each an ordinary `Linear`, Task 3's convention),
    which is an equivalent reparameterisation of one bias vector, not an
    extra behaviour. `z_next = out[:d_z]`, `dneeds = out[d_z:]`.

    `params`/`grads` alias all four `Linear`s' own dicts (prefixed
    `"lin_z."`, `"lin_a."`, `"lin_o."`, `"lin_s."`), the same aliasing
    convention `encoder.py`'s `Adapter` uses, so a single `Adam([self],
    lr=...)` optimises every parameter of this model.

    Tracks a running error estimate ("reliability") separately for each
    action index seen so far, as a plain lookup table.
    """

    def __init__(self, cfg: Config, n_needs: int, rng: np.random.Generator):
        self.cfg = cfg
        self.n_needs = n_needs
        self.d_z = cfg.d_z
        self.d_a = cfg.d_a
        self.n_factors = cfg.hidden
        out_dim = cfg.d_z + n_needs

        self.lin_z = Linear(cfg.d_z, self.n_factors, rng)
        self.lin_a = Linear(cfg.d_a, self.n_factors, rng)
        self.lin_o = Linear(self.n_factors, out_dim, rng)
        self.lin_s = Linear(cfg.d_z + cfg.d_a, out_dim, rng)
        self._subs = [self.lin_z, self.lin_a, self.lin_o, self.lin_s]
        self._sub_names = ["lin_z", "lin_a", "lin_o", "lin_s"]

        self.params: dict[str, np.ndarray] = {}
        self.grads: dict[str, np.ndarray] = {}
        for name, sub in zip(self._sub_names, self._subs):
            for pname, p in sub.params.items():
                self.params[f"{name}.{pname}"] = p
            for pname, g in sub.grads.items():
                self.grads[f"{name}.{pname}"] = g

        self.opt = Adam([self], lr=cfg.lr)

        # Per-action running error (controller ruling R9): keyed by the
        # action index handed to `learn`, used only as a table key.
        self._reliability: dict[int, float] = {}
        self._cache: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None

    def zero_grad(self) -> None:
        for sub in self._subs:
            sub.zero_grad()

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
    # forward
    # ------------------------------------------------------------------

    def _forward(self, z: np.ndarray, a_emb: np.ndarray) -> np.ndarray:
        z_lin = self.lin_z.forward(z)
        a_lin = self.lin_a.forward(a_emb)
        f = z_lin * a_lin  # the action-conditional factoring (R11)
        self._cache = (z_lin, a_lin, f)

        o1 = self.lin_o.forward(f)
        o2 = self.lin_s.forward(np.concatenate([z, a_emb]))
        return o1 + o2

    def predict(self, z: np.ndarray, a_emb: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """The model's current belief about the next code and the change
        in needs, from `z` and the action's embedding alone. Reads
        parameters but never writes gradients or parameters, so it is safe
        to call repeatedly (e.g. from an imagining planner) without
        disturbing anything `learn` depends on.
        """

        z = self._checked("z", z, self.d_z)
        a_emb = self._checked("a_emb", a_emb, self.d_a)

        out = self._forward(z, a_emb)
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
        """Zero every sub-module's grads, forward this single example,
        backward the mean-squared loss by hand through the product `f =
        z_lin * a_lin`, and return the squared error -- the mean over the
        `d_z + n_needs` outputs of `(pred - true)**2`, computed from the
        forward pass just run (i.e. *before* any update). No optimiser
        step: `learn` adds that. Kept separate so a gradient check can call
        this repeatedly under a parameter perturbed between calls, exactly
        as `encoder.py`'s `_window_grads` does for the same reason.
        """

        self.zero_grad()
        out = self._forward(z, a_emb)
        target = np.concatenate([z_next_true, dneeds_true])
        diff = out - target
        err = float(np.dot(diff, diff)) / diff.size

        d_out = (2.0 / diff.size) * diff

        # out = lin_o(f) + lin_s([z; a_emb]): both branches get d_out
        # directly (d(a+b)/da = d(a+b)/db = 1).
        d_f = self.lin_o.backward(d_out)
        self.lin_s.backward(d_out)  # dx w.r.t. [z; a_emb] has no further use

        # f = z_lin * a_lin (elementwise product): the hand-written
        # product rule this fix round adds (R11) -- the gradient w.r.t.
        # each factor is d_f times the *other* factor.
        z_lin, a_lin, _f = self._cache
        d_z_lin = d_f * a_lin
        d_a_lin = d_f * z_lin

        self.lin_z.backward(d_z_lin)  # dx w.r.t. z has no further use
        self.lin_a.backward(d_a_lin)  # dx w.r.t. a_emb has no further use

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
