"""Tests for the button world (portable/worlds/buttons.py, plan Task 2)."""

import numpy as np
import pytest

from portable.body import check_obs
from portable.worlds.buttons import ButtonWorld


def _land(seed, **kwargs):
    world = ButtonWorld(**kwargs)
    obs = world.reset(seed)
    return world, obs


def test_same_seed_same_land():
    world_a, obs_a = _land(7)
    world_b, obs_b = _land(7)

    assert world_a.roles == world_b.roles
    assert np.array_equal(world_a.lamp_of, world_b.lamp_of)
    assert world_a.enabling_lamp == world_b.enabling_lamp
    assert np.array_equal(obs_a.senses, obs_b.senses)
    assert np.array_equal(obs_a.needs, obs_b.needs)

    # same actions from here must give identical trajectories
    actions = [0, 1, 2, 3, 4, 0, 1, 2, 3, 4]
    for a in actions:
        step_a = world_a.step(a)
        step_b = world_b.step(a)
        assert np.array_equal(step_a.senses, step_b.senses)
        assert np.array_equal(step_a.needs, step_b.needs)
        assert step_a.done == step_b.done


def test_lands_differ():
    world_1, _ = _land(1)
    world_2, _ = _land(2)

    land_1 = (tuple(world_1.roles), tuple(world_1.lamp_of), world_1.enabling_lamp)
    land_2 = (tuple(world_2.roles), tuple(world_2.lamp_of), world_2.enabling_lamp)
    assert land_1 != land_2


def test_role_counts_for_five_buttons():
    world, _ = _land(3)
    assert world.roles.count("feeder") == 1
    assert world.roles.count("switch") == 2
    assert world.roles.count("noise") == 1
    assert world.roles.count("nothing") == 1
    assert len(world.roles) == 5


def test_hunger_rises_and_life_ends():
    world, obs = _land(7)
    assert obs.needs[0] == pytest.approx(0.3)

    nothing_idx = world.roles.index("nothing")

    last = obs
    for step_i in range(1, 210):
        last = world.step(nothing_idx)
        assert not last.done, f"done too early at step {step_i}"

    last = world.step(nothing_idx)
    assert last.done
    assert last.needs[0] == pytest.approx(1.0, abs=1e-9)


def test_feeder_needs_lamp():
    world, obs = _land(7, hunger_rate=1 / 300, meal=0.3)
    feeder_idx = world.roles.index("feeder")
    enabling_lamp = world.enabling_lamp

    # the lamp starts off
    assert obs.senses[enabling_lamp] == 0.0

    # pressing feeder with its lamp off: hunger only rises, no meal
    before = obs.needs[0]
    after_feeder = world.step(feeder_idx)
    assert after_feeder.needs[0] == pytest.approx(before + world.hunger_rate)
    assert after_feeder.senses[enabling_lamp] == 0.0

    # find the switch wired to the feeder's enabling lamp
    switch_idx = next(
        i
        for i, role in enumerate(world.roles)
        if role == "switch" and world.lamp_of[i] == enabling_lamp
    )

    before = after_feeder.needs[0]
    after_switch = world.step(switch_idx)
    assert after_switch.senses[enabling_lamp] == 1.0
    assert after_switch.needs[0] == pytest.approx(before + world.hunger_rate)

    before = after_switch.needs[0]
    after_feeder_2 = world.step(feeder_idx)
    expected = before + world.hunger_rate - world.meal
    assert after_feeder_2.needs[0] == pytest.approx(expected)
    # the enabling lamp turns off again once the meal is taken
    assert after_feeder_2.senses[enabling_lamp] == 0.0


def test_too_few_buttons_raises():
    with pytest.raises(ValueError):
        ButtonWorld(n_buttons=1)


def test_role_counts_match_buttons():
    for n in range(2, 9):
        world = ButtonWorld(n_buttons=n)
        world.reset(0)
        assert len(world.roles) == n
        assert world.roles.count("feeder") == 1


def test_obs_passes_contract():
    world, obs = _land(11)
    check_obs(obs, world)

    rng = np.random.default_rng(99)
    for _ in range(100):
        a = int(rng.integers(world.n_actions))
        obs = world.step(a)
        check_obs(obs, world)
        if obs.done:
            world.reset(11)
