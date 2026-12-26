"""Episodic memory and replay (plan v1, Task 8; design v2, section 6 point
6: "a bounded store of raw past steps ... filled with priority by surprise
and size of the felt change ... replayed as a mix of recent and older
steps").

`Replay` stores *raw* experienced steps -- senses, action, needs, next
senses, next needs and a body id -- never the encoder's `z` codes or any
other learned or body-specific number. That is what lets a memory from an
old body be replayed later through that body's own adapter (Global
Constraints; design v2 section 3, principle 2): the buffer itself never
depends on a body's sizes, and nothing here is "told" what a sense or an
action means.

Memory must stay bounded through a very long life (Review Focus 4: "no
`done` for 100k steps ... memory use must stay bounded"). Controller
ruling R15 fixes the exact mechanism:

- "Recent" means the last `RECENT_SIZE` (500) adds, kept in a `deque`.
- Once the store holds `cfg.replay_size` entries, each further `add`
  evicts the lowest-priority entry among the *older* ones (not in the
  last `RECENT_SIZE`), ties broken by the oldest -- a min-heap keyed on
  `(priority, insertion_count)` over those older entries, so both the
  per-add eviction and the per-add aging-out of the recent deque's oldest
  member stay O(log N); the total stored never exceeds `cfg.replay_size`.
- What follows about "old" draws is `Config.relive = "surprise"`, Bob until 26 Dec 2026. Since then he is "here": the old
  draws take turns, one evenly over the whole store, one by priority, and priority only counts for the body he is in
  (`_pick_old`).
- `sample(n)`: each of the `n` draws independently picks the "old" pool
  with probability `cfg.replay_old_share` (from the `rng` passed to the
  constructor) -- an "old" draw comes from the *whole* store, with
  probability proportional to priority; otherwise the draw is uniform
  over the recent deque. Draws are with replacement. If the pool a draw
  would use happens to be empty while the other is not (only reachable in
  a degenerate configuration; see `_sample_tagged`), the other pool is
  used instead, so a draw is never simply skipped while the store holds
  anything at all.
"""

from __future__ import annotations

import heapq
from collections import deque

import numpy as np

from portable.config import Config

# Controller ruling R15: "'recent' = the last 500 adds (a deque)". Named,
# as the ruling asks, rather than left as a bare literal.
RECENT_SIZE = 500

# How the "old" draws are picked (`Config.relive`, explained there). The C++ engine knows them by their place in this row.
WAYS = ("surprise", "even", "half", "here")

# The step dict's exact keys (plan v1 Task 8: "the step dict holds raw
# senses, action, needs, next senses, next needs and a body id"). Chosen
# and documented here, as the brief asks, so every caller and this module
# agree on the same names.
REQUIRED_KEYS = frozenset(
    {"senses", "action", "needs", "next_senses", "next_needs", "body"}
)


def _copy_value(value):
    """A defensive copy of one step value: arrays are copied so later
    mutation of the caller's array can't reach the stored step; anything
    else (an int action, a string/int body id) is immutable enough to
    share.
    """

    if isinstance(value, np.ndarray):
        return np.array(value, copy=True)
    return value


def _copy_step(step: dict) -> dict:
    """A shallow-per-key defensive copy of a whole step dict (see
    `_copy_value`) -- cheap, since a step's values are a handful of small
    arrays and two scalars, and done on every `add` so the caller's own
    arrays can never alias stored memory.
    """

    return {k: _copy_value(v) for k, v in step.items()}


class Replay:
    """A bounded episodic buffer of raw steps, sampled as a mix of recent
    and priority-weighted older memories (controller ruling R15; see the
    module docstring for the exact mechanism).

    Internally, every stored step lives in exactly one of two places at a
    time:
    - `_recent`: a `deque` of the last `RECENT_SIZE` adds, in insertion
      order (oldest at the left);
    - `_heap`: a min-heap of everything older, keyed on
      `(priority, insertion_count)` so the lowest-priority, and among
      ties the oldest, is always at the top -- exactly what an eviction
      needs to remove in `O(log N)`.

    An entry is a dict `{"step": ..., "priority": ..., "seq": ...}`;
    `seq` is this buffer's own strictly increasing insertion counter, used
    only to break priority ties by age and to keep heap tuples always
    comparable (two entries never have the same `seq`, so Python never has
    to fall back to comparing the `step` dicts themselves).
    """

    def __init__(self, cfg: Config, rng: np.random.Generator):
        if cfg.relive not in WAYS:
            raise ValueError(f"relive must be one of {WAYS}, got {cfg.relive!r}")
        self.cfg = cfg
        self.rng = rng
        self._turn = 0  # "half" and "here": whose turn it is, evenly (even numbers) or by surprise
        self._live: dict = {}  # moment (its `seq`) -> its entry, as long as it is stored

        self._recent: deque = deque()
        self._heap: list = []
        self._seq = 0

    # ------------------------------------------------------------------
    # storage
    # ------------------------------------------------------------------

    def __len__(self) -> int:
        return len(self._recent) + len(self._heap)

    def _all_entries(self) -> list:
        """Every stored entry, recent and older alike, in no particular
        order. Used by `sample`'s "whole store" pool and by tests; not
        part of the documented interface.
        """

        return list(self._recent) + [entry for _, _, entry in self._heap]

    @staticmethod
    def _validate_step(step: dict) -> None:
        missing = REQUIRED_KEYS - step.keys()
        if missing:
            raise ValueError(f"step is missing required keys: {sorted(missing)}")

    def add(self, step: dict, priority: float) -> None:
        """Store a copy of `step` (so later mutation of the caller's
        arrays can't change memory) with the given `priority`.

        Raises `ValueError` if `priority` is not finite and > 0, or if
        `step` is missing any of `REQUIRED_KEYS`.

        Once the store holds `cfg.replay_size` entries, each further call
        evicts the lowest-priority entry among the older ones (ties
        broken by the oldest) before adding the new one, so the total
        stored never exceeds `cfg.replay_size` (Review Focus 4).
        """

        priority = float(priority)
        if not np.isfinite(priority) or priority <= 0.0:
            raise ValueError(f"priority must be finite and > 0, got {priority}")
        self._validate_step(step)

        entry = {"step": _copy_step(step), "priority": priority, "seq": self._seq}
        self._seq += 1

        if len(self) >= self.cfg.replay_size:
            if self._heap:
                del self._live[heapq.heappop(self._heap)[1]]
            elif self._recent:
                # Only reachable if cfg.replay_size <= RECENT_SIZE, so
                # there is no "older" pool yet to evict from -- fall back
                # to the oldest recent entry rather than overflow.
                del self._live[self._recent.popleft()["seq"]]

        self._recent.append(entry)
        self._live[entry["seq"]] = entry
        if len(self._recent) > RECENT_SIZE:
            aged = self._recent.popleft()
            heapq.heappush(self._heap, (aged["priority"], aged["seq"], aged))

    # ------------------------------------------------------------------
    # inner states (`Config.refresh`)
    # ------------------------------------------------------------------

    def inner_state(self, moment: int) -> np.ndarray:
        """The inner state he is in at the start of a stored moment, as it is remembered now."""
        return self._live[moment]["step"]["h_prev"]

    def refresh_next(self, moment: int, h: np.ndarray) -> None:
        """Write `h`, the inner state after reliving `moment`, into the moment that followed it in the same body, if it is
        still stored.
        """
        here, after = self._live[moment], self._live.get(moment + 1)
        if after is not None and after["step"]["body"] == here["step"]["body"]:
            after["step"]["h_prev"] = np.array(h, copy=True)

    # ------------------------------------------------------------------
    # sampling
    # ------------------------------------------------------------------

    @staticmethod
    def _out(entry: dict) -> dict:
        """A copy of a stored step for the caller, with the number of the moment."""
        return {**_copy_step(entry["step"]), "moment": entry["seq"]}

    def _pick_old(self, whole: list, n: int) -> list:
        """`n` older moments in the ways "even", "half" and "here". One number of the dice for each, as in the C++ engine."""
        way, size, now = self.cfg.relive, len(whole), self._recent[-1]["step"]["body"]
        elsewhere = [way == "here" and e["step"]["body"] != now for e in whole]
        away = any(elsewhere)
        surprise = np.cumsum([0.0 if x else e["priority"] for x, e in zip(elsewhere, whole)])
        picks = []
        for v in self.rng.random(n):
            j = min(size - 1, int(v * size))
            even = way == "even"
            if not even:
                even = self._turn % 2 == 0
                self._turn += 1
            if not even and not elsewhere[j]:
                if away:
                    v = v * size - j  # what is left of this number is as even as before
                j = min(size - 1, int(np.searchsorted(surprise, v * surprise[-1], side="right")))
            picks.append(whole[j])
        return picks

    def sample(self, n: int) -> list:
        """`n` draws with replacement, each independently "old" (from the
        whole store, weighted by priority) with probability
        `cfg.replay_old_share`, else uniform over the recent `RECENT_SIZE`
        adds (controller ruling R15). Returns `[]` for an empty store.
        Each returned dict is a fresh copy, so a caller mutating it can't
        reach the buffer's own stored memory.

        Raises `ValueError` if `n < 0`.
        """

        return [step for step, _pool in self._sample_tagged(n)]

    def sample_uniform(self, n: int) -> list:
        """`n` draws uniformly at random with replacement across the whole
        store, ignoring entry priorities. Used for `Value` replay updates so
        high-priority rare events (e.g. fatal crashes) do not bias value
        estimates.
        """

        n = int(n)
        if n < 0:
            raise ValueError(f"n must be >= 0, got {n}")
        if n == 0 or len(self) == 0:
            return []

        whole = self._all_entries()
        idx = self.rng.integers(0, len(whole), size=n)
        return [self._out(whole[int(i)]) for i in idx]

    def _sample_tagged(self, n: int) -> list:
        """Like `sample`, but each draw is paired with which pool it came
        from, `"old"` or `"recent"` -- a test hook (plan v1 Task 8 brief:
        "make that share measure which pool each draw came from"), kept
        honest by tagging the draw actually made rather than guessing it
        back from the result afterwards.
        """

        n = int(n)
        if n < 0:
            raise ValueError(f"n must be >= 0, got {n}")
        if n == 0 or len(self) == 0:
            return []

        whole = self._all_entries()
        recent_list = list(self._recent)

        is_old = self.rng.random(n) < self.cfg.replay_old_share

        # Defensive fallback for the degenerate case where the pool a
        # draw wants is empty but the store as a whole is not (see the
        # module docstring); with RECENT_SIZE >= 1 and every add going
        # through _recent first, both pools are in practice non-empty
        # whenever len(self) > 0, but this keeps that an invariant this
        # method enforces rather than assumes.
        if not whole:
            is_old[:] = False
        if not recent_list:
            is_old[:] = True

        n_old = int(np.sum(is_old))
        n_recent = n - n_old

        old_picks: list = []
        if n_old > 0 and self.cfg.relive != "surprise":
            old_picks = self._pick_old(whole, n_old)
        elif n_old > 0:
            weights = np.array([e["priority"] for e in whole], dtype=np.float64)
            probs = weights / weights.sum()
            idx = self.rng.choice(len(whole), size=n_old, replace=True, p=probs)
            old_picks = [whole[i] for i in idx]

        recent_picks: list = []
        if n_recent > 0:
            idx = self.rng.integers(0, len(recent_list), size=n_recent)
            recent_picks = [recent_list[i] for i in idx]

        old_iter = iter(old_picks)
        recent_iter = iter(recent_picks)
        tagged = []
        for old in is_old:
            if old:
                entry = next(old_iter)
                tagged.append((self._out(entry), "old"))
            else:
                entry = next(recent_iter)
                tagged.append((self._out(entry), "recent"))
        return tagged
