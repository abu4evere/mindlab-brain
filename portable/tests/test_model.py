"""Tests for the action model and its per-body need head with reliability
(portable/core/model.py, plan Task 5; updated for Task 10a's R17 split of
`ActionModel` -- the shared, body-free predictor of `z_next` -- from
`NeedHead`, the per-body predictor of `dneeds` and owner of that body's
reliability table).

Two tests named in the original brief (`test_learns_deterministic_map`,
`test_reliability_tracks_error`), plus:
- `test_action_model_gradcheck`: a gradient check of the model's own loss
  against its parameters (Global Constraints: "every gradient hand-written
  and gradient-checked"), using the shipped `ActionModel._grad_pass` as the
  loss function so what is checked is exactly what `learn` runs -- now
  checking the head's two `Linear`s too, since `_grad_pass` trains both
  halves in one call.
- `test_param_count`: reports the shared `ActionModel`'s total learned-number
  count (now body-free, so it no longer depends on `n_needs`).
- `test_head_param_count`: reports `NeedHead`'s own count (depends only on
  `n_needs`, never on senses or actions).
- `test_rejects_wrong_shapes`: the boundary validation `predict` and
  `learn` must do on `z`, `a_emb`, `z_next_true`, `dneeds_true`.
- `test_reliability_untried_action`: the fallback rule for an action index
  never passed to `learn` (controller ruling R9), now read off the head.
- `test_two_heads_share_model_core_unchanged`: two `NeedHead`s of
  different `n_needs` both use one shared `ActionModel`; learning through
  the second head must not touch the first head's own parameters
  (Task 10a's point 4).

History of `test_learns_deterministic_map`: fix round 1 (controller ruling
R10) replaced the brief's absolute `error < 0.01` gate -- which turned out
to be satisfied almost entirely by "training makes outputs small", not by
the model using the action at all -- with two scale-free contrasts against
an action-blind control and a zero predictor. With the plain
concatenate-then-`MLP` form `ActionModel` had at the time, *neither*
contrast was met at either scale tried (trained/action-blind ratio ~1.00:
the model had learned nothing `a_emb`-specific), so the test was kept
`xfail(strict=True)` carrying the measured numbers as a capacity finding.

Fix round 2 (controller ruling R11) diagnosed *why*: a `tanh`-MLP over
`[z; a_emb]` has no `z`-times-`a_emb` term at any layer (`tanh` is odd; a
`Linear` is linear in each input separately), so it structurally cannot
represent an effect depending on both the situation and the action.
`model.py` now computes `f = (W_z z + b_z) * (W_a a_emb + b_a)` as its
first operation (Oh et al. 2015's action-conditional factoring) before any
output layer. With that change, the same R10 contrasts pass with real
margins at the brief's `z ~ U(-1, 1)` and 5,000 updates (see the
function's own docstring for the measured numbers) -- so the `xfail` is
removed. Task 10a's split keeps this factoring (and so these numbers)
unchanged: `f` is still computed once and shared, just now with the
output layers that consume it split across two objects.
"""

import numpy as np
import pytest

from portable.config import Config
from portable.core.model import ActionModel, NeedHead
from portable.core.nn import n_params

# Central-difference step for the parameter gradient check
# (`test_action_model_gradcheck`). 1e-6 (nn.py's own single-primitive
# default) was re-measured after Task 10a split the shared factors `f`
# between `ActionModel`'s and `NeedHead`'s output layers: on this test's
# own seed=9, 1e-6 now leaves a worst-case relative error of ~3.2e-3 --
# well over the 1e-5 gate, the extra cancellation from summing two
# consumers' gradient into `f` (`d_f_from_z + d_f_from_n`) apparently
# making the check more sensitive to the finite-difference step than
# the pre-split single-consumer `f` was. EPS=1e-4 clears every
# parameter with real margin (measured worst rel_err ~4.6e-6 on this
# same seed), the same reasoning `test_encoder.py` uses for its own EPS
# (controller ruling: make the check well-conditioned, not the
# tolerance looser).
EPS = 1e-4


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


def test_learns_deterministic_map():
    """Toy (kept exactly as the plan specifies, unchanged across both fix
    rounds and Task 10a's split): 3 actions with fixed random embeddings;
    z drawn from a bounded distribution; z_next = z rolled by the action's
    index, dneeds = -0.1 for action 0 else 0.

    R10's two scale-free contrasts, measured on a held-out batch of 500
    fresh examples after the brief's 5,000 updates, at the brief's
    `z ~ U(-1, 1)`:
    (a) the trained model's error < 0.5x an action-blind control's (same
        seed, same data stream, `a_emb` replaced by zeros throughout);
    (b) the trained model's error < 0.2x an untrained all-zero predictor's.

    With round 2's multiplicative form (R11), before Task 10a's split,
    both were met with real margin (seed=0): trained=0.01458,
    action-blind=0.21819 (ratio 0.067, gate (a) wants <0.5),
    zero-predictor=0.31711 (ratio 0.046, gate (b) wants <0.2) -- a 15x
    and 22x margin respectively, not a near-miss.

    Task 10a's split changed these numbers: splitting the one `Adam`
    that used to optimise `z_next` and `dneeds` together into a separate
    `Adam` for `ActionModel` and one for `NeedHead` changes the training
    trajectory even though the shared factors `f` and the per-output
    forward/backward math are otherwise the same. Re-measured after the
    split (same seed=0, same train/held-out streams): trained=0.02152,
    action-blind=0.21837 (ratio 0.099, gate (a) wants <0.5),
    zero-predictor=0.31711 (ratio 0.068, gate (b) wants <0.2) -- about a
    5x and 3x margin respectively. Both gates still clear comfortably,
    just with smaller margins than before the split.
    """

    cfg = Config()
    n_needs = 1
    n_actions = 3
    shifts = [0, 1, 2]
    scale = 1.0  # the brief's z ~ U(-1, 1)
    seed = 0

    def make_target(z: np.ndarray, a: int) -> tuple[np.ndarray, np.ndarray]:
        z_next_true = np.roll(z, shifts[a])
        dneeds_true = np.array([-0.1]) if a == 0 else np.array([0.0])
        return z_next_true, dneeds_true

    # One data rng drives both pairs' training stream and the held-out
    # batch, so "same seed, same data stream" (R10's wording for the
    # action-blind control) is exact, not approximate.
    data_rng = np.random.default_rng(seed)
    a_embs = data_rng.standard_normal((n_actions, cfg.d_a)) / np.sqrt(cfg.d_a)
    train = [
        (int(data_rng.integers(n_actions)), data_rng.uniform(-scale, scale, size=cfg.d_z))
        for _ in range(5000)
    ]
    held_out = [
        (int(data_rng.integers(n_actions)), data_rng.uniform(-scale, scale, size=cfg.d_z))
        for _ in range(500)
    ]
    zero_emb = np.zeros(cfg.d_a)

    # Same model/head-init seeds for both pairs, so the only difference
    # between (model, head) and (blind, blind_head) is whether `a_emb` or
    # an all-zero vector of the same width is fed to `learn`/`predict`.
    model = ActionModel(cfg, np.random.default_rng(seed + 1000))
    head = NeedHead(n_needs, cfg, np.random.default_rng(seed + 2000))
    for a, z in train:
        z_next_true, dneeds_true = make_target(z, a)
        model.learn(z, a_embs[a], z_next_true, dneeds_true, a, head)

    blind = ActionModel(cfg, np.random.default_rng(seed + 1000))
    blind_head = NeedHead(n_needs, cfg, np.random.default_rng(seed + 2000))
    for a, z in train:
        z_next_true, dneeds_true = make_target(z, a)
        blind.learn(z, zero_emb, z_next_true, dneeds_true, a, blind_head)

    def eval_err(m: ActionModel, h: NeedHead, use_real_emb: bool) -> float:
        errs = []
        for a, z in held_out:
            z_next_true, dneeds_true = make_target(z, a)
            emb = a_embs[a] if use_real_emb else zero_emb
            z_pred, d_pred = m.predict(z, emb, h)
            diff = np.concatenate([z_pred - z_next_true, d_pred - dneeds_true])
            errs.append(float(np.dot(diff, diff)) / diff.size)
        return float(np.mean(errs))

    trained_err = eval_err(model, head, use_real_emb=True)
    blind_err = eval_err(blind, blind_head, use_real_emb=False)
    zero_err = float(
        np.mean(
            [
                float(np.dot(t, t)) / t.size
                for a, z in held_out
                for t in [np.concatenate(make_target(z, a))]
            ]
        )
    )

    assert trained_err < 0.5 * blind_err, (
        f"trained {trained_err:.5f} not < 0.5x action-blind {blind_err:.5f} "
        f"(ratio {trained_err / blind_err:.3f})"
    )
    assert trained_err < 0.2 * zero_err, (
        f"trained {trained_err:.5f} not < 0.2x zero-predictor {zero_err:.5f} "
        f"(ratio {trained_err / zero_err:.3f})"
    )


def test_reliability_tracks_error():
    """One action's outcome is a deterministic function of z (identity);
    another's is independent random noise, unlearnable from z. After
    enough interleaved updates, the random action's running reliability
    error (now read off the head) is higher (less reliable) than the
    deterministic action's.
    """

    cfg = Config()
    rng = np.random.default_rng(7)
    n_needs = 1
    scale = 0.1
    DET, RAND = 0, 1

    model = ActionModel(cfg, rng)
    head = NeedHead(n_needs, cfg, rng)
    a_embs = rng.standard_normal((2, cfg.d_a)) / np.sqrt(cfg.d_a)

    for _ in range(4000):
        a = int(rng.integers(2))
        z = rng.uniform(-scale, scale, size=cfg.d_z)
        if a == DET:
            z_next_true = z.copy()
            dneeds_true = np.array([0.0])
        else:
            z_next_true = rng.uniform(-scale, scale, size=cfg.d_z)
            dneeds_true = rng.uniform(-0.1, 0.1, size=n_needs)
        model.learn(z, a_embs[a], z_next_true, dneeds_true, a, head)

    det_reliability = head.reliability(DET)
    rand_reliability = head.reliability(RAND)
    assert rand_reliability > det_reliability, (
        f"random action's reliability error {rand_reliability} is not "
        f"greater than the deterministic action's {det_reliability}"
    )


def test_reliability_untried_action():
    """An action index never passed to `learn` returns the largest running
    error among the actions that have been -- and 0.0 before any action
    has been learned from at all. Reliability is the head's own state.
    """

    cfg = Config()
    rng = np.random.default_rng(11)
    n_needs = 1
    model = ActionModel(cfg, rng)
    head = NeedHead(n_needs, cfg, rng)

    assert head.reliability(0) == 0.0  # nothing learned yet

    a_emb0 = rng.standard_normal(cfg.d_a)
    a_emb1 = rng.standard_normal(cfg.d_a)
    z = rng.standard_normal(cfg.d_z) * 0.1
    z_next = rng.standard_normal(cfg.d_z) * 0.1
    dneeds = rng.standard_normal(n_needs) * 0.1

    err0 = model.learn(z, a_emb0, z_next, dneeds, a=0, head=head)
    err1 = model.learn(z, a_emb1, z_next, dneeds, a=1, head=head)

    # Action 2 was never learned: it must report the largest of the two
    # tried actions' reliabilities, never 0.0 and never a value outside
    # that set.
    assert head.reliability(2) == max(head.reliability(0), head.reliability(1))
    assert head.reliability(2) == max(err0, err1)


def test_rejects_wrong_shapes():
    """`predict` and `learn` validate every array's length at the boundary
    (Review Focus 2's spirit, applied to this module's own inputs)."""

    cfg = Config()
    rng = np.random.default_rng(3)
    n_needs = 2
    model = ActionModel(cfg, rng)
    head = NeedHead(n_needs, cfg, rng)

    z = np.zeros(cfg.d_z)
    a_emb = np.zeros(cfg.d_a)
    z_next = np.zeros(cfg.d_z)
    dneeds = np.zeros(n_needs)

    with pytest.raises(ValueError):
        model.predict(np.zeros(cfg.d_z + 1), a_emb, head)
    with pytest.raises(ValueError):
        model.predict(z, np.zeros(cfg.d_a - 1), head)
    with pytest.raises(ValueError):
        model.learn(z, a_emb, np.zeros(cfg.d_z + 1), dneeds, a=0, head=head)
    with pytest.raises(ValueError):
        model.learn(z, a_emb, z_next, np.zeros(n_needs + 1), a=0, head=head)

    # valid shapes do not raise
    model.predict(z, a_emb, head)
    model.learn(z, a_emb, z_next, dneeds, a=0, head=head)


def test_param_count():
    """The shared `ActionModel`'s total learned numbers -- body-free since
    Task 10a's R17, so it no longer depends on `n_needs` at all: `lin_z`
    (d_z*F+F=800) + `lin_a` (d_a*F+F=224) + `lin_o` (F*d_z+d_z=792) +
    `lin_s` ((d_z+d_a)*d_z+d_z=744) = 2,560 at the defaults (Global
    Constraints: "the core's learned numbers total a few thousand, report
    the count in a test")."""

    cfg = Config()
    rng = np.random.default_rng(42)
    model = ActionModel(cfg, rng)

    assert n_params([model]) == 2560


def test_head_param_count():
    """`NeedHead`'s total learned numbers depend only on `n_needs` (and
    `cfg`'s globally fixed `d_z`/`d_a`/`hidden`) -- never on `n_senses` or
    `n_actions`: `lin_on` (F*n_needs+n_needs) + `lin_sn`
    ((d_z+d_a)*n_needs+n_needs). At the button world's `n_needs=1`: 33 + 31
    = 64."""

    cfg = Config()
    rng = np.random.default_rng(43)
    head = NeedHead(1, cfg, rng)

    assert n_params([head]) == 64


def test_two_heads_share_model_core_unchanged():
    """Two `NeedHead`s of different `n_needs` (1 and 3) both use the same
    shared `ActionModel`. Learning through the second head must not
    change the first head's own parameters -- the per-body reliability
    table and output layers are fully independent per-body state; the
    shared `ActionModel` (and only it) is what both have in common
    (Task 10a's point 4).
    """

    cfg = Config()
    rng = np.random.default_rng(13)
    model = ActionModel(cfg, rng)
    head_a = NeedHead(1, cfg, np.random.default_rng(14))
    head_b = NeedHead(3, cfg, np.random.default_rng(15))

    z = rng.standard_normal(cfg.d_z) * 0.1
    a_emb = rng.standard_normal(cfg.d_a) * 0.1
    z_next = rng.standard_normal(cfg.d_z) * 0.1

    model.learn(z, a_emb, z_next, rng.standard_normal(1) * 0.1, a=0, head=head_a)

    head_a_params_before = {k: v.copy() for k, v in head_a.params.items()}
    model_params_before = {k: v.copy() for k, v in model.params.items()}

    # A different body (3 needs instead of 1) learning through head_b must
    # not crash (same shared model, different-sized head) and must not
    # touch head_a's own parameters.
    model.learn(z, a_emb, z_next, rng.standard_normal(3) * 0.1, a=0, head=head_b)

    for k, v in head_a.params.items():
        np.testing.assert_array_equal(v, head_a_params_before[k])

    # The shared model itself *does* keep training from both heads (it is
    # the one thing genuinely shared), so it should have moved.
    assert any(
        not np.array_equal(v, model_params_before[k]) for k, v in model.params.items()
    ), "the shared ActionModel should have been trained by the second head's call too"


def test_action_model_gradcheck():
    """Gradient-checks the shipped `ActionModel._grad_pass` -- the exact
    loss `learn` backpropagates, through the hand-written product rule for
    `f = z_lin * a_lin` (R11) and through the shared-`f` split into the
    model's own output layers and the head's (R17) -- against central
    differences, for every parameter of all four of the model's `Linear`s
    and both of the head's (Global Constraints: "every gradient
    hand-written and gradient-checked, relative error < 1e-5")."""

    cfg = Config()
    rng = np.random.default_rng(9)
    n_needs = 2
    model = ActionModel(cfg, rng)
    head = NeedHead(n_needs, cfg, rng)

    z = rng.standard_normal(cfg.d_z) * 0.3
    a_emb = rng.standard_normal(cfg.d_a) * 0.3
    z_next_true = rng.standard_normal(cfg.d_z) * 0.3
    dneeds_true = rng.standard_normal(n_needs) * 0.1

    def loss_now() -> float:
        return model._grad_pass(z, a_emb, z_next_true, dneeds_true, head)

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
                continue  # both negligible: central-difference float noise
            err = _rel_err(a, n)
            assert err < 1e-5, f"{label}: analytic={a} numeric={n} rel_err={err}"

    # Snapshot the analytic grads (a fresh `_grad_pass` call, matching the
    # parameters as they are right now) before `numeric_grad` starts
    # mutating-and-restoring them one entry at a time.
    loss_now()
    analytic_model = {k: v.copy() for k, v in model.grads.items()}
    analytic_head = {k: v.copy() for k, v in head.grads.items()}

    for name in model.params:
        check(analytic_model[name], numeric_grad(model.params[name]), name)
    for name in head.params:
        check(analytic_head[name], numeric_grad(head.params[name]), f"head.{name}")
