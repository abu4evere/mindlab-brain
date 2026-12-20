"""Learning progress: Bob's one built-in drive besides body feelings
(plan v1, Task 7; design v2, section 10: "felt badness ... reward = 10 *
(D_t - D_{t+1}), as today's Bob, plus learning progress").

`LearningProgress` rewards the brain for getting *better* at predicting
its own actions' effects -- not for a world that happens to be easy, not
for a world that happens to be random, and not for falling back to
something it already knew. Three failure modes it is built to resist, and
how:

- **An unpredictable TV.** A pure-noise error stream has no persistent
  downward trend: its fast and slow EMAs track the same long-run mean, so
  `term = max(0, min(slow, best_slow) - fast)` hovers at/near zero on
  average (it is never systematically positive) -- and, since fix round 1
  (ruling R14), whatever small positive drift chance alone produces is
  itself measured and subtracted out (`adj = raw - 2*se` below) rather
  than trusted at face value. `test_noise_gives_none` checks this.
- **A change Bob did not cause.** `observe` is handed the *action
  model's* error and an *action-blind baseline's* error, both for the
  same transition; `raw = term_model - term_baseline`. If the world gets
  more predictable for every predictor alike (nothing Bob's action
  explains), the two terms track each other and cancel. `a` is only a
  lookup key here, exactly as `model.py`'s `reliability` treats it
  (controller ruling R8) -- this module never looks at what the action
  *is*. `test_uncontrollable_change_gives_none` checks this.
- **Relearning what Bob already knew.** `best_slow` only ever falls
  (`best_slow = min(best_slow, slow)`), so once the slow EMA has reached
  some low point, a later rise-and-fall-again back to that same point
  cannot push `term` (and so `raw`) as high the second time: `term`'s
  first argument is `min(slow, best_slow)`, which is capped at the old
  best regardless of how large the current `slow` climbs back to before
  falling again. `test_no_credit_for_relearning` checks this.

Controller ruling R13 fixed the state layout and the sustained-window
gate (state kept per `(region, action)`, separately for the model's and
the baseline's errors; `best_slow`; the window, the 60% and 20-entry
rules; the prototypes) -- all of that still stands. Fix round 1's review
found that R13's seeding (both EMAs started at the first error seen)
left a key's *first* few hundred steps -- exactly the situation a newly
created key is in for real, every time the agent meets a new
`(region, action)` pair -- able to earn sustained spurious credit from
nothing but which way that first draw happened to land (see
`_EmaState`'s docstring for the mechanism). Controller ruling R14
replaces the seeding with bias-corrected EMAs started at zero (the same
device Adam uses for its own moment estimates) and adds an explicit
noise floor, `se`, subtracted from `raw` before anything is credited;
see `_EmaState.update` and `LearningProgress.observe` for the ruling's
formulas next to the lines of code that implement them.
"""

from __future__ import annotations

import math
from collections import deque

import numpy as np

from portable.config import Config

# Controller ruling R13 (unchanged by R14): "require at least 20 entries
# before anything is credited" -- below this, a fraction computed from a
# handful of observations (e.g. 1/1 = 100%) would be noise dressed up as
# certainty, so no signal is credited at all until there is enough of a
# window to judge "sustained" by.
_MIN_WINDOW = 20


class _EmaState:
    """One stream's (the model's, or the baseline's) running state for a
    single `(region, action)` key: a fast EMA and a slow EMA of the
    error, a running estimate of that error's local variance, and the
    lowest (bias-corrected) slow EMA ever seen for this key.

    Ruling R14 (fix round 1): both EMAs now start at 0 and are
    bias-corrected on every call, exactly as Adam corrects its own first
    and second moment estimates -- `fast_c = fast / (1 - (1-rate)**n)`,
    `slow_c` likewise, where `n` is this stream's own observation count.
    This replaces R13's seeding (both EMAs started at the first error
    seen). The review that forced the change: seeding at the first draw
    makes a *high* first draw hold the slow EMA up for roughly
    `1/lp_slow` (~500) steps while the fast EMA has already relaxed
    toward the stream's true level, so `slow - fast` (and so `term`,
    and so the final signal) stays spuriously positive for hundreds of
    steps on pure noise, purely from which way one coin flip landed --
    and every new `(region, action)` key starts in exactly that cold
    state in the live agent, not just in a test's opening transient.

    Bias correction removes that: at `n=1`, `fast_c == slow_c == err`
    for *any* rate (`rate*err / (1-(1-rate)) == rate*err/rate == err`),
    so the first observation gives `term == 0.0` regardless of the
    draw's value -- the same "no fake progress at the start" property
    R13's seeding aimed for, but one that holds on every subsequent step
    too, not just the first, because there is no arbitrary seed value
    left to relax away from.

    `var` (new in R14) is the bias-corrected, `lp_slow`-rate EMA of
    `(err - fast_c)**2` -- a running estimate of how noisy this stream's
    own error is around its current fast-EMA estimate, used by
    `LearningProgress.observe` to size the noise floor `se` that `raw`
    must clear before being credited.
    """

    __slots__ = ("fast", "slow", "var_raw", "n", "best_slow_c")

    def __init__(self) -> None:
        self.fast = 0.0
        self.slow = 0.0
        self.var_raw = 0.0
        self.n = 0
        # The lowest bias-corrected slow EMA seen so far. +inf until the
        # first `update` call, so that call's `min(slow_c, best_before)`
        # is `slow_c` itself (nothing to cap it against yet) -- the R14
        # analogue of R13's "seeded with the first error" for this field.
        self.best_slow_c = math.inf

    def update(self, err: float, fast_rate: float, slow_rate: float) -> tuple[float, float]:
        """One step of ruling R14: advance both raw EMAs and the raw
        variance accumulator, bias-correct all three using this stream's
        own observation count `n`, then compute `term` from the
        corrected values exactly as R13 specified (`best_slow_c` read
        *before* this call updates it -- see the note below on why that
        ordering, despite being specified, cannot actually be observed
        by any test).

        Returns `(term, var_c)`: `term` feeds `raw = term_model -
        term_baseline` in `observe`; `var_c` feeds that call's noise
        floor `se`.

        Note on the before/after ordering the docstring above (and R13)
        calls out: algebraically, `min(slow_c, min(best_before,
        slow_c)) == min(best_before, slow_c)` -- updating `best_slow_c`
        to include `slow_c` *before* taking the min with `slow_c` again
        changes nothing, because `slow_c` was already one of the two
        values being minimised. So whether `best_slow_c` is updated
        before or after computing `term`, `term` comes out identical;
        the ordering below matches R13's specified order for clarity
        (and because a future change to the formula might make the
        order matter again), not because any test could tell the two
        orders apart.
        """

        self.n += 1
        self.fast += fast_rate * (err - self.fast)
        self.slow += slow_rate * (err - self.slow)

        fast_c = self.fast / (1.0 - (1.0 - fast_rate) ** self.n)
        slow_c = self.slow / (1.0 - (1.0 - slow_rate) ** self.n)

        resid = err - fast_c
        self.var_raw += slow_rate * (resid * resid - self.var_raw)
        var_c = self.var_raw / (1.0 - (1.0 - slow_rate) ** self.n)

        best_before = self.best_slow_c
        term = max(0.0, min(slow_c, best_before) - fast_c)

        self.best_slow_c = min(self.best_slow_c, slow_c)
        return term, var_c


class LearningProgress:
    """Learning progress over a stable-code region and an action.

    `region(z_slow) -> int` buckets the encoder's slow-reference code
    into one of `cfg.lp_protos` online-learned prototypes (never told
    which bucket is "right" -- there is no such thing here, only nearest
    neighbour among what has been seen). `observe(region, a, err_model,
    err_baseline) -> float` is the reward Task 10's agent adds to its
    body-feeling reward each real step.

    Memory is bounded by construction: at most `cfg.lp_protos *
    n_actions` keys, each holding two `_EmaState`s (four floats and an
    int each) and one fixed-size `deque` (Global Constraints: "the
    core's learned numbers total a few thousand" -- this module's state
    is the same order of magnitude smaller still, and never grows with
    the length of a life).
    """

    def __init__(self, cfg: Config, n_actions: int, rng: np.random.Generator):
        if cfg.lp_protos < 1:
            raise ValueError(f"cfg.lp_protos must be >= 1, got {cfg.lp_protos}")
        if n_actions < 1:
            raise ValueError(f"n_actions must be >= 1, got {n_actions}")

        self.cfg = cfg
        self.n_actions = n_actions
        # No random draw is needed anywhere below (nearest-prototype
        # assignment and the 1% prototype move are both deterministic
        # given the codes seen), but the constructor still takes `rng`
        # per this module's Interfaces signature and the Global
        # Constraint that any future draw must come from a passed
        # generator rather than a module-level one.
        self.rng = rng
        self.d_z = cfg.d_z

        self._protos: list[np.ndarray | None] = [None] * cfg.lp_protos

        # Two independent EMA states per (region, action) key -- one for
        # the action model's error stream, one for the action-blind
        # baseline's (ruling R13: "State is kept per (region, action),
        # separately for the model's errors and the baseline's errors").
        self._model_state: dict[tuple[int, int], _EmaState] = {}
        self._baseline_state: dict[tuple[int, int], _EmaState] = {}

        # The sustained-progress window: the last cfg.lp_window booleans
        # (adj > 0, ruling R14 -- was raw > 0 under R13) seen for this
        # key. `maxlen` bounds memory regardless of how long a life runs
        # (Review Focus 4).
        self._windows: dict[tuple[int, int], deque] = {}

    # ------------------------------------------------------------------
    # region assignment
    # ------------------------------------------------------------------

    def region(self, z_slow: np.ndarray) -> int:
        """The region index for a stable code `z_slow`: the first
        `cfg.lp_protos` codes seen each claim the next empty prototype
        slot, in arrival order, with no check for how similar they are
        to one another or to an existing slot; after all slots are
        filled, the nearest prototype (Euclidean) is returned and moved
        1% toward `z_slow` (`p += 0.01 * (z_slow - p)`).

        Validates both `z_slow`'s length against `cfg.d_z` and that
        every entry is finite (fix round 1, Important finding 3: a
        NaN/Inf code would otherwise be accepted, claim or win a
        prototype slot, and permanently corrupt it -- `np.argmin` on
        distances involving NaN is undefined, and every later lookup
        against that slot would be poisoned too).

        Not pure: every call after the prototypes are full updates the
        winning prototype in place, exactly as the brief specifies
        ("region(z_slow) -> int ... learned online by moving the winner
        1% toward the code").
        """

        z_slow = np.asarray(z_slow, dtype=np.float64)
        if z_slow.shape != (self.d_z,):
            raise ValueError(f"z_slow has shape {z_slow.shape}, expected ({self.d_z},)")
        if not np.all(np.isfinite(z_slow)):
            raise ValueError(f"z_slow must be finite, got {z_slow}")

        for i, p in enumerate(self._protos):
            if p is None:
                self._protos[i] = z_slow.copy()
                return i

        dists = [float(np.dot(z_slow - p, z_slow - p)) for p in self._protos]
        idx = int(np.argmin(dists))
        winner = self._protos[idx]
        winner += 0.01 * (z_slow - winner)
        return idx

    # ------------------------------------------------------------------
    # progress
    # ------------------------------------------------------------------

    @staticmethod
    def _checked_error(name: str, err: float) -> float:
        err = float(err)
        if not np.isfinite(err) or err < 0.0:
            raise ValueError(f"{name} must be finite and >= 0, got {err}")
        return err

    def observe(self, region: int, a: int, err_model: float, err_baseline: float) -> float:
        """One real step's learning-progress signal for `(region, a)`.

        `err_model` and `err_baseline` must be the action model's and the
        action-blind baseline's prediction errors for this same
        transition, **measured before their own update** (so what is
        rewarded is the gap being closed, not the closing of it counted
        twice) -- this module only consumes the two numbers and trusts
        the caller (Task 10's agent) for that ordering.

        `a` is used only as half of the dict key `(region, a)`; its value
        is never inspected otherwise (never given meaning, matching
        `model.py`'s treatment of an action index, ruling R8).

        Steps (ruling R14; replaces R13's step 2 and the window's
        `raw > 0` with a noise floor subtracted first):
        1. Update each stream's fast/slow EMAs and variance (via
           `_EmaState.update`, bias-corrected, which also returns that
           stream's `term` and `var`).
        2. `raw = term_model - term_baseline`.
        3. `se = sqrt((var_model + var_baseline) * lp_fast / (2 -
           lp_fast))` -- the standard error of the difference of the two
           streams' fast EMAs, from the standard stationary-variance
           formula for an EMA of i.i.d. noise of variance `var` at rate
           `rate`: `var * rate / (2 - rate)`; the two streams are
           independent, so their variances of that difference add.
        4. `adj = raw - 2*se` -- a fixed two-standard-error margin (the
           ruling: "not tuned"), so a `raw` that is within noise of zero
           is pulled to zero or below before anything downstream sees
           it.
        5. Append `adj > 0` to this key's sustained-progress window (was
           `raw > 0` under R13).
        6. While the window holds fewer than `cfg.lp_window` entries, the
           fraction is taken over the entries present (not the window's
           full capacity) -- but no signal is credited at all
           (`return 0.0`) until the window holds at least `_MIN_WINDOW`
           (20) entries: a fraction computed from a handful of steps
           would overstate how "sustained" a few lucky draws are.
        7. Return `max(0.0, adj)` if that fraction is >= 60%, else
           `0.0`.
        """

        if not (0 <= region < self.cfg.lp_protos):
            raise ValueError(f"region must be in [0, {self.cfg.lp_protos}), got {region}")
        if not (0 <= a < self.n_actions):
            raise ValueError(f"a must be in [0, {self.n_actions}), got {a}")

        err_model = self._checked_error("err_model", err_model)
        err_baseline = self._checked_error("err_baseline", err_baseline)

        key = (region, a)

        model_state = self._model_state.get(key)
        if model_state is None:
            model_state = _EmaState()
            self._model_state[key] = model_state

        baseline_state = self._baseline_state.get(key)
        if baseline_state is None:
            baseline_state = _EmaState()
            self._baseline_state[key] = baseline_state

        fast_rate = self.cfg.lp_fast
        slow_rate = self.cfg.lp_slow

        term_model, var_model = model_state.update(err_model, fast_rate, slow_rate)
        term_baseline, var_baseline = baseline_state.update(err_baseline, fast_rate, slow_rate)
        raw = term_model - term_baseline

        se = math.sqrt((var_model + var_baseline) * fast_rate / (2.0 - fast_rate))
        adj = raw - 2.0 * se

        window = self._windows.get(key)
        if window is None:
            window = deque(maxlen=self.cfg.lp_window)
            self._windows[key] = window
        window.append(adj > 0)

        if len(window) < _MIN_WINDOW:
            return 0.0

        frac_positive = sum(window) / len(window)
        if frac_positive >= 0.6:
            return max(0.0, adj)
        return 0.0
