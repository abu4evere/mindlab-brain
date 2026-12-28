"""How a Bob is built and what a child gets of it."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "studies" / "growing"))
from build import FIRST_PARENT, LEAST, MOST, Build, born, child, wires  # noqa: E402

from portable.worlds.growing import Ground  # noqa: E402


def life(make, steps=250):
    land = Ground(3, 1)
    b, = land.bodies
    b.dies, b.fat = 10 ** 9, 5.0
    ag, o, moves = make(), b._obs(), []
    ag.attach(b)
    for _ in range(steps):
        a = ag.act(o)
        x = land.step([a])[0]
        ag.learn(o, a, x)
        o = x
        moves.append(a)
    return moves


def test_the_first_parent_is_told_small_move_by_move():
    import repair
    assert life(lambda: born(FIRST_PARENT, 4120)) == life(lambda: repair.N.born("told small", 4120))


def test_every_number_changes_him():
    plain = life(lambda: born(FIRST_PARENT, 4120))
    for b in (Build(cells=36), Build(memory=100), Build(speed=3.0), Build(curious=0.0), Build(curious=4.0)):
        assert life(lambda: born(b, 4120)) != plain, b


def test_wires():
    assert wires(24) == 6_777 and wires(12) < 6_777 < wires(48)


def test_a_child_is_a_little_different_as_often_up_as_down():
    dice = np.random.default_rng(0)
    K = [child(FIRST_PARENT, dice) for _ in range(4_000)]
    for q in ("cells", "memory", "speed", "curious"):
        x = np.log([getattr(k, q) / getattr(FIRST_PARENT, q) for k in K])
        assert abs(x.mean()) < .01 and .09 < x.std() < .12, q
    b = MOST
    for _ in range(200):
        b = child(b, dice, 1.0)
        assert all(lo <= x <= hi for lo, x, hi in zip(vars(LEAST).values(), vars(b).values(), vars(MOST).values()))


def test_the_price_of_a_brain():
    import slope
    from portable.worlds import growing
    assert slope.size(FIRST_PARENT) == 1 and slope.size(Build(memory=10_000)) == 1.5
    was, growing.Mortal = growing.Mortal, slope.Priced
    try:
        b, = Ground(3, 1).bodies
        plain = b.cost()
        b.burns = 1.2
        assert plain == b.land.laws.hunger_rate and abs(b.cost() - 1.2 * plain) < 1e-12
    finally:
        growing.Mortal = was


def test_the_count_finds_a_slope_that_is_there_and_no_other():
    import slope
    d, land = np.random.default_rng(1), np.repeat(np.arange(24), 480)
    X = d.normal(0, .5, (len(land), 5))
    f = slope.slopes(X, 2_000 + 300 * X[:, 2] + d.normal(0, 2_000, len(land)) + 200 * land, land)
    assert abs(f[2] - 300) < 120 and np.abs(np.delete(f, 2)).max() < 120
