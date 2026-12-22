"""Curiosity v1.2: situations that split where Bob's own action errors differ (cfg.lp_split)."""
from __future__ import annotations

import dataclasses

import numpy as np

from portable.config import Config
from portable.core.progress import LearningProgress


def _lp(**kw):
    cfg = dataclasses.replace(Config(), lp_split=True, **kw)
    return LearningProgress(cfg, n_actions=3, rng=np.random.default_rng(0)), cfg


def _feed(lp, cfg, n, code_fn, err_fn, act_fn, rng):
    regions = []
    for t in range(n):
        z = code_fn(t, rng)
        r = lp.region(z)
        a = act_fn(t, rng)
        e = err_fn(z, a, rng)
        lp.observe(r, a, e, e + 0.5)
        regions.append((r, z))
    return regions


def test_off_by_default():
    assert Config().lp_split is False
    lp = LearningProgress(Config(), n_actions=3, rng=np.random.default_rng(0))
    assert not lp._split


def test_splits_where_errors_differ_and_separates_the_two_states():
    lp, cfg = _lp()
    rng = np.random.default_rng(1)
    d = cfg.d_z

    def code(t, rng):
        z = rng.normal(0, 1, d)
        z[3] = 1.0 if t % 2 else -1.0                 # two states, told apart by one dimension of the code
        return z

    def err(z, a, rng):
        return (0.30 if z[3] > 0 else 0.05) + abs(rng.normal(0, 0.02))

    regions = _feed(lp, cfg, 400, code, err, lambda t, rng: int(rng.integers(3)), rng)
    assert lp.n_splits >= 1
    late = regions[-100:]
    on = {r for r, z in late if z[3] > 0}
    off = {r for r, z in late if z[3] < 0}
    assert not (on & off), (on, off)


def test_noise_rarely_splits():
    rng = np.random.default_rng(2)
    splits = []
    for _ in range(5):
        lp, cfg = _lp()
        _feed(lp, cfg, 3000, lambda t, r: r.normal(0, 1, cfg.d_z), lambda z, a, r: abs(r.normal(0.1, 0.05)),
              lambda t, r: int(r.integers(3)), rng)
        splits.append(lp.n_splits)
    assert np.mean(splits) <= 3, splits              # measured, then calibrated on SHAM pilot seeds before freezing


def test_errors_that_depend_only_on_the_action_do_not_split():
    lp, cfg = _lp()
    rng = np.random.default_rng(3)

    def code(t, rng):
        z = rng.normal(0, 1, cfg.d_z)
        z[0] = float(t % 3)                           # the code also tells which action comes next
        return z

    _feed(lp, cfg, 2000, code, lambda z, a, r: 0.05 + 0.3 * a + abs(r.normal(0, 0.01)), lambda t, r: t % 3, rng)
    assert lp.n_splits <= 1


def test_a_split_never_pays_by_itself():
    lp, cfg = _lp()
    rng = np.random.default_rng(4)

    def code(t, rng):
        z = rng.normal(0, 1, cfg.d_z)
        z[5] = 1.0 if t % 2 else -1.0
        return z

    for t in range(2000):
        z = code(t, rng)
        r = lp.region(z)
        before = lp.n_splits
        a = int(rng.integers(3))
        lp.observe(r, a, (0.3 if z[5] > 0 else 0.05) + abs(rng.normal(0, 0.02)), 0.6)
        if lp.n_splits > before:
            for child in lp._leaves[-2:]:
                for act in range(3):
                    assert (child, act) not in lp._visits          # no history: nothing to pay from
                    assert lp.bonus(child, act) == 0.0             # tried in the parent: no "untried" pull
            break
    assert lp.n_splits >= 1


def test_never_more_than_the_ceiling():
    lp, cfg = _lp(lp_max_situations=4, lp_split_k=0.0)
    rng = np.random.default_rng(5)
    _feed(lp, cfg, 5000, lambda t, r: r.normal(0, 1, cfg.d_z), lambda z, a, r: abs(z[t % 3] if False else z[1]) * 0.1,
          lambda t, r: int(r.integers(3)), rng)
    assert len(lp._leaves) <= 4
