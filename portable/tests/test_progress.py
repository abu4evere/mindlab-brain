"""Tests for learning progress (portable/core/progress.py, plan v1.1
Task 2; design `D:/mindlab/design/portable_brain/design.md` section 14).

v1.1 replaces the whole fast/slow-EMA machinery (ruling R13/R14, the old
`_EmaState`) with Oudeyer-style 20-visit blocks over the explained share
`g = explained(e_action, e_blind)` (`portable.core.heads.explained`,
Task 1). Why: R14's running averages never fired in the assembled agent
-- see `progress.py`'s module docstring for the diagnosis. This file
tests the new behaviour end to end; none of the old EMA-specific tests
(seeding, bias correction, the 60% sustained-window gate) apply any more
because that machinery no longer exists.

Fix round "the Task 2 review" found two leaks in the first cut of this
file and fixed them in the code, not the tests: ruling R3 made
`explained` symmetric and bounded (`(e_blind - e_action) / (e_blind +
e_action)`, not divided by `e_blind` alone), and ruling R4 added a
2-standard-error significance test to the "the action head's own error
fell" condition (not a bare inequality between two noisy means).

Fix round 1 (this review) found the two gates R4 added decide *whether*
a visit is credited but not *how much* -- a genuinely rising `e_blind`
could still carry the *whole* `g`-rise past both gates often enough to
pay out at a rate comparable to real learning (finding I1). Ruling R5
caps the payout at what the action head's own fall explains, holding
`e_blind` fixed at the reference level (see `progress.py`'s module
docstring). It also found (finding I2) that no fixed 2-SE design can
drive every one of 20 seeds' per-visit means under 1e-3 at a short
visit count, because roughly 4% of keys get one early false-positive
burst regardless -- that is real, bounded noise, not a bug, and diluting
it with more visits (as the first cut of this file did) hid its true
size relative to a life's worth of real learning. Ruling R6 replaces
"is the raw mean near zero" with "is the pay small *relative to a real,
slow learner, over one life's length* (100 seeds, 300 visits per key)" --
see `_slow_learner_stream`, `test_noise_gives_none` and
`test_regression_of_blind_earns_nothing` below.

No burn-in anywhere: every test measures from step 0 (that is itself
part of what "no spurious credit in a cold key" means), and streams are
built fresh, realistic and seeded rather than hand-fitted to the
implementation. `test_regression_of_blind_earns_nothing` restores the
*original* blind-regression stream (ruling R6 names this explicitly) and
is a documented residual leak, not a claim of zero -- see its own
docstring for the measured size.

Ruling R7 (the controller, after R6's own calibration notes were read
back): a single data-seed base's ratio for that test moved from 23.9% to
45% across otherwise-fair choices, so a pass at one base (24.0% under a
25% gate) was luck, not evidence. `test_regression_of_blind_earns_
nothing` now averages the blind-decline stream's pay and the slow
learner's pay each over `_FIVE_BASES` (five seed bases, 100 seeds per
base) and asserts the *averaged* ratio is under 50% -- a much coarser,
far more stable bound than R6's single-base 25%, traded deliberately for
not depending on which base happened to be picked. `progress.py` was not
touched for this ruling.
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
# ruling R6: judge at life length (100 seeds, 300 visits per key),
# against a real, slow learner's pay over the same life -- not a raw
# per-visit mean against an absolute gate (ruling I2's finding: no fixed
# 2-SE design drives every one of 20 seeds' means under a tiny absolute
# threshold at a short visit count, because a low, bounded false-positive
# rate is real; what matters is whether that rate is small *relative to
# real learning*, not whether it is literally zero).
# ----------------------------------------------------------------------

_LIFE_SEEDS = range(100)
_LIFE_VISITS = 300

# Ruling R7: five data-seed bases, each its own batch of 100 seeds, used
# by test_regression_of_blind_earns_nothing to judge the blind-decline
# residual as an average over bases rather than a single pairing -- a
# single base's ratio moved from 23.9% to 45% across otherwise-fair
# choices while calibrating ruling R6's version of that test, so one
# base alone is not a stable measurement. Plain, round, ascending --
# not selected by sweeping for a favourable average.
_FIVE_BASES = (4000, 5000, 6000, 7000, 8000)


def _slow_learner_stream(t: int, rng: np.random.Generator) -> tuple[float, float]:
    """Ruling R6's slow, noisy learner: `e_blind` flat and noisy
    (`|Normal(0.5, 0.05)|`, drawn fresh every visit -- an action-blind
    predictor that is simply never very good at this transition, not
    trending), `e_action` falling from `0.5` toward `0.1` on `tau=600`
    plus `Normal(0, 0.05)` noise, clipped `>= 0` -- a real, if modest and
    slow, improvement for the action head to make over a 300-visit life.
    This is the yardstick both gate tests below pay against, not an
    absolute unit."""

    e_blind = abs(rng.normal(0.5, 0.05))
    e_action = max(0.1 + 0.4 * np.exp(-t / 600.0) + rng.normal(0, 0.05), 0.0)
    return e_action, e_blind


def _pay_and_share(
    seeds: range, data_seed_base: int, stream_fn, n_visits: int = _LIFE_VISITS
) -> tuple[float, float]:
    """Run `stream_fn` on a single `(region=0, a=0)` key for `n_visits`,
    once per seed in `seeds` (a fresh `LearningProgress` each time -- one
    key, one life), and return `(mean total pay per key, share of keys
    with any credit at all)` across all the seeds -- the two quantities
    ruling R6 judges against."""

    pays = np.empty(len(seeds))
    for i, seed in enumerate(seeds):
        rng = np.random.default_rng(seed)
        lp = LearningProgress(Config(), n_actions=1, rng=rng)
        data_rng = np.random.default_rng(data_seed_base + seed)
        total = 0.0
        for t in range(n_visits):
            e_action, e_blind = stream_fn(t, data_rng)
            total += lp.observe(0, 0, e_action, e_blind)
        pays[i] = total

    return float(pays.mean()), float(np.mean(pays > 0.0))


def _noise_stream(t: int, rng: np.random.Generator) -> tuple[float, float]:
    e_action = abs(rng.normal(0.5, 0.15))
    e_blind = abs(rng.normal(0.5, 0.15))
    return e_action, e_blind


def test_noise_gives_none():
    """`e_action` and `e_blind` drawn i.i.d. `|Normal(0.5, 0.15)|`,
    independently of each other, every step -- no persistent trend in
    either, so the explained share `g` has nothing systematic to rise
    on. Judged ruling R6's way, at life length (100 seeds, 300 visits
    per key, one key per seed): the mean pay per key must be <= 5% of
    the slow learner's mean pay over the same life, and the share of
    keys that earn any credit at all must be <= 10%.

    Measured: slow learner, mean pay 6.63 per key, 95% of keys credited
    (a real, if modest, learner collects some credit in almost every
    life). Noise: mean pay 0.145 per key (2.2% of the slow learner's),
    4% of keys credited -- both comfortably inside the ruling's 5% / 10%
    gates.

    This replaces the first cut's test, which checked a raw per-seed
    mean against an absolute `1e-3` and needed its visit count inflated
    (to 15,000) to pass on every one of only 20 seeds. Ruling I2's
    finding: that gate was never achievable at a short, realistic visit
    count for *any* fixed-threshold significance test, because roughly
    4% of keys get one early false-positive burst regardless of how
    tight the floor is -- not a bug, just the irreducible cost of
    running a 2-standard-error test many times over a life. What matters
    is whether that bounded leak is small next to real learning, which
    is what this version checks directly, at the life length (300
    visits) the design is actually meant to run at, instead of diluting
    the leak with extra visits no real life would have.
    """

    mean_slow, _ = _pay_and_share(_LIFE_SEEDS, 5000, _slow_learner_stream)
    mean_noise, share_noise = _pay_and_share(_LIFE_SEEDS, 1000, _noise_stream)

    assert mean_noise <= 0.05 * mean_slow, (
        f"noise mean pay {mean_noise} exceeds 5% of the slow learner's {mean_slow}"
    )
    assert share_noise <= 0.10, f"share of keys credited under noise {share_noise} exceeds 10%"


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
    (seed 0, after rulings R3 and R5): peak signal ~1.41, faded (mean of
    the last 1,000 visits) exactly 0.0 -- both comfortably inside the
    `peak > 0.1` / `faded < 10% of peak` gates. Ruling R5's credit cap
    barely touches this stream (`e_blind` is exactly flat here, so the
    cap and the uncapped `g_progress` are close), which is why the peak
    moved only slightly from the R3-only measurement (~1.44).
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
    first time. Measured (seed 0, after rulings R3 and R5): first peak
    ~1.43, second peak exactly 0.0 (ratio 0.0) -- comfortably under the
    10% gate.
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


def _blind_regression_stream(t: int, rng: np.random.Generator) -> tuple[float, float]:
    """Ruling R6: the ORIGINAL blind-regression stream, named explicitly
    in the ruling and restored here -- `e_blind` rising `0.05 -> 0.55` on
    `tau=300` (`asym + start*(1 - exp(-t/tau))`, `asym=0.05, start=0.5`),
    `e_action` noisy-flat `Normal(0.3, 0.03)` clipped `>= 0`. A fix-round
    "the Task 2 review" version of this test moved `e_blind`'s starting
    level up near `e_action`'s own (`0.3`) to remove what looked like a
    manufactured edge case; the reviewer's finding I1 was that doing so
    also hid a real, measurable leak this exact stream exposes (see
    `test_regression_of_blind_earns_nothing`'s docstring) -- so the
    original start is back, and the leak is now measured and bounded
    instead of hidden."""

    e_blind = max(0.05 + 0.5 * (1.0 - np.exp(-t / 300.0)) + rng.normal(0, 0.01), 1e-6)
    e_action = max(rng.normal(0.3, 0.03), 0.0)
    return e_action, e_blind


def test_regression_of_blind_earns_nothing():
    """`e_blind` rises over time (the action-blind predictor gets worse
    at this transition -- nothing Bob did) while `e_action` stays
    noisy-flat around `Normal(0.3, 0.03)`, clipped `>= 0`.

    Ruling R7 (the controller, after the previous round's own finding):
    a single-base measurement of this stream's pay against the slow
    learner's is not a stable property -- five otherwise-fair,
    non-cherry-picked seed-base choices gave ratios from 23.9% to 45%
    against a 25% gate, so a pass at ~24% would have been luck, not
    evidence. This test now asserts only the robust fact: the
    blind-decline pay per key, **averaged over five seed bases of 100
    seeds each** (`_FIVE_BASES` below -- the same five bases used for
    both this stream and the slow learner, so each base pairs one
    measurement of each), is under 50% of the slow learner's pay
    averaged over those same five bases. `progress.py` was not changed
    for this ruling -- only how this one test measures and reports what
    it already does.

    Measured (five bases, 100 seeds each, 300 visits per key):

    | base | blind mean pay | slow mean pay | ratio |
    |------|---------------:|--------------:|------:|
    | 4000 | 1.59 | 5.46 | 29.1% |
    | 5000 | 2.28 | 6.63 | 34.3% |
    | 6000 | 2.31 | 6.32 | 36.7% |
    | 7000 | 1.64 | 4.98 | 32.9% |
    | 8000 | 2.57 | 6.34 | 40.6% |

    Per-base ratio range: 29.1% to 40.6%. Averaged pay: blind 2.08,
    slow 5.95, **overall ratio 35.0%** -- comfortably under the 50%
    gate, and far more stable across bases than the single-base figure
    the previous round reported (24.0% at one specific pairing of bases,
    which is not reproduced here because this test now pairs each base
    with *itself* for both streams, rather than letting the two streams'
    bases drift apart as the previous round's test did).

    This is named plainly, per the ruling, as a **known residual
    leak** (design section 14, item 8), not zero: rulings R4 and R5
    narrowed it but did not close it, because a rising `e_blind` can
    still carry some of `g`'s rise past both 2-SE gates even after R5's
    cap holds `e_blind` fixed for the credit calculation itself (the cap
    bounds the *size* of each credited visit, not whether a given visit
    clears the gates at all). Whether this residual matters in practice
    -- whether it meaningfully dulls the contrast between a world where
    actions do something and one where they don't -- is exactly what
    design section 14 item 5's frozen REAL-vs-SHAM check is for, not
    something this unit test can settle on its own; this test's job is
    only to keep the residual bounded and visible, not to judge whether
    it is small enough for Bob.
    """

    blind_means = []
    slow_means = []
    for base in _FIVE_BASES:
        blind_means.append(_pay_and_share(_LIFE_SEEDS, base, _blind_regression_stream)[0])
        slow_means.append(_pay_and_share(_LIFE_SEEDS, base, _slow_learner_stream)[0])

    blind_avg = float(np.mean(blind_means))
    slow_avg = float(np.mean(slow_means))
    ratios = [b / s for b, s in zip(blind_means, slow_means)]

    assert blind_avg < 0.5 * slow_avg, (
        f"blind-decline average pay {blind_avg} is not under 50% of the slow learner's {slow_avg} "
        f"(per-base ratios: {ratios})"
    )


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
    so far"). With `lp_wake="off"`: "stale", the default since 23 Dec 2026, also lets a visited key pull (test_wake.py)."""

    cfg = dataclasses.replace(Config(), lp_wake="off")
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


def test_lp_window_below_two_raises():
    """`LearningProgress.__init__` raises `ValueError` for
    `cfg.lp_window < 2`: sample variance (`ddof=1`) is undefined for
    blocks of length 1."""

    cfg = dataclasses.replace(Config(), lp_window=1)
    rng = np.random.default_rng(0)

    with pytest.raises(ValueError):
        LearningProgress(cfg, n_actions=1, rng=rng)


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
