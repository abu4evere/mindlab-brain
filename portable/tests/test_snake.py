"""Tests for SnakeWorld and unchanged Agent portability into Snake."""

from __future__ import annotations

import numpy as np
import pytest

from portable.agent import Agent
from portable.body import check_obs
from portable.config import Config
from portable.run import run_life
from portable.worlds.buttons import ButtonWorld
from portable.worlds.snake import SnakeWorld


def test_snake_contract_and_determinism():
    w1 = SnakeWorld()
    w2 = SnakeWorld()
    assert w1.n_senses == 24
    assert w1.n_needs == 1
    assert w1.n_actions == 3

    obs1 = check_obs(w1.reset(7), w1)
    obs2 = check_obs(w2.reset(7), w2)
    assert np.array_equal(obs1.senses, obs2.senses)
    assert np.array_equal(obs1.needs, obs2.needs)
    assert obs1.done is False

    rng = np.random.default_rng(123)
    for _ in range(40):
        if obs1.done:
            break
        a = int(rng.integers(3))
        obs1 = check_obs(w1.step(a), w1)
        obs2 = check_obs(w2.step(a), w2)
        assert np.array_equal(obs1.senses, obs2.senses)
        assert np.array_equal(obs1.needs, obs2.needs)
        assert obs1.done == obs2.done

    # Drive to end and verify step() after done raises
    w3 = SnakeWorld(life=5)
    o = w3.reset(1)
    while not o.done:
        o = w3.step(1)
    with pytest.raises(RuntimeError):
        w3.step(1)


def test_snake_rays_and_occlusion():
    w = SnakeWorld(size=10, n_apples=1)
    w.reset(0)
    # Place snake facing North (heading=0) at (5, 5), body at (6, 5), (7, 5)
    w.heading = 0
    w.snake = [(5, 5), (6, 5), (7, 5)]
    # Place apple directly North at (3, 5) (distance 2) and another South at (9, 5) (occluded by body at (6, 5))
    w.apples = [(3, 5), (9, 5)]
    obs = w._obs()

    # Ray 0 = straight ahead (North): hits apple at dist 2 -> [0, 0, 0.5]
    assert np.allclose(obs.senses[0:3], [0.0, 0.0, 0.5])
    # Ray 4 = back (South): body at (6, 5) dist 1 occludes apple at (9, 5) -> [0, 1.0, 0]
    assert np.allclose(obs.senses[12:15], [0.0, 1.0, 0.0])
    # Ray 2 = right (East): wall at col 10, dist 5 -> [0.2, 0, 0]
    assert np.allclose(obs.senses[6:9], [0.2, 0.0, 0.0])

    # Rotate heading to East (heading=1): straight ahead (Ray 0) should now see East wall at dist 5
    w.heading = 1
    obs_e = w._obs()
    assert np.allclose(obs_e.senses[0:3], [0.2, 0.0, 0.0])
    # Left (Ray 6 = North) now sees the apple at dist 2
    assert np.allclose(obs_e.senses[18:21], [0.0, 0.0, 0.5])


def test_snake_apple_eases_hunger_and_grows():
    w = SnakeWorld(size=10, n_apples=1, hunger_rate=0.01, meal=0.35)
    w.reset(2)
    w.heading = 0
    w.snake = [(5, 5), (6, 5), (7, 5)]
    w.apples = [(4, 5)]
    w._hunger = 0.2

    obs = w.step(1)  # straight North onto (4, 5)
    assert obs.done is False
    assert w.apples_eaten == 1
    assert len(w.snake) == 4
    assert obs.needs[0] == pytest.approx(0.0)  # floored at 0.0
    assert len(w.apples) == 1
    assert w.apples[0] not in w.snake


def test_snake_wall_and_self_collisions():
    # Wall hit
    w_wall = SnakeWorld(size=6, n_apples=1)
    w_wall.reset(0)
    w_wall.heading = 0
    w_wall.snake = [(0, 3), (1, 3), (2, 3)]
    obs_w = w_wall.step(1)
    assert obs_w.done is True
    assert obs_w.needs[0] == pytest.approx(1.0)
    assert w_wall.death_reason == "wall"

    # Self hit
    w_self = SnakeWorld(size=8, n_apples=1)
    w_self.reset(0)
    w_self.heading = 0  # facing North at (4, 4), body loops around (4, 3)
    w_self.snake = [(4, 4), (5, 4), (5, 3), (4, 3), (3, 3)]
    w_self.apples = [(0, 0)]
    obs_s = w_self.step(0)  # turn left -> West onto (4, 3)
    assert obs_s.done is True
    assert obs_s.needs[0] == pytest.approx(1.0)
    assert w_self.death_reason == "self"


def test_unchanged_agent_lives_in_snake_and_switches_bodies():
    cfg = Config()
    agent = Agent(cfg, np.random.default_rng(11))
    snake = SnakeWorld(size=10, n_apples=2, life=60)
    res = run_life(agent, snake, seed=11, learn=True, max_steps=60)
    assert res["steps"] > 0
    assert np.isfinite(res["felt_mean"])

    # Verify core params remain 6,777 and switching ButtonWorld <-> SnakeWorld works seamlessly
    shared_n = sum(
        p.size
        for mod in (agent.encoder.gru, agent.model, agent.value)
        for p in mod.params.values()
    )
    assert shared_n == 6777

    buttons = ButtonWorld()
    run_life(agent, buttons, seed=12, learn=True, max_steps=20)
    run_life(agent, snake, seed=13, learn=True, max_steps=20)
