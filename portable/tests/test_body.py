"""Tests for the body-brain contract (portable/body.py)."""

import numpy as np
import pytest

from portable.body import Obs, felt, check_obs


class _FakeBody:
    """A minimal stand-in for a Body, just enough for check_obs."""

    def __init__(self, n_senses=3, n_needs=2, n_actions=4):
        self.n_senses = n_senses
        self.n_needs = n_needs
        self.n_actions = n_actions

    def reset(self, seed: int) -> Obs:
        rng = np.random.default_rng(seed)
        return Obs(
            senses=rng.random(self.n_senses),
            needs=rng.random(self.n_needs),
            done=False,
        )

    def step(self, a: int) -> Obs:
        raise NotImplementedError


def test_felt_sum_of_squares():
    assert felt(np.array([0.5, 0.0])) == pytest.approx(0.25)


def test_check_obs_rejects_bad_needs():
    body = _FakeBody(n_senses=3, n_needs=1, n_actions=4)

    # need above 1
    bad_high = Obs(senses=np.zeros(3), needs=np.array([1.2]), done=False)
    with pytest.raises(ValueError):
        check_obs(bad_high, body)

    # need is NaN
    bad_nan = Obs(senses=np.zeros(3), needs=np.array([np.nan]), done=False)
    with pytest.raises(ValueError):
        check_obs(bad_nan, body)

    # wrong senses length
    bad_shape = Obs(senses=np.zeros(5), needs=np.array([0.5]), done=False)
    with pytest.raises(ValueError):
        check_obs(bad_shape, body)


def test_check_obs_passes_good():
    body = _FakeBody(n_senses=3, n_needs=2, n_actions=4)
    good = Obs(senses=np.array([0.1, 0.2, 0.3]), needs=np.array([0.0, 1.0]), done=False)
    result = check_obs(good, body)
    assert result is good or (
        np.array_equal(result.senses, good.senses)
        and np.array_equal(result.needs, good.needs)
        and result.done == good.done
    )
