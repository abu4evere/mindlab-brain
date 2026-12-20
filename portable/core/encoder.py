"""Per-body adapter and the core's recurrent encoder with a slow reference
copy (plan v1, Task 4; body-sized parts moved to the adapter by controller
ruling R17, Task 10a).

`Adapter` is the only place that knows a body's runtime sizes (`n_senses`,
`n_needs`, `n_actions`); `Encoder` is the core-shared recurrent code that
turns the adapter's fixed-width output and the previous action's embedding
into a compact code `h` of "the situation now" (design v2, section 5, part
2). Both are built only from `Linear`, `MLP`, `GRU` and `Adam` (Task 3) and
the `Config` (Task 1); neither imports anything from `portable/worlds/`.

Ruling R17 (Task 10a) moves every body-sized piece onto `Adapter`, so
`Encoder` itself is a single object with no `n_senses`/`n_needs` of its own
and can be shared, byte-identical, across bodies of different sizes:
- `Adapter.inp` now takes `concat(senses, dneeds)` (width `n_senses +
  n_needs`), not senses alone -- need changes enter through the adapter
  exactly like senses do, rather than being concatenated onto the GRU's
  input directly.
- `Adapter.dec`, the decoder MLP, moved here from `Encoder` (it predicts a
  body-sized target, so it cannot live on the core).
- `Encoder.gru`'s input is now only `d_in + d_a` wide (`adapter.inp`'s
  output plus the action embedding) -- no trailing `n_needs` slice.

Ruling R19 (Task 10a, fix round 1) moves the slow copy of `inp` the same
way: it is per-body state (its shape is `adapter.inp`'s shape), so a
single un-partitioned slot on `Encoder` either silently blends a second
adapter's fast weights into a first adapter's slow copy (when the two
adapters happen to share `inp`'s width) or fully reseeds it on every
switch between adapters of different widths (losing the lag entirely) --
either way, state that must stay separate per body was living on the
one object meant to hold no body-sized state at all. `Adapter.slow_inp`
is now seeded at construction (zero distance from the fresh fast `inp`,
exactly like the GRU's slow copy at `Encoder` construction) and lives on
`Adapter`, never on `Encoder`; it is excluded from `Adapter.params`/
`.grads` since it is a reference copy, not a learned parameter -- no
`Adam` or `n_params` call should see it.

Three rulings this file still follows (from the controller, not the plan
text verbatim, and unchanged by R17):
- The decoder predicts the body's RAW next senses and need changes, not
  the adapter's own output -- a target that moves with the adapter being
  learned could let the whole system collapse to a trivial fixed point.
  So the decoder's target is always `(senses_next, dneeds_next)` as the
  body reports them, independent of `Adapter.inp` (ruling R2).
- `act_emb` is a learned `(n_actions, d_a)` array with no sub-module of
  its own; `Adapter` gives it a `params`/`grads` entry directly, aliased
  to the same array object, so it can sit in an `Adam`'s module list next
  to ordinary `Linear`/`MLP`/`GRU` modules.
- `Adapter.params`/`.grads` also alias `dec`'s own dicts (prefixed
  `"dec."`), the same convention, so a single per-adapter `Adam` trains
  `inp`, `act_emb` and `dec` together (R17's point 1).

Truncated BPTT (Review Focus 4, pinned to this task): `Encoder` keeps a
window of at most `cfg.bptt` steps' raw inputs (senses, action, dneeds)
and the `GRU`'s own tape; every time the window fills, `_learn_window`
runs `_window_grads` (a pure gradient pass: replay the window's forward
pass from scratch under the current parameters, then backward once, no
optimiser step) followed by one optimiser step, and clears both the
window and the GRU's tape, so a life of any length uses bounded memory.
`_window_grads` is also what the gradient-check test calls directly, so
the checked routing is exactly the shipped one, at the production window
length (ruling R6). The very last step of a window has no target yet (its
target is the first observation of the *next* window) and is dropped at
the window boundary rather than carried over -- a small, intentional edge
loss standard to windowed truncated BPTT.

`peek` (new in R17) is a pure forward with the fast weights -- no tape
entry, no window append, no training -- so a caller (an imagining planner,
or a test) can ask "what would `h_new` be" without disturbing the window
`step` is accumulating or the GRU's tape.

No normalising by a variance anywhere in this file (Review Focus 3): a
sense that never changes cannot produce a division by zero, because there
is no such division to begin with.
"""

from __future__ import annotations

import numpy as np

from portable.config import Config
from portable.core.nn import GRU, MLP, Adam, Linear


def _sigmoid(a: np.ndarray) -> np.ndarray:
    # Same numerically stable logistic as nn.py's private helper,
    # duplicated rather than imported so this module does not reach into
    # another module's private name.
    out = np.empty_like(a, dtype=np.float64)
    pos = a >= 0
    out[pos] = 1.0 / (1.0 + np.exp(-a[pos]))
    exp_a = np.exp(a[~pos])
    out[~pos] = exp_a / (1.0 + exp_a)
    return out


def _gru_cell(params: dict, x: np.ndarray, h: np.ndarray) -> np.ndarray:
    """One GRU step with an explicit `params` dict, no tape and no
    gradients -- the same equations as `GRU.step`, used both for the slow
    reference copy (`Encoder.code_slow`, which must never be trained
    directly and must never grow a tape) and for the fast-weights pure
    forward (`Encoder.peek`, which must not touch the real tape either).
    """

    p = params
    a_r = x @ p["W_r"] + h @ p["U_r"] + p["b_r"]
    r = _sigmoid(a_r)
    a_z = x @ p["W_z"] + h @ p["U_z"] + p["b_z"]
    z = _sigmoid(a_z)
    a_n = x @ p["W_n"] + (r * h) @ p["U_n"] + p["b_n"]
    n = np.tanh(a_n)
    return (1.0 - z) * h + z * n


class Adapter:
    """A per-body map from the body's sense-and-need-change vector to the
    core's fixed-size input, a per-body learned embedding of its anonymous
    actions, and the per-body decoder that predicts the body's raw next
    senses and need changes (R17: every body-sized piece lives here, never
    on `Encoder`).

    `inp`: `Linear(n_senses + n_needs -> cfg.d_in)`, applied to
    `concat(senses, dneeds)` -- need changes enter through the adapter
    exactly like senses do (R17's point 1).
    `act_emb`: `(n_actions, cfg.d_a)`, learned; no activation, no bias --
    a plain lookup table trained by whatever gradient flows back into the
    row of the action actually taken.
    `dec`: `MLP([cfg.d_z, cfg.hidden, n_senses + n_needs])`, the decoder,
    moved here from `Encoder`; its target is unchanged by the move (R2):
    the body's raw `(senses_next, dneeds_next)`.
    `slow_inp`: the slow reference copy of `inp`'s params (R19, Task 10a
    fix round 1), seeded here at construction as a copy of the fresh fast
    `inp` (zero distance), and blended toward the fast `inp` by
    `Encoder.update_slow`. It is per-body state -- a second `Adapter`
    sharing an `Encoder` must never blend into, or reseed, this one's
    `slow_inp` -- so it lives here, not on `Encoder`, and it is **not** a
    learned parameter: deliberately excluded from `params`/`grads` below,
    so neither `Adam` nor `n_params` ever sees it.

    `params`/`grads` alias `inp`'s own dicts (under `"inp.W"`/`"inp.b"`),
    `"act_emb"`, and `dec`'s own dicts (under `"dec.<layer>.<name>"`), so
    an `Adam` can optimise an `Adapter` exactly like any other module in
    `nn.py` (same shape of API, Task 3's convention) -- this is what lets
    `Encoder`'s per-adapter `Adam` train `inp`, `act_emb` and `dec`
    together. `slow_inp` is deliberately not in either dict.
    """

    def __init__(
        self,
        n_senses: int,
        n_needs: int,
        n_actions: int,
        cfg: Config,
        rng: np.random.Generator,
    ):
        self.n_senses = n_senses
        self.n_needs = n_needs
        self.n_actions = n_actions
        self.cfg = cfg

        self.inp = Linear(n_senses + n_needs, cfg.d_in, rng)

        # The slow reference copy of `inp` (R19): seeded immediately as a
        # copy of the fresh fast weights (zero distance), exactly like
        # the GRU's slow copy at `Encoder` construction. Per-body state,
        # so it lives here and nowhere else.
        self.slow_inp: dict[str, np.ndarray] = {
            k: v.copy() for k, v in self.inp.params.items()
        }

        scale = 1.0 / np.sqrt(max(1, cfg.d_a))
        self.act_emb = (
            rng.standard_normal((n_actions, cfg.d_a)).astype(np.float64) * scale
        )

        self.dec = MLP([cfg.d_z, cfg.hidden, n_senses + n_needs], rng)

        self.params: dict[str, np.ndarray] = {
            "inp.W": self.inp.params["W"],
            "inp.b": self.inp.params["b"],
            "act_emb": self.act_emb,
        }
        self.grads: dict[str, np.ndarray] = {
            "inp.W": self.inp.grads["W"],
            "inp.b": self.inp.grads["b"],
            "act_emb": np.zeros_like(self.act_emb),
        }
        for name, p in self.dec.params.items():
            self.params[f"dec.{name}"] = p
        for name, g in self.dec.grads.items():
            self.grads[f"dec.{name}"] = g

    def adapted(self, senses: np.ndarray, dneeds: np.ndarray) -> np.ndarray:
        """`inp.forward(concat(senses, dneeds))` -- the one place this
        concatenation happens, shared by `Encoder.step`, `_window_grads`
        and `peek` so they cannot drift apart on the input's layout."""

        return self.inp.forward(np.concatenate([senses, dneeds]))

    def action_embedding(self, prev_action: int | None) -> np.ndarray:
        """The learned embedding of `prev_action`, or a zero vector when
        there is no previous action (the very first step of a body's
        life)."""

        if prev_action is None:
            return np.zeros(self.cfg.d_a, dtype=np.float64)
        return self.act_emb[prev_action]

    def zero_grad(self) -> None:
        self.inp.zero_grad()  # also zeros self.grads["inp.W"/"inp.b"] (aliased)
        self.grads["act_emb"][...] = 0.0
        self.dec.zero_grad()  # also zeros self.grads["dec.*"] (aliased)


class Encoder:
    """The core's recurrent encoder: a `GRU` over `[adapted senses-and-
    need-changes, action embedding]`, plus a slow reference copy of the
    GRU. Holds no body-sized state at all (R17, and R19 for the slow
    copy specifically) -- `self.gru = GRU(cfg.d_in + cfg.d_a, cfg.d_z)`
    is sized purely from `cfg`, so one `Encoder` instance is byte-identical
    across bodies of any size; the decoder, all per-body sizes, and now
    the slow copy of `inp` (`adapter.slow_inp`, R19) live on `Adapter`.
    """

    def __init__(self, cfg: Config, rng: np.random.Generator):
        self.cfg = cfg

        self.gru = GRU(cfg.d_in + cfg.d_a, cfg.d_z, rng)

        # The slow reference copy of the GRU: owned by this Encoder (the
        # GRU is body-free, so there is exactly one of it), seeded
        # immediately (zero distance from the fresh fast weights). The
        # adapter's `inp` slow copy (R19) lives on `Adapter.slow_inp`
        # instead -- per-body state never belongs here.
        self.slow: dict = {
            "gru": {k: v.copy() for k, v in self.gru.params.items()},
        }

        # Truncated-BPTT window bookkeeping (Review Focus 4): bounded to
        # cfg.bptt entries, cleared on every training pass together with
        # the GRU's own tape. Each entry stores only the raw per-step
        # inputs (senses, action, dneeds), not any derived forward value,
        # so `_window_grads` can replay the forward pass from scratch
        # under the *current* parameters every time it is called -- this
        # is what makes it safe to call repeatedly under a gradient check
        # that perturbs a parameter between calls (a stale cached forward
        # value would silently ignore the perturbation).
        self._window: list[dict] = []
        self._window_h0: np.ndarray | None = None
        self.last_loss: float | None = None

        # Lazily built optimisers: one shared across this Encoder's own
        # modules (now only `gru` -- the decoder moved to the adapter,
        # R17), and one per adapter instance seen so far (a new body's
        # fresh adapter gets its own momentum state rather than inheriting
        # a previous body's; that adapter's Adam now also trains its
        # `dec`, since `adapter.params` includes it). See the Task 4
        # report for why this lives here rather than at the Agent level.
        self._opt: Adam | None = None
        self._adapter_opts: dict[int, Adam] = {}

    # ------------------------------------------------------------------
    # fast path: forward + truncated BPTT training
    # ------------------------------------------------------------------

    def step(
        self,
        adapter: Adapter,
        senses: np.ndarray,
        prev_action: int | None,
        dneeds: np.ndarray,
        h: np.ndarray,
        *,
        _auto_train: bool = True,
    ) -> np.ndarray:
        """Advance the recurrent code by one real step and return `h_new`.

        Internally appends this step's raw inputs to the current
        truncated-BPTT window and, once the window reaches `cfg.bptt`
        entries, runs `_learn_window` (one gradient pass plus one
        optimiser step, updating `adapter.inp`, `adapter.act_emb`,
        `adapter.dec` and `self.gru`), then clears the window and the
        GRU's tape. `self.last_loss` holds the most recent window's
        average decoder loss, or `None` before the first window
        completes.

        `_auto_train` is keyword-only, defaults to `True` (unchanged
        production behaviour), and exists only so tests (the gradient
        check in particular) can build a full `cfg.bptt`-length window
        without the automatic training pass consuming it before the test
        gets to call `_window_grads` itself.
        """

        senses = np.asarray(senses, dtype=np.float64)
        dneeds = np.asarray(dneeds, dtype=np.float64)
        h = np.asarray(h, dtype=np.float64)

        if not self._window:
            self._window_h0 = h.copy()

        adapted = adapter.adapted(senses, dneeds)
        act = adapter.action_embedding(prev_action)
        x = np.concatenate([adapted, act])
        h_new = self.gru.step(x, h)

        self._window.append(
            {
                "senses": senses.copy(),
                "action": prev_action,
                "dneeds": dneeds.copy(),
            }
        )

        if _auto_train and len(self._window) >= self.cfg.bptt:
            self.last_loss = self._learn_window(adapter)

        return h_new

    def peek(
        self,
        adapter: Adapter,
        senses: np.ndarray,
        prev_action: int | None,
        dneeds: np.ndarray,
        h: np.ndarray,
    ) -> np.ndarray:
        """The same forward equations as `step`, with the current fast
        weights, but pure: no window entry, no GRU tape entry, no
        training. Lets a caller (an imagining planner, or a test) ask
        "what would `h_new` be from here" without disturbing the window
        `step` is accumulating or the GRU's tape it is building.

        Computed directly from `adapter.inp.params` and `self.gru.params`
        (via `_gru_cell`, the same tape-free equations `code_slow` uses
        for the slow copy) rather than through `adapter.inp.forward` /
        `self.gru.step`, so it never touches either module's single-slot
        forward cache or tape.
        """

        senses = np.asarray(senses, dtype=np.float64)
        dneeds = np.asarray(dneeds, dtype=np.float64)
        h = np.asarray(h, dtype=np.float64)

        x_in = np.concatenate([senses, dneeds])
        adapted = x_in @ adapter.inp.params["W"] + adapter.inp.params["b"]
        act = adapter.action_embedding(prev_action)
        x = np.concatenate([adapted, act])

        return _gru_cell(self.gru.params, x, h)

    def _window_grads(self, adapter: Adapter) -> float:
        """The pure gradient pass over the stored window: zero every
        module's grads, replay the window's forward pass from
        `self._window_h0` under the *current* parameters (so this is safe
        to call repeatedly under a gradient check that perturbs a
        parameter between calls), backward once, and fill `.grads` on
        `self.gru`, `adapter.dec`, `adapter.inp` and `adapter`'s
        `act_emb`. No optimiser step, no parameter mutation -- `_learn_window`
        adds those. Returns the window's mean decoder loss.
        """

        window = self._window

        self.gru.zero_grad()
        adapter.zero_grad()
        self.gru.clear_tape()

        h = self._window_h0
        hs: list[np.ndarray] = []
        for entry in window:
            adapted = adapter.adapted(entry["senses"], entry["dneeds"])
            act = adapter.action_embedding(entry["action"])
            x = np.concatenate([adapted, act])
            h = self.gru.step(x, h)
            hs.append(h)

        dh_list: list[np.ndarray] = []
        losses: list[float] = []
        n = len(window)
        n_valid = n - 1  # every entry has a target except the last one
        for i in range(n):
            if i + 1 >= n:
                # The last entry in a window: its target is the first
                # observation of the next window, which hasn't happened
                # yet. No decoder gradient at this step; the GRU still
                # gets whatever flows back through time from later steps
                # (none, here, since this is the latest step in the tape).
                dh_list.append(np.zeros(self.cfg.d_z, dtype=np.float64))
                continue
            target = np.concatenate([window[i + 1]["senses"], window[i + 1]["dneeds"]])
            pred = adapter.dec.forward(hs[i])
            diff = pred - target
            losses.append(float(np.dot(diff, diff)) / diff.size)
            # The returned loss is the *mean* over `n_valid` entries'
            # per-entry losses (just below), so the gradient fed backward
            # here must be of that mean, not of a single entry's own loss
            # or of their sum -- divide by `n_valid` too, or `_window_grads`
            # would return `mean(losses)` while actually backpropagating
            # the gradient of `sum(losses)` (exactly `n_valid` times too
            # large; caught by `test_encoder_window_gradcheck`).
            d_pred = (2.0 / (diff.size * n_valid)) * diff
            dh_list.append(adapter.dec.backward(d_pred))

        dx_list = self.gru.backward_through_time(dh_list)

        d_in, d_a = self.cfg.d_in, self.cfg.d_a
        for entry, dx in zip(window, dx_list):
            d_adapted = dx[:d_in]
            d_act = dx[d_in : d_in + d_a]
            adapter.adapted(entry["senses"], entry["dneeds"])  # refresh Linear's single-slot cache
            adapter.inp.backward(d_adapted)  # dx w.r.t. [senses; dneeds] has no further use
            if entry["action"] is not None:
                adapter.grads["act_emb"][entry["action"]] += d_act

        return float(np.mean(losses)) if losses else 0.0

    def _learn_window(self, adapter: Adapter) -> float:
        loss = self._window_grads(adapter)

        self._core_opt().step()
        self._adapter_opt(adapter).step()

        self._window = []
        self._window_h0 = None
        self.gru.clear_tape()

        return loss

    def _core_opt(self) -> Adam:
        if self._opt is None:
            self._opt = Adam([self.gru], lr=self.cfg.lr)
        return self._opt

    def _adapter_opt(self, adapter: Adapter) -> Adam:
        key = id(adapter)
        opt = self._adapter_opts.get(key)
        if opt is None:
            opt = Adam([adapter], lr=self.cfg.lr)
            self._adapter_opts[key] = opt
        return opt

    # ------------------------------------------------------------------
    # slow reference copy
    # ------------------------------------------------------------------

    def update_slow(self, adapter: Adapter, rate: float) -> None:
        """Move every slow array exactly `rate` of the way to the matching
        fast array: `slow = (1 - rate) * slow + rate * fast`.

        Blends `adapter.slow_inp` toward `adapter.inp.params` (R19: that
        slow copy is per-body state living on `adapter`, already seeded
        at the adapter's construction, so there is always a meaningful
        previous value to blend from here -- no lazy seeding, no reseed
        branch, and no risk of one adapter's update touching another's
        slow copy, however many adapters share this `Encoder`), plus the
        GRU's own slow copy, which this `Encoder` owns directly.
        """

        fast_inp = adapter.inp.params
        for k in adapter.slow_inp:
            adapter.slow_inp[k] = (1.0 - rate) * adapter.slow_inp[k] + rate * fast_inp[k]

        for k in self.slow["gru"]:
            self.slow["gru"][k] = (1.0 - rate) * self.slow["gru"][k] + rate * self.gru.params[k]

    def code_slow(
        self,
        adapter: Adapter,
        senses: np.ndarray,
        prev_action: int | None,
        dneeds: np.ndarray,
        h_slow: np.ndarray,
    ) -> np.ndarray:
        """The stable code used by memory and learning progress: the same
        equations as `step`, but with the slow weights, no tape and no
        gradients. `act_emb` has no slow copy (only the GRU and `inp` do,
        per the plan brief), so the action embedding here is the current
        fast one.

        Reads `adapter.slow_inp` (R19) -- always present, since it is
        seeded at the adapter's own construction -- rather than any slow
        state on `self`, so this works on a fresh adapter with no prior
        `update_slow` call at all; there is no longer a "never seeded"
        error case to raise.
        """

        senses = np.asarray(senses, dtype=np.float64)
        dneeds = np.asarray(dneeds, dtype=np.float64)

        x_in = np.concatenate([senses, dneeds])
        adapted = x_in @ adapter.slow_inp["W"] + adapter.slow_inp["b"]
        act = adapter.action_embedding(prev_action)
        x = np.concatenate([adapted, act])

        return _gru_cell(self.slow["gru"], x, np.asarray(h_slow, dtype=np.float64))
