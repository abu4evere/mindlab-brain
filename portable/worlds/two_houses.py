"""Two houses (design/portable_brain/study_two_houses_frozen.md): one room, two kinds of food, X and Y. A house is two things: how its walls look (0 or 1)
and which food is good there (0 = X, 1 = Y). The other food is bad. One body in both houses: only `look` and `good` change, and nobody tells the brain.

Senses: 8 rays (ahead first, then clockwise), four numbers each: wall of look 0, wall of look 1, X, Y; 1 / distance to the first thing the ray meets.
Need: hunger. Moves: 0 turn left and step, 1 step, 2 turn right and step; a wall only stops him.
`twin`: the same room with the two foods exchanged. The brain never reads anything here but the `Body` contract."""
from __future__ import annotations

import numpy as np

from portable.body import Body, Obs

STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))
RAYS = ((-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1))


class TwoHouses(Body):
    n_senses, n_needs, n_actions = 32, 1, 3

    def __init__(self, look: int = 0, good: int = 0, size: int = 7, each: int = 2, life: int = 600, hunger_rate: float = 1 / 200, meal: float = 0.35, bad: float = 0.2):
        self.look, self.good, self.twin = look, good, False
        self.size, self.each, self.life, self.hunger_rate, self.meal, self.bad = size, each, life, hunger_rate, meal, bad
        self.ended = True

    def reset(self, seed: int) -> Obs:
        self._dice = np.random.default_rng(seed)
        self.at, self.heading = (self.size // 2, self.size // 2), int(self._dice.integers(4))
        self.food: dict[tuple[int, int], int] = {}
        self.hunger, self.t, self.ate, self.ended = 0.3, 0, -1, False
        for kind in (0, 1):
            for _ in range(self.each):
                self._lay(1 - kind if self.twin else kind)
        return self._obs()

    def _lay(self, kind: int) -> None:
        n = range(self.size)
        free = [(r, c) for r in n for c in n if (r, c) not in self.food and (r, c) != self.at]
        self.food[free[int(self._dice.integers(len(free)))]] = kind

    def step(self, a: int) -> Obs:
        """`ate` afterwards: -1 nothing, 0 X, 1 Y."""
        if self.ended:
            raise RuntimeError("this life is over: reset first")
        if a not in (0, 1, 2):
            raise ValueError(f"no such move: {a}")
        self.heading = (self.heading + a - 1) % 4
        r, c = self.at[0] + STEPS[self.heading][0], self.at[1] + STEPS[self.heading][1]
        self.t, self.hunger, self.ate = self.t + 1, self.hunger + self.hunger_rate, -1
        if 0 <= r < self.size and 0 <= c < self.size:
            self.at = (r, c)
            if self.at in self.food:
                self.ate = self.food.pop(self.at)
                self.hunger = max(0.0, self.hunger - self.meal) if self.ate == self.good else self.hunger + self.bad
                self._lay(self.ate)
        self.hunger = min(1.0, self.hunger)
        self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
        return self._obs()

    def _obs(self) -> Obs:
        s = np.zeros((8, 4))
        for k in range(8):
            dr, dc = RAYS[(2 * self.heading + k) % 8]
            (r, c), d = self.at, 0
            while True:
                r, c, d = r + dr, c + dc, d + 1
                if not (0 <= r < self.size and 0 <= c < self.size):
                    s[k, self.look] = 1 / d
                    break
                if (r, c) in self.food:
                    s[k, 2 + self.food[(r, c)]] = 1 / d
                    break
        return Obs(s.ravel(), np.array([self.hunger]), self.ended)
