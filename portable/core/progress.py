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
  average (it is never systematically positive). `test_noise_gives_none`
  checks this.
- **A change Bob did not cause.** `observe` is handed the *action
  model's* error and an *action-blind baseline's* error, both for the
  same transition; `raw = term_model - term_baseline`. If the world gets
  more predictable for every predictor alike (nothing Bob's action
  explains), the two terms track each other and cancel. `a` is only a
  lookup key here, exactly as `model.py`'s `reliability` treats it
  (controller ruling R8) -- this module never looks at what the action
  *is*.
- **Relearning what Bob already knew.** `best_slow` only ever falls
  (`best_slow = min(best_slow, slow)`), so once the slow EMA has reached
  some low point, a later rise-and-fall-again back to that same point
  cannot push `term` (and so `raw`) as high the second time: `term`'s
  first argument is `min(slow, best_slow)`, which is capped at the old
  best regardless of how large the current `slow` climbs back to before
  falling again. `test_no_credit_for_relearning` checks this.

Controller ruling R13 fixes the exact semantics implemented below (state
kept per `(region, action)`, separately for the model's and the
baseline's errors; the fast/slow-EMA/best-slow update order; the
sustained-window gate). See each method's docstring for the ruling's text
next to the line of code it specifies.
"""

from __future__ import annotations

from collections import deque

import numpy as np

from portable.config import Config

# Controller ruling R13: "require at least 20 entries before anything is
# credited" -- below this, a fraction computed from a handful of
# observations (e.g. 1/1 = 100%) would be noise dressed up as certainty,
# so no signal is credited at all until there is enough of a window to
# judge "sustained" by.
_MIN_WINDOW = 20


class _EmaState:
    """One stream's (the model's, or the baseline's) running state for a
    single `(region, action)` key: a fast EMA, a slow EMA, and the lowest
    slow EMA ever seen for this key.

    Seeded with the first error observed for this key (ruling R13: "both
    seeded with the first error seen for that key, so there is no fake
    progress at the start") -- `fast == slow == best_slow == first_err`
    on construction, so the very first `update` call necessarily returns
    `term == 0.0` (its own `err - err == 0` move leaves everything
    unchanged, and `min(slow, best_slow) - fast` is then `0`).
    """

    __slots__ = ("fast", "slow", "best_slow")

    def __init__(self, first_err: float) -> None:
        self.fast = first_err
        self.slow = first_err
        self.best_slow = first_err

    def update(self, err: float, fast_rate: float, slow_rate: float) -> float:
        """Ruling R13, step by step, in the exact order it specifies:

        1. "Update the EMAs with the new error" -- done first, below.
        2. "term = max(0, min(slow, best_slow_before_this_update) -
           fast). Use best_slow as it stood before this observation" --
           `self.best_slow` has not been touched yet when `term` is
           computed, so it is still "before this observation" even
           though step 1 already ran; `slow`/`fast` are already the
           *updated* values, which is what the ruling's formula names.
        3. "then update best_slow = min(best_slow, slow)" -- done last,
           after `term` has already read the old value.
        """

        self.fast += fast_rate * (err - self.fast)
        self.slow += slow_rate * (err - self.slow)

        term = max(0.0, min(self.slow, self.best_slow) - self.fast)

        self.best_slow = min(self.best_slow, self.slow)
        return term


class LearningProgress:
    """Learning progress over a stable-code region and an action.

    `region(z_slow) -> int` buckets the encoder's slow-reference code
    into one of `cfg.lp_protos` online-learned prototypes (never told
    which bucket is "right" -- there is no such thing here, only nearest
    neighbour among what has been seen). `observe(region, a, err_model,
    err_baseline) -> float` is the reward Task 10's agent adds to its
    body-feeling reward each real step.

    Memory is bounded by construction: at most `cfg.lp_protos *
    n_actions` keys, each holding two `_EmaState`s (three floats each)
    and one fixed-size `deque` (Global Constraints: "the core's learned
    numbers total a few thousand" -- this module's state is the same
    order of magnitude smaller still, and never grows with the length of
    a life).
    """

    def __init__(self, cfg: Config, n_actions: int, rng: np.random.Generator):
        if n_actions < 1:
            raise ValueError(f"n_actions must be >= 1, got {n_actions}")

        self.cfg = cfg
        self.n_actions = n_actions
        # No random draw is needed anywhere below (nearest-prototype
        # assignment and the 1% prototype move are both deterministic
        # given the codes seen), but the constructor still takes `rng`
        # per this module's Interfaces signature and the Global
        # Constraint that every draw, if any is ever added, must come
        # from a passed generator rather than a module-level one.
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
        # (raw > 0) seen for this key. `maxlen` bounds memory regardless
        # of how long a life runs (Review Focus 4).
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

        Not pure: every call after the prototypes are full updates the
        winning prototype in place, exactly as the brief specifies
        ("region(z_slow) -> int ... learned online by moving the winner
        1% toward the code").
        """

        z_slow = np.asarray(z_slow, dtype=np.float64)
        if z_slow.shape != (self.d_z,):
            raise ValueError(f"z_slow has shape {z_slow.shape}, expected ({self.d_z},)")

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

        Steps (ruling R13):
        1. Update each stream's fast/slow EMAs (via `_EmaState.update`,
           which also returns that stream's `term` using `best_slow` as
           it stood *before* this observation).
        2. `raw = term_model - term_baseline`.
        3. Append `raw > 0` to this key's sustained-progress window.
        4. While the window holds fewer than `cfg.lp_window` entries, the
           fraction is taken over the entries present (not the window's
           full capacity) -- but no signal is credited at all
           (`return 0.0`) until the window holds at least `_MIN_WINDOW`
           (20) entries: a fraction computed from a handful of steps
           would overstate how "sustained" a few lucky draws are.
        5. Return `max(0.0, raw)` if that fraction is >= 60%, else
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
            model_state = _EmaState(err_model)
            self._model_state[key] = model_state

        baseline_state = self._baseline_state.get(key)
        if baseline_state is None:
            baseline_state = _EmaState(err_baseline)
            self._baseline_state[key] = baseline_state

        term_model = model_state.update(err_model, self.cfg.lp_fast, self.cfg.lp_slow)
        term_baseline = baseline_state.update(err_baseline, self.cfg.lp_fast, self.cfg.lp_slow)
        raw = term_model - term_baseline

        window = self._windows.get(key)
        if window is None:
            window = deque(maxlen=self.cfg.lp_window)
            self._windows[key] = window
        window.append(raw > 0)

        if len(window) < _MIN_WINDOW:
            return 0.0

        frac_positive = sum(window) / len(window)
        if frac_positive >= 0.6:
            return max(0.0, raw)
        return 0.0
