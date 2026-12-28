"""The seeds land (design/portable_brain/seeds_world_v1.md; the creator's yes, 27 Dec 2026): what a body eats leaves a seed, and the seed falls where the body goes.

One land for good, with plants and any number of bodies. A plant is good or bad to eat (its kind) and bears one fruit at a time; only ripe fruits smell. Laws, the same for both kinds:
  eaten      the fruit is gone, the next one ripens; its seed stays in the belly for a while and then falls
  sprout     a seed that falls where nothing grows becomes a plant, more seldom the more plants stand around it (shade)
  shade      the more plants around, the slower a fruit ripens
  wind       a fruit nobody eats falls some day, and the wind takes its seed anywhere
  age        plants die
`rule`: "here" the seed falls where the body is then; "dice" the wind takes it, like the others, at the same moment; "none" it is lost. All else is equal.

A body (`Dweller`) feels what the worm felt (studies/worm_exam/dial.py): six kinds of receptors at each side of his nose, every smell a mixture over them by dice, and whether something stopped his last
step. Need: hunger. Moves: 0 turn left and step, 1 step, 2 turn right and step. A wall or another body only stops him. When he starves the land stays as it is, only the body is new.
Nobody tells him that he drops seeds, that plants grow, or that a life ended. The brain never reads anything here but the `Body` contract."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from portable.body import Body, Obs

STEPS = ((-1, 0), (0, 1), (1, 0), (0, -1))
KINDS, RULES = 6, ("here", "dice", "none")


@dataclass(frozen=True)
class Laws:
    size: int = 31
    start: float = 0.2              # part of the land with plants at the beginning, half of them good
    ripen: int = 400                # steps until the next fruit, without shade
    shade: float = 0.25             # every plant around makes that so much longer
    crowd: int = 3                  # with so many plants around no seed sprouts any more
    grow: int = 300                 # steps from seed to first fruit, without shade
    wind: float = 1 / 1500          # chance of a ripe fruit to fall, each step
    age: int = 3000                 # how long a plant lives, half to one and a half times that
    belly: tuple = (5, 26)          # steps a seed stays in the belly
    fall: float = 2.0               # how smells fade: 1 / distance to this power
    hunger_rate: float = 1 / 200    # the next three as in the two houses
    meal: float = 0.35
    bad: float = 0.2
    rest: float | None = None       # a fourth move, to stay where he is, and what it costs in hunger; None: he cannot, every move is a step (looks until 68)


class Land:
    pace = 1.0                                                              # how fast fruits ripen now; a land with a year changes it (growing.py)

    def __init__(self, seed: int, rule: str = "here", bodies: int = 1, laws: Laws = Laws()):
        if rule not in RULES:
            raise ValueError(f"no such rule: {rule}")
        self.laws, self.rule, self.t, n = laws, rule, 0, laws.size
        self._dice, p = np.random.default_rng([seed, 1]), np.random.default_rng([seed, 41]).random((2, KINDS))
        self.pattern = p / np.sqrt((p ** 2).sum(1, keepdims=True))
        self.good = seed % 2                                                # which of the two smells is good to eat
        self.kind = np.full((n, n), -1)                                     # what grows there: -1 nothing
        self.wait = np.zeros((n, n))                                        # work left until the next fruit; 0 = ripe
        self.left = np.zeros((n, n), int)                                   # steps left to live
        self.by = np.full((n, n), -1)                                       # whose belly the plant came from, -1 the wind; only for counting, nobody feels it
        self.fallen, self.sprouted = 0, 0                                   # seeds from bellies
        self._near = None
        cells = self._dice.permutation(n * n)[: round(laws.start * n * n)]
        for i, c in enumerate(cells):
            self._plant((c // n, c % n), i % 2, self._dice.integers(laws.ripen), self._dice.integers(1, laws.age))
        self._dice2 = np.random.default_rng([seed, 2])                      # where the wind takes seeds from bellies: dice of its own, so that wild seeds are the same under every rule
        self.bodies = [Dweller(self, k) for k in range(bodies)]

    def _plant(self, at, kind, wait, left=None, by=-1):
        self.kind[at], self.wait[at], self.by[at], self._near = kind, wait, by, None
        self.left[at] = left if left is not None else self._dice.integers(self.laws.age // 2, 3 * self.laws.age // 2)

    def around(self):
        """How many plants stand around each cell."""
        if self._near is None:                                              # plants came or went
            a = np.pad((self.kind >= 0).astype(int), 1)
            r = a[:-2] + a[1:-1] + a[2:]
            self._near = r[:, :-2] + r[:, 1:-1] + r[:, 2:] - a[1:-1, 1:-1]
        return self._near

    def seed_falls(self, at, kind, by=-1):
        """True if it sprouts."""
        if self.kind[at] >= 0:
            return False
        r, c = at
        near = (self.kind[max(0, r - 1):r + 2, max(0, c - 1):c + 2] >= 0).sum()
        if self._dice.random() >= 1 - near / self.laws.crowd:
            return False
        self._plant(at, kind, self.laws.grow, by=by)
        return True

    def anywhere(self, dice):
        return tuple(int(x) for x in dice.integers(self.laws.size, size=2))

    def step(self, moves):
        """All bodies move, one after the other (who is first goes round); then one step passes for the land. Bodies whose life is over must be reset before."""
        if len(moves) != len(self.bodies):
            raise ValueError("one move for each body")
        k = self.t % len(moves)
        for i in [*range(k, len(moves)), *range(k)]:
            self.bodies[i]._move(moves[i])
        self._pass()
        return [b._obs() for b in self.bodies]

    def _pass(self):
        L, on = self.laws, self.kind >= 0
        self.t += 1
        self.left[on] -= 1
        old = on & (self.left <= 0)
        if old.any():
            self.kind[old], self._near = -1, None
            on = self.kind >= 0
        ripe = on & (self.wait <= 0)
        self.wait = np.where(on & ~ripe, np.maximum(0, self.wait - self.pace / (1 + L.shade * self.around())), self.wait)
        luck = self._dice.random(self.kind.shape)
        for r, c in np.argwhere(ripe & (luck < L.wind)):                    # the wind
            self.wait[r, c] = L.ripen
            self.seed_falls(self.anywhere(self._dice), int(self.kind[r, c]))

    def ripe(self):
        return np.argwhere((self.kind >= 0) & (self.wait <= 0))


class Dweller(Body):
    n_senses, n_needs, n_actions = 2 * KINDS + 1, 1, 3

    def __init__(self, land: Land, k: int):
        self.land, self.k, self.at, self.ended = land, k, None, True
        self.n_actions = 3 if land.laws.rest is None else 4

    def reset(self, seed: int) -> Obs:
        dice = self._dice = np.random.default_rng([seed, self.k, 3])
        taken = {b.at for b in self.land.bodies if b is not self and b.at}
        while (at := self.land.anywhere(dice)) in taken:
            pass
        self.at, self.heading, self.hunger = at, int(dice.integers(4)), 0.3
        self.belly, self.stopped, self.ate, self.sower, self.t, self.ended = [], 0.0, -1, -1, 0, False
        return self._obs()

    def step(self, a: int) -> Obs:
        """For a body that is alone in its land."""
        if len(self.land.bodies) != 1:
            raise RuntimeError("several bodies: use Land.step")
        return self.land.step([a])[0]

    def _move(self, a: int) -> None:
        """`ate` afterwards: -1 nothing, 1 good, 0 bad; `sower`: from whose belly the eaten plant once fell (-1 the wind). Both only for counting."""
        if self.ended:
            raise RuntimeError("this life is over: reset first")
        if a not in range(self.n_actions):
            raise ValueError(f"no such move: {a}")
        land, L, rests = self.land, self.land.laws, a == 3
        if not rests:
            self.heading = (self.heading + a - 1) % 4
        to = (self.at[0] + STEPS[self.heading][0], self.at[1] + STEPS[self.heading][1])
        free = not rests and 0 <= to[0] < L.size and 0 <= to[1] < L.size and all(b.at != to for b in land.bodies)
        self.t, self.hunger, self.ate, self.stopped = self.t + 1, self.hunger + (L.rest if rests else L.hunger_rate), -1, float(not free and not rests)
        if free:
            self.at = to
            kind = int(land.kind[to])
            if kind >= 0 and land.wait[to] <= 0:
                self.ate, self.sower, land.wait[to] = int(kind == land.good), int(land.by[to]), L.ripen
                self.hunger = max(0.0, self.hunger - L.meal) if self.ate else self.hunger + L.bad
                self.belly.append((self.t + int(self._dice.integers(*L.belly)), kind))
        for due, kind in [s for s in self.belly if s[0] <= self.t]:
            self.belly.remove((due, kind))
            anywhere = land.anywhere(land._dice2)                           # thrown under every rule, so that the dice stay the same
            if land.rule != "none":
                land.fallen += 1
                land.sprouted += land.seed_falls(self.at if land.rule == "here" else anywhere, kind, self.k)
        self.hunger = min(1.0, self.hunger)
        self.ended = self.hunger >= 1 - 1e-9

    def smells(self):
        """Left and right of his nose (half a cell ahead, half a cell to the side), good and bad kind apart; the receptors mix them."""
        n, ripe = np.zeros((2, 2)), self.land.ripe()
        if len(ripe):
            (dr, dc), (r, c) = STEPS[self.heading], self.at
            kinds = self.land.kind[ripe[:, 0], ripe[:, 1]]
            for side, sg in enumerate((-1, 1)):
                y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
                s = 1 / np.maximum(.5, np.hypot(ripe[:, 0] - y, ripe[:, 1] - x)) ** self.land.laws.fall
                n[side] = np.bincount(kinds, s, 2)
        return n

    def _obs(self) -> Obs:
        return Obs(np.append((self.smells() @ self.land.pattern).ravel(), self.stopped), np.array([self.hunger]), self.ended)
