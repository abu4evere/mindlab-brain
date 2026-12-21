"""The Snake world (design section 12): egocentric ray-cast senses, one hunger
need eased by apples, and three anonymous steering actions (turn left, go
straight, turn right).

Zero gifts: rays report only what they hit first (wall, own body, apple) and
proximity (`1 / dist`), with full occlusion (no x-ray vision) and no
direction-to-apple or coordinate hints. `snake`, `apples`, `heading`,
`last_ray_hits`, `death_reason`, and `apples_eaten` are exposed for tests and
visualisation only; the brain never reads anything beyond `Body`.
"""

from __future__ import annotations

import numpy as np

from portable.body import Body, Obs

# Compass headings: 0=N, 1=E, 2=S, 3=W
_DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))
# 8 compass rays clockwise starting from North
_COMPASS_8 = (
    (-1, 0),   # N
    (-1, 1),   # NE
    (0, 1),    # E
    (1, 1),    # SE
    (1, 0),    # S
    (1, -1),   # SW
    (0, -1),   # W
    (-1, -1),  # NW
)


class SnakeWorld(Body):
    """A gift-free grid Snake body implementing `portable.body.Body`."""

    def __init__(
        self,
        size: int = 10,
        n_apples: int = 2,
        life: int = 1500,
        hunger_rate: float = 1 / 200,
        meal: float = 0.35,
    ):
        if size < 5:
            raise ValueError("SnakeWorld requires size >= 5")
        if n_apples < 1:
            raise ValueError("SnakeWorld requires n_apples >= 1")

        self.size = size
        self.n_apples = n_apples
        self.life = life
        self.hunger_rate = hunger_rate
        self.meal = meal

        self.n_senses = 24
        self.n_needs = 1
        self.n_actions = 3

        # Exposed for tests & viewer only; never read by Agent.
        self.snake: list[tuple[int, int]] = []
        self.heading: int = 0
        self.apples: list[tuple[int, int]] = []
        self.last_ray_hits: list[tuple[int, int, str, int]] = []
        self.death_reason: str | None = None
        self.apples_eaten: int = 0

        self._rng: np.random.Generator | None = None
        self._hunger: float = 0.3
        self._step_count: int = 0
        self._done: bool = False

    def reset(self, seed: int) -> Obs:
        self._rng = np.random.default_rng([seed, 541])
        rng = self._rng

        self.heading = int(rng.integers(4))
        dr, dc = _DIRS[self.heading]
        center = self.size // 2
        self.snake = [
            (center, center),
            (center - dr, center - dc),
            (center - 2 * dr, center - 2 * dc),
        ]
        self.apples = []
        for _ in range(self.n_apples):
            self._spawn_apple()

        self._hunger = 0.3
        self._step_count = 0
        self._done = False
        self.death_reason = None
        self.apples_eaten = 0

        return self._obs()

    def _spawn_apple(self) -> bool:
        assert self._rng is not None
        occupied = set(self.snake) | set(self.apples)
        empty = [
            (r, c)
            for r in range(self.size)
            for c in range(self.size)
            if (r, c) not in occupied
        ]
        if not empty:
            return False
        idx = int(self._rng.integers(len(empty)))
        self.apples.append(empty[idx])
        return True

    def _sense_rays(self) -> np.ndarray:
        senses = np.zeros(self.n_senses, dtype=np.float64)
        hr, hc = self.snake[0]
        body_set = set(self.snake[1:])
        apple_set = set(self.apples)
        hits: list[tuple[int, int, str, int]] = []

        for k in range(8):
            dr, dc = _COMPASS_8[(self.heading * 2 + k) % 8]
            dist = 0
            r, c = hr, hc
            hit_kind = "wall"
            while True:
                dist += 1
                r += dr
                c += dc
                if not (0 <= r < self.size and 0 <= c < self.size):
                    hit_kind = "wall"
                    senses[k * 3 + 0] = 1.0 / dist
                    break
                if (r, c) in body_set:
                    hit_kind = "body"
                    senses[k * 3 + 1] = 1.0 / dist
                    break
                if (r, c) in apple_set:
                    hit_kind = "apple"
                    senses[k * 3 + 2] = 1.0 / dist
                    break
            hits.append((r, c, hit_kind, dist))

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

        # 0: turn left, 1: straight, 2: turn right
        if a == 0:
            self.heading = (self.heading - 1) % 4
        elif a == 2:
            self.heading = (self.heading + 1) % 4

        dr, dc = _DIRS[self.heading]
        hr, hc = self.snake[0]
        new_head = (hr + dr, hc + dc)

        self._step_count += 1
        self._hunger += self.hunger_rate

        if not (0 <= new_head[0] < self.size and 0 <= new_head[1] < self.size):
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

        self.snake.insert(0, new_head)
        if eating:
            self.apples_eaten += 1
            self._hunger = max(0.0, self._hunger - self.meal)
            self.apples.remove(new_head)
            if not self._spawn_apple() and len(self.snake) == self.size * self.size:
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
