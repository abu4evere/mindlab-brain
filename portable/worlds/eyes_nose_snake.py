"""Snake with two senses: eyes and a nose (the creator's next study; design/portable_brain/eyes_nose_draft_v1.md).

The rules of `SnakeWorld` exactly; only what the body feels differs. Nothing is labelled, nothing says what an apple is or where it is.
  eyes   the 8 rays of `SnakeWorld` (24 numbers). `sight` = how many cells a ray reaches: None as today (to the wall), 2 in thick fog, 0 blind (all rays 0).
         A ray that meets nothing within its reach reports nothing: three zeros.
  nose   smell at a point = the sum over sources of 1 / (1 + d), d the straight-line distance, through walls and bodies alike (as in smell_snake.py).
         "one"   one number, at the head, like the worm
         "two"   two numbers, at the left and the right front corner of the head, one cell apart, like a snake's forked tongue
         "none"  no nose, no extra number
  ghost  the smell comes from invisible ghost apples instead: placed like apples from their own random stream, still until the head enters their
         cell, then placed again; no food and no growth. The same kind of signal, with no relation to food."""
from __future__ import annotations

import math

import numpy as np

from portable.body import Obs
from portable.worlds.snake import _DIRS, SnakeWorld

NOSES = {"none": 0, "one": 1, "two": 2}


class EyesNoseSnake(SnakeWorld):
    def __init__(self, sight: int | None = None, nose: str = "two", ghost: bool = False, **kw):
        if nose not in NOSES or (sight is not None and sight < 0) or (ghost and nose == "none"):
            raise ValueError(f"no such body: sight {sight}, nose {nose}, ghost {ghost}")
        super().__init__(**kw)
        self.sight, self.nose, self.ghost = sight, nose, ghost
        self.n_senses = 24 + NOSES[nose]
        self.ghosts: list[tuple[int, int]] = []
        self._ghost_rng: np.random.Generator | None = None

    def reset(self, seed: int) -> Obs:
        self._ghost_rng, self.ghosts = np.random.default_rng([seed, 542]), []
        super().reset(seed)
        while self.ghost and len(self.ghosts) < self.n_apples:
            self._spawn_ghost()
        return self._obs()

    def _spawn_ghost(self) -> None:
        taken = set(self.snake) | set(self.apples) | set(self.ghosts)
        empty = [(r, c) for r in range(self.size) for c in range(self.size) if (r, c) not in taken]
        if empty:
            self.ghosts.append(empty[int(self._ghost_rng.integers(len(empty)))])

    def step(self, a: int) -> Obs:
        obs = super().step(a)
        if self.ghost and not self._done and self.snake[0] in self.ghosts:
            self.ghosts.remove(self.snake[0])
            self._spawn_ghost()
            obs = self._obs()
        return obs

    def smell(self) -> list[float]:
        if self.nose == "none":
            return []
        r, c = self.snake[0]
        fr, fc = _DIRS[self.heading]
        # left of (fr, fc) is (-fc, fr); each tip is half a cell ahead and half a cell to its side
        points = [(r, c)] if self.nose == "one" else [(r + (fr - side * fc) / 2, c + (fc + side * fr) / 2) for side in (1, -1)]  # left, right
        return [sum(1.0 / (1.0 + math.hypot(y - i, x - j)) for i, j in (self.ghosts if self.ghost else self.apples)) for y, x in points]

    def _obs(self) -> Obs:
        rays = self._sense_rays()
        if self.sight is not None:
            for k, (_, _, _, dist) in enumerate(self.last_ray_hits):
                if dist > self.sight:
                    rays[3 * k:3 * k + 3] = 0.0
        senses = np.concatenate([rays[:24], self.smell()])
        return Obs(senses=senses, needs=np.array([float(np.clip(self._hunger, 0.0, 1.0))]), done=self._done)
