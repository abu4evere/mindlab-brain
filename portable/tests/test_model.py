"""Tests for the action model and its per-action reliability
(portable/core/model.py, plan Task 5).

Two tests named in the brief (`test_learns_deterministic_map`,
`test_reliability_tracks_error`), plus:
- `test_action_model_gradcheck`: a gradient check of the model's own loss
  against its parameters (Global Constraints: "every gradient hand-written
  and gradient-checked"), using the shipped `ActionModel._grad_pass` as the
  loss function so what is checked is exactly what `learn` runs.
- `test_rejects_wrong_shapes`: the boundary validation `predict` and
  `learn` must do on `z`, `a_emb`, `z_next_true`, `dneeds_true`.
- `test_reliability_untried_action`: the fallback rule for an action index
  never passed to `learn` (controller ruling R9).

`test_learns_deterministic_map` (controller ruling R10, fix round 1): a
review found the original absolute `error < 0.01` gate was satisfied
almost entirely by "training makes outputs small", not by the model
actually using the action -- an untrained zero predictor already scored
under 3x the gate's bound on that toy. R10 replaces the absolute number
with two scale-free contrasts against an action-blind control (same seed,
same data stream, `a_emb` replaced by zeros throughout) and a zero
predictor, measured on a held-out batch, at the brief's 5,000 updates.
Measured here (see the function's own docstring and the Task 5 report for
the full numbers): neither contrast is met at either scale tried, and the
gap barely narrows with 20x-100x more updates -- a real capacity finding
for the later settings pilot, not a bug in this file or in `model.py`.
The test is kept, marked `xfail(strict=True)`, carrying the measured
numbers, per the controller's ruling that the full-roll toy must not be
swapped for an easier one just to make this pass.
"""

import numpy as np
import pytest

from portable.config import Config
from portable.core.model import ActionModel

# Central-difference step for the parameter gradient check
# (`test_action_model_gradcheck`). 1e-6 (nn.py's own single-primitive
# default) leaves a worst-case relative error of ~8e-6 here -- inside the
# 1e-5 gate but with little margin; 1e-4 clears every parameter with margin
# to spare (empirically, worst observed rel_err ~3.7e-7 across ten seeds,
# vs ~8e-6 at 1e-6), the same reasoning `test_encoder.py` uses for its own
# EPS (controller ruling: make the check well-conditioned, not the
# tolerance looser).
EPS = 1e-4


def _rel_err(a: float, n: float) -> float:
    return abs(a - n) / max(1e-8, abs(a) + abs(n))


@pytest.mark.xfail(
    strict=True,
    reason=(
        "Controller ruling R10: the plan's toy (z_next = z rolled by a over "
        "the FULL d_z=24 vector, 3 actions, dneeds -0.1 for action 0 else 0) "
        "does not let ActionModel learn to use the action within hidden=32 "
        "and the brief's 5,000 updates -- measured on a 500-example held-out "
        "batch, against an action-blind control (identical seed and data "
        "stream, a_emb replaced by zeros) and a zero predictor. Measured "
        "(seed=0): scale=U(-1,1): trained=0.2197 blind=0.2193 zero=0.3171 "
        "(gate a wants trained<0.5*blind=0.1097, ratio 1.00; gate b wants "
        "trained<0.2*zero=0.0634, ratio 0.69). scale=U(-0.1,0.1): "
        "trained=0.00234 blind=0.00235 zero=0.00330 (gate a wants "
        "trained<0.00117, ratio 1.00; gate b wants trained<0.00066, ratio "
        "0.71). Neither scale meets either gate. Separately measured (not "
        "asserted here): even 100,000 updates (20x the budget) only moves "
        "the trained/blind ratio from 0.996 to 0.966 -- a representational "
        "or optimisation ceiling at hidden=32 for this full-width "
        "conditional permutation, not a training-budget shortfall. A real "
        "capacity finding for the later settings pilot (design v2 S10), "
        "not a defect in ActionModel itself: `test_reliability_tracks_error` "
        "below shows the same model DOES pick up a cruder action-conditioned "
        "signal (deterministic vs. random outcome) inside the same budget."
    ),
)
def test_learns_deterministic_map():
    """Toy (kept exactly as the plan specifies, per R10 -- not swapped for
    an easier one): 3 actions with fixed random embeddings; z drawn from a
    bounded distribution; z_next = z rolled by the action's index, dneeds =
    -0.1 for action 0 else 0.

    R10 replaces the original absolute `error < 0.01` gate (satisfied
    almost entirely by "training makes outputs small": an *untrained*
    zero predictor already scored under 3x that bound) with two
    scale-free contrasts, measured on a held-out batch of 500 fresh
    examples after the brief's 5,000 updates, at both `scale=U(-1, 1)`
    and this file's chosen `scale=U(-0.1, 0.1)`:
    (a) the trained model's error < 0.5x an action-blind control's (same
        seed, same data stream, `a_emb` replaced by zeros throughout);
    (b) the trained model's error < 0.2x an untrained all-zero predictor's.
    Both contrasts are checked at both scales; see the module docstring
    and the Task 5 report for the measured numbers and why this is
    expected to fail.
    """

    cfg = Config()
    n_needs = 1
    n_actions = 3
    shifts = [0, 1, 2]

    def make_target(z: np.ndarray, a: int) -> tuple[np.ndarray, np.ndarray]:
        z_next_true = np.roll(z, shifts[a])
        dneeds_true = np.array([-0.1]) if a == 0 else np.array([0.0])
        return z_next_true, dneeds_true

    def measure(scale: float, seed: int = 0, n_updates: int = 5000, n_eval: int = 500):
        # One data rng drives both models' training stream and the
        # held-out batch, so "same seed, same data stream" (R10's wording
        # for the action-blind control) is exact, not approximate.
        data_rng = np.random.default_rng(seed)
        a_embs = data_rng.standard_normal((n_actions, cfg.d_a)) / np.sqrt(cfg.d_a)
        train = [
            (int(data_rng.integers(n_actions)), data_rng.uniform(-scale, scale, size=cfg.d_z))
            for _ in range(n_updates)
        ]
        held_out = [
            (int(data_rng.integers(n_actions)), data_rng.uniform(-scale, scale, size=cfg.d_z))
            for _ in range(n_eval)
        ]
        zero_emb = np.zeros(cfg.d_a)

        # Same model-init seed for both, so the only difference between
        # `model` and `blind` is whether `a_emb` or an all-zero vector of
        # the same width is fed to `learn`/`predict`.
        model = ActionModel(cfg, n_needs, np.random.default_rng(seed + 1000))
        for a, z in train:
            z_next_true, dneeds_true = make_target(z, a)
            model.learn(z, a_embs[a], z_next_true, dneeds_true, a)

        blind = ActionModel(cfg, n_needs, np.random.default_rng(seed + 1000))
        for a, z in train:
            z_next_true, dneeds_true = make_target(z, a)
            blind.learn(z, zero_emb, z_next_true, dneeds_true, a)

        def eval_err(m: ActionModel, use_real_emb: bool) -> float:
            errs = []
            for a, z in held_out:
                z_next_true, dneeds_true = make_target(z, a)
                emb = a_embs[a] if use_real_emb else zero_emb
                z_pred, d_pred = m.predict(z, emb)
                diff = np.concatenate([z_pred - z_next_true, d_pred - dneeds_true])
                errs.append(float(np.dot(diff, diff)) / diff.size)
            return float(np.mean(errs))

        trained_err = eval_err(model, use_real_emb=True)
        blind_err = eval_err(blind, use_real_emb=False)
        zero_err = float(
            np.mean(
                [
                    float(np.dot(t, t)) / t.size
                    for a, z in held_out
                    for t in [np.concatenate(make_target(z, a))]
                ]
            )
        )
        return trained_err, blind_err, zero_err

    lines = []
    all_ok = True
    for scale in (1.0, 0.1):  # R10: report both U(-1, 1) and the chosen scale
        trained_err, blind_err, zero_err = measure(scale)
        a_ok = trained_err < 0.5 * blind_err
        b_ok = trained_err < 0.2 * zero_err
        all_ok = all_ok and a_ok and b_ok
        lines.append(
            f"scale={scale}: trained={trained_err:.5f} blind={blind_err:.5f} "
            f"zero={zero_err:.5f} | (a) trained<0.5*blind: {a_ok} "
            f"(ratio {trained_err / blind_err:.3f}) | (b) trained<0.2*zero: "
            f"{b_ok} (ratio {trained_err / zero_err:.3f})"
        )

    assert all_ok, "contrasts (a)/(b) not met at one or both scales:\n" + "\n".join(lines)


def test_reliability_tracks_error():
    """One action's outcome is a deterministic function of z (identity);
    another's is independent random noise, unlearnable from z. After
    enough interleaved updates, the random action's running reliability
    error is higher (less reliable) than the deterministic action's.
    """

    cfg = Config()
    rng = np.random.default_rng(7)
    n_needs = 1
    scale = 0.1
    DET, RAND = 0, 1

    model = ActionModel(cfg, n_needs, rng)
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
        model.learn(z, a_embs[a], z_next_true, dneeds_true, a)

    det_reliability = model.reliability(DET)
    rand_reliability = model.reliability(RAND)
    assert rand_reliability > det_reliability, (
        f"random action's reliability error {rand_reliability} is not "
        f"greater than the deterministic action's {det_reliability}"
    )


def test_reliability_untried_action():
    """An action index never passed to `learn` returns the largest running
    error among the actions that have been -- and 0.0 before any action
    has been learned from at all.
    """

    cfg = Config()
    rng = np.random.default_rng(11)
    n_needs = 1
    model = ActionModel(cfg, n_needs, rng)

    assert model.reliability(0) == 0.0  # nothing learned yet

    a_emb0 = rng.standard_normal(cfg.d_a)
    a_emb1 = rng.standard_normal(cfg.d_a)
    z = rng.standard_normal(cfg.d_z) * 0.1
    z_next = rng.standard_normal(cfg.d_z) * 0.1
    dneeds = rng.standard_normal(n_needs) * 0.1

    err0 = model.learn(z, a_emb0, z_next, dneeds, a=0)
    err1 = model.learn(z, a_emb1, z_next, dneeds, a=1)

    # Action 2 was never learned: it must report the largest of the two
    # tried actions' reliabilities, never 0.0 and never a value outside
    # that set.
    assert model.reliability(2) == max(model.reliability(0), model.reliability(1))
    assert model.reliability(2) == max(err0, err1)


def test_rejects_wrong_shapes():
    """`predict` and `learn` validate every array's length at the boundary
    (Review Focus 2's spirit, applied to this module's own inputs)."""

    cfg = Config()
    rng = np.random.default_rng(3)
    n_needs = 2
    model = ActionModel(cfg, n_needs, rng)

    z = np.zeros(cfg.d_z)
    a_emb = np.zeros(cfg.d_a)
    z_next = np.zeros(cfg.d_z)
    dneeds = np.zeros(n_needs)

    with pytest.raises(ValueError):
        model.predict(np.zeros(cfg.d_z + 1), a_emb)
    with pytest.raises(ValueError):
        model.predict(z, np.zeros(cfg.d_a - 1))
    with pytest.raises(ValueError):
        model.learn(z, a_emb, np.zeros(cfg.d_z + 1), dneeds, a=0)
    with pytest.raises(ValueError):
        model.learn(z, a_emb, z_next, np.zeros(n_needs + 1), a=0)

    # valid shapes do not raise
    model.predict(z, a_emb)
    model.learn(z, a_emb, z_next, dneeds, a=0)


def test_action_model_gradcheck():
    """Gradient-checks the shipped `ActionModel._grad_pass` -- the exact
    loss `learn` backpropagates -- against central differences, for every
    parameter of the model's `MLP` (Global Constraints: "every gradient
    hand-written and gradient-checked, relative error < 1e-5")."""

    cfg = Config()
    rng = np.random.default_rng(9)
    n_needs = 2
    model = ActionModel(cfg, n_needs, rng)

    z = rng.standard_normal(cfg.d_z) * 0.3
    a_emb = rng.standard_normal(cfg.d_a) * 0.3
    z_next_true = rng.standard_normal(cfg.d_z) * 0.3
    dneeds_true = rng.standard_normal(n_needs) * 0.1

    def loss_now() -> float:
        return model._grad_pass(z, a_emb, z_next_true, dneeds_true)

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
    analytic = {k: v.copy() for k, v in model.mlp.grads.items()}

    for name in model.mlp.params:
        check(analytic[name], numeric_grad(model.mlp.params[name]), name)
