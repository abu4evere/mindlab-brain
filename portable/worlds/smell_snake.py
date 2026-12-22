"""SmellSnake: Snake without eyes (study_smell_snake_frozen.md).

The rules of `SnakeWorld` exactly; only the senses differ (13 unlabelled numbers, nothing seen):
  0      smell: sum over sources of 1 / (1 + d), d the straight-line distance from the head's cell to the source's
  1      heat: 1 / d_wall, d_wall = min(r + 1, c + 1, size - r, size - c) (1 next to the edge)
  2..11  joint sense: the bend at body segments 1..10 (+1 right, -1 left, 0 straight or beyond the body)
  12     length: body length / 100
Modes: "smell" (sources = the real apples), "sham" (sources = two ghost apples: placed like apples from their own
random stream, still until the head enters their cell, then placed again; no food, no growth), "nosmell" (smell 0),
"nojoint" (smell from apples; the 10 bends always 0, length kept). `ghosts`, `last_smell`, `last_heat` and
`source_moved` are exposed for logging and tests only; the brain reads only `Body`'s contract.
"""

from __future__ import annotations

import math

import numpy as np

from portable.body import Obs
from portable.worlds.snake import SnakeWorld

MODES = ("smell", "sham", "nosmell", "nojoint")


class SmellSnakeWorld(SnakeWorld):
    def __init__(self, mode: str = "smell", **kw):
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}, got {mode}")
        super().__init__(**kw)
        self.mode = mode
        self.n_senses = 13
        self.ghosts: list[tuple[int, int]] = []
        self._ghost_rng: np.random.Generator | None = None
        self.last_smell = 0.0
        self.last_heat = 0.0
        self.source_moved = False

    def reset(self, seed: int) -> Obs:
        self._ghost_rng = np.random.default_rng([seed, 542])
        self.ghosts = []
        obs = super().reset(seed)           # places the snake and the real apples, then calls _obs
        if self.mode == "sham":
            for _ in range(self.n_apples):
                self._spawn_ghost()
        self.source_moved = False
        return self._obs()

    def _spawn_ghost(self) -> None:
        occupied = set(self.snake) | set(self.apples) | set(self.ghosts)
        empty = [(r, c) for r in range(self.size) for c in range(self.size) if (r, c) not in occupied]
        if empty:
            self.ghosts.append(empty[int(self._ghost_rng.integers(len(empty)))])

    def step(self, a: int) -> Obs:
        n_eaten = self.apples_eaten
        super().step(a)                     # SnakeWorld's rules exactly
        ghost_moved = False
        if self.mode == "sham" and not self._done and self.snake[0] in self.ghosts:
            self.ghosts.remove(self.snake[0])
            self._spawn_ghost()
            ghost_moved = True
        # did the smell's sources change on this step? (for the worm-turn analysis only)
        if self.mode == "sham":
            self.source_moved = ghost_moved
        elif self.mode == "nosmell":
            self.source_moved = False
        else:
            self.source_moved = self.apples_eaten != n_eaten
        return self._obs()

    def _bends(self) -> np.ndarray:
        out = np.zeros(10)
        s = self.snake
        for k in range(1, 11):
            if k + 1 >= len(s):
                break
            u = (s[k][0] - s[k + 1][0], s[k][1] - s[k + 1][1])      # into segment k
            v = (s[k - 1][0] - s[k][0], s[k - 1][1] - s[k][1])      # out of segment k, toward the head
            cross = u[0] * v[1] - u[1] * v[0]
            out[k - 1] = -float(np.sign(cross))                     # right turn +1, left turn -1
        return out

    def _obs(self) -> Obs:
        senses = np.zeros(self.n_senses, dtype=np.float64)
        hr, hc = self.snake[0] if self.snake else (0, 0)
        sources = self.ghosts if self.mode == "sham" else ([] if self.mode == "nosmell" else self.apples)
        smell = sum(1.0 / (1.0 + math.hypot(hr - r, hc - c)) for r, c in sources)
        d_wall = min(hr + 1, hc + 1, self.size - hr, self.size - hc)
        heat = 1.0 / max(1, d_wall)
        senses[0], senses[1] = smell, heat
        if self.mode != "nojoint":
            senses[2:12] = self._bends()
        senses[12] = len(self.snake) / 100.0
        self.last_smell, self.last_heat = smell, heat
        self.last_ray_hits = []
        hunger = float(np.clip(self._hunger, 0.0, 1.0))
        return Obs(senses=senses, needs=np.array([hunger], dtype=np.float64), done=self._done)
