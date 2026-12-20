"""The two per-body progress predictors (plan v1.1, Task 1; design §14).

`ProgressHeads` holds a pair of small predictors, both aimed at the same
target -- the body's *raw* next senses and need changes concatenated into
one `n_out`-length vector (`n_out = n_senses + n_needs`), never the core's
own drifting code `z_next` (that was v1's mistake, see the plan header:
curiosity measured against a code that keeps moving as the encoder itself
learns is not progress on anything Bob can feel). One predictor sees the
action taken (`a_emb`) in addition to the pre-action code `z`; the other
sees `z` alone. How much better the action-aware predictor does than the
action-blind one, on the very same transition, is `explained` -- the raw
material `LearningProgress` (Task 2) will turn into a felt pull toward
outcomes Bob's own choices still explain something new about.

Both heads are scored and trained on *every* real step (never only when
curiosity happens to be checked), so their errors stay comparable moment
to moment; `score` and `learn` always return `(e_action, e_blind)` in that
order, each the mean over the `n_out` outputs of the squared error.

Why two full predictors and not one model with an ablated input: the
action-blind head must be a genuinely separate set of weights, trained on
exactly the same targets, so that its error measures what *no* action
information can predict about this transition -- an ablated input to a
single shared model would still let the action-aware path's weights do
some of the blind path's work through shared layers, silently shrinking
the gap `explained` depends on.

The action-aware head is multiplicative, following `model.py`'s
`ActionModel` (controller ruling R11, Oh et al. 2015's action-conditional
factoring): `f = (W_z z + b_z) * (W_a a_emb + b_a)`,
`out = W_o f + W_s [z; a_emb] + b` (`F = cfg.hidden` factors), built from
four `Linear` pieces exactly as `ActionModel` is. Unlike `ActionModel`,
this head predicts the flat `n_out` target directly -- there is no
further per-body split here (`ProgressHeads` itself *is* the per-body
object; `n_out` is already body-sized) -- so there is no shared `f` handed
to a second consumer and no `R17`-style gradient sum into `f`.

The action-blind head is a plain `MLP([d_z, hidden, n_out])` on `z` alone
-- no multiplicative form is needed (there is no second input stream to
cross with), so the plain stack `nn.py` already provides is enough.

Each head keeps its own `Adam(cfg.lr)` (`params`/`grads` aliasing its own
`Linear`s, the same convention `model.py` uses), so `learn`'s two Adam
steps never see or move the other head's parameters. `_grad_pass_action`
and `_grad_pass_blind` are split from the optimiser step, `model.py`'s
house pattern, so a gradient check runs on exactly the code `learn` ships
(zero the one head's grads, forward, compute the mean-squared loss,
backward by hand, return the pre-update error) without taking the Adam
step that would otherwise make repeated calls under a perturbed parameter
move the loss landscape out from under the check.

The gift audit (design §14 item 6) this module answers for: nothing here
chooses or forces an action (`score`/`learn` only ever report numbers);
no sense, need or button is given meaning (`z`, `a_emb` and `target` are
opaque fixed-width vectors throughout, never indexed by name); no rule
ties this to hunger or any other named need (both heads see the same
undifferentiated `n_out` target the caller builds); no running statistic
of Bob's own reward feeds back into either head (both only ever see raw
senses/need-changes as supplied, never a reward or progress value).
"""

from __future__ import annotations

import numpy as np

from portable.config import Config
from portable.core.nn import MLP, Adam, Linear


class _ActionHead:
    """The multiplicative, action-aware predictor of the flat `n_out`
    target (`model.py`'s `ActionModel` form, with the output taken
    straight to `n_out` instead of to a body-free `z_next` plus a second
    per-body head -- see the module docstring for why no further split is
    needed here).
    """

    def __init__(self, n_out: int, cfg: Config, rng: np.random.Generator):
        self.d_z = cfg.d_z
        self.d_a = cfg.d_a
        self.n_out = n_out
        self.n_factors = cfg.hidden

        self.lin_z = Linear(cfg.d_z, self.n_factors, rng)
        self.lin_a = Linear(cfg.d_a, self.n_factors, rng)
        self.lin_o = Linear(self.n_factors, n_out, rng)
        self.lin_s = Linear(cfg.d_z + cfg.d_a, n_out, rng)
        self._subs = [self.lin_z, self.lin_a, self.lin_o, self.lin_s]
        self._sub_names = ["lin_z", "lin_a", "lin_o", "lin_s"]

        self.params: dict[str, np.ndarray] = {}
        self.grads: dict[str, np.ndarray] = {}
        for name, sub in zip(self._sub_names, self._subs):
            for pname, p in sub.params.items():
                self.params[f"{name}.{pname}"] = p
            for pname, g in sub.grads.items():
                self.grads[f"{name}.{pname}"] = g

        self._cache: tuple[np.ndarray, np.ndarray, np.ndarray] | None = None

    def zero_grad(self) -> None:
        for sub in self._subs:
            sub.zero_grad()

    def forward(self, z: np.ndarray, a_emb: np.ndarray) -> np.ndarray:
        z_lin = self.lin_z.forward(z)
        a_lin = self.lin_a.forward(a_emb)
        f = z_lin * a_lin  # the action-conditional factoring (R11)
        self._cache = (z_lin, a_lin, f)
        o1 = self.lin_o.forward(f)
        o2 = self.lin_s.forward(np.concatenate([z, a_emb]))
        return o1 + o2

    def backward(self, d_out: np.ndarray) -> None:
        # out = lin_o(f) + lin_s([z; a_emb]): both branches get d_out
        # directly (d(a+b)/da = d(a+b)/db = 1).
        d_f = self.lin_o.backward(d_out)
        self.lin_s.backward(d_out)  # dx w.r.t. [z; a_emb] has no further use

        # f = z_lin * a_lin (elementwise product): the hand-written
        # product rule (R11) -- the gradient w.r.t. each factor is d_f
        # times the *other* factor.
        z_lin, a_lin, _f = self._cache
        d_z_lin = d_f * a_lin
        d_a_lin = d_f * z_lin

        self.lin_z.backward(d_z_lin)  # dx w.r.t. z has no further use
        self.lin_a.backward(d_a_lin)  # dx w.r.t. a_emb has no further use


class ProgressHeads:
    """A per-body pair of predictors of the raw `n_out = n_senses +
    n_needs` outcome: `action` (sees `z` and `a_emb`), `blind` (sees `z`
    alone). See the module docstring for what each is for and why they
    are fully separate networks.
    """

    def __init__(self, n_out: int, cfg: Config, rng: np.random.Generator):
        if n_out < 1:
            raise ValueError(f"n_out must be >= 1, got {n_out}")

        self.cfg = cfg
        self.n_out = n_out
        self.d_z = cfg.d_z
        self.d_a = cfg.d_a

        self.action = _ActionHead(n_out, cfg, rng)
        self.blind = MLP([cfg.d_z, cfg.hidden, n_out], rng)

        self._opt_action = Adam([self.action], lr=cfg.lr)
        self._opt_blind = Adam([self.blind], lr=cfg.lr)

    # ------------------------------------------------------------------
    # shape validation
    # ------------------------------------------------------------------

    @staticmethod
    def _checked(name: str, arr: np.ndarray, length: int, *, check_finite: bool = False) -> np.ndarray:
        arr = np.asarray(arr, dtype=np.float64)
        if arr.shape != (length,):
            raise ValueError(f"{name} has shape {arr.shape}, expected ({length},)")
        if check_finite and not np.all(np.isfinite(arr)):
            raise ValueError(f"{name} must be finite, got {arr}")
        return arr

    def _validate(
        self, z: np.ndarray, a_emb: np.ndarray, target: np.ndarray
    ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        z = self._checked("z", z, self.d_z, check_finite=True)
        a_emb = self._checked("a_emb", a_emb, self.d_a, check_finite=True)
        target = self._checked("target", target, self.n_out, check_finite=True)
        return z, a_emb, target

    # ------------------------------------------------------------------
    # gradient passes (split from the optimiser step, model.py's house
    # pattern, so a gradient check runs on exactly the code learn() ships)
    # ------------------------------------------------------------------

    def _grad_pass_action(self, z: np.ndarray, a_emb: np.ndarray, target: np.ndarray) -> float:
        self.action.zero_grad()
        out = self.action.forward(z, a_emb)
        diff = out - target
        err = float(np.dot(diff, diff)) / diff.size
        d_out = (2.0 / diff.size) * diff
        self.action.backward(d_out)
        return err

    def _grad_pass_blind(self, z: np.ndarray, target: np.ndarray) -> float:
        self.blind.zero_grad()
        out = self.blind.forward(z)
        diff = out - target
        err = float(np.dot(diff, diff)) / diff.size
        d_out = (2.0 / diff.size) * diff
        self.blind.backward(d_out)
        return err

    # ------------------------------------------------------------------
    # public interface
    # ------------------------------------------------------------------

    def score(
        self, z: np.ndarray, a_emb: np.ndarray, target: np.ndarray
    ) -> tuple[float, float]:
        """`(e_action, e_blind)` for this transition, each the mean over
        the `n_out` outputs of the squared error. Reads parameters but
        never writes gradients or parameters -- safe to call repeatedly
        (e.g. to report curiosity without also training on it) without
        disturbing anything `learn` depends on.
        """

        z, a_emb, target = self._validate(z, a_emb, target)

        out_action = self.action.forward(z, a_emb)
        out_blind = self.blind.forward(z)

        diff_action = out_action - target
        diff_blind = out_blind - target
        e_action = float(np.dot(diff_action, diff_action)) / diff_action.size
        e_blind = float(np.dot(diff_blind, diff_blind)) / diff_blind.size
        return e_action, e_blind

    def learn(
        self, z: np.ndarray, a_emb: np.ndarray, target: np.ndarray
    ) -> tuple[float, float]:
        """One Adam step on each head toward this single real transition.
        Returns `(e_action, e_blind)`, the same two errors `score` would
        report, computed *before* either update (so what is measured is
        the gap being closed, not the closing of it counted twice --
        `model.py`'s `learn`/ruling R9 convention).
        """

        z, a_emb, target = self._validate(z, a_emb, target)

        e_action = self._grad_pass_action(z, a_emb, target)
        e_blind = self._grad_pass_blind(z, target)

        self._opt_action.step()
        self._opt_blind.step()

        return e_action, e_blind


def explained(e_action: float, e_blind: float) -> float:
    """The share of the surprise the action-aware head accounts for,
    relative to the action-blind head, on the same transition:
    `(e_blind - e_action) / (e_blind + e_action)` when the two errors'
    sum is safely above a noise floor (`> 1e-12`), else `0.0`.

    Controller ruling R3 (fix round 2, Task 2 review): v1.1's first cut
    divided by `e_blind` alone, which is unbounded whenever `e_blind` is
    small but nonzero and `e_action` is not -- a real artifact of
    dividing by (near-)nothing, not a measure of progress, and one that
    could dominate a whole 20-visit block's mean from a single draw (see
    `progress.py`'s test-stream notes for the incident that surfaced
    this). Dividing by the *sum* instead bounds the result to `[-1, 1]`
    for any nonnegative `e_action`, `e_blind` (the sum is at least as
    large as either term alone), keeps the same meaning at the ends --
    `explained(0, x>0) == 1` (the action head is perfect, the blind head
    is not: all of the surprise is explained), `explained(x>0, 0) == -1`
    (the reverse: the blind head is perfect and the action head is
    actively wrong -- still something, just explained the wrong way),
    `explained(0, 0) == 0` (nothing to explain either way) -- and is
    antisymmetric under swapping the two errors (`explained(a, b) ==
    -explained(b, a)`), a property the ratio form it replaces did *not*
    have (controller finding M2, fix round 1 review: `(e_blind -
    e_action) / e_blind` at `e_action=1, e_blind=2` gives `0.5`; swapped,
    `e_action=2, e_blind=1` gives `-1`, not `-0.5` -- dividing by
    `e_blind` alone breaks the symmetry between the two heads, on top of
    being unbounded).
    """

    e_action = float(e_action)
    e_blind = float(e_blind)
    denom = e_action + e_blind
    if denom > 1e-12:
        return (e_blind - e_action) / denom
    return 0.0
