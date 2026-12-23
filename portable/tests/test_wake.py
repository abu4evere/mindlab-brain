"""Tests for "a curiosity that wakes up" (design/portable_brain/curiosity_wake_draft_v2.md): `cfg.lp_wake`."""

import dataclasses

import numpy as np
import pytest

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config
from portable.core.progress import LearningProgress
from portable.worlds.buttons import ButtonWorld


def lp(wake="off", **kw):
    return LearningProgress(dataclasses.replace(Config(), lp_wake=wake, **kw), 3, np.random.default_rng(0))


def feed(p, seq):
    return [p.observe(r, a, ea, eb) for r, a, ea, eb in seq]


def stream(n, seed=0):
    """Errors that fall with practice, over 3 situations and 3 actions."""
    g, count, out = np.random.default_rng(seed), {}, []
    for _ in range(n):
        r, a = int(g.integers(3)), int(g.integers(3))
        k = count[(r, a)] = count.get((r, a), 0) + 1
        out.append((r, a, float((0.05 + np.exp(-k / 30)) * g.uniform(0.8, 1.2)), float(g.uniform(0.9, 1.1))))
    return out


def test_what_he_is_paid_never_changes():
    paid = {w: feed(lp(w, lp_alarm_q=1.0), stream(2000)) for w in ("off", "stale", "surprise")}
    assert sum(paid["off"]) > 0
    assert paid["off"] == paid["stale"] == paid["surprise"]


def test_off_is_todays_pull():
    p = lp()
    feed(p, stream(1500))
    assert all(p.bonus(r, a) == p.bonus_today(r, a) for r in range(5) for a in range(3))


def test_stale_counts_visits_to_the_situation_and_starts_slowly():
    p = lp("stale", lp_stale_t=100)
    p.observe(0, 1, 0.1, 0.1)
    p.max_felt = 8.0
    assert p.age(0, 1) == 1 and p.age(0, 2) is None
    feed(p, [(1, 0, 0.1, 0.1)] * 50)  # elsewhere: does not age it
    assert p.age(0, 1) == 1
    feed(p, [(0, 0, 0.1, 0.1)] * 49)
    assert p.age(0, 1) == 50 and p.bonus(0, 1) == pytest.approx(8.0 * 0.25)
    assert p.bonus(0, 0) == pytest.approx(8.0 / 100**2)  # tried on the last visit
    assert p.bonus(0, 2) == 8.0  # never tried: today's rule
    feed(p, [(0, 0, 0.1, 0.1)] * 500)
    assert p.bonus(0, 1) == 8.0  # never above the strongest progress felt
    p.observe(0, 1, 0.1, 0.1)
    assert p.age(0, 1) == 1


def test_stale_never_lowers_todays_pull():
    p = lp("stale")
    feed(p, stream(3000))
    assert all(p.bonus(r, a) >= p.bonus_today(r, a) for r in range(3) for a in range(3))


def test_newborn_feels_no_pull_in_any_version():
    for w in ("off", "stale", "surprise"):
        p = lp(w)
        feed(p, [(0, 0, 0.1, 0.1)] * 400)
        assert all(p.bonus(0, a) == 0.0 for a in range(3))


def noisy(g, n, level=0.1):
    return [(0, 0, level * float(g.uniform(0.8, 1.2)), 0.1) for _ in range(n)]


def test_alarm_rings_on_a_jump_not_on_noise_and_wipes_only_marks():
    p, g = lp("surprise", lp_alarm_q=5.0), np.random.default_rng(1)
    feed(p, [(2, 1, 0.1, 0.1)] + noisy(g, 2000))
    p.max_felt = 8.0
    assert p.n_alarms == 0 and p.bonus(2, 1) == p.bonus_today(2, 1) == 0.0
    visits, blocks = dict(p._visits), dict(p._blocks)
    k = next(i for i, s in enumerate(noisy(g, 20, 0.5)) if feed(p, [s]) and p.n_alarms)
    assert k < 20 and p.n_alarms == 1
    assert p.bonus(2, 1) == p.bonus(0, 0) == 8.0  # everything in this body counts as untested
    assert p._visits[(2, 1)] == visits[(2, 1)] and p._blocks.keys() == blocks.keys()
    feed(p, [(2, 1, 0.1, 0.1)])
    assert p.bonus(2, 1) == 0.0 and p.bonus(0, 0) == 8.0  # one try is enough


def test_alarm_needs_fresh_steps_before_it_rings_again():
    p, g = lp("surprise", lp_alarm_q=1.0), np.random.default_rng(2)
    feed(p, noisy(g, 300))
    p.alarm()
    n = p.n_alarms
    feed(p, [(0, 0, 5.0, 0.1)] * 19)
    assert p.n_alarms == n
    feed(p, [(0, 0, 5.0, 0.1)])
    assert p.n_alarms == n + 1


def test_a_boring_rut_never_rings():
    """The reason STALE exists: pressing one well-known button over and over surprises nobody."""
    p = lp("surprise", lp_alarm_q=3.0)
    feed(p, noisy(np.random.default_rng(3), 60) + [(0, 0, 0.1, 0.1)] * 1000)
    assert p.n_alarms == 0


def test_bad_settings_raise():
    for kw in ({"wake": "loud"}, {"lp_stale_t": 0}, {"lp_alarm_q": 0.0}):
        with pytest.raises(ValueError):
            lp(**kw)


def test_whole_brain_runs_off_ignores_the_new_settings_and_the_default_is_stale_300():
    def life(cfg):
        ag, body, out = Agent(cfg, np.random.default_rng(5)), ButtonWorld(), []
        ag.attach(body)
        obs = check_obs(body.reset(5), body)
        for _ in range(200):
            a = ag.act(obs)
            nxt = check_obs(body.step(a), body)
            ag.learn(obs, a, nxt)
            out.append((a, ag.last_err_m, ag.last_lp_sig))
            obs = nxt
        return out
    base = life(dataclasses.replace(Config(), lp_wake="off"))
    assert base == life(dataclasses.replace(Config(), lp_wake="off", lp_stale_t=7, lp_alarm_q=1.0))
    for w in ("stale", "surprise"):
        assert len(life(dataclasses.replace(Config(), lp_wake=w))) == 200
    assert life(Config()) == life(dataclasses.replace(Config(), lp_wake="stale", lp_stale_t=300))  # adopted 23 Dec 2026
