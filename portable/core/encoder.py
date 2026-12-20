"""Per-body adapter and the core's recurrent encoder with a slow reference
copy (plan v1, Task 4).

`Adapter` is the only place that knows a body's runtime sizes (`n_senses`,
`n_actions`); `Encoder` is the (eventually core-shared) recurrent code that
turns an adapted sense vector, the previous action's embedding and the
need changes into a compact code `h` of "the situation now" (design v2,
section 5, part 2). Both are built only from `Linear`, `MLP`, `GRU` and
`Adam` (Task 3) and the `Config` (Task 1); neither imports anything from
`portable/worlds/`.

Two rulings this file follows (from the controller, not the plan text
verbatim):
- The decoder predicts the body's RAW next senses and need changes, not
  the adapter's own output -- a target that moves with the adapter being
  learned could let the whole system collapse to a trivial fixed point.
  So the decoder's target is always `(senses_next, dneeds_next)` as the
  body reports them, independent of `Adapter.inp`.
- `act_emb` is a learned `(n_actions, d_a)` array with no sub-module of
  its own; `Adapter` gives it a `params`/`grads` entry directly, aliased
  to the same array object, so it can sit in an `Adam`'s module list next
  to ordinary `Linear`/`MLP`/`GRU` modules.

Truncated BPTT (Review Focus 4, pinned to this task): `Encoder` keeps a
window of at most `cfg.bptt` steps' bookkeeping and the `GRU`'s own tape;
every time the window fills, it runs one backward pass through the window
and clears both, so a life of any length uses bounded memory. The very
last step of a window has no target yet (its target is the first
observation of the *next* window) and is dropped at the window boundary
rather than carried over -- a small, intentional edge loss standard to
windowed truncated BPTT.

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
    gradients -- the same equations as `GRU.step`, used for the slow
    reference copy (`Encoder.code_slow`), which must never be trained
    directly and must never grow a tape.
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
    """A per-body map from the body's sense vector to the core's fixed-size
    input, and a per-body learned embedding of its anonymous actions.

    `inp`: `Linear(n_senses -> cfg.d_in)`.
    `act_emb`: `(n_actions, cfg.d_a)`, learned; no activation, no bias --
    a plain lookup table trained by whatever gradient flows back into the
    row of the action actually taken.

    `params`/`grads` alias `inp`'s own dicts (under `"inp.W"`/`"inp.b"`)
    plus `"act_emb"`, so an `Adam` can optimise an `Adapter` exactly like
    any other module in `nn.py` (same shape of API, Task 3's convention).
    """

    def __init__(self, n_senses: int, n_actions: int, cfg: Config, rng: np.random.Generator):
        self.n_senses = n_senses
        self.n_actions = n_actions
        self.cfg = cfg

        self.inp = Linear(n_senses, cfg.d_in, rng)

        scale = 1.0 / np.sqrt(max(1, cfg.d_a))
        self.act_emb = (
            rng.standard_normal((n_actions, cfg.d_a)).astype(np.float64) * scale
        )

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


class Encoder:
    """The core's recurrent encoder: a `GRU` over `[adapted senses, action
    embedding, need changes]`, plus a decoder trained to predict the next
    raw senses and need changes, plus a slow reference copy of the GRU and
    the adapter's `inp`.

    `n_senses` is not in the plan brief's one-line signature for `Encoder`
    (only `n_needs` is), but the decoder's output width is `n_senses +
    n_needs` by the controller's ruling above, so the constructor needs it;
    this is a body-contract runtime size like any other (Global
    Constraints: "sizes come only from the body's n_senses, n_needs,
    n_actions"), not a named thing.
    """

    def __init__(self, n_senses: int, n_needs: int, cfg: Config, rng: np.random.Generator):
        self.n_senses = n_senses
        self.n_needs = n_needs
        self.cfg = cfg

        self.gru = GRU(cfg.d_in + cfg.d_a + n_needs, cfg.d_z, rng)
        self.decoder = MLP([cfg.d_z, cfg.hidden, n_senses + n_needs], rng)

        # The slow reference copy: GRU is owned by this Encoder, so it can
        # be seeded immediately (zero distance from the fresh fast
        # weights). The adapter's `inp` is a foreign, per-body object not
        # held here, so its slow copy is seeded lazily on first contact in
        # `update_slow`.
        self.slow: dict = {
            "gru": {k: v.copy() for k, v in self.gru.params.items()},
            "inp": None,
        }

        # Truncated-BPTT window bookkeeping (Review Focus 4): bounded to
        # cfg.bptt entries, cleared on every training pass together with
        # the GRU's own tape.
        self._window: list[dict] = []
        self.last_loss: float | None = None

        # Lazily built optimisers: one shared across this Encoder's own
        # modules (gru, decoder), and one per adapter instance seen so far
        # (a new body's fresh adapter gets its own momentum state rather
        # than inheriting a previous body's). See the Task 4 report for
        # why this lives here rather than at the (not-yet-built) Agent
        # level.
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
    ) -> np.ndarray:
        """Advance the recurrent code by one real step and return `h_new`.

        Internally appends this step to the current truncated-BPTT window
        and, once the window reaches `cfg.bptt` entries, runs one backward
        pass and an optimiser step over it (updating `adapter.inp`,
        `adapter.act_emb`, `self.gru` and `self.decoder`), then clears the
        window and the GRU's tape. `self.last_loss` holds the most recent
        window's average decoder loss, or `None` before the first window
        completes.
        """

        senses = np.asarray(senses, dtype=np.float64)
        dneeds = np.asarray(dneeds, dtype=np.float64)

        adapted = adapter.inp.forward(senses)
        act = adapter.action_embedding(prev_action)
        x = np.concatenate([adapted, act, dneeds])
        h = np.asarray(h, dtype=np.float64)
        h_new = self.gru.step(x, h)

        # The decoder predicts the *next* observation from the state
        # *after* incorporating this step's senses (h_new), not from the
        # state that preceded this step -- h_new is "the situation now,
        # having just seen senses", which is what should let the decoder
        # anticipate what comes next.
        self._window.append(
            {
                "senses": senses.copy(),
                "action": prev_action,
                "h": h_new,
                "target_obs": None,
            }
        )
        if len(self._window) >= 2:
            self._window[-2]["target_obs"] = np.concatenate([senses, dneeds])

        if len(self._window) >= self.cfg.bptt:
            self.last_loss = self._learn_window(adapter)

        return h_new

    def _learn_window(self, adapter: Adapter) -> float:
        window = self._window

        self.gru.zero_grad()
        self.decoder.zero_grad()
        adapter.zero_grad()

        dh_list: list[np.ndarray] = []
        losses: list[float] = []
        for entry in window:
            if entry["target_obs"] is None:
                # The last entry in a window: its target is the first
                # observation of the next window, which hasn't happened
                # yet. No decoder gradient at this step; the GRU still
                # gets whatever flows back through time from later steps
                # (none, here, since this is the latest step in the tape).
                dh_list.append(np.zeros(self.cfg.d_z, dtype=np.float64))
                continue
            pred = self.decoder.forward(entry["h"])
            diff = pred - entry["target_obs"]
            losses.append(float(np.dot(diff, diff)) / diff.size)
            d_pred = (2.0 / diff.size) * diff
            dh_list.append(self.decoder.backward(d_pred))

        dx_list = self.gru.backward_through_time(dh_list)

        d_in, d_a = self.cfg.d_in, self.cfg.d_a
        for entry, dx in zip(window, dx_list):
            d_sense = dx[:d_in]
            d_act = dx[d_in : d_in + d_a]
            # dx[d_in + d_a:] is the gradient w.r.t. the need-changes
            # input; no learnable parameter produces it, so it is dropped.
            adapter.inp.forward(entry["senses"])  # refresh Linear's single-slot cache
            adapter.inp.backward(d_sense)
            if entry["action"] is not None:
                adapter.grads["act_emb"][entry["action"]] += d_act

        self._core_opt().step()
        self._adapter_opt(adapter).step()

        self._window = []
        self.gru.clear_tape()

        return float(np.mean(losses)) if losses else 0.0

    def _core_opt(self) -> Adam:
        if self._opt is None:
            self._opt = Adam([self.gru, self.decoder], lr=self.cfg.lr)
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

        The adapter's `inp` slow copy is seeded (not blended) the first
        time any adapter is seen, or whenever a differently-shaped adapter
        arrives (a fresh adapter for a new body, Review Focus 5) -- in
        both cases there is no meaningful "previous slow value" to blend
        from yet, so the right starting point is the current fast value
        (zero distance), exactly like the GRU's slow copy at construction.
        """

        fast_inp = adapter.inp.params
        if self.slow["inp"] is None or set(self.slow["inp"]) != set(fast_inp) or any(
            self.slow["inp"][k].shape != fast_inp[k].shape for k in fast_inp
        ):
            self.slow["inp"] = {k: v.copy() for k, v in fast_inp.items()}
        else:
            for k in self.slow["inp"]:
                self.slow["inp"][k] = (1.0 - rate) * self.slow["inp"][k] + rate * fast_inp[k]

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
        """

        if self.slow["inp"] is None:
            raise RuntimeError(
                "code_slow called before any update_slow seeded the slow "
                "copy of this adapter's inp"
            )

        senses = np.asarray(senses, dtype=np.float64)
        dneeds = np.asarray(dneeds, dtype=np.float64)

        adapted = senses @ self.slow["inp"]["W"] + self.slow["inp"]["b"]
        act = adapter.action_embedding(prev_action)
        x = np.concatenate([adapted, act, dneeds])

        return _gru_cell(self.slow["gru"], x, np.asarray(h_slow, dtype=np.float64))
