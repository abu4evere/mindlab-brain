"""The ways of picking older moments (Config.relive) and the refreshed inner states (Config.refresh)."""
import dataclasses

import numpy as np
import pytest

from portable.config import Config, before_here
from portable.core.replay import RECENT_SIZE, Replay


def step(i, body):
    return {"senses": np.zeros(2), "action": 0, "needs": np.zeros(1), "next_senses": np.zeros(2), "next_needs": np.zeros(1), "body": body, "h_prev": np.full(3, float(i))}


def filled(way, bodies, priorities, seed=0, **kw):
    r = Replay(dataclasses.replace(Config(), relive=way, replay_old_share=1.0, **kw), np.random.default_rng(seed))
    for i, (b, p) in enumerate(zip(bodies, priorities)):
        r.add(step(i, b), p)
    return r


def share(r, n=40_000):
    return np.bincount([s["moment"] for s in r.sample(n)], minlength=len(r)) / n


def test_here_is_the_default_and_the_old_bob_has_a_name():
    assert (Config().relive, Config().refresh, Config().own_knowhow) == ("here", True, True)
    assert (before_here().relive, before_here().refresh, before_here().own_knowhow) == ("surprise", False, False)
    with pytest.raises(ValueError):
        Replay(dataclasses.replace(Config(), relive="nonsense"), np.random.default_rng(0))


@pytest.mark.parametrize("way", ["half", "here"])
def test_one_body_half_evenly_half_by_surprise(way):
    p = np.array([1.0, 1.0, 6.0, 2.0])
    assert np.abs(share(filled(way, [0] * 4, p)) - (0.5 / 4 + 0.5 * p / p.sum())).max() < 0.012


def test_even_does_not_look_at_surprise():
    assert np.abs(share(filled("even", [0] * 4, [1.0, 1.0, 90.0, 2.0])) - 0.25).max() < 0.012


def test_surprise_only_counts_for_the_body_he_is_in():
    p = np.array([50.0, 1.0, 1.0, 3.0])  # bodies 0, 0, 1, 1; he is in body 1 now
    got = share(filled("here", [0, 0, 1, 1], p))
    want = np.array([0.25, 0.25, 0.125 + 0.25 * 1 / 4, 0.125 + 0.25 * 3 / 4])  # the other body: evenly in both turns
    assert np.abs(got - want).max() < 0.012


def test_a_refreshed_state_goes_into_the_next_moment_of_the_same_body_only():
    r = filled("here", [0, 0, 1], [1.0] * 3)
    r.refresh_next(0, np.full(3, 7.0))
    r.refresh_next(1, np.full(3, 8.0))  # the next moment belongs to another body
    r.refresh_next(2, np.full(3, 9.0))  # there is no next moment
    assert [r.inner_state(i)[0] for i in range(3)] == [0.0, 7.0, 2.0]


def test_forgotten_moments_leave_no_trace():
    size = RECENT_SIZE + 20
    r = filled("here", [0] * (size + 60), np.random.default_rng(1).random(size + 60) + 0.1, replay_size=size)
    assert len(r) == size == len(r._live)
    assert {e["seq"] for e in r._all_entries()} == set(r._live)
    gone = next(i for i in range(size) if i not in r._live)
    if gone:
        r.refresh_next(gone - 1, np.zeros(3)) if gone - 1 in r._live else None
