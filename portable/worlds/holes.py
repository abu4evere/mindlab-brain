"""The seeds land (seeds.py) with holes that have water in them (design/portable_brain/hungry_ground_v1.md; the creator's yes, 30 Dec 2026: "yes build the hungry-ground copy, ask council first"). A copy to try with; the land of the people is not changed.
A hole looks like nothing and smells of its water, by the same law as stones do. Who steps into it
  cold       is hungrier at once by `cost` (or not, in a land where the water is not cold)
  carried    is carried along under the ground for `way` steps: his moves do nothing there and he smells only the water. His body is at rest in it: his hunger stands still. (First it went on rising. The sums showed that then a long trip is a long hunger too, and nobody could have told
             the hurt at the door from the hurt of the length: worth_out.txt. Changed before any Bob, 30 Dec, 12:41)
  meal       passes something to eat at the end (or nothing, in a land where the holes are empty), and
  out        comes out of the ground at the other end of that hole, always the same place.
Where the holes are and where they end is the same in all four kinds of land. Nothing tells him what is in a hole. The brain never reads anything here but the `Body` contract."""
from __future__ import annotations

import numpy as np

from portable.body import Obs
from portable.worlds.seeds import KINDS, STEPS, Dweller, Land, Laws


class Holed(Land):
    rising = False                                                          # the first form: hunger goes on rising in the water

    def __init__(self, seed: int, way: int, cost: float, meal: float, holes: int = 6, laws: Laws = Laws()):
        super().__init__(seed, "here", 1, laws)
        self.seed, self.way, self.cost, self.meal, n = seed, way, cost, meal, laws.size
        dice, cells = np.random.default_rng([seed, 51]), []
        while len(cells) < 2 * holes:                                       # no hole at the edge, none and no end of one within two cells of another
            q = tuple(int(x) for x in dice.integers(1, n - 1, size=2))
            if all(max(abs(q[0] - r), abs(q[1] - c)) > 2 for r, c in cells):
                cells.append(q)
        self.ends = dict(zip(cells[:holes], cells[holes:]))
        self.holes = np.array(cells[:holes])
        for q in cells[:holes]:
            self.kind[q], self._near = -1, None
        p = dice.random(KINDS)
        self.water = p / np.linalg.norm(p)
        self.bodies = [Diver(self, 0)]

    def seed_falls(self, at, kind, by=-1):
        return False if tuple(at) in self.ends else super().seed_falls(at, kind, by)


class Diver(Dweller):
    def reset(self, seed):
        self.under, self.hole, self.into = 0, None, False
        o = super().reset(seed)
        while self.at in self.land.ends:                                    # nobody is born in a hole
            self.at = self.land.anywhere(self._dice)
            o = self._obs()
        return o

    def _move(self, a):
        """`into`: he stepped into a hole just now. `fed`: how much hunger the meal down there took away just now. Both only for counting."""
        self.into, self.fed = False, 0.0
        if self.under:
            if self.ended:
                raise RuntimeError("this life is over: reset first")
            L = self.land
            self.t, self.hunger, self.ate, self.stopped = self.t + 1, self.hunger + (L.laws.hunger_rate if L.rising else 0.0), -1, 0.0
            self.hunger = min(1.0, self.hunger)
            self.ended = self.hunger >= 1 - 1e-9
            self.under -= 1
            if not self.under and not self.ended:
                self.fed = min(self.hunger, L.meal)
                self.hunger -= self.fed
                self.at, self.hole = L.ends[self.hole], None
            return
        super()._move(a)
        if not self.ended and self.at in self.land.ends:
            self.into, self.hole, self.under = True, self.at, self.land.way
            self.hunger = min(1.0, self.hunger + self.land.cost)
            self.ended = self.hunger >= 1 - 1e-9

    def _obs(self):
        air = np.zeros((2, KINDS))
        if self.under:
            air += self.land.water / .5 ** self.land.laws.fall              # he is in it: as near as a thing can be
        else:
            air += self.smells() @ self.land.pattern
            (dr, dc), (r, c), h = STEPS[self.heading], self.at, self.land.holes
            for side, sg in enumerate((-1, 1)):
                y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
                air[side] += (1 / np.maximum(.5, np.hypot(h[:, 0] - y, h[:, 1] - x)) ** self.land.laws.fall).sum() * self.land.water
        return Obs(np.append(air.ravel(), self.stopped), np.array([self.hunger]), self.ended)

    def beside(self):
        """Which of his three moves would take him into a hole now, or -1."""
        if self.under:
            return -1
        for a in range(3):
            f = STEPS[(self.heading + a - 1) % 4]
            if (self.at[0] + f[0], self.at[1] + f[1]) in self.land.ends:
                return a
        return -1
