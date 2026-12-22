"""3D Snake world (`Snake3DWorld`, design section 12 extension): a 3-layer
10x10x3 grid with egocentric horizontal rays, local up/down rays, one hunger
need eased by apples, and 5 anonymous actions (turn left, straight, turn right,
move up one layer, move down one layer).

Zero gifts: no apple coordinates, no pathfinder, no hints about when to change
layers, and no extra reward for changing layers. Supports two board types:
  - "cross_layer": every apple spawns on a different layer than the snake's
    head (on reset, z != 1) so reaching apples requires changing layers.
  - "same_layer": every apple spawns on the snake's current layer (on reset,
    z == 1) with exact matched 3D Manhattan distances on reset.
"""

from __future__ import annotations

from collections import deque
from functools import lru_cache

import numpy as np

from portable.body import Body, Obs

# Horizontal compass headings: 0=N, 1=E, 2=S, 3=W
_DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))
_COMPASS_8 = (
    (-1, 0),
    (-1, 1),
    (0, 1),
    (1, 1),
    (1, 0),
    (1, -1),
    (0, -1),
    (-1, -1),
)


class Snake3DWorld(Body):
    """A gift-free 3-layer 3D Snake body implementing `portable.body.Body`."""

    def __init__(
        self,
        size: int = 10,
        layers: int = 3,
        n_apples: int = 2,
        life: int = 600,
        hunger_rate: float = 1 / 200,
        meal: float = 0.35,
        board_type: str = "cross_layer",
    ):
        if size < 5:
            raise ValueError("Snake3DWorld requires size >= 5")
        if layers != 3:
            raise ValueError("Snake3DWorld requires layers == 3")
        if n_apples < 1:
            raise ValueError("Snake3DWorld requires n_apples >= 1")
        if board_type not in ("cross_layer", "same_layer"):
            raise ValueError(f"board_type must be 'cross_layer' or 'same_layer', got {board_type!r}")

        self.size = size
        self.layers = layers
        self.n_apples = n_apples
        self.life = life
        self.hunger_rate = hunger_rate
        self.meal = meal
        self.board_type = board_type

        # 8 horizontal rays + 1 up ray + 1 down ray = 10 rays x 3 channels
        self.n_senses = 30
        self.n_needs = 1
        # 0=turn left+step, 1=straight+step, 2=turn right+step, 3=up (z+1), 4=down (z-1)
        self.n_actions = 5

        # Exposed for tests and measurement only; never read by Agent.
        self.snake: list[tuple[int, int, int]] = []
        self.heading: int = 0
        self.apples: list[tuple[int, int, int]] = []
        self.last_ray_hits: list[tuple[int, int, int, str, int]] = []
        self.death_reason: str | None = None
        self.apples_eaten: int = 0
        self.layer_changes: int = 0
        self.first_apple_step: int | None = None
        self.first_other_layer_apple_step: int | None = None

        self._start_layer: int = 1
        self._rng: np.random.Generator | None = None
        self._hunger: float = 0.3
        self._step_count: int = 0
        self._done: bool = False

    def reset(self, seed: int) -> Obs:
        self._rng = np.random.default_rng([seed, 887])
        rng = self._rng

        self._start_layer = 1
        self.heading = int(rng.integers(4))
        dr, dc = _DIRS[self.heading]
        center = self.size // 2
        self.snake = [
            (self._start_layer, center, center),
            (self._start_layer, center - dr, center - dc),
            (self._start_layer, center - 2 * dr, center - 2 * dc),
        ]

        # Draw matched 3D Manhattan distances from [3, 7] so cross_layer and
        # same_layer boards start at identical 3D distances from the head.
        self.apples = []
        target_dists = [int(rng.integers(3, 8)) for _ in range(self.n_apples)]
        for d_target in target_dists:
            self._spawn_initial_apple_at_dist(d_target)

        self._hunger = 0.3
        self._step_count = 0
        self._done = False
        self.death_reason = None
        self.apples_eaten = 0
        self.layer_changes = 0
        self.first_apple_step = None
        self.first_other_layer_apple_step = None

        return self._obs()

    @staticmethod
    @lru_cache(maxsize=32)
    def shortest_legal_move_map(
        size: int, layers: int, start_layer: int, heading: int, max_depth: int = 9
    ) -> dict[tuple[int, int, int], int]:
        """Exact shortest legal move count from the 3-segment starting snake
        to every reachable cell `(z, r, c)` up to `max_depth`, accounting for
        heading, non-reversing turns, bounds, and starting-body collision.
        Validation/setup helper only; never exposed to the Agent.
        """
        dr0, dc0 = _DIRS[heading]
        c = size // 2
        start_snake = (
            (start_layer, c, c),
            (start_layer, c - dr0, c - dc0),
            (start_layer, c - 2 * dr0, c - 2 * dc0),
        )
        dist_map: dict[tuple[int, int, int], int] = {start_snake[0]: 0}
        seen = {(start_snake, heading)}
        q = deque([(start_snake, heading, 0)])

        while q:
            snake, h, d = q.popleft()
            if d >= max_depth:
                continue
            hz, hr, hc = snake[0]
            body_no_tail = set(snake[:-1])
            for a in range(5):
                if a in (0, 1, 2):
                    nh = (h - 1) % 4 if a == 0 else ((h + 1) % 4 if a == 2 else h)
                    dr, dc = _DIRS[nh]
                    nz, nr, nc = hz, hr + dr, hc + dc
                elif a == 3:
                    nh = h
                    nz, nr, nc = hz + 1, hr, hc
                else:
                    nh = h
                    nz, nr, nc = hz - 1, hr, hc

                if not (0 <= nz < layers and 0 <= nr < size and 0 <= nc < size):
                    continue
                nxt_head = (nz, nr, nc)
                if nxt_head in body_no_tail:
                    continue
                if nxt_head not in dist_map:
                    dist_map[nxt_head] = d + 1
                nxt_snake = (nxt_head,) + snake[:-1]
                key = (nxt_snake, nh)
                if key not in seen:
                    seen.add(key)
                    q.append((nxt_snake, nh, d + 1))

        return dist_map

    def _spawn_initial_apple_at_dist(self, dist_target: int) -> None:
        assert self._rng is not None
        occupied = set(self.snake) | set(self.apples)
        dist_map = self.shortest_legal_move_map(
            self.size, self.layers, self._start_layer, self.heading
        )
        z_allowed = (0, 2) if self.board_type == "cross_layer" else (self._start_layer,)
        candidates = [
            cell
            for cell, d in dist_map.items()
            if d == dist_target and cell[0] in z_allowed and cell not in occupied
        ]
        if not candidates:
            self._spawn_apple(ref_z=self._start_layer)
            return
        idx = int(self._rng.integers(len(candidates)))
        self.apples.append(candidates[idx])

    def _spawn_apple(self, ref_z: int) -> bool:
        assert self._rng is not None
        occupied = set(self.snake) | set(self.apples)
        if self.board_type == "cross_layer":
            z_allowed = [z for z in range(self.layers) if z != ref_z]
        else:
            z_allowed = [ref_z]
        empty = [
            (z, r, c)
            for z in z_allowed
            for r in range(self.size)
            for c in range(self.size)
            if (z, r, c) not in occupied
        ]
        if not empty:
            empty = [
                (z, r, c)
                for z in range(self.layers)
                for r in range(self.size)
                for c in range(self.size)
                if (z, r, c) not in occupied
            ]
        if not empty:
            return False
        idx = int(self._rng.integers(len(empty)))
        self.apples.append(empty[idx])
        return True

    def _sense_rays(self) -> np.ndarray:
        senses = np.zeros(self.n_senses, dtype=np.float64)
        hz, hr, hc = self.snake[0]
        body_set = set(self.snake[1:])
        apple_set = set(self.apples)
        hits: list[tuple[int, int, int, str, int]] = []

        # 8 egocentric horizontal rays on current layer hz + up (dz=+1) + down (dz=-1)
        ray_dirs = [
            (0, *_COMPASS_8[(self.heading * 2 + k) % 8]) for k in range(8)
        ] + [(1, 0, 0), (-1, 0, 0)]

        for k, (dz, dr, dc) in enumerate(ray_dirs):
            dist = 0
            z, r, c = hz, hr, hc
            while True:
                dist += 1
                z += dz
                r += dr
                c += dc
                if not (0 <= z < self.layers and 0 <= r < self.size and 0 <= c < self.size):
                    hit_kind = "wall"
                    senses[k * 3 + 0] = 1.0 / dist
                    break
                if (z, r, c) in body_set:
                    hit_kind = "body"
                    senses[k * 3 + 1] = 1.0 / dist
                    break
                if (z, r, c) in apple_set:
                    hit_kind = "apple"
                    senses[k * 3 + 2] = 1.0 / dist
                    break
            hits.append((z, r, c, hit_kind, dist))

        self.last_ray_hits = hits
        return senses

    def _obs(self) -> Obs:
        senses = self._sense_rays()
        hunger = float(np.clip(self._hunger, 0.0, 1.0))
        return Obs(
            senses=senses,
            needs=np.array([hunger], dtype=np.float64),
            done=self._done,
        )

    def step(self, a: int) -> Obs:
        if self._done:
            raise RuntimeError("step() called after the life ended; call reset()")
        if not (0 <= a < self.n_actions):
            raise ValueError(f"action {a} out of range [0, {self.n_actions})")

        hz, hr, hc = self.snake[0]
        if a in (0, 1, 2):
            if a == 0:
                self.heading = (self.heading - 1) % 4
            elif a == 2:
                self.heading = (self.heading + 1) % 4
            dr, dc = _DIRS[self.heading]
            new_head = (hz, hr + dr, hc + dc)
        elif a == 3:
            new_head = (hz + 1, hr, hc)
        else:
            new_head = (hz - 1, hr, hc)

        self._step_count += 1
        self._hunger += self.hunger_rate

        if not (
            0 <= new_head[0] < self.layers
            and 0 <= new_head[1] < self.size
            and 0 <= new_head[2] < self.size
        ):
            self._hunger = 1.0
            self._done = True
            self.death_reason = "wall"
            return self._obs()

        eating = new_head in self.apples
        body_to_check = self.snake if eating else self.snake[:-1]
        if new_head in body_to_check:
            self._hunger = 1.0
            self._done = True
            self.death_reason = "self"
            return self._obs()

        if new_head[0] != hz:
            self.layer_changes += 1

        self.snake.insert(0, new_head)
        if eating:
            self.apples_eaten += 1
            if self.first_apple_step is None:
                self.first_apple_step = self._step_count
            if new_head[0] != self._start_layer and self.first_other_layer_apple_step is None:
                self.first_other_layer_apple_step = self._step_count
            self._hunger = max(0.0, self._hunger - self.meal)
            self.apples.remove(new_head)
            if not self._spawn_apple(ref_z=new_head[0]) and len(self.snake) == self.layers * self.size * self.size:
                self._done = True
                self.death_reason = "full"
                return self._obs()
        else:
            self.snake.pop()

        if self._hunger >= 1.0 - 1e-9:
            self._hunger = 1.0
            self._done = True
            self.death_reason = "starved"
        elif self._step_count >= self.life:
            self._done = True
            self.death_reason = "survived"

        return self._obs()
