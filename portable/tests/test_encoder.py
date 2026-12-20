"""Tests for the adapter and recurrent encoder with a slow reference copy
(portable/core/encoder.py, plan Task 4; updated for Task 10a's R17 move of
every body-sized piece -- the decoder and the need-changes input -- onto
`Adapter`, leaving `Encoder` itself body-free).

Four tests named in the original brief, plus: a gradient check of the
shipped `Encoder._window_grads` pass (the one piece of new gradient-plumbing
code in this task; everything else reuses `nn.py`'s already gradient-checked
primitives); a noise-safety test (Review Focus 3's "pure noise" half,
`test_constant_sense_is_safe` above being the "never changes" half); a
purity check of the new `peek` method; and a test that two differently
sized `Adapter`s can drive one shared `Encoder` without either adapter's
own parameters leaking into the other (Task 10a's point 4).
"""

import numpy as np

from portable.config import Config
from portable.core.encoder import Adapter, Encoder

# Central-difference step for the composite window gradient check
# (`test_encoder_window_gradcheck`) only. 1e-6 (as nn.py's own test_nn.py
# uses, where every check is on a single primitive in isolation) leaves
# some chained-through-16-GRU-steps entries with floating-point roundoff
# comparable to the entry's own tiny (~1e-7) analytic magnitude, pushing
# this test's own worst entry (measured directly from this test's own
# seed=4, by calling its numeric_grad routine standalone) to rel_err
# ~3.6e-5 at EPS=1e-6 -- over the 1e-5 gate; EPS=1e-4 brings that same
# worst entry down to ~8.9e-7, clearing the gate with margin, without
# weakening the 1e-5 gate itself (controller ruling R5: make the check
# well-conditioned, not the tolerance looser). These numbers were
# re-measured after Task 10a's move of the decoder onto `adapter.dec`;
# the move changed the exact figures from an earlier measurement of
# this same test (pre-move), but not the conclusion.
EPS = 1e-4


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


def test_shapes():
    """d_z output for a body of 3 senses, 2 actions, 1 need."""

    cfg = Config()
    rng = np.random.default_rng(0)
    n_senses, n_actions, n_needs = 3, 2, 1

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    assert adapter.inp.params["W"].shape == (n_senses + n_needs, cfg.d_in)
    assert adapter.act_emb.shape == (n_actions, cfg.d_a)

    h0 = np.zeros(cfg.d_z)
    senses = rng.standard_normal(n_senses)
    dneeds = np.zeros(n_needs)

    h1 = encoder.step(adapter, senses, None, dneeds, h0)
    assert h1.shape == (cfg.d_z,)
    assert np.all(np.isfinite(h1))

    h2 = encoder.step(adapter, rng.standard_normal(n_senses), 0, dneeds, h1)
    assert h2.shape == (cfg.d_z,)


def test_slow_lags_fast():
    """After one `update_slow(0.005)` the slow weights moved exactly 0.5%
    of the way from their previous value toward the current fast value,
    for both the GRU group and the adapter's `inp` group.
    """

    cfg = Config()
    rng = np.random.default_rng(1)
    n_senses, n_actions, n_needs = 4, 3, 2
    rate = 0.005

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    def perturb(params):
        for k in params:
            params[k] = params[k] + rng.standard_normal(params[k].shape)

    # The GRU slow copy is seeded at construction (equal to the fresh fast
    # weights); the adapter's `inp` slow copy is seeded lazily on first
    # contact with a concrete adapter. Do one "warm-up" call first so both
    # groups have a settled, non-trivial slow value to blend from, then
    # bracket exactly one more `update_slow` call -- the one under test --
    # between "before" snapshots and perturbed fast weights.
    perturb(encoder.gru.params)
    encoder.update_slow(adapter, rate)
    assert encoder.slow["inp"] is not None

    slow_gru_before = {k: v.copy() for k, v in encoder.slow["gru"].items()}
    slow_inp_before = {k: v.copy() for k, v in encoder.slow["inp"].items()}

    perturb(encoder.gru.params)
    perturb(adapter.inp.params)

    encoder.update_slow(adapter, rate)

    for k in encoder.gru.params:
        expected = (1.0 - rate) * slow_gru_before[k] + rate * encoder.gru.params[k]
        np.testing.assert_allclose(encoder.slow["gru"][k], expected, rtol=0, atol=1e-12)

    for k in adapter.inp.params:
        expected = (1.0 - rate) * slow_inp_before[k] + rate * adapter.inp.params[k]
        np.testing.assert_allclose(encoder.slow["inp"][k], expected, rtol=0, atol=1e-12)


def test_constant_sense_is_safe():
    """A sense that is always 0.7 for 1,000 steps: no NaN, finite loss."""

    cfg = Config()
    rng = np.random.default_rng(2)
    n_senses, n_actions, n_needs = 3, 2, 1

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    senses = np.full(n_senses, 0.7)
    dneeds = np.zeros(n_needs)
    h = np.zeros(cfg.d_z)
    prev_action = None

    for t in range(1000):
        h = encoder.step(adapter, senses, prev_action, dneeds, h)
        assert np.all(np.isfinite(h)), f"h not finite at step {t}"
        prev_action = t % n_actions

    assert np.all(np.isfinite(h))
    for arr in encoder.gru.params.values():
        assert np.all(np.isfinite(arr))
    for arr in adapter.dec.params.values():
        assert np.all(np.isfinite(arr))
    for arr in adapter.params.values():
        assert np.all(np.isfinite(arr))
    if encoder.last_loss is not None:
        assert np.isfinite(encoder.last_loss)


def test_learns_to_predict_alternation():
    """Senses alternate [1,0],[0,1]: decoder prediction error falls below
    0.05 within 3,000 steps.
    """

    cfg = Config()
    rng = np.random.default_rng(3)
    n_senses, n_actions, n_needs = 2, 2, 1

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    patterns = [np.array([1.0, 0.0]), np.array([0.0, 1.0])]
    dneeds = np.zeros(n_needs)
    h = np.zeros(cfg.d_z)
    prev_action = None

    last_loss = None
    for t in range(3000):
        senses = patterns[t % 2]
        h = encoder.step(adapter, senses, prev_action, dneeds, h)
        prev_action = 0
        if encoder.last_loss is not None:
            last_loss = encoder.last_loss

    assert last_loss is not None, "the window never trained"
    assert last_loss < 0.05, f"final decoder loss {last_loss} >= 0.05"


def test_encoder_window_gradcheck():
    """Gradient-checks the *shipped* `Encoder._window_grads` pass itself
    (not a hand-rolled mimic of it) against central differences of its own
    returned loss, at the production window length (`cfg.bptt`): the
    decoder (now `adapter.dec`) forward/backward, the GRU's
    `backward_through_time`, and the dx -> (adapter.inp, adapter.act_emb)
    routing are all exercised exactly as `_learn_window` (and so `step`)
    uses them in production, so a regression inside `_window_grads` itself
    would be caught here (R6).

    `_window_grads` replays its window's forward pass from scratch on
    every call under whatever parameters are live at the time (needed so
    it stays correct under the fast training loop's windowing, see the
    module docstring) -- which also makes it directly usable as the
    "loss as a function of a live parameter array" central differences
    need: perturb one scalar, call `_window_grads` again, read the new
    loss off its return value.
    """

    cfg = Config()
    rng = np.random.default_rng(4)
    n_senses, n_actions, n_needs = 2, 2, 1

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    h0 = rng.standard_normal(cfg.d_z) * 0.1
    senses_seq = [rng.standard_normal(n_senses) for _ in range(cfg.bptt)]
    actions_seq = [None] + [int(rng.integers(n_actions)) for _ in range(cfg.bptt - 1)]
    dneeds_seq = [rng.standard_normal(n_needs) * 0.1 for _ in range(cfg.bptt)]

    h = h0
    for t in range(cfg.bptt):
        h = encoder.step(
            adapter, senses_seq[t], actions_seq[t], dneeds_seq[t], h, _auto_train=False
        )
    assert len(encoder._window) == cfg.bptt, "window should hold exactly cfg.bptt entries"

    def loss_now() -> float:
        return encoder._window_grads(adapter)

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

    def check(analytic: np.ndarray, numeric: np.ndarray, label: str) -> None:
        for a, n in zip(np.asarray(analytic).ravel(), np.asarray(numeric).ravel()):
            a, n = float(a), float(n)
            if abs(a) < 1e-8 and abs(n) < 1e-8:
                # Both negligible: central-difference floating-point noise
                # (controller ruling R5's absolute floor), not a real
                # entry to check.
                continue
            err = _rel_err(a, n)
            assert err < 1e-5, f"{label}: analytic={a} numeric={n} rel_err={err}"

    # Every `numeric_grad` call above restores each scalar it perturbs
    # before returning, so by now every parameter array is back to its
    # original value; one more `_window_grads` call gives the matching
    # analytic baseline to compare against. The `.grads` arrays are
    # mutated *in place* by every later `_window_grads` call (including
    # the ones inside `numeric_grad` below), so each analytic gradient
    # must be snapshotted with `.copy()` right now -- passing the live
    # array by reference into `check(...)` would read back whatever the
    # most recent `numeric_grad` call left behind, not this baseline.
    loss_now()
    analytic_inp_w = adapter.inp.grads["W"].copy()
    analytic_inp_b = adapter.inp.grads["b"].copy()
    analytic_act_emb = adapter.grads["act_emb"].copy()
    analytic_gru = {k: v.copy() for k, v in encoder.gru.grads.items()}
    analytic_dec = {k: v.copy() for k, v in adapter.dec.grads.items()}

    check(analytic_inp_w, numeric_grad(adapter.inp.params["W"]), "inp.W")
    check(analytic_inp_b, numeric_grad(adapter.inp.params["b"]), "inp.b")
    check(analytic_act_emb, numeric_grad(adapter.act_emb), "act_emb")
    for name in encoder.gru.params:
        check(analytic_gru[name], numeric_grad(encoder.gru.params[name]), f"gru.{name}")
    for name in adapter.dec.params:
        check(
            analytic_dec[name],
            numeric_grad(adapter.dec.params[name]),
            f"dec.{name}",
        )


def test_noise_sense_is_safe():
    """Pure random-noise senses for a few hundred steps with learning on:
    `h`, the loss and every parameter stay finite (Review Focus 3's
    "pure noise" half; `test_constant_sense_is_safe` above covers the
    "never changes" half). Learning progress staying near 0 for noise is
    `progress.py`'s job (Task 7), not this task's -- here only
    numerical safety is checked.
    """

    cfg = Config()
    rng = np.random.default_rng(5)
    n_senses, n_actions, n_needs = 3, 2, 2

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    h = np.zeros(cfg.d_z)
    prev_action = None

    for t in range(500):
        senses = rng.standard_normal(n_senses)
        dneeds = rng.standard_normal(n_needs) * 0.1
        h = encoder.step(adapter, senses, prev_action, dneeds, h)
        assert np.all(np.isfinite(h)), f"h not finite at step {t}"
        prev_action = int(rng.integers(n_actions))

        if encoder.last_loss is not None:
            assert np.isfinite(encoder.last_loss), f"loss not finite at step {t}"

    for arr in encoder.gru.params.values():
        assert np.all(np.isfinite(arr))
    for arr in adapter.dec.params.values():
        assert np.all(np.isfinite(arr))
    for arr in adapter.params.values():
        assert np.all(np.isfinite(arr))


def test_peek_is_pure():
    """`peek` computes the same `h_new` the equivalent real `step` would,
    using the same fast weights, but touches neither the truncated-BPTT
    window nor the GRU's tape, and trains nothing (Task 10a's new method,
    needed so an imagining planner -- or a test -- can ask "what would
    happen" without disturbing the step loop's own bookkeeping).
    """

    cfg = Config()
    rng = np.random.default_rng(30)
    n_senses, n_actions, n_needs = 3, 2, 1

    adapter = Adapter(n_senses, n_needs, n_actions, cfg, rng)
    encoder = Encoder(cfg, rng)

    h = np.zeros(cfg.d_z)
    senses = rng.standard_normal(n_senses)
    dneeds = np.zeros(n_needs)

    h_peek = encoder.peek(adapter, senses, None, dneeds, h)

    # peek must not have appended to the window or the GRU's tape.
    assert encoder._window == []
    assert encoder.gru.tape == []

    # Pure and deterministic: calling it again from the same inputs and
    # the same (untouched) weights gives the identical result.
    h_peek2 = encoder.peek(adapter, senses, None, dneeds, h)
    np.testing.assert_allclose(h_peek, h_peek2)

    adapter_params_before = {k: v.copy() for k, v in adapter.params.items()}
    gru_params_before = {k: v.copy() for k, v in encoder.gru.params.items()}

    # A real step from the same starting point runs the exact same
    # equations with the exact same (still-untrained) weights, so it must
    # produce the same h_new peek predicted.
    h_step = encoder.step(adapter, senses, None, dneeds, h)
    np.testing.assert_allclose(h_peek, h_step)

    # peek itself never mutates a parameter (only the real step's window
    # bookkeeping above could have, and cfg.bptt=16 means one step alone
    # never triggers training).
    for k, v in adapter.params.items():
        np.testing.assert_array_equal(v, adapter_params_before[k])
    for k, v in encoder.gru.params.items():
        np.testing.assert_array_equal(v, gru_params_before[k])


def test_two_adapters_share_encoder_core_unchanged():
    """Two `Adapter`s of different body sizes (3 senses / 2 actions / 1
    need, and 5 senses / 4 actions / 2 needs) both drive the same
    `Encoder` -- body-free since Task 10a's R17, so this must work with
    no shape mismatch at all. Training through the second adapter's body
    (a full `cfg.bptt`-step window, so its window-learn actually fires)
    must not change the first adapter's own parameters: the per-body
    state lives only on each `Adapter`, never on the shared `Encoder`.
    """

    cfg = Config()
    rng = np.random.default_rng(20)
    encoder = Encoder(cfg, rng)

    adapter_a = Adapter(3, 1, 2, cfg, np.random.default_rng(21))
    adapter_b = Adapter(5, 2, 4, cfg, np.random.default_rng(22))

    h = np.zeros(cfg.d_z)
    prev_action = None
    for _ in range(cfg.bptt):
        senses = rng.standard_normal(3)
        dneeds = rng.standard_normal(1) * 0.1
        h = encoder.step(adapter_a, senses, prev_action, dneeds, h)
        prev_action = int(rng.integers(2))
    assert encoder.last_loss is not None, "adapter_a's window should have trained"

    adapter_a_params_before = {k: v.copy() for k, v in adapter_a.params.items()}

    h2 = np.zeros(cfg.d_z)
    prev_action2 = None
    for _ in range(cfg.bptt):
        senses = rng.standard_normal(5)
        dneeds = rng.standard_normal(2) * 0.1
        h2 = encoder.step(adapter_b, senses, prev_action2, dneeds, h2)
        prev_action2 = int(rng.integers(4))
    assert encoder.last_loss is not None, "adapter_b's window should have trained too"

    for k, v in adapter_a.params.items():
        np.testing.assert_array_equal(v, adapter_a_params_before[k])
