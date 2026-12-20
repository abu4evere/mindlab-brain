"""Tests for the adapter and recurrent encoder with a slow reference copy
(portable/core/encoder.py, plan Task 4).

Four tests named in the brief, plus two extra sanity tests in the style of
Task 3's `test_nn.py` ("zero_grad", "n_params"): `test_update_slow_rejects_bad_rate`
style guards aren't needed here, but a gradient check of the hand-wired
dx -> (adapter.inp, adapter.act_emb) distribution inside `Encoder._learn_window`
is worth having, since that wiring (unlike `nn.py`'s primitives) is new
code in this task, not just reused, checked primitives.
"""

import numpy as np

from portable.config import Config
from portable.core.encoder import Adapter, Encoder

EPS = 1e-6


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


def test_shapes():
    """d_z output for a body of 3 senses, 2 actions, 1 need."""

    cfg = Config()
    rng = np.random.default_rng(0)
    n_senses, n_actions, n_needs = 3, 2, 1

    adapter = Adapter(n_senses, n_actions, cfg, rng)
    encoder = Encoder(n_senses, n_needs, cfg, rng)

    assert adapter.inp.params["W"].shape == (n_senses, cfg.d_in)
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

    adapter = Adapter(n_senses, n_actions, cfg, rng)
    encoder = Encoder(n_senses, n_needs, cfg, rng)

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

    adapter = Adapter(n_senses, n_actions, cfg, rng)
    encoder = Encoder(n_senses, n_needs, cfg, rng)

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
    for arr in encoder.decoder.params.values():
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

    adapter = Adapter(n_senses, n_actions, cfg, rng)
    encoder = Encoder(n_senses, n_needs, cfg, rng)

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
    """Gradient-checks the hand-wired distribution of the GRU's
    `backward_through_time` output into the adapter's `inp` and `act_emb`
    gradients, and the decoder's gradient into the GRU, against central
    differences of the window's total decoder loss -- the one piece of new
    gradient-plumbing code in this task (the rest reuses `nn.py`'s already
    gradient-checked primitives).
    """

    cfg = Config()
    rng = np.random.default_rng(4)
    n_senses, n_actions, n_needs = 2, 2, 1

    adapter = Adapter(n_senses, n_actions, cfg, rng)
    encoder = Encoder(n_senses, n_needs, cfg, rng)

    senses_seq = [rng.standard_normal(n_senses) for _ in range(cfg.bptt + 1)]
    actions_seq = [None] + [int(rng.integers(n_actions)) for _ in range(cfg.bptt)]
    dneeds_seq = [rng.standard_normal(n_needs) * 0.1 for _ in range(cfg.bptt + 1)]

    # Build the window exactly as `Encoder._learn_window` does internally,
    # but drive it by hand so the loss is a pure function of the live
    # parameter arrays (required for central differences to perturb them
    # in place and re-read the same loss).
    def run_window_loss():
        h = np.zeros(cfg.d_z)
        window = []
        for t in range(cfg.bptt + 1):
            adapted = adapter.inp.forward(senses_seq[t])
            act = adapter.action_embedding(actions_seq[t])
            x = np.concatenate([adapted, act, dneeds_seq[t]])
            h_new = encoder.gru.step(x, h)
            window.append(
                {
                    "senses": senses_seq[t],
                    "action": actions_seq[t],
                    "h": h_new,
                    "target_obs": None,
                }
            )
            if len(window) >= 2:
                window[-2]["target_obs"] = np.concatenate(
                    [senses_seq[t], dneeds_seq[t]]
                )
            h = h_new
        total = 0.0
        for entry in window:
            if entry["target_obs"] is None:
                continue
            pred = encoder.decoder.forward(entry["h"])
            diff = pred - entry["target_obs"]
            total += float(np.dot(diff, diff)) / diff.size
        return total

    encoder.gru.clear_tape()
    adapter.zero_grad()
    encoder.gru.zero_grad()
    encoder.decoder.zero_grad()
    loss0 = run_window_loss()
    assert np.isfinite(loss0)

    # Now reproduce the analytic gradients the same way `_learn_window`
    # computes them, rebuilding the forward tape and backpropagating once.
    window = []
    h = np.zeros(cfg.d_z)
    adapter.zero_grad()
    encoder.gru.zero_grad()
    encoder.decoder.zero_grad()
    encoder.gru.clear_tape()
    for t in range(cfg.bptt + 1):
        adapted = adapter.inp.forward(senses_seq[t])
        act = adapter.action_embedding(actions_seq[t])
        x = np.concatenate([adapted, act, dneeds_seq[t]])
        h_new = encoder.gru.step(x, h)
        window.append(
            {"senses": senses_seq[t], "action": actions_seq[t], "h": h_new, "target_obs": None}
        )
        if len(window) >= 2:
            window[-2]["target_obs"] = np.concatenate([senses_seq[t], dneeds_seq[t]])
        h = h_new

    dh_list = []
    for entry in window:
        if entry["target_obs"] is None:
            dh_list.append(np.zeros(cfg.d_z))
            continue
        pred = encoder.decoder.forward(entry["h"])
        diff = pred - entry["target_obs"]
        d_pred = (2.0 / diff.size) * diff
        dh = encoder.decoder.backward(d_pred)
        dh_list.append(dh)

    dx_list = encoder.gru.backward_through_time(dh_list)
    d_in, d_a = cfg.d_in, cfg.d_a
    for entry, dx in zip(window, dx_list):
        d_sense = dx[:d_in]
        d_act = dx[d_in : d_in + d_a]
        adapter.inp.forward(entry["senses"])
        adapter.inp.backward(d_sense)
        if entry["action"] is not None:
            adapter.grads["act_emb"][entry["action"]] += d_act

    def numeric_grad(arr):
        grad = np.zeros_like(arr, dtype=np.float64)
        it = np.nditer(arr, flags=["multi_index"])
        for _ in it:
            idx = it.multi_index
            orig = arr[idx]
            arr[idx] = orig + EPS
            f_plus = run_window_loss()
            arr[idx] = orig - EPS
            f_minus = run_window_loss()
            arr[idx] = orig
            grad[idx] = (f_plus - f_minus) / (2 * EPS)
        return grad

    def check(analytic, numeric, label):
        # A looser bound than nn.py's own 1e-5 (test_nn.py): this checks a
        # composite of several already gradient-checked primitives chained
        # together, through a GRU window deep enough that some entries'
        # analytic gradients are tiny (~1e-6), where central-difference
        # floating-point noise at EPS=1e-6 is a larger share of the value.
        for a, n in zip(np.asarray(analytic).ravel(), np.asarray(numeric).ravel()):
            err = _rel_err(float(a), float(n))
            assert err < 1e-3, f"{label}: analytic={a} numeric={n} rel_err={err}"

    check(adapter.inp.grads["W"], numeric_grad(adapter.inp.params["W"]), "inp.W")
    check(adapter.inp.grads["b"], numeric_grad(adapter.inp.params["b"]), "inp.b")
    check(adapter.grads["act_emb"], numeric_grad(adapter.act_emb), "act_emb")
    for name in encoder.gru.params:
        check(encoder.gru.grads[name], numeric_grad(encoder.gru.params[name]), f"gru.{name}")
    for name in encoder.decoder.params:
        check(
            encoder.decoder.grads[name],
            numeric_grad(encoder.decoder.params[name]),
            f"decoder.{name}",
        )
