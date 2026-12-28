"""The growing land: fat, children, age, the pouch and the ground, one law at a time."""
from dataclasses import replace

import numpy as np
import pytest

from portable.body import check_obs
from portable.worlds.growing import GROUNDS, Ground, More

CALM = replace(More(), wind=0.0, start=0.0, stones=0)


def alone(**k):
    land = Ground(2, 1, replace(CALM, **k))
    b, = land.bodies
    b.at, b.heading, b.dies = (7, 7), 0, 10 ** 9
    return land, b


@pytest.mark.parametrize("ground", GROUNDS)
def test_contract_same_twice_and_the_books_balance(ground):
    ends = []
    for _ in range(2):
        land, dice, alive, dead = Ground(5, 8, replace(More(), ground=ground)), np.random.default_rng(1), 8, 0
        for _ in range(1500):
            for o, b in zip(land.step([int(dice.integers(4)) for _ in land.bodies]), land.bodies):
                check_obs(o, b)
                assert not o.done and b.fat >= 0
            alive, dead = alive + len(land.born) - len(land.dead), dead + len(land.dead)
            assert alive == len(land.bodies) and len({b.at for b in land.bodies}) == alive
            assert all(b.why in ("hunger", "age") for b in land.dead)
        ends.append((alive, dead, land.kind.tobytes(), sorted(land.buried.items())))
    assert ends[0] == ends[1] and ends[0][1] > 0


def test_fat_keeps_him_alive_and_then_he_starves():
    land, b = alone()
    b.hunger, b.fat = .99, .5
    n = 0
    while land.bodies:
        land.step([0])
        n += 1
        assert n < 200
    assert b.why == "hunger" and n == pytest.approx(.5 * 200 + 2, abs=2)


def test_only_what_is_eaten_beyond_being_full_becomes_fat():
    land, b = alone()
    b.fat = 0.0
    for hunger, fat in ((.6, 0.0), (.045, (1 - land.laws.waste) * (.35 - .05))):
        land.kind[:], b.hunger, b.at, b.heading = -1, hunger, (7, 7), 0
        land._plant((6, 7), land.good, 0, 10_000)
        land.step([1])
        assert b.ate == 1 and b.fat == pytest.approx(fat)


def test_a_child_costs_fat_and_is_born_beside_him():
    land, b = alone()
    b.fat = land.laws.birth
    land.step([1])
    child, = land.born
    assert land.births == b.children == 1 and child.parent is b and child.generation == 1
    assert b.fat == pytest.approx(land.laws.birth - land.laws.gift - land.laws.lost) and child.fat == land.laws.gift and child.hunger == .3
    assert max(abs(child.at[0] - b.at[0]), abs(child.at[1] - b.at[1])) <= 2 and child.at != b.at


def test_old_age():
    land, b = alone()
    b.dies, b.fat = 5, 5.0
    for _ in range(5):
        land.step([0])
    assert not land.bodies and b.why == "age"


def take_and_bury(ground):
    land, b = alone(ground=ground)
    land._plant((6, 7), land.good, 0, 10_000)
    land.step([3])
    assert b.did == "take" and b.pouch == land.good and land.wait[6, 7] > 0 and b.ate == -1
    o = land.step([3])[0]
    assert b.did == "bury" and b.pouch == -1 and (7, 7) in land.buried and o.senses[-1] == 0
    return land, b


def test_what_lies_in_the_ground_can_be_dug_up_where_it_lies_and_smelled_only_from_near():
    land, b = take_and_bury("hides")
    land.kind[:] = -1                                                        # nothing else smells
    land._near = None
    assert b._obs().senses[:-2].any()
    b.at = (7, 9)
    assert not b._obs().senses[:-2].any()
    land.step([3])
    assert b.did == ""                                                       # digging elsewhere finds nothing
    b.at, b.hunger = (7, 7), .8
    land.step([3])
    assert b.did == "dig" and b.ate == 1 and b.dug == 1 and b.late == 0 and b.hunger == pytest.approx(.8 + land.laws.hunger_rate - .35) and not land.buried


def test_counted_apart_is_what_he_digs_up_after_he_was_away():
    land, b = take_and_bury("hides")
    land.t += 100
    land.step([3])
    assert b.did == "dig" and b.dug == b.late == 1


def test_in_the_other_land_it_is_lost_as_food():
    land, b = take_and_bury("rots")
    land.kind[:] = -1
    assert not b._obs().senses[:-2].any()
    b.hunger = .8
    land.step([3])
    assert b.did == "" and b.ate == -1


@pytest.mark.parametrize("ground", GROUNDS)
def test_forgotten_food_may_sprout(ground):
    land, b = take_and_bury(ground)
    land.laws = replace(land.laws, keep=0, crowd=10 ** 6)
    land.buried = {(3, 3): (1, land.t + 2, 0)}
    for _ in range(4):
        land._pass()
    assert not land.buried and land.kind[3, 3] == 1


def test_winter_is_slower():
    fast, slow = (Ground(2, 0, replace(CALM, cold=c, year=1000, winter=1.0)) for c in (1.0, .25))
    for land in (fast, slow):
        land._plant((5, 5), 0, 400, 10_000)
        for _ in range(100):
            land._pass()
    assert fast.wait[5, 5] == pytest.approx(300) and slow.wait[5, 5] == pytest.approx(375)
    for _ in range(1505):
        slow._pass()
    assert slow.wait[5, 5] == 0                                              # slower, but it does get ripe


def test_others_smell_each_a_little_different_and_nobody_smells_himself():
    land = Ground(3, 3, CALM)
    a, b, c = land.bodies
    land.kind[:], land._near = -1, None
    a.at, a.heading, b.at, c.at = (15, 15), 0, (13, 14), (0, 30)             # b ahead of him, a little to the left; c far away
    s = a._obs().senses[:12].reshape(2, 6)
    assert s[0].sum() > s[1].sum() > 0
    far = a._obs().senses[:12].sum()
    b.at = (30, 0)
    assert a._obs().senses[:12].sum() < far / 5
    assert .5 < a.scent @ b.scent < .9999 and a.scent @ a.scent == pytest.approx(1)
    land.bodies = [a]
    assert not a._obs().senses[:12].any()                                    # alone: nothing to smell, not even himself
    land.bodies, land.laws = [a, b, c], replace(land.laws, scent=0.0)
    assert not a._obs().senses[:12].any()


def test_stones_smell_and_never_move():
    land = Ground(3, 1, replace(CALM, stones=4))
    b, = land.bodies
    b.at = tuple(int(x) for x in land.stones[0])
    here = b._obs().senses[:12].copy()
    b.at = (0, 0) if b.at != (0, 0) else (20, 20)
    assert here.sum() > b._obs().senses[:12].sum() > 0
