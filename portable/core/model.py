"""The action model and its per-body need head with reliability (plan v1,
Task 5; body-sized parts moved to a per-body head by controller ruling
R17, Task 10a).

`ActionModel` is the brain's core, shared, body-free place that learns
what an anonymous action does to the *situation code* alone: given the
encoder's code `z` (Task 4) and an action's embedding `a_emb`, it predicts
the next code `z_next`. `NeedHead` is the per-body place that learns what
an action does to *that body's needs*: given the same inputs (routed
through `ActionModel.predict`/`learn`, never recomputed independently) it
predicts `dneeds`, and holds that body's per-action reliability table.
Both halves learn from the error of a single prediction after every real
step (design v2, section 5, part 3: "Learning what each action does and
what things mean to the body both live here" -- R17 reads "what things
mean to the body" as exactly the part that must live on the per-body
head, not the core). A later planner (Task 9) uses `predict` to imagine,
and `reliability` to know how far to trust each action's imagined
outcome.

Why the split is at `z_next` vs `dneeds` and not anywhere else: `z_next`
is the core's own code, the same fixed width `cfg.d_z` in every body, so
predicting it is genuinely body-free; `dneeds` is `n_needs` wide, a
body-sized output by definition (Global Constraints: "sizes come only
from the body's n_senses, n_needs, n_actions"), so it cannot sit on the
shared, cross-body `ActionModel`.

Fix round 2 (controller ruling R11) made the model's form multiplicative,
not a plain concatenate-then-MLP. A `z`/`a_emb` concatenation fed through
`tanh` layers has no `z`-times-`a_emb` term at all -- `tanh` is odd, so its
Taylor expansion has no even-order (and so no cross) term, and a linear
layer on the concatenation is linear in each input separately. Such a
network cannot represent an effect that depends on *both* the situation
and which action was taken (round 1's `xfail`'d trained/action-blind ratio
of ~1.00 was exactly that: the model learned nothing `a_emb`-specific at
all). `f = (W_z z + b_z) * (W_a a_emb + b_a)` (Oh et al. 2015's
action-conditional factoring) makes that product the model's *first*
operation, so every later layer -- on both the shared and the per-body
side -- sees a genuinely situation-by-action quantity, not two
independent linear paths. R17 keeps this factoring shared: `f` is computed
once by `ActionModel` and handed to both `ActionModel`'s own output layers
and `NeedHead`'s, so the head's `dneeds` prediction still benefits from
the same action-conditional feature the core learns, without the head
duplicating `lin_z`/`lin_a`.

The model still never sees an action index -- only the continuous `z` and
`a_emb`, both of fixed, body-independent width (Global Constraints: never
branch on an action index, a sense channel or a need by position).
`reliability` is tracked per action index, but the index there is only a
key into a lookup table, never a value the model's forward or backward
computation touches (controller ruling R8).

Reliability is exposed as `head.reliability(a)` (not a second method on
`ActionModel`): the running error table is per-body state -- two bodies
sharing one `ActionModel` must not share, or even see, each other's
reliability numbers -- so it belongs entirely on `NeedHead`, the object
that already owns the rest of that body's learned numbers.
"""

from __future__ import annotations

import numpy as np

from portable.config import Config
from portable.core.nn import Adam, Linear


class ActionModel:
    """Predicts `z_next` from `(z, a_emb)` through a multiplicative,
    action-conditional form, body-free (R17: the same instance is shared,
    byte-identical, across every body):

        f      = (W_z z + b_z) * (W_a a_emb + b_a)   # elementwise, F = cfg.hidden factors
        z_next = W_o f + W_s [z; a_emb] + b_o         # out has length d_z

    built from four `Linear` pieces (`lin_z: d_z -> F`, `lin_a: d_a -> F`,
    `lin_o: F -> d_z`, `lin_s: d_z + d_a -> d_z`); the formula's single
    bias `b_o` is realised as the sum of `lin_o`'s and `lin_s`'s own
    biases (each an ordinary `Linear`, Task 3's convention), which is an
    equivalent reparameterisation of one bias vector, not an extra
    behaviour.

    `params`/`grads` alias all four `Linear`s' own dicts (prefixed
    `"lin_z."`, `"lin_a."`, `"lin_o."`, `"lin_s."`), the same aliasing
    convention `encoder.py`'s `Adapter` uses, so a single `Adam([self],
    lr=...)` optimises every parameter of this model.

    Holds no per-action reliability and no `n_needs` of any kind -- both
    live on `NeedHead` (below). `predict` and `learn` take a `head`
    argument: the shared factors `f` this model computes are handed to
    that head's own output layers, so `dneeds` is predicted from the same
    action-conditional feature `z_next` is, without the head recomputing
    `lin_z`/`lin_a` itself.
    """

    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg
        self.d_z = cfg.d_z
        self.d_a = cfg.d_a
        self.n_factors = cfg.hidden

        self.lin_z = Linear(cfg.d_z, self.n_factors, rng)
        self.lin_a = Linear(cfg.d_a, self.n_factors, rng)
        self.lin_o = Linear(self.n_factors, cfg.d_z, rng)
        self.lin_s = Linear(cfg.d_z + cfg.d_a, cfg.d_z, rng)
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

    def _factors(self, z: np.ndarray, a_emb: np.ndarray) -> np.ndarray:
        z_lin = self.lin_z.forward(z)
        a_lin = self.lin_a.forward(a_emb)
        f = z_lin * a_lin  # the action-conditional factoring (R11)
        self._cache = (z_lin, a_lin, f)
        return f

    def _forward_z_next(self, z: np.ndarray, a_emb: np.ndarray, f: np.ndarray) -> np.ndarray:
        o1 = self.lin_o.forward(f)
        o2 = self.lin_s.forward(np.concatenate([z, a_emb]))
        return o1 + o2

    def predict(
        self, z: np.ndarray, a_emb: np.ndarray, head: "NeedHead"
    ) -> tuple[np.ndarray, np.ndarray]:
        """The model's current belief about the next code and (through
        `head`) the change in that body's needs, from `z` and the
        action's embedding alone. Reads parameters but never writes
        gradients or parameters, so it is safe to call repeatedly (e.g.
        from an imagining planner) without disturbing anything `learn`
        depends on.
        """

        z = self._checked("z", z, self.d_z)
        a_emb = self._checked("a_emb", a_emb, self.d_a)

        f = self._factors(z, a_emb)
        z_next = self._forward_z_next(z, a_emb, f)
        dneeds = head._forward_dneeds(f, z, a_emb)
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
        head: "NeedHead",
    ) -> float:
        """Zero every sub-module's grads (on both `self` and `head`),
        forward this single example through both the shared `z_next` path
        and the head's `dneeds` path, backward the mean-squared loss over
        all `d_z + n_needs` outputs by hand -- including through the
        shared factors `f`, which receives gradient from *both* paths --
        and return the squared error computed from the forward pass just
        run (i.e. *before* any update). No optimiser step: `learn` adds
        that. Kept separate so a gradient check can call this repeatedly
        under a parameter perturbed between calls, exactly as
        `encoder.py`'s `_window_grads` does for the same reason.
        """

        self.zero_grad()
        head.zero_grad()

        f = self._factors(z, a_emb)
        z_next = self._forward_z_next(z, a_emb, f)
        dneeds = head._forward_dneeds(f, z, a_emb)

        out = np.concatenate([z_next, dneeds])
        target = np.concatenate([z_next_true, dneeds_true])
        diff = out - target
        err = float(np.dot(diff, diff)) / diff.size

        d_out = (2.0 / diff.size) * diff
        d_z_next = d_out[: self.d_z]
        d_dneeds = d_out[self.d_z :]

        # z_next = lin_o(f) + lin_s([z; a_emb]): both branches get
        # d_z_next directly (d(a+b)/da = d(a+b)/db = 1).
        d_f_from_z = self.lin_o.backward(d_z_next)
        self.lin_s.backward(d_z_next)  # dx w.r.t. [z; a_emb] has no further use

        # dneeds = lin_on(f) + lin_sn([z; a_emb]): same shape of split,
        # on the head's own output layers.
        d_f_from_n = head.lin_on.backward(d_dneeds)
        head.lin_sn.backward(d_dneeds)  # dx w.r.t. [z; a_emb] has no further use

        # f feeds both output paths, so its gradient is the sum of what
        # each path sends back (R17: this is the one place the shared
        # core and a per-body head must be differentiated together).
        d_f = d_f_from_z + d_f_from_n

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
        head: "NeedHead",
    ) -> float:
        """One Adam step on `self` (the shared core) and one Adam step on
        `head` (that body's own optimiser state, never shared with
        another body's head) toward this single real transition (`z`,
        `a_emb` taken, `z_next_true`, `dneeds_true` observed), plus one
        update of `a`'s running reliability on `head`. Returns the squared
        error over all `d_z + n_needs` outputs, computed *before* the
        update (controller ruling R9).

        `a` is the action's index, used only as a key into `head`'s
        reliability table (ruling R8) -- it plays no part in either
        module's forward or backward computation, which already ran on
        `z` and `a_emb` alone.
        """

        z = self._checked("z", z, self.d_z)
        a_emb = self._checked("a_emb", a_emb, self.d_a)
        z_next_true = self._checked("z_next_true", z_next_true, self.d_z)
        dneeds_true = self._checked("dneeds_true", dneeds_true, head.n_needs)

        err = self._grad_pass(z, a_emb, z_next_true, dneeds_true, head)
        self.opt.step()
        head.opt.step()

        prev = head._reliability.get(a)
        head._reliability[a] = err if prev is None else 0.98 * prev + 0.02 * err

        return err


class NeedHead:
    """The per-body part of the action model: predicts that body's change
    in needs from the shared factors `f` (computed once by `ActionModel`)
    and the raw `(z, a_emb)`, and holds that body's per-action running
    reliability -- all of it state that must never be shared between two
    bodies, even when they share one `ActionModel` core (R17).

        dneeds = W_on f + W_sn [z; a_emb] + b_on

    built from two `Linear` pieces (`lin_on: F -> n_needs`, `lin_sn:
    d_z + d_a -> n_needs`), the same split-bias convention `ActionModel`
    uses for its own output. `params`/`grads` alias both `Linear`s' own
    dicts, so this head's own `Adam` (constructed here, never shared with
    the core's or another head's) optimises exactly this body's two
    output layers.
    """

    def __init__(self, n_needs: int, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg
        self.n_needs = n_needs
        self.d_z = cfg.d_z
        self.d_a = cfg.d_a
        self.n_factors = cfg.hidden

        self.lin_on = Linear(self.n_factors, n_needs, rng)
        self.lin_sn = Linear(cfg.d_z + cfg.d_a, n_needs, rng)
        self._subs = [self.lin_on, self.lin_sn]
        self._sub_names = ["lin_on", "lin_sn"]

        self.params: dict[str, np.ndarray] = {}
        self.grads: dict[str, np.ndarray] = {}
        for name, sub in zip(self._sub_names, self._subs):
            for pname, p in sub.params.items():
                self.params[f"{name}.{pname}"] = p
            for pname, g in sub.grads.items():
                self.grads[f"{name}.{pname}"] = g

        self.opt = Adam([self], lr=cfg.lr)

        # Per-action running error (controller ruling R9): keyed by the
        # action index handed to `ActionModel.learn`, used only as a
        # table key -- this body's own table, never shared with another
        # body's head even when both use the same shared `ActionModel`.
        self._reliability: dict[int, float] = {}

    def zero_grad(self) -> None:
        for sub in self._subs:
            sub.zero_grad()

    def _forward_dneeds(self, f: np.ndarray, z: np.ndarray, a_emb: np.ndarray) -> np.ndarray:
        o1 = self.lin_on.forward(f)
        o2 = self.lin_sn.forward(np.concatenate([z, a_emb]))
        return o1 + o2

    def reliability(self, a: int) -> float:
        """The running prediction-error estimate for action `a` (lower is
        more reliable). An action never passed to `ActionModel.learn`
        (with this head) returns the largest running error among the
        actions that have been (0.0 if none have), so an untried action
        is never mistaken for a trusted one.
        """

        r = self._reliability.get(a)
        if r is not None:
            return r
        if not self._reliability:
            return 0.0
        return max(self._reliability.values())
