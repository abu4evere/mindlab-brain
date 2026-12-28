"""The seeds land: its laws, one by one, and that the brain sees nothing but the contract."""
from dataclasses import replace

import numpy as np
import pytest

from portable.body import check_obs
from portable.worlds.seeds import RULES, Land, Laws

CALM = replace(Laws(), wind=0.0, start=0.0)                                  # an empty land without wind


def walk(land, steps, dice, look=None):
    obs = [b.reset(100 + b.k) for b in land.bodies]
    for t in range(steps):
        for i, b in enumerate(land.bodies):
            if b.ended:
                obs[i] = b.reset(10_000 + t * 10 + i)
        obs = [check_obs(o, b) for o, b in zip(land.step([int(dice.integers(3)) for _ in land.bodies]), land.bodies)]
        if look:
            look(land)
    return obs


@pytest.mark.parametrize("rule", RULES)
def test_contract_and_same_twice(rule):
    a, b = Land(5, rule, 3), Land(5, rule, 3)
    x, y = walk(a, 1500, np.random.default_rng(1)), walk(b, 1500, np.random.default_rng(1))
    assert all(np.array_equal(p.senses, q.senses) and np.array_equal(p.needs, q.needs) for p, q in zip(x, y))
    assert np.array_equal(a.kind, b.kind) and np.array_equal(a.wait, b.wait) and x[0]._fields == ("senses", "needs", "done")


def feed_and_walk(rule, kind):
    """One ripe fruit ahead of him; he eats it and goes on, round in a square. Where was he when the seed fell, and what grows?"""
    land = Land(2, rule, 1, replace(CALM, crowd=10 ** 6))                    # shade does not stop a seed here
    b, = land.bodies
    b.reset(1)
    b.at, b.heading = (7, 7), 0
    land._plant((6, 7), kind, 0, 10_000)
    b.step(1)
    assert b.ate == int(kind == land.good) and land.wait[6, 7] > 0
    for t in range(40):
        before = land.fallen
        b.step(0)
        if land.fallen > before:
            return land, b.at
    return land, None


@pytest.mark.parametrize("kind", (0, 1))
def test_the_seed_falls_where_he_is(kind):
    land, at = feed_and_walk("here", kind)
    assert at and land.fallen == land.sprouted == 1 and land.kind[at] == kind and (land.kind >= 0).sum() == 2


def test_dice_takes_it_elsewhere_and_none_loses_it():
    land, at = feed_and_walk("dice", 0)
    assert land.fallen == 1 and land.kind[at] == -1 and (land.kind >= 0).sum() == 2
    land, at = feed_and_walk("none", 0)
    assert at is None and land.fallen == 0 and (land.kind >= 0).sum() == 1


def test_wild_dice_are_the_same_under_every_rule():
    """Until the first seed from a belly falls, the lands under the three rules are one and the same."""
    lands = [Land(9, r) for r in RULES]
    for land in lands:
        land.bodies[0].reset(4)
    dice, same = np.random.default_rng(3), 0
    while not lands[0].fallen and same < 3000:
        a = int(dice.integers(3))
        if lands[0].bodies[0].ended:
            break
        for land in lands:
            land.step([a])
        if not lands[0].fallen:
            assert all(np.array_equal(lands[0].kind, land.kind) and np.array_equal(lands[0].wait, land.wait) for land in lands)
            same += 1
    assert same > 5


def test_shade():
    land = Land(2, "here", 1, CALM)
    land.bodies[0].reset(1)
    land._plant((3, 3), 0, 100, 10_000)
    land._plant((10, 10), 0, 100, 10_000)
    for c in ((9, 10), (11, 10)):
        land._plant(c, 1, 100, 10_000)
    assert land.around()[10, 10] == 2 and land.around()[3, 3] == 0
    for _ in range(100):
        land._pass()
    assert land.wait[3, 3] <= 1e-9 < land.wait[10, 10]
    assert not land.seed_falls((10, 10), 0)                                  # something grows there
    land._plant((10, 11), 1, 0, 10_000)
    assert not any(land.seed_falls((10, 9), 0) for _ in range(200)) or land.around()[10, 9] < CALM.crowd


def test_the_land_stays_when_he_dies():
    land = Land(3)
    b, = land.bodies
    b.reset(1)
    b.hunger = 1 - 1e-6
    while not b.ended:
        b.step(1)
        if b.hunger < .9:
            b.hunger = 1 - 1e-6
    with pytest.raises(RuntimeError):
        b.step(1)
    kind, wait = land.kind.copy(), land.wait.copy()
    o = b.reset(2)
    assert np.array_equal(kind, land.kind) and np.array_equal(wait, land.wait) and o.needs[0] == .3 and not o.done and b.belly == []


def test_two_bodies_never_share_a_cell_and_feel_each_other():
    land, met = Land(4, "here", 6, replace(Laws(), size=5)), []

    def look(l):
        assert len({b.at for b in l.bodies}) == 6
        met.append(sum(b.stopped for b in l.bodies))
    walk(land, 500, np.random.default_rng(0), look)
    assert max(met) >= 1


def test_smell_is_stronger_on_the_side_of_the_fruit():
    land = Land(2, "here", 1, CALM)
    b, = land.bodies
    b.reset(1)
    b.at, b.heading = (7, 7), 0                                              # he looks up
    assert not b.smells().any()
    land._plant((6, 9), 1, 0, 10_000)
    s = b.smells()
    assert s[1, 1] > s[0, 1] > 0 and s[:, 0].sum() == 0
    land.wait[6, 9] = 5
    assert not b.smells().any()                                              # unripe: no smell


@pytest.mark.parametrize("seed", range(3))
def test_a_wild_land_neither_dies_nor_fills_up(seed):
    land = Land(seed)
    land.bodies[0].reset(0)
    for _ in range(20_000):
        land._pass()
    full = [(land.kind == k).mean() for k in (0, 1)]
    assert .03 < sum(full) < .3


def test_rest_costs_less_and_moves_nothing():
    land = Land(2, "here", 1, replace(CALM, rest=1 / 600))
    b, = land.bodies
    assert b.n_actions == 4 and Land(2).bodies[0].n_actions == 3
    b.reset(1)
    was = b.at, b.heading, b.hunger
    b.step(3)
    assert (b.at, b.heading) == was[:2] and b.hunger == pytest.approx(was[2] + 1 / 600) and b.stopped == 0
    b.at, b.heading = (7, 7), 0
    land._plant((7, 7), land.good, 0, 10_000)                                # a fruit under him: one eats by stepping onto it, not by resting
    b.step(3)
    assert b.ate == -1
    old, = Land(2).bodies
    old.reset(1)
    with pytest.raises(ValueError):
        old.step(3)
