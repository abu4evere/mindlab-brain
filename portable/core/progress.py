"""Learning progress: Bob's one built-in drive besides body feelings
(plan v1.1, Task 2; design `D:/mindlab/design/portable_brain/design.md`
section 14, "Curiosity v1.1").

`LearningProgress` rewards the brain for getting *better* at predicting
what its own action does to the body's next raw senses and need changes
-- not for a world that happens to be easy, not for a world that happens
to be random, and not for falling back to something it already knew.

What changed from v1, and why. v1's `observe` compared a fast and a slow
EMA of two code-space prediction errors (`_EmaState`, controller rulings
R13/R14); that machinery is gone, replaced below by Oudeyer-style
20-visit blocks over the *explained share* `g = explained(e_action,
e_blind)` (`portable.core.heads.explained`, Task 1) -- the share of the
next raw outcome's surprise that this action explains, scored by two
small predictors (one action-aware, one action-blind) on the shared raw
target, not on the core's own drifting code. The plan header for this
round names the reason: "v1's comparison of slow and fast averages ...
never fired in the assembled agent" -- R14's bias-corrected EMAs and
60%-sustained-window gate were tuned against synthetic streams that do
not resemble what an assembled agent's own two predictors actually
produce (shared code drift, correlated targets, no clean separation
between a fast and a slow timescale), so the gate essentially never
opened. Design section 14 replaces it outright ("No 500-step average and
no 60% gate -- they starved the signal") with a window short enough (20
visits) and a comparison simple enough (this block's mean `g` against the
best *earlier* block's mean `g`, a fixed 2-standard-error floor, and a
check that the action head's own error actually fell, by the same margin)
to resolve on the timescales a real body produces.

Round 2 (controller rulings R3, R4 -- the Task 2 review): the first cut
of this module divided `explained`'s ratio by `e_blind` alone (unbounded
whenever `e_blind` is small but `e_action` is not) and required only a
bare, un-tested inequality between two noisy means for the "the action
head's own error fell" check. Both leaked: a wide-tailed noise stream
could send one `e_blind` near zero and spike a whole block's mean `g`
from a single draw (R3's fix, in `heads.explained`: divide by the sum,
not `e_blind` alone, bounding `g` to `[-1, 1]`); and a flat, noisy
`e_action` satisfied "recent mean < reference mean" by chance roughly
half the time regardless of how tight the noise was, so a baseline that
merely got worse could still smuggle in credit on its lucky half (R4's
fix, below: the same 2-standard-error significance test `g`'s own
progress check uses, applied to `e_action` against the *same* reference
block).

Round 3 (ruling R5 -- the fix-round-1 review): R4's two gates (both
2-standard-error tests) decide *whether* a visit is credited, but what
got paid out was still the *whole* rise in `g`, `g_progress`, even on a
genuinely rising `e_blind` -- and a rising `e_blind` alone can carry
`g_progress` well past both gates often enough to pay out at a rate the
reviewer measured as comparable to a real, slow learner's (7.0-7.3 units
per key, 80-88% of keys credited, over 100 seeds x 300 visits on the
original blind-regression stream). R5's fix changes *how much* is paid,
not just whether: credit is capped at how far the explained share would
have risen from the action head's own fall *alone*, holding `e_blind`
fixed at the reference block's own level --
`explained(mean(recent e_action), best.mean_e_blind) -
explained(best.mean_e_action, best.mean_e_blind)` -- so a `g`-rise that
is really `e_blind` getting worse (which raises `explained` even at a
fixed `e_action`) no longer inflates the payout, only a fall in
`e_action` itself does.

Four failure modes this is built to resist, by the machinery below:

- **An unpredictable TV.** A pure-noise `(e_action, e_blind)` stream has
  no persistent block-to-block rise in `g`: `recent`'s mean tracks the
  same long-run level every earlier block already reached, so `progress`
  (`mean(recent g) - reference mean g`) hovers at/below zero, and
  whatever small positive drift chance alone produces must still clear
  `2 * standard error of the two sampled means` before anything is
  credited. `test_noise_gives_none` checks this.
- **A change Bob did not cause.** `observe` is handed the *action head's*
  error and the *action-blind head's* error for the same transition
  (Task 1's `ProgressHeads.score`/`learn`); if both fall together because
  the world got more predictable for every predictor alike, `g`'s level
  does not rise (there is nothing newly explained), so no block beats an
  earlier one. `a` is only ever a lookup key here, exactly as `model.py`'s
  `reliability` and v1's own `observe` treated it -- this module never
  looks at what the action *is*. `test_uncontrollable_gives_none` checks
  this.
- **Relearning what Bob already knew.** The reference block is the *best*
  (highest mean `g`) closed block ever seen for this key, which, unlike a
  single most-recent value, never resets when `g` dips and climbs back:
  a second climb back to the same ceiling a first climb already reached
  cannot beat that ceiling, so it earns far less credit the second time.
  `test_no_credit_for_relearning` checks this.
- **A baseline getting worse is not progress (rulings R4, R5).** `g` can
  rise because `e_blind` got worse rather than because `e_action` got
  better. R4: credit requires *both* a `g`-rise past its noise floor
  *and* that the action head's own error (`e_action`) fell relative to
  the *same* reference block `g` is measured against, by more than that
  comparison's own 2-standard-error floor -- a bare inequality between
  two noisy means is not enough (R4's diagnosis: it is a coin flip on a
  truly flat stream, regardless of noise scale). R5: clearing both gates
  still is not the same as the *size* of the payout being justified --
  even past both gates, a genuinely rising `e_blind` can carry
  `g_progress` far above what `e_action`'s own fall explains, so the
  amount credited is capped at that smaller, `e_blind`-held-fixed figure
  (a *documented residual*, not a claim of zero leak -- see
  `test_regression_of_blind_earns_nothing`'s own docstring for the
  measured size of what is left). `test_regression_of_blind_earns_
  nothing` checks this.

`bonus` is the felt pull toward an action never tried in a region (design
section 14, item 4): "as interesting as the strongest progress he has
felt in this body so far" -- `max_felt`, the largest signal `observe` has
ever returned for *any* key in this body, nothing before any signal. This
is a feeling the planner may weigh, never a forced action (the gift audit,
design section 14 item 6): `LearningProgress` never chooses or performs
anything, it only ever reports two numbers.
"""

from __future__ import annotations

import math
from collections import deque
from dataclasses import dataclass

import numpy as np

from portable.config import Config
from portable.core.heads import explained


@dataclass
class _Block:
    """One closed 20-visit block's summary for a `(region, action)` key:
    the mean and sample variance (ddof=1) of `g` over its 20 visits, the
    mean and sample variance (ddof=1) of `e_action` over the same 20
    visits (ruling R4: the e_action significance check needs its own
    variance, exactly like `g`'s does), the mean `e_blind` over the same
    20 visits (ruling R5: crediting only the action head's own explained
    share needs this block's blind-error level as a fixed reference), and
    the visit count at which it closed (`end_index`)."""

    mean_g: float
    var_g: float
    mean_e_action: float
    var_e_action: float
    mean_e_blind: float
    end_index: int


class LearningProgress:
    """Learning progress over a stable-code region and an action.

    `region(z_slow) -> int` buckets the encoder's slow-reference code
    into one of `cfg.lp_protos` online-learned prototypes, unchanged from
    v1 (never told which bucket is "right" -- there is no such thing
    here, only nearest neighbour among what has been seen).

    `observe(region, a, e_action, e_blind) -> float` is the reward the
    agent adds to its body-feeling reward each real step; `bonus(region,
    a) -> float` is the separate felt pull toward an untried action
    (never added automatically -- the planner, not this module, decides
    whether to weigh it).

    Memory is bounded by construction: at most `cfg.lp_protos *
    n_actions` keys, each holding one fixed-size history `deque` (at most
    `2 * cfg.lp_window` `(g, e_action, e_blind)` triples), at most two
    `_Block` records (the best closed block and the latest -- nothing
    earlier is ever looked up again, see `observe`'s docstring), a visit
    counter and a last-signal float.
    """

    def __init__(self, cfg: Config, n_actions: int, rng: np.random.Generator):
        if cfg.lp_protos < 1:
            raise ValueError(f"cfg.lp_protos must be >= 1, got {cfg.lp_protos}")
        if cfg.lp_window < 2:
            raise ValueError(f"cfg.lp_window must be >= 2, got {cfg.lp_window}")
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
        self.window = cfg.lp_window

        self._protos: list[np.ndarray | None] = [None] * cfg.lp_protos

        # Per-(region, action) key state. `_history` bounds Review Focus
        # 5 directly: a fixed-size deque regardless of how long a life
        # runs. `_visits` is the only place the *total* visit count for a
        # key lives, since `_history`'s length stops growing once it hits
        # its cap and can no longer be used to tell visit 2W from visit
        # 200,000.
        self._history: dict[tuple[int, int], deque] = {}
        self._visits: dict[tuple[int, int], int] = {}

        # (best, latest): the best closed block ever seen for this key
        # (excluding whichever block currently overlaps the sliding
        # `recent` window -- see `observe`'s docstring), and the most
        # recently closed block (kept only so the next close can tell
        # whether it has become eligible to fold into `best`).
        self._blocks: dict[tuple[int, int], tuple[_Block | None, _Block | None]] = {}

        # The key's last returned signal (0.0 until credited, and 0.0
        # again whenever a later visit is not credited) -- `bonus`'s
        # answer for a key that has been visited at least once.
        self._last_signal: dict[tuple[int, int], float] = {}

        # The largest signal `observe` has ever returned for any key in
        # this body (0.0 before any signal) -- `bonus`'s answer for a
        # key that has never been visited. One per `LearningProgress`
        # instance, i.e. one per body (design section 14, item 4): a new
        # body's untried pull starts at 0, regardless of what another
        # body ever felt (Review Focus 4).
        self.max_felt: float = 0.0

        # Curiosity v1.2 (cfg.lp_split): situations are the leaves of a binary tree over the slow code, grown by
        # splitting a leaf where Bob's own action errors differ (Oudeyer's IAC). Off: v1.1's prototypes, unchanged.
        self._split = bool(cfg.lp_split)
        if self._split:
            self._tree: dict[int, tuple[int, float, int, int]] = {}   # leaf turned node -> (dim, cut, left, right)
            self._leaves: list[int] = [0]
            self._next_id = 1
            self._parent: dict[int, int] = {}
            self._buf: dict[int, list] = {0: []}                     # leaf -> recent (code, action, e_action)
            self._cand: dict[int, tuple[int, float, float]] = {}     # leaf -> chosen cut awaiting confirmation
            self._cool: dict[int, int] = {}                           # leaf -> visits to wait before trying again
            self._last_z: np.ndarray | None = None
            self.n_splits = 0
            self.n_failed = 0

    # ------------------------------------------------------------------
    # region assignment (unchanged from v1)
    # ------------------------------------------------------------------

    def region(self, z_slow: np.ndarray) -> int:
        """The region index for a stable code `z_slow`: the first
        `cfg.lp_protos` codes seen each claim the next empty prototype
        slot, in arrival order, with no check for how similar they are
        to one another or to an existing slot; after all slots are
        filled, the nearest prototype (Euclidean) is returned and moved
        1% toward `z_slow` (`p += 0.01 * (z_slow - p)`).

        Validates both `z_slow`'s length against `cfg.d_z` and that
        every entry is finite: a NaN/Inf code would otherwise be
        accepted, claim or win a prototype slot, and permanently
        corrupt it (`np.argmin` on distances involving NaN is undefined,
        and every later lookup against that slot would be poisoned too).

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

        if self._split:                            # v1.2: walk the tree; no prototype moves
            node = 0
            while node in self._tree:
                d, cut, left, right = self._tree[node]
                node = left if z_slow[d] <= cut else right
            self._last_z = z_slow.copy()
            return node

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

    def _check_key(self, region: int, a: int) -> None:
        n_ids = 2 * self.cfg.lp_max_situations - 1 if self._split else self.cfg.lp_protos
        if not (0 <= region < n_ids):
            raise ValueError(f"region must be in [0, {n_ids}), got {region}")
        if not (0 <= a < self.n_actions):
            raise ValueError(f"a must be in [0, {self.n_actions}), got {a}")

    def observe(self, region: int, a: int, e_action: float, e_blind: float) -> float:
        """One real step's learning-progress signal for `(region, a)`.

        `e_action` and `e_blind` must be the action head's and the
        action-blind head's prediction errors for this same transition
        (Task 1's `ProgressHeads.score`/`learn`, called before either
        head learns from it -- this module only consumes the two numbers
        and trusts the caller for that ordering, as v1 did).

        `a` is used only as half of the dict key `(region, a)`; its value
        is never inspected otherwise.

        Steps (design section 14, items 1-3; rulings R3, R4 and R5):
        1. `g = explained(e_action, e_blind)` (Task 1; symmetric and
           bounded to `[-1, 1]` since ruling R3, `0.0` when both errors
           are at or below the noise floor, never unbounded or `NaN` --
           Review Focus 2). Append `(g, e_action, e_blind)` to this key's
           history, a deque bounded at `2 * cfg.lp_window` triples
           (Review Focus 5).
        2. On every `cfg.lp_window`-th visit of this key (visit `W`,
           `2W`, `3W`, ...), close a block from the `W` just-finished
           triples: the mean and sample variance (ddof=1) of each of `g`
           and `e_action` over the block, the plain mean of `e_blind`
           over the block (ruling R5; no variance needed, only used as a
           fixed reference level), and its visit index. Fold the
           *previous* `latest` block (now no longer the most recent)
           into `best` if its mean `g` beats `best`'s (or `best` is
           still unset), and set `latest` to the newly closed block.
           Only `best` and `latest` are ever kept -- see the note below
           on why nothing earlier is needed.
        3. Once this key has at least `2 * cfg.lp_window` visits: let
           `recent` be the last `cfg.lp_window` triples (a sliding
           window, re-evaluated every visit, not only when a block
           closes -- Oudeyer-style), and let `best` be the reference
           block from step 2. `g_progress = mean(recent g) -
           best.mean_g`, gated on clearing a fixed two-standard-error
           floor, `2 * sqrt(var(recent g)/W + best.var_g/W)` (sample
           variances; if both are exactly 0 and `g_progress > 0`, the
           floor is 0 and a truly deterministic improvement counts).
           Ruling R4: gated, in addition, on the action head's own error
           having fallen against that *same* reference block by a floor
           of the same shape -- `best.mean_e_action -
           mean(recent e_action)` must clear `2 * sqrt(var(recent
           e_action)/W + best.var_e_action/W)` -- not a bare inequality
           between two noisy means (which a flat, merely-noisy
           `e_action` would satisfy by chance roughly half the time).
        4. Ruling R5: when both gates pass, the amount credited is not
           `g_progress` itself but `min(g_progress, action_term)`,
           clipped to `>= 0`, where `action_term =
           explained(mean(recent e_action), best.mean_e_blind) -
           explained(best.mean_e_action, best.mean_e_blind)` -- the rise
           in explained share `e_action`'s own fall alone would produce,
           with `e_blind` held fixed at the reference block's level. A
           `g`-rise driven mainly by `e_blind` getting worse (which
           raises `explained` even at an unchanged `e_action`) no longer
           inflates the payout: `action_term` only moves with
           `e_action`, so it caps the credit at what the action head
           itself explains. This is a documented reduction of the leak
           R4's two gates still let through, not a claim of zero
           residual -- see `test_regression_of_blind_earns_nothing` for
           the measured size of what is left.
        5. Return `cfg.reward_scale * min(g_progress, action_term)`
           (clipped to `>= 0`) when both gates hold, else `0.0`. Store it
           as this key's last signal (for `bonus`) and raise `max_felt`
           if it is the largest signal felt so far in this body.

        Why `best`/`latest` are enough, and nothing earlier is ever kept:
        "the best closed block that ended at or before the start of
        `recent`" must exclude whichever block is still *inside*
        `recent`'s span -- and since blocks close every `W` visits and
        `recent` is always the last `W` triples, at any time exactly one
        closed block (the current `latest`) overlaps `recent`; every
        older closed block is eligible. `best` is maintained to already
        exclude the current `latest` (it only ever folds in a block once
        a *newer* one has closed, at which point that block has become
        eligible), so `best` directly answers "the best *eligible*
        closed block" without re-scanning history -- and, since ruling
        R4 measures the e_action condition, and ruling R5 the credit cap,
        against this same `best`, no second reference block is needed at
        all.
        """

        self._check_key(region, a)
        e_action = self._checked_error("e_action", e_action)
        e_blind = self._checked_error("e_blind", e_blind)

        key = (region, a)
        g = explained(e_action, e_blind)

        W = self.window
        hist = self._history.get(key)
        if hist is None:
            hist = deque(maxlen=2 * W)
            self._history[key] = hist
        hist.append((g, e_action, e_blind))

        n = self._visits.get(key, 0) + 1
        self._visits[key] = n

        if n % W == 0:
            block_triples = list(hist)[-W:]
            gs = np.array([p[0] for p in block_triples], dtype=np.float64)
            eas = np.array([p[1] for p in block_triples], dtype=np.float64)
            ebs = np.array([p[2] for p in block_triples], dtype=np.float64)
            new_block = _Block(
                mean_g=float(gs.mean()),
                var_g=float(gs.var(ddof=1)),
                mean_e_action=float(eas.mean()),
                var_e_action=float(eas.var(ddof=1)),
                mean_e_blind=float(ebs.mean()),
                end_index=n,
            )

            best, latest = self._blocks.get(key, (None, None))
            if latest is not None and (best is None or latest.mean_g > best.mean_g):
                best = latest
            latest = new_block
            self._blocks[key] = (best, latest)

        signal = 0.0
        if n >= 2 * W:
            best, _latest = self._blocks[key]
            recent_triples = list(hist)[-W:]
            recent_g = np.array([p[0] for p in recent_triples], dtype=np.float64)
            recent_e = np.array([p[1] for p in recent_triples], dtype=np.float64)

            g_progress = float(recent_g.mean()) - best.mean_g
            g_floor = 2.0 * math.sqrt(float(recent_g.var(ddof=1)) / W + best.var_g / W)

            e_progress = best.mean_e_action - float(recent_e.mean())
            e_floor = 2.0 * math.sqrt(float(recent_e.var(ddof=1)) / W + best.var_e_action / W)

            if g_progress > g_floor and e_progress > e_floor:
                # Ruling R5: cap the payout at the explained-share rise
                # the action head's own fall alone would produce, with
                # e_blind held fixed at the reference block's level --
                # a g_progress rise driven mainly by e_blind getting
                # worse no longer inflates the credit.
                action_term = explained(float(recent_e.mean()), best.mean_e_blind) - explained(
                    best.mean_e_action, best.mean_e_blind
                )
                credit = min(g_progress, action_term)
                signal = max(0.0, self.cfg.reward_scale * credit)

        self._last_signal[key] = signal
        if signal > self.max_felt:
            self.max_felt = signal
        if self._split:
            self._split_step(region, a, e_action)
        return signal

    # ------------------------------------------------------------------
    # v1.2: splitting a situation where predictions differ
    # ------------------------------------------------------------------

    def _split_step(self, leaf: int, a: int, e_action: float) -> None:
        """Collect this step's (code, action, action error) in its situation. With `lp_split_n` collected: if no cut
        is waiting, choose the median cut along the code dimension that best separates the action errors within each
        action (errors minus their action's mean), with at least `lp_split_min` codes on each side; then collect
        `lp_split_n` new codes and split only if the same cut separates them again in the same direction by more than
        `lp_split_k` standard errors (difference of the two halves' mean residual errors). A failed confirmation, or no
        usable cut, makes the situation wait `lp_split_n` visits. The two halves start with no progress history (new
        keys), so a split never pays by itself; at most `lp_max_situations` situations."""
        if leaf not in self._buf or self._last_z is None:
            return
        cool = self._cool.get(leaf, 0)
        if cool > 0:
            self._cool[leaf] = cool - 1
            return
        buf = self._buf[leaf]
        buf.append((self._last_z, int(a), float(e_action)))
        N, m = self.cfg.lp_split_n, self.cfg.lp_split_min
        if len(buf) < N:
            return
        Z = np.array([b[0] for b in buf])
        A = np.array([b[1] for b in buf])
        E = np.array([b[2] for b in buf])
        resid = E.copy()
        for act in np.unique(A):
            resid[A == act] -= E[A == act].mean()
        buf.clear()
        if leaf not in self._cand:
            if len(self._leaves) >= self.cfg.lp_max_situations:
                self._cool[leaf] = N
                return
            best = None
            for d in range(self.d_z):
                cut = float(np.median(Z[:, d]))
                left = Z[:, d] <= cut
                nl, nr = int(left.sum()), int((~left).sum())
                if nl < m or nr < m:
                    continue
                diff = float(resid[left].mean() - resid[~left].mean())
                score = nl * nr * diff * diff
                if best is None or score > best[0]:
                    best = (score, d, cut, diff)
            if best is None:
                self._cool[leaf] = N
            else:
                self._cand[leaf] = (best[1], best[2], best[3])
            return
        d, cut, diff0 = self._cand.pop(leaf)
        left = Z[:, d] <= cut
        nl, nr = int(left.sum()), int((~left).sum())
        ok = False
        if nl >= m and nr >= m:
            diff = float(resid[left].mean() - resid[~left].mean())
            se = math.sqrt(float(resid[left].var(ddof=1)) / nl + float(resid[~left].var(ddof=1)) / nr)
            ok = diff * diff0 > 0 and abs(diff) > self.cfg.lp_split_k * se
        if ok and len(self._leaves) >= self.cfg.lp_max_situations:
            ok = False                             # the ceiling was reached while this cut waited
        if not ok:
            self.n_failed += 1
            self._cool[leaf] = N
            return
        lo, hi = self._next_id, self._next_id + 1
        self._next_id += 2
        self._tree[leaf] = (d, cut, lo, hi)
        self._leaves.remove(leaf)
        self._leaves += [lo, hi]
        for child in (lo, hi):
            self._parent[child] = leaf
            self._buf[child] = []
        del self._buf[leaf]
        self.n_splits += 1

    def bonus(self, region: int, a: int) -> float:
        """The felt pull toward trying `a` in `region` (design section
        14, item 4): this key's last signal if it has ever been visited,
        else `self.max_felt` -- the strongest progress felt anywhere in
        this body so far (0.0 before any signal anywhere). Never forces
        anything: this is one more number the planner may weigh, exactly
        like `observe`'s return value.
        """

        self._check_key(region, a)
        key = (region, a)
        last = self._last_signal.get(key)
        if last is not None:
            return last
        if self._split:                            # v1.2: an action tried in a parent situation is not new
            node = self._parent.get(region)
            while node is not None:
                if (node, a) in self._visits:
                    return 0.0
                node = self._parent.get(node)
        return self.max_felt
