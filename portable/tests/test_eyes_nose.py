"""The body with eyes and a nose (portable/worlds/eyes_nose_snake.py)."""
import math

import numpy as np
import pytest

from portable.body import check_obs
from portable.worlds.eyes_nose_snake import EyesNoseSnake
from portable.worlds.snake import _DIRS, SnakeWorld


def play(world, seed, n=300):
    """The same random moves for every body: what it felt, and the apples it had."""
    g, obs, k, out = np.random.default_rng(seed), check_obs(world.reset(seed), world), 0, []
    for _ in range(n):
        out.append((obs.senses.copy(), obs.needs.copy(), obs.done, tuple(world.snake), tuple(world.apples), world.last_ray_hits, world.apples_eaten))
        if obs.done:
            k += 1
            obs = check_obs(world.reset(seed + 1000 * k), world)
        else:
            obs = check_obs(world.step(int(g.integers(3))), world)
    return out


@pytest.mark.parametrize("seed", range(6))
def test_no_nose_and_full_sight_is_the_old_snake(seed):
    for a, b in zip(play(SnakeWorld(), seed), play(EyesNoseSnake(nose="none"), seed)):
        assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]) and a[2:5] == b[2:5]


@pytest.mark.parametrize("nose, ghost, sight", [("one", False, 2), ("two", True, 2), ("two", False, 0), ("one", True, None)])
def test_only_the_senses_differ(nose, ghost, sight):
    for a, b in zip(play(SnakeWorld(), 3), play(EyesNoseSnake(sight, nose, ghost), 3)):
        assert a[2:5] == b[2:5] and a[6] == b[6] and np.array_equal(a[1], b[1])
        for k, (_, _, _, dist) in enumerate(b[5]):
            ray = b[0][3 * k:3 * k + 3]
            assert np.array_equal(ray, a[0][3 * k:3 * k + 3]) if sight is None or dist <= sight else not ray.any()


def test_the_nose_knows_how_near_and_the_tongue_which_side():
    for heading, (fr, fc) in enumerate(_DIRS):
        w = EyesNoseSnake(nose="two")
        w.reset(0)
        w.heading, w.snake = heading, [(5, 5), (5 - fr, 5 - fc), (5 - 2 * fr, 5 - 2 * fc)]
        for side, where in (("left", (-fc, fr)), ("right", (fc, -fr)), ("ahead", (fr, fc))):
            w.apples = [(5 + 3 * where[0], 5 + 3 * where[1])]
            left, right = w.smell()
            assert (left > right + 0.01) if side == "left" else (right > left + 0.01) if side == "right" else math.isclose(left, right)
        w.apples = [(5 + 3 * fr, 5 + 3 * fc)]
        far = w.smell()
        w.apples = [(5 + fr, 5 + fc)]
        assert min(w.smell()) > max(far)
    w = EyesNoseSnake(nose="one")
    w.reset(0)
    w.snake, w.apples = [(5, 5), (5, 4), (5, 3)], [(5, 8), (9, 5)]
    assert math.isclose(w.smell()[0], 1 / 4 + 1 / 5)


def test_a_ghost_feeds_nobody_and_moves_when_found():
    w = EyesNoseSnake(nose="one", ghost=True)
    w.reset(1)
    fr, fc = _DIRS[w.heading]
    r, c = w.snake[0]
    w.apples, w.ghosts = [(0, 0), (0, 9)], [(r + fr, c + fc), (9, 9)]
    n, hunger = len(w.snake), w._hunger
    w.step(1)
    assert len(w.snake) == n and w.apples_eaten == 0 and w._hunger > hunger and (r + fr, c + fc) not in w.ghosts and len(w.ghosts) == 2


def test_bodies_that_make_no_sense_are_refused():
    for bad in (dict(nose="three"), dict(sight=-1), dict(nose="none", ghost=True)):
        with pytest.raises(ValueError):
            EyesNoseSnake(**bad)
