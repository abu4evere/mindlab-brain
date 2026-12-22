"""SmellSnake (study_smell_snake_frozen.md): no eyes; smell, heat, joint sense, length."""
from __future__ import annotations

import math

import numpy as np

from portable.worlds.smell_snake import SmellSnakeWorld
from portable.worlds.snake import SnakeWorld


def test_same_rules_as_snake():
    for mode in ("smell", "sham", "nosmell", "nojoint"):
        a, b = SmellSnakeWorld(mode=mode, size=10, n_apples=2, life=600), SnakeWorld(size=10, n_apples=2, life=600)
        a.reset(7); b.reset(7)
        rng = np.random.default_rng(1)
        for _ in range(300):
            act = int(rng.integers(3))
            oa, ob = a.step(act), b.step(act)
            assert a.snake == b.snake and a.apples == b.apples and a.death_reason == b.death_reason
            assert np.array_equal(oa.needs, ob.needs) and oa.done == ob.done
            if oa.done:
                break


def test_senses():
    w = SmellSnakeWorld(mode="smell")
    obs = w.reset(3)
    assert obs.senses.shape == (13,)
    hr, hc = w.snake[0]
    exp = sum(1 / (1 + math.hypot(hr - r, hc - c)) for r, c in w.apples)
    assert abs(obs.senses[0] - exp) < 1e-12
    assert obs.senses[1] == 1 / min(hr + 1, hc + 1, 10 - hr, 10 - hc)
    assert np.all(obs.senses[2:12] == 0)                     # a straight body at birth
    assert obs.senses[12] == len(w.snake) / 100


def test_bends_left_and_right():
    w = SmellSnakeWorld(mode="smell")
    w.reset(0)
    w.snake = [(5, 6), (5, 5), (6, 5), (7, 5)]               # came north up column 5, then turned right (east)
    assert w._obs().senses[2] == 1.0
    w.snake = [(5, 4), (5, 5), (6, 5), (7, 5)]               # came north, then turned left (west)
    assert w._obs().senses[2] == -1.0
    nj = SmellSnakeWorld(mode="nojoint"); nj.reset(0); nj.snake = [(5, 6), (5, 5), (6, 5), (7, 5)]
    o = nj._obs()
    assert np.all(o.senses[2:12] == 0) and o.senses[12] == 0.04


def test_sham_ghosts_and_nosmell():
    w = SmellSnakeWorld(mode="sham")
    obs = w.reset(5)
    assert len(w.ghosts) == 2 and not (set(w.ghosts) & (set(w.apples) | set(w.snake)))
    hr, hc = w.snake[0]
    assert abs(obs.senses[0] - sum(1 / (1 + math.hypot(hr - r, hc - c)) for r, c in w.ghosts)) < 1e-12
    g = w.ghosts[0]
    w.ghosts[0] = (w.snake[0][0] + (-1, 0, 1, 0)[w.heading], w.snake[0][1] + (0, 1, 0, -1)[w.heading])
    before = w.apples_eaten
    w.step(1)
    assert w.source_moved and w.apples_eaten == before and len(w.ghosts) == 2
    n = SmellSnakeWorld(mode="nosmell")
    assert n.reset(5).senses[0] == 0.0
