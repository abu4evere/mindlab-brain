"""Tests for the episodic replay buffer (portable/core/replay.py, plan
v1, Task 8).

The brief's three tests, as written:
- `test_strong_event_survives`: one priority-10 step among 20,000
  priority-1 steps is still stored at the end.
- `test_bounded`: after 100,000 adds, `len(replay) == cfg.replay_size`.
- `test_mix`: over 1,000 samples, the recent share is `cfg.replay_old_share`
  within 0.05 -- measured by which pool each draw actually came from
  (`Replay._sample_tagged`, a test hook), not re-derived from priorities.

Plus, per the brief's "Tests" section:
- `test_old_favours_high_priority`: an "old" draw prefers a high-priority
  entry over many low-priority ones, far more than its 1-in-N population
  share.
- `test_add_copies_arrays`: mutating a caller's array after `add` does not
  change the stored step (controller ruling R15 via the task brief: "Store
  a copy, so later mutation of the caller's arrays can't change memory").
- `test_deterministic_with_seed`: the same seed on the constructor's `rng`
  gives the same samples.
- `test_len`: `__len__` exists and tracks the number of stored steps.

Plus boundary tests for `add`'s and `sample`'s own validation:
- `test_add_rejects_bad_priority`, `test_add_rejects_missing_keys`,
  `test_sample_rejects_negative_n`, `test_sample_empty_is_empty_list`.
"""

import numpy as np
import pytest

from portable.config import Config
from portable.core.replay import RECENT_SIZE, Replay


def _step(senses_val=0.0, n=4, action=0, body="b"):
    """A minimal, valid step dict with all required keys."""

    return {
        "senses": np.full(n, senses_val, dtype=np.float64),
        "action": action,
        "needs": np.array([0.1, 0.2], dtype=np.float64),
        "next_senses": np.full(n, senses_val, dtype=np.float64),
        "next_needs": np.array([0.1, 0.2], dtype=np.float64),
        "body": body,
    }


def test_strong_event_survives():
    """One priority-10 step among 20,000 priority-1 steps is still in the
    store at the end (`cfg.replay_size` defaults to 5,000, so without
    priority-aware eviction the single strong step would be gone long
    before the run ends).
    """

    cfg = Config()
    rng = np.random.default_rng(0)
    replay = Replay(cfg, rng)

    strong = _step(senses_val=999.0, action=7)
    replay.add(strong, priority=10.0)

    for i in range(20_000):
        replay.add(_step(senses_val=float(i), action=1), priority=1.0)

    found = any(
        e["step"]["action"] == 7 and e["step"]["senses"][0] == 999.0
        for e in replay._all_entries()
    )
    assert found


def test_bounded():
    """After 100,000 adds, the store holds exactly `cfg.replay_size`
    entries -- never fewer (once full) and never more.
    """

    cfg = Config()
    rng = np.random.default_rng(1)
    replay = Replay(cfg, rng)

    for i in range(100_000):
        replay.add(_step(senses_val=float(i)), priority=float(1 + (i % 7)))

    assert len(replay) == cfg.replay_size


def test_mix():
    """Over 1,000 samples, the share drawn from the recent pool is
    `cfg.replay_old_share` within 0.05 -- here that means close to half
    recent, half old, since `replay_old_share == 0.5`.
    """

    cfg = Config()
    rng = np.random.default_rng(2)
    replay = Replay(cfg, rng)

    for i in range(10_000):
        replay.add(_step(senses_val=float(i)), priority=1.0)

    tagged = replay._sample_tagged(1000)
    assert len(tagged) == 1000

    recent_count = sum(1 for _step_dict, pool in tagged if pool == "recent")
    recent_share = recent_count / 1000
    expected_recent_share = 1.0 - cfg.replay_old_share

    assert abs(recent_share - expected_recent_share) <= 0.05


def test_old_favours_high_priority():
    """An "old" draw is weighted by priority, not uniform over the whole
    store: one priority-1000 entry among 999 priority-1 entries should be
    picked by "old" draws far more often than its 1-in-1000 population
    share.
    """

    cfg = Config()
    rng = np.random.default_rng(3)
    replay = Replay(cfg, rng)

    # Enough adds to push everything but the strong one out of "recent",
    # so the "old" pool's weighting is what matters here, not `sample`'s
    # recent/old mix -- but it's easiest to check `_sample_tagged` and
    # only count "old" draws that land on the strong entry.
    replay.add(_step(senses_val=-1.0, action=9), priority=1000.0)
    for i in range(999):
        replay.add(_step(senses_val=float(i)), priority=1.0)
    for i in range(RECENT_SIZE + 500):
        # age everything, including the strong entry, out of "recent"
        replay.add(_step(senses_val=float(1000 + i)), priority=1.0)

    tagged = replay._sample_tagged(2000)
    old_draws = [s for s, pool in tagged if pool == "old"]
    assert len(old_draws) > 0

    strong_hits = sum(1 for s in old_draws if s["action"] == 9 and s["senses"][0] == -1.0)
    strong_share = strong_hits / len(old_draws)

    # Population share of the strong entry among everything ever added
    # (1 in 999 + 1 + RECENT_SIZE + 500) is far under 1%; priority weight
    # makes it ~1000x any other single entry, so it should come up often.
    assert strong_share > 0.05


def test_add_copies_arrays():
    """Mutating the caller's arrays after `add` must not change the
    stored step.
    """

    cfg = Config()
    rng = np.random.default_rng(4)
    replay = Replay(cfg, rng)

    step = _step(senses_val=1.0)
    replay.add(step, priority=1.0)

    step["senses"][:] = -99.0
    step["needs"][:] = -99.0
    step["next_senses"][:] = -99.0
    step["next_needs"][:] = -99.0

    stored = replay._all_entries()[0]["step"]
    assert np.all(stored["senses"] == 1.0)
    assert np.all(stored["needs"] == np.array([0.1, 0.2]))
    assert np.all(stored["next_senses"] == 1.0)
    assert np.all(stored["next_needs"] == np.array([0.1, 0.2]))


def test_deterministic_with_seed():
    """The same seed on the constructor's `rng` gives the same samples."""

    cfg = Config()

    replay_a = Replay(cfg, np.random.default_rng(5))
    replay_b = Replay(cfg, np.random.default_rng(5))

    for i in range(300):
        replay_a.add(_step(senses_val=float(i)), priority=float(1 + i % 5))
        replay_b.add(_step(senses_val=float(i)), priority=float(1 + i % 5))

    sample_a = replay_a.sample(50)
    sample_b = replay_b.sample(50)

    assert len(sample_a) == len(sample_b) == 50
    for da, db in zip(sample_a, sample_b):
        assert np.array_equal(da["senses"], db["senses"])
        assert da["action"] == db["action"]


def test_len():
    """`__len__` exists and tracks the number of stored steps."""

    cfg = Config()
    rng = np.random.default_rng(6)
    replay = Replay(cfg, rng)

    assert len(replay) == 0
    replay.add(_step(), priority=1.0)
    assert len(replay) == 1
    for _ in range(10):
        replay.add(_step(), priority=1.0)
    assert len(replay) == 11


def test_add_rejects_bad_priority():
    cfg = Config()
    replay = Replay(cfg, np.random.default_rng(7))

    for bad in (0.0, -1.0, float("nan"), float("inf"), float("-inf")):
        with pytest.raises(ValueError):
            replay.add(_step(), priority=bad)


def test_add_rejects_missing_keys():
    cfg = Config()
    replay = Replay(cfg, np.random.default_rng(8))

    step = _step()
    del step["next_needs"]
    with pytest.raises(ValueError):
        replay.add(step, priority=1.0)


def test_sample_rejects_negative_n():
    cfg = Config()
    replay = Replay(cfg, np.random.default_rng(9))
    replay.add(_step(), priority=1.0)

    with pytest.raises(ValueError):
        replay.sample(-1)


def test_sample_empty_is_empty_list():
    cfg = Config()
    replay = Replay(cfg, np.random.default_rng(10))

    assert replay.sample(5) == []
    assert replay.sample(0) == []


def test_sample_uniform_ignores_priority_skew():
    """`sample_uniform` must draw uniformly across the buffer even when one
    entry has huge priority."""

    cfg = Config()
    replay = Replay(cfg, np.random.default_rng(11))
    for i in range(99):
        replay.add(_step(action=0), priority=0.01)
    replay.add(_step(action=1), priority=1000.0)

    draws = replay.sample_uniform(1000)
    high_count = sum(1 for d in draws if d["action"] == 1)
    assert 0 <= high_count < 40, f"expected ~1% draws, got {high_count}/1000"
