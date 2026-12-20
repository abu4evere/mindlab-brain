"""Tests for the button world (portable/worlds/buttons.py, plan Task 2).

Finding C1 (final review) added the hunger-floor tests at the bottom:
`ButtonWorld.step`'s feeder branch used to let `self._hunger` run
arbitrarily negative (observed as low as -440 over many lands) while
`_obs` clipped only the *reported* need to [0, 1] -- the world was
banking hidden, unlimited food. The fix floors `self._hunger` at 0.0 the
moment a meal is taken.
"""

import numpy as np
import pytest

from portable.body import check_obs, felt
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


# ----------------------------------------------------------------------
# finding C1: the hunger floor
# ----------------------------------------------------------------------


def _feeder_idx(world: ButtonWorld) -> int:
    return world.roles.index("feeder")


def _enabling_switch_idx(world: ButtonWorld) -> int:
    """The one switch wired to the feeder's enabling lamp."""

    enabling_lamp = world.enabling_lamp
    return next(
        i
        for i, role in enumerate(world.roles)
        if role == "switch" and world.lamp_of[i] == enabling_lamp
    )


def _oracle_action(world: ButtonWorld, obs) -> int:
    """Feed whenever feeding is possible, using the test-only `roles`,
    `lamp_of` and `enabling_lamp` attributes (never read by the brain):
    press the feeder when its enabling lamp is already on; otherwise
    press the one switch that turns that lamp on, so the very next step
    can feed.
    """

    enabling_lamp = world.enabling_lamp
    if obs.senses[enabling_lamp] == 1.0:
        return _feeder_idx(world)
    return _enabling_switch_idx(world)


def _run_full_life(world: ButtonWorld, seed: int, policy) -> dict:
    """Run `world` from `reset(seed)` to `done` under `policy(world, obs)
    -> action`. Returns `felt_mean`, `meals`, `steps` and `survived`
    (mirroring `portable.run.run_life`'s own metrics, computed here
    directly from the world so this test needs no `Agent` at all)."""

    obs = world.reset(seed)
    felt_sum = 0.0
    steps = 0
    meals = 0
    while True:
        a = policy(world, obs)
        obs2 = world.step(a)
        felt_sum += felt(obs2.needs)
        if np.any(np.asarray(obs2.needs) < np.asarray(obs.needs) - 1e-12):
            meals += 1
        steps += 1
        obs = obs2
        if obs2.done:
            break

    survived = bool(float(np.max(obs.needs)) < 1.0 - 1e-9)
    felt_mean = felt_sum / steps if steps > 0 else 0.0
    return {"felt_mean": felt_mean, "meals": meals, "steps": steps, "survived": survived}


def test_hunger_floor_feed_always():
    """Internal hunger never goes below 0 under a feed-always policy
    (finding C1): cycling switch-then-feed drives as many meals as
    possible, which under the old, unfloored code drove `_hunger` to
    around -440 over a few lands; with the floor it must never go below
    0 even by a tiny numerical margin.
    """

    for seed in (1, 2, 3):
        world = ButtonWorld(n_buttons=5, n_lamps=6, life=5000)
        obs = world.reset(seed)
        while True:
            a = _oracle_action(world, obs)
            obs = world.step(a)
            assert world._hunger >= -1e-12, (
                f"seed {seed}: internal hunger went below 0: {world._hunger}"
            )
            if obs.done:
                break


def test_oracle_feeding_beats_random():
    """An oracle policy that feeds whenever feeding is possible (using
    the test-only `roles`/`lamp_of`/`enabling_lamp` attributes) must get
    lower mean felt badness than a uniform random policy, averaged over
    a few lands, in the hunger-floor-fixed world. Full lives (no
    `max_steps`), since the world alone is cheap to run without an
    agent.
    """

    seeds = (101, 102, 103, 104, 105)

    oracle_runs = []
    random_runs = []
    for seed in seeds:
        world_oracle = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
        oracle_runs.append(_run_full_life(world_oracle, seed, _oracle_action))

        world_random = ButtonWorld(n_buttons=5, n_lamps=6, life=3000)
        rng = np.random.default_rng(seed)

        def _random_action(world, obs, rng=rng):
            return int(rng.integers(world.n_actions))

        random_runs.append(_run_full_life(world_random, seed, _random_action))

    oracle_mean_felt = float(np.mean([r["felt_mean"] for r in oracle_runs]))
    random_mean_felt = float(np.mean([r["felt_mean"] for r in random_runs]))

    assert oracle_mean_felt < random_mean_felt, (
        f"oracle felt badness {oracle_mean_felt} was not lower than "
        f"random's {random_mean_felt}"
    )
