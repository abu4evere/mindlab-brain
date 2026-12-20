"""Tests for learning progress (portable/core/progress.py, plan Task 7;
fix round 1, controller ruling R14).

- `test_noise_gives_none`: i.i.d. error for the model, against both a
  flat baseline and an equally-i.i.d. baseline, over >= 20 seeds, no
  burn-in -- every seed's whole-stream mean AND its first-2,000-step
  mean are < 1e-3 (fix round 1, Important finding 1: R13's seeding let a
  cold key's opening steps earn sustained spurious credit from nothing
  but which way its first draw landed; this is the regression test for
  that, checked at the exact scale -- std 0.15 around mean 0.5 -- where
  the review found up to 33% of 30 noisy seeds failing under R13).
- `test_uncontrollable_change_gives_none`: a shared falling trend with
  *independent* noise on the model's and the baseline's streams (the
  realistic case -- fix round 1, Important finding 2: the original test
  fed literally identical streams, so `raw` was 0 by construction and
  the test could never fail), over >= 20 seeds -- every seed's mean is
  < 1e-3. The identical-stream version is kept below as a labelled
  sanity check only.
- `test_learnable_gives_progress_then_fades`: a falling-error stream
  gives a clearly positive signal (> 0.01) while it falls, then (after
  it flattens) a signal under 10% of that peak.
- `test_no_credit_for_relearning`: error falls, jumps back up, falls
  again to the old best -- the second fall's peak earns < 10% of the
  first's.
- `test_region_stable_and_distinct_for_separated_clusters`: `region()`
  settles on one stable index per well-separated cluster of codes, and a
  different index for a different cluster.
- `test_region_rejects_nan_inf`: fix round 1, Important finding 3 -- a
  NaN/Inf code must be rejected, not silently corrupt a prototype.
- `test_two_keys_stay_independent`: a second, fix-round-1-requested
  check that two `(region, action)` keys never share state.
- `test_lp_protos_below_one_raises`: fix round 1's minor finding.

Plus boundary-validation tests for `region` and `observe`, and a
memory-bound test.

No burn-in anywhere in this file (fix round 1 struck it out): under R13,
a key's fast/slow EMAs were seeded with the first error seen, so an
arbitrary first draw produced a one-off warm-up transient that could
look like sustained progress for hundreds of steps -- exactly the
state every new `(region, action)` key starts a real life in, which a
burned-in test would never see. Ruling R14 (bias-corrected EMAs started
at 0, plus a subtracted noise floor `se`) is built to not need one; every
test below measures from step 0, which is itself part of what is being
checked.
"""

import dataclasses

import numpy as np
import pytest

from portable.config import Config
from portable.core.progress import LearningProgress

# All falling-stream tests share one shape: the controller's own
# throwaway check of ruling R14 used this exact curve (median peak
# signal 0.053 across 20 seeds at 20,000 steps), so re-using it here
# means this file's numbers are directly comparable to that check rather
# than to a shape picked separately for each test.
LEARN_TAU = 2000.0
LEARN_START = 0.5
LEARN_ASYM = 0.05
LEARN_NOISE = 0.01
FLAT_BASELINE = LEARN_START + LEARN_ASYM  # 0.55: the model's own t=0 level


def _learn_err(t: int, data_rng: np.random.Generator) -> float:
    """One sample of the shared falling-error shape: `0.5*exp(-t/2000) +
    0.05 + N(0, 0.01)`, floored above 0 (a real squared error can get
    arbitrarily close to 0 but never negative, so the floor is physical,
    not a fudge)."""

    return max(LEARN_START * np.exp(-t / LEARN_TAU) + LEARN_ASYM + data_rng.normal(0, LEARN_NOISE), 1e-6)


def _flat_err(level: float, data_rng: np.random.Generator) -> float:
    return max(level + data_rng.normal(0, LEARN_NOISE), 1e-6)


def test_noise_gives_none():
    """Model error i.i.d. `abs(N(0.5, 0.15))` -- a scale comparable to
    the learnable stream's own range of ~0.05 to 0.55, not trivially
    small -- against two baseline variants: flat (an action-blind
    predictor that never even sees noise) and equally i.i.d. (two
    independent noise sources). Neither has anything to learn or
    anything uncontrollable-but-real to filter out, just noise; nothing
    is discarded, so a step-0 cold key's own opening stretch is measured
    along with everything else.

    Measured (20 seeds, 10,000 steps each, no burn-in): every seed's
    whole-stream mean and first-2,000-step mean were *exactly* 0.0 for
    both baseline variants. (The controller's own reference check, at
    these same parameters over 20,000 steps, reported the same: "a mean
    of exactly 0 on every seed, including the first 2,000 steps.")
    """

    cfg = Config()
    n = 10_000

    for variant, baseline_is_noisy in (("flat baseline", False), ("noisy baseline", True)):
        for seed in range(20):
            rng = np.random.default_rng(seed)
            lp = LearningProgress(cfg, n_actions=1, rng=rng)
            data_rng = np.random.default_rng(1000 + seed)

            signals = np.empty(n)
            for t in range(n):
                err_model = abs(data_rng.normal(0.5, 0.15))
                err_baseline = abs(data_rng.normal(0.5, 0.15)) if baseline_is_noisy else 0.5
                signals[t] = lp.observe(0, 0, err_model, err_baseline)

            whole_mean = signals.mean()
            first_2000_mean = signals[:2000].mean()
            assert whole_mean < 1e-3, (
                f"{variant}, seed={seed}: whole-stream mean {whole_mean} not under 1e-3"
            )
            assert first_2000_mean < 1e-3, (
                f"{variant}, seed={seed}: first-2000-step mean {first_2000_mean} not under 1e-3"
            )


def test_uncontrollable_change_gives_none():
    """The model's and the baseline's errors share the same falling
    trend (`0.5*exp(-t/2000) + 0.05`, the same curve the learnable test
    uses) but with *independent* noise (std 0.03) added to each -- the
    realistic version of "uncontrollable change": both predictors get
    better together because the world got easier for everyone, not
    because the action model learned anything about the action, and
    each predictor's own measurement of that is separately noisy, as a
    real model and a real action-blind baseline's would be.

    Measured (20 seeds, 10,000 steps each, no burn-in): every seed's
    mean was < 2e-5 -- the controller's own reference check at this
    scale (independent noise std 0.03) reported a max mean of 2.3e-4
    across its 20 seeds; both are comfortably under the 1e-3 gate.
    """

    cfg = Config()
    n = 10_000
    noise = 0.03

    def shared_trend(t: int) -> float:
        return LEARN_START * np.exp(-t / LEARN_TAU) + LEARN_ASYM

    for seed in range(20):
        rng = np.random.default_rng(seed)
        lp = LearningProgress(cfg, n_actions=1, rng=rng)
        data_rng = np.random.default_rng(3000 + seed)

        signals = np.empty(n)
        for t in range(n):
            trend = shared_trend(t)
            err_model = max(trend + data_rng.normal(0, noise), 1e-6)
            err_baseline = max(trend + data_rng.normal(0, noise), 1e-6)
            signals[t] = lp.observe(0, 0, err_model, err_baseline)

        mean = signals.mean()
        assert mean < 1e-3, f"seed={seed}: mean signal {mean} not under 1e-3"


def test_uncontrollable_identical_streams_sanity_check():
    """Sanity check only (fix round 1, Important finding 2: the original
    version of this test fed the model and the baseline the *exact same*
    error at every step, which makes `raw = term_model - term_baseline`
    exactly 0.0 by construction -- `_EmaState.update` is a deterministic
    function of a stream's own past state and the error handed to it, so
    two states fed an identical sequence of errors produce an identical
    sequence of `term`s. That is real, but it cannot fail, so it is no
    longer the test that stands for "uncontrollable change gives none" --
    `test_uncontrollable_change_gives_none` above, with independent noise
    on each stream, is. This is kept only as a cheap, always-green check
    that the two states really are wired independently off the same
    input rather than sharing one object by accident.
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(3)

    region, a = 0, 0
    signals = []
    for t in range(4000):
        err = _learn_err(t, data_rng)
        signals.append(lp.observe(region, a, err, err))
    for _ in range(2000):
        err = _flat_err(LEARN_ASYM, data_rng)
        signals.append(lp.observe(region, a, err, err))

    signals = np.array(signals)
    assert signals.max() == 0.0, f"max signal {signals.max()} not exactly 0"


def test_learnable_gives_progress_then_fades():
    """A single (region, action) key whose model error falls
    `0.5*exp(-t/2000) + 0.05 + N(0, 0.01)` over 8,000 steps while the
    baseline's error stays flat at 0.55 (an action-blind predictor that
    never improves): the signal should rise to a clearly positive peak
    (> 0.01) during the fall, then (over 3,000 more steps at the
    flattened level) fall to under 10% of that peak.

    Measured (seed 0): peak ~0.054, faded (max of the last 500 signals)
    0.0 -- comfortably inside both gates. (The controller's own
    reference check at this shape, 20 seeds: median peak 0.053.)
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(10)

    region, a = 0, 0
    n_fall, n_flat = 8000, 3000
    signals = []

    for t in range(n_fall):
        signals.append(lp.observe(region, a, _learn_err(t, data_rng), FLAT_BASELINE))

    for _ in range(n_flat):
        err_model = _flat_err(LEARN_ASYM, data_rng)
        signals.append(lp.observe(region, a, err_model, FLAT_BASELINE))

    signals = np.array(signals)
    peak = signals.max()
    faded = signals[-500:].max()

    assert peak > 0.01, f"expected a clearly positive peak while falling, got {peak}"
    assert faded < 0.1 * peak, f"faded={faded} not under 10% of peak={peak}"


def test_no_credit_for_relearning():
    """The model's error falls (first fall, 8,000 steps), jumps back up
    to its starting level and holds there for 1,000 steps, then falls
    again along the same curve (second fall, 8,000 steps) -- the
    baseline stays flat at 0.55 throughout. The second fall's peak
    signal should earn under 10% of the first fall's peak, because
    `best_slow_c` only ever decreases (ruling R13, unchanged by R14): by
    the time the second fall reaches the same low error the first fall
    already reached, `min(slow_c, best_slow_c)` is capped at that old
    best rather than crediting the climb back up as if it were new
    ground to recover.

    Measured (seed 0): first peak ~0.053, second peak ~0.0 (ratio ~0.0)
    -- comfortably under the 10% gate. (The controller's own reference
    check reported the same: "relearning gave a second peak of 0.")
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(20)

    region, a = 0, 0
    signals = []

    for t in range(8000):
        signals.append(lp.observe(region, a, _learn_err(t, data_rng), FLAT_BASELINE))
    first_peak = max(signals)

    for _ in range(1000):  # jump back up and hold
        err_model = _flat_err(LEARN_START + LEARN_ASYM, data_rng)
        signals.append(lp.observe(region, a, err_model, FLAT_BASELINE))

    second_fall_start = len(signals)
    for t in range(8000):  # fall again, to the same old best
        signals.append(lp.observe(region, a, _learn_err(t, data_rng), FLAT_BASELINE))
    second_peak = max(signals[second_fall_start:])

    assert first_peak > 0.01, f"expected a clearly positive first peak, got {first_peak}"
    assert second_peak < 0.1 * first_peak, (
        f"second_peak={second_peak} not under 10% of first_peak={first_peak}"
    )


def test_region_stable_and_distinct_for_separated_clusters():
    """Two well-separated clusters of `d_z`-length codes should each
    settle on their own prototype slot and keep returning it.

    `region`'s fill rule ("the first `cfg.lp_protos` codes seen each
    fill an empty prototype slot") claims a slot for *whichever* code
    arrives while slots remain empty, regardless of how close it is to
    an existing slot -- so with only two clusters and `cfg.lp_protos=8`,
    naively alternating just the two clusters would let each one grab
    several of the 8 slots before any are full, and nearest-neighbour
    assignment (needed for "the same stable index every time") would
    not even start until that happens. This test sidesteps the
    ambiguity instead of relying on it: it primes all 8 slots first,
    one representative draw from each of 8 widely separated clusters (so
    priming order alone determines slot index, 1-to-1), and only then
    exercises the nearest-neighbour behaviour the brief actually asks
    about, on two of those eight clusters.

    Centres are spaced 20.0 apart along the diagonal of the 24-dimensional
    code space (Euclidean inter-centre distance ~98), against a per-draw
    jitter of std 0.01 and a 1%-per-step prototype drift -- both far too
    small to ever make a different cluster's slot the nearest one.
    """

    cfg = Config()
    rng = np.random.default_rng(2)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(9)

    centres = [np.full(cfg.d_z, 20.0 * i) for i in range(cfg.lp_protos)]

    primed = [lp.region(c + data_rng.normal(0, 0.01, cfg.d_z)) for c in centres]
    assert primed == list(range(cfg.lp_protos)), "priming did not claim slots 1-to-1 in order"

    region_a, region_b = primed[0], primed[3]
    assert region_a != region_b

    for _ in range(300):
        ra = lp.region(centres[0] + data_rng.normal(0, 0.01, cfg.d_z))
        rb = lp.region(centres[3] + data_rng.normal(0, 0.01, cfg.d_z))
        assert ra == region_a, "cluster A's region drifted to a different slot"
        assert rb == region_b, "cluster B's region drifted to a different slot"


def test_region_rejects_wrong_shape():
    """`region` validates `z_slow`'s length against `cfg.d_z`."""

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)

    with pytest.raises(ValueError):
        lp.region(np.zeros(cfg.d_z + 1))
    with pytest.raises(ValueError):
        lp.region(np.zeros(cfg.d_z - 1))

    lp.region(np.zeros(cfg.d_z))  # valid: does not raise


def test_region_rejects_nan_inf():
    """`region` rejects a non-finite code outright (fix round 1,
    Important finding 3): accepting one would either claim an empty
    slot with NaN/Inf (permanently corrupting it -- every later
    distance computed against that slot would also be NaN) or feed NaN
    into `np.argmin`'s distances (undefined which slot "wins"). Checked
    both before and after the prototypes are full, and that a rejected
    call leaves the table unchanged (a later valid call still claims a
    fresh slot, not one a rejected NaN call half-claimed)."""

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)

    bad_nan = np.zeros(cfg.d_z)
    bad_nan[5] = np.nan
    bad_inf = np.zeros(cfg.d_z)
    bad_inf[5] = np.inf

    with pytest.raises(ValueError):
        lp.region(bad_nan)
    with pytest.raises(ValueError):
        lp.region(bad_inf)

    # the rejected calls must not have claimed a slot
    r0 = lp.region(np.zeros(cfg.d_z))
    assert r0 == 0, f"expected the first valid code to claim slot 0, got {r0}"

    # fill the remaining slots, then check NaN/Inf is still rejected
    # once nearest-neighbour assignment (not fill) is in play
    for i in range(1, cfg.lp_protos):
        lp.region(np.full(cfg.d_z, float(i)))

    with pytest.raises(ValueError):
        lp.region(bad_nan)
    with pytest.raises(ValueError):
        lp.region(bad_inf)


def test_two_keys_stay_independent():
    """Two different `(region, action)` keys must never share state:
    feeding key A a learnable stream interleaved with key B getting an
    unrelated flat/noisy stream must produce exactly the same sequence
    of signals for key A as running key A alone -- any cross-talk (a
    shared `_EmaState`, a shared window, a shared prototype counter
    bleeding into the dict keys) would make the interleaved run diverge
    from the solo run."""

    cfg = Config()

    def run_a_alone():
        rng = np.random.default_rng(0)
        lp = LearningProgress(cfg, n_actions=2, rng=rng)
        data_rng = np.random.default_rng(30)
        return [lp.observe(0, 0, _learn_err(t, data_rng), FLAT_BASELINE) for t in range(3000)]

    def run_a_interleaved_with_b():
        rng = np.random.default_rng(0)
        lp = LearningProgress(cfg, n_actions=2, rng=rng)
        data_rng = np.random.default_rng(30)
        b_rng = np.random.default_rng(99)
        sig_a = []
        for t in range(3000):
            sig_a.append(lp.observe(0, 0, _learn_err(t, data_rng), FLAT_BASELINE))
            lp.observe(1, 1, abs(b_rng.normal(0.5, 0.15)), abs(b_rng.normal(0.5, 0.15)))
        return sig_a

    sig_alone = run_a_alone()
    sig_interleaved = run_a_interleaved_with_b()

    assert sig_alone == sig_interleaved, "key A's signals changed when key B was also observed"


def test_observe_rejects_bad_inputs():
    """`observe` validates `region` against `cfg.lp_protos`, `a` against
    `n_actions`, and both errors as finite and non-negative."""

    cfg = Config()
    rng = np.random.default_rng(0)
    n_actions = 3
    lp = LearningProgress(cfg, n_actions=n_actions, rng=rng)

    with pytest.raises(ValueError):
        lp.observe(-1, 0, 1.0, 1.0)
    with pytest.raises(ValueError):
        lp.observe(cfg.lp_protos, 0, 1.0, 1.0)
    with pytest.raises(ValueError):
        lp.observe(0, -1, 1.0, 1.0)
    with pytest.raises(ValueError):
        lp.observe(0, n_actions, 1.0, 1.0)
    with pytest.raises(ValueError):
        lp.observe(0, 0, float("nan"), 1.0)
    with pytest.raises(ValueError):
        lp.observe(0, 0, float("inf"), 1.0)
    with pytest.raises(ValueError):
        lp.observe(0, 0, -1.0, 1.0)
    with pytest.raises(ValueError):
        lp.observe(0, 0, 1.0, -1.0)

    lp.observe(0, 0, 1.0, 1.0)  # valid: does not raise


def test_lp_protos_below_one_raises():
    """`LearningProgress.__init__` raises `ValueError` for
    `cfg.lp_protos < 1` (fix round 1, minor finding) -- a 0-slot
    prototype table would make `region` unable to ever return anything
    (the fill loop would never find an empty slot, and `argmin` over an
    empty `_protos` list is undefined), so this is rejected at
    construction rather than failing confusingly later."""

    cfg = dataclasses.replace(Config(), lp_protos=0)
    rng = np.random.default_rng(0)

    with pytest.raises(ValueError):
        LearningProgress(cfg, n_actions=1, rng=rng)

    # a valid cfg still constructs fine
    LearningProgress(Config(), n_actions=1, rng=rng)


def test_memory_stays_bounded():
    """After many distinct (region, action) pairs and a long run at one
    key, the per-key state stays fixed-size: at most `cfg.lp_protos *
    n_actions` keys in each table, and each window deque capped at
    `cfg.lp_window` (Global Constraints / Review Focus 4: bounded memory
    for an arbitrarily long life)."""

    cfg = Config()
    rng = np.random.default_rng(0)
    n_actions = 5
    lp = LearningProgress(cfg, n_actions=n_actions, rng=rng)
    data_rng = np.random.default_rng(11)

    for region in range(cfg.lp_protos):
        for a in range(n_actions):
            for _ in range(5):
                lp.observe(region, a, abs(data_rng.normal(0.5, 0.1)), abs(data_rng.normal(0.5, 0.1)))

    max_keys = cfg.lp_protos * n_actions
    assert len(lp._model_state) <= max_keys
    assert len(lp._baseline_state) <= max_keys
    assert len(lp._windows) <= max_keys

    for _ in range(10_000):
        lp.observe(0, 0, abs(data_rng.normal(0.5, 0.1)), abs(data_rng.normal(0.5, 0.1)))
    assert len(lp._windows[(0, 0)]) <= cfg.lp_window
