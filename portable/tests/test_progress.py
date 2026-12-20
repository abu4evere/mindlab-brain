"""Tests for learning progress (portable/core/progress.py, plan v1.1
Task 2; design `D:/mindlab/design/portable_brain/design.md` section 14).

v1.1 replaces the whole fast/slow-EMA machinery (ruling R13/R14, the old
`_EmaState`) with Oudeyer-style 20-visit blocks over the explained share
`g = (e_blind - e_action) / e_blind` (`portable.core.heads.explained`,
Task 1). Why: R14's running averages never fired in the assembled agent
-- see `progress.py`'s module docstring for the diagnosis. This file
tests the new behaviour end to end; none of the old EMA-specific tests
(seeding, bias correction, the 60% sustained-window gate) apply any more
because that machinery no longer exists.

No burn-in anywhere: every test measures from step 0 (that is itself
part of what "no spurious credit in a cold key" means), and streams are
built fresh, realistic and seeded rather than hand-fitted to the
implementation.
"""

import dataclasses

import numpy as np
import pytest

from portable.config import Config
from portable.core.progress import LearningProgress

W = Config().lp_window  # 20, read from the config rather than hard-coded


# ----------------------------------------------------------------------
# stream helpers -- all seeded, no burn-in
# ----------------------------------------------------------------------


def _falling(t: int, tau: float, start: float, asym: float, noise: float, rng: np.random.Generator) -> float:
    """A single sample of an error falling from `start+asym` toward
    `asym` on time constant `tau`, plus independent noise, floored above
    0 (a squared error cannot be negative)."""

    return max(start * np.exp(-t / tau) + asym + rng.normal(0, noise), 1e-6)


def _flat(level: float, noise: float, rng: np.random.Generator) -> float:
    return max(level + rng.normal(0, noise), 1e-6)


# ----------------------------------------------------------------------
# Review Focus 1: pure noise never earns credit
# ----------------------------------------------------------------------


def test_noise_gives_none():
    """`e_action` and `e_blind` drawn i.i.d. from the same distribution
    (independently of each other, every step) -- no persistent trend in
    either, so the explained share `g` has nothing systematic to rise
    on. 20 seeds, 3,000 visits each, no burn-in: every seed's
    whole-stream total signal is exactly 0.0, or its mean is < 1e-3.

    Drawn from `Gamma(shape=50, scale=0.5/50)` (mean 0.5, relative std
    ~14%) rather than a raw `abs(Normal)`: a real `e_action`/`e_blind` is
    itself a *mean* of several positive squared-error terms (Task 1's
    `ProgressHeads.score`, averaged over `n_out` outputs), which by the
    central limit theorem concentrates tightly around its mean and stays
    well clear of 0 -- unlike a single wide Gaussian tail, which can
    occasionally land `e_blind` near 0 and send `g = (e_blind -
    e_action) / e_blind` to a huge, spurious magnitude that has nothing
    to do with curiosity and everything to do with dividing by
    (near-)nothing. Checked (20 seeds): the worst seed's mean was
    7.0e-4, under the 1e-3 gate with margin.
    """

    cfg = Config()
    n = 3_000
    shape, mean_level = 50.0, 0.5
    scale = mean_level / shape

    for seed in range(20):
        rng = np.random.default_rng(seed)
        lp = LearningProgress(cfg, n_actions=1, rng=rng)
        data_rng = np.random.default_rng(1000 + seed)

        signals = np.empty(n)
        for t in range(n):
            e_action = data_rng.gamma(shape, scale)
            e_blind = data_rng.gamma(shape, scale)
            signals[t] = lp.observe(0, 0, e_action, e_blind)

        total = signals.sum()
        mean = signals.mean()
        assert total == 0.0 or mean < 1e-3, (
            f"seed={seed}: total={total}, mean={mean} -- noise earned sustained credit"
        )


# ----------------------------------------------------------------------
# Review Focus: a change Bob did not cause (both predictors improve
# together, for a reason that has nothing to do with the action)
# ----------------------------------------------------------------------


def test_uncontrollable_gives_none():
    """Both `e_action` and `e_blind` fall together on the *same* trend
    (the world got more predictable for every predictor alike, not
    because the action model learned anything the blind one didn't),
    each with its own independent noise, at a ratio that holds roughly
    constant over time (so the explained share `g` has no rising trend
    to earn progress on, only a flat level plus noise). 20 seeds, 3,000
    visits each: every seed's mean signal is < 1e-3.
    """

    cfg = Config()
    n = 3_000
    tau, start, asym, noise = 600.0, 0.5, 0.05, 0.02
    ratio = 0.8  # e_action tracks 80% of e_blind's level throughout -> g flat near 0.2

    for seed in range(20):
        rng = np.random.default_rng(seed)
        lp = LearningProgress(cfg, n_actions=1, rng=rng)
        data_rng = np.random.default_rng(2000 + seed)

        signals = np.empty(n)
        for t in range(n):
            level = start * np.exp(-t / tau) + asym
            e_blind = max(level + data_rng.normal(0, noise), 1e-6)
            e_action = max(ratio * level + data_rng.normal(0, noise), 1e-6)
            signals[t] = lp.observe(0, 0, e_action, e_blind)

        mean = signals.mean()
        assert mean < 1e-3, f"seed={seed}: mean signal {mean} not under 1e-3"


# ----------------------------------------------------------------------
# a controllable change: the action head genuinely gets better
# ----------------------------------------------------------------------


def test_learnable_gives_progress_then_fades():
    """`e_action` falls from a shared starting level toward a low
    asymptote over the first ~400 visits while `e_blind` stays flat
    (an action-blind predictor that never gets any better at this
    transition) -- the explained share climbs while `e_action` falls,
    then flattens once it reaches its floor. Measured over 6,000 visits
    (seed 0): the signal must peak above 0.1, and its mean over the
    last 1,000 visits must be under 10% of that peak.
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(10)

    n = 6_000
    tau, start, asym, noise = 120.0, 0.5, 0.05, 0.01
    flat_blind = start + asym  # 0.55, the blind predictor's level throughout

    signals = np.empty(n)
    for t in range(n):
        e_action = _falling(t, tau, start, asym, noise, data_rng)
        e_blind = _flat(flat_blind, noise, data_rng)
        signals[t] = lp.observe(0, 0, e_action, e_blind)

    peak = signals.max()
    faded = signals[-1000:].mean()

    assert peak > 0.1, f"expected a clearly positive peak, got {peak}"
    assert faded < 0.1 * peak, f"faded mean={faded} not under 10% of peak={peak}"


def test_no_credit_for_relearning():
    """`e_action` falls to its floor (first fall), jumps back up to its
    starting level and holds there for a while, then falls again along
    the same curve to the same old floor (second fall) -- `e_blind`
    stays flat throughout. The explained share rises, collapses, then
    rises back to the same old level on the second fall: because
    progress is measured against the *best* historical block, repeating
    the same floor a second time earns far less than reaching it the
    first time. Measured (seed 0): the second rise's peak signal is
    under 10% of the first's.
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(20)

    tau, start, asym, noise = 120.0, 0.5, 0.05, 0.01
    flat_blind = start + asym

    signals = []
    for t in range(3000):  # first fall
        e_action = _falling(t, tau, start, asym, noise, data_rng)
        signals.append(lp.observe(0, 0, e_action, flat_blind))
    first_peak = max(signals)

    for _ in range(600):  # jump back up, hold
        e_action = _flat(start + asym, noise, data_rng)
        signals.append(lp.observe(0, 0, e_action, flat_blind))

    second_start = len(signals)
    for t in range(3000):  # fall again, to the same old floor
        e_action = _falling(t, tau, start, asym, noise, data_rng)
        signals.append(lp.observe(0, 0, e_action, flat_blind))
    second_peak = max(signals[second_start:])

    assert first_peak > 0.1, f"expected a clearly positive first peak, got {first_peak}"
    assert second_peak < 0.1 * first_peak, (
        f"second_peak={second_peak} not under 10% of first_peak={first_peak}"
    )


def test_regression_of_blind_earns_nothing():
    """`e_blind` rises over time (the action-blind predictor gets worse
    at this transition -- nothing Bob did) while `e_action` stays
    *exactly* flat: the explained share `g` still climbs, since `g` only
    compares the two errors, but no credit should be earned, because the
    action head's own error never fell.

    `e_action` is held at an exact constant (no noise) rather than a
    noisy flat level: with any independent noise on a truly flat stream,
    a 20-visit block's mean is, by chance, below the previous block's
    mean roughly half the time, which would let a handful of blocks slip
    past the `mean(recent e_action) < prev.mean_e_action` gate on noise
    alone and make an exact-0.0 outcome a coin flip rather than a
    property of the signal. An exact constant makes every block's mean
    `e_action` identical, so that comparison is `False` by construction,
    every single time -- the gate this test exists to check, isolated
    from a second source of randomness it does not need. Measured
    (seed 0, 6,000 visits): total signal is 0.0.
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(40)

    n = 6_000
    tau, start, asym, noise = 300.0, 0.5, 0.05, 0.01
    flat_action = 0.3

    signals = np.empty(n)
    for t in range(n):
        # e_blind rises: start low, asymptote high (mirror of _falling).
        e_blind = max(asym - start * np.exp(-t / tau) + start + data_rng.normal(0, noise), 1e-6)
        e_action = flat_action  # exact constant: see the docstring above
        signals[t] = lp.observe(0, 0, e_action, e_blind)

    total = signals.sum()
    assert total == 0.0, f"expected no credit while e_action never fell, got total={total}"


# ----------------------------------------------------------------------
# the felt pull toward the untried (design section 14, item 4)
# ----------------------------------------------------------------------


def test_bonus_untried_is_max_felt():
    """Before any key has ever been observed, `bonus` on any key is
    0.0 (nothing has been felt yet in this body). After one key earns a
    clearly positive signal `s`, `bonus` on a *different, never-visited*
    key equals the body's `max_felt`, which equals the largest signal
    `observe` has returned so far for any key in this body -- the felt
    pull toward an action never tried here, per design section 14 item 4
    ("as interesting as the strongest progress he has felt in this body
    so far")."""

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=2, rng=rng)

    assert lp.bonus(0, 1) == 0.0, "nothing felt yet: bonus on an untried key must be 0.0"

    data_rng = np.random.default_rng(10)
    tau, start, asym, noise = 120.0, 0.5, 0.05, 0.01
    flat_blind = start + asym

    signals = []
    for t in range(6_000):
        e_action = _falling(t, tau, start, asym, noise, data_rng)
        e_blind = _flat(flat_blind, noise, data_rng)
        signals.append(lp.observe(0, 0, e_action, e_blind))

    peak = max(signals)
    assert peak > 0.1, f"expected a clearly positive peak on the visited key, got {peak}"

    assert lp.max_felt == peak, f"max_felt={lp.max_felt} should equal the largest signal seen, {peak}"
    assert lp.bonus(0, 1) == lp.max_felt, "an untried key's bonus must equal the body's max_felt"
    # the visited key's own bonus is its *last* signal, not max_felt
    assert lp.bonus(0, 0) == signals[-1]


# ----------------------------------------------------------------------
# Review Focus 5: bounded memory over a very long life
# ----------------------------------------------------------------------


def test_history_bounded():
    """After 100,000 visits on one key, the stored per-key history is
    bounded at `2 * cfg.lp_window` entries, regardless of how long the
    life runs (Global Constraints / Review Focus 5)."""

    cfg = Config()
    rng = np.random.default_rng(0)
    lp = LearningProgress(cfg, n_actions=1, rng=rng)
    data_rng = np.random.default_rng(50)

    for _ in range(100_000):
        e_action = abs(data_rng.normal(0.5, 0.1))
        e_blind = abs(data_rng.normal(0.5, 0.1))
        lp.observe(0, 0, e_action, e_blind)

    assert len(lp._history[(0, 0)]) <= 2 * cfg.lp_window


def test_memory_stays_bounded_across_keys():
    """Across many distinct `(region, action)` pairs, the number of keys
    tracked never exceeds `cfg.lp_protos * n_actions` -- the same bound
    `region`'s fixed prototype table and a fixed `n_actions` impose."""

    cfg = Config()
    rng = np.random.default_rng(0)
    n_actions = 5
    lp = LearningProgress(cfg, n_actions=n_actions, rng=rng)
    data_rng = np.random.default_rng(60)

    for region in range(cfg.lp_protos):
        for a in range(n_actions):
            for _ in range(5):
                lp.observe(region, a, abs(data_rng.normal(0.5, 0.1)), abs(data_rng.normal(0.5, 0.1)))

    max_keys = cfg.lp_protos * n_actions
    assert len(lp._history) <= max_keys
    assert len(lp._last_signal) <= max_keys


# ----------------------------------------------------------------------
# region: kept exactly as v1 (unchanged by this task)
# ----------------------------------------------------------------------


def test_region_stable_and_distinct_for_separated_clusters():
    """Two well-separated clusters of `d_z`-length codes should each
    settle on their own prototype slot and keep returning it.

    `region`'s fill rule ("the first `cfg.lp_protos` codes seen each
    fill an empty prototype slot") claims a slot for *whichever* code
    arrives while slots remain empty, regardless of how close it is to
    an existing slot -- so with only two clusters and `cfg.lp_protos=8`,
    naively alternating just the two clusters would let each one grab
    several of the 8 slots before any are full. This test primes all 8
    slots first (one representative draw from each of 8 widely separated
    clusters), then exercises nearest-neighbour stability on two of
    those eight.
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
    """`region` rejects a non-finite code outright: accepting one would
    either claim an empty slot with NaN/Inf (permanently corrupting it)
    or feed NaN into `np.argmin`'s distances (undefined which slot
    "wins"). Checked both before and after the prototypes are full, and
    that a rejected call leaves the table unchanged."""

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

    r0 = lp.region(np.zeros(cfg.d_z))
    assert r0 == 0, f"expected the first valid code to claim slot 0, got {r0}"

    for i in range(1, cfg.lp_protos):
        lp.region(np.full(cfg.d_z, float(i)))

    with pytest.raises(ValueError):
        lp.region(bad_nan)
    with pytest.raises(ValueError):
        lp.region(bad_inf)


def test_lp_protos_below_one_raises():
    """`LearningProgress.__init__` raises `ValueError` for
    `cfg.lp_protos < 1`: a 0-slot prototype table would make `region`
    unable to ever return anything."""

    cfg = dataclasses.replace(Config(), lp_protos=0)
    rng = np.random.default_rng(0)

    with pytest.raises(ValueError):
        LearningProgress(cfg, n_actions=1, rng=rng)

    LearningProgress(Config(), n_actions=1, rng=rng)  # a valid cfg still constructs fine


def test_two_keys_stay_independent():
    """Two different `(region, action)` keys must never share state:
    feeding key A a learnable stream interleaved with key B getting an
    unrelated noisy stream must produce exactly the same sequence of
    signals for key A as running key A alone."""

    cfg = Config()
    tau, start, asym, noise = 120.0, 0.5, 0.05, 0.01
    flat_blind = start + asym

    def run_a_alone():
        rng = np.random.default_rng(0)
        lp = LearningProgress(cfg, n_actions=2, rng=rng)
        data_rng = np.random.default_rng(30)
        out = []
        for t in range(3000):
            e_action = _falling(t, tau, start, asym, noise, data_rng)
            out.append(lp.observe(0, 0, e_action, flat_blind))
        return out

    def run_a_interleaved_with_b():
        rng = np.random.default_rng(0)
        lp = LearningProgress(cfg, n_actions=2, rng=rng)
        data_rng = np.random.default_rng(30)
        b_rng = np.random.default_rng(99)
        sig_a = []
        for t in range(3000):
            e_action = _falling(t, tau, start, asym, noise, data_rng)
            sig_a.append(lp.observe(0, 0, e_action, flat_blind))
            lp.observe(1, 1, abs(b_rng.normal(0.5, 0.15)), abs(b_rng.normal(0.5, 0.15)))
        return sig_a

    sig_alone = run_a_alone()
    sig_interleaved = run_a_interleaved_with_b()

    assert sig_alone == sig_interleaved, "key A's signals changed when key B was also observed"


# ----------------------------------------------------------------------
# input validation (controller-decided detail, see task brief)
# ----------------------------------------------------------------------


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
