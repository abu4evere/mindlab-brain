"""The seeds land (seeds.py) where food works only some steps after the bite (design/portable_brain/late_food_v1.md; the creator's yes, 30 Dec 2026: "yes add the late food law and test the copy there"). A practice land; the land of the people is not changed.
  law     a bite changes nothing at once, for the good fruit as for the bad one. What it does to hunger (good: less, bad: more, as much as in his land) comes `after` steps later, while he walks on. `after` is one number, or (least, most): thrown anew for each bite.
          Who starves before it works starves; the new body has nothing in it.
  given   for a control: what comes to his hunger is what came in the life of another, at the same steps of the life, whatever he himself bites; his own bites do nothing.
Nothing tells him that he bit, which fruit it was, or that something is on its way. The brain never reads anything here but the `Body` contract."""
from __future__ import annotations

import numpy as np

from portable.worlds.seeds import Dweller, Land, Laws

ROOM = Laws(size=15, start=24 / 225, ripen=60, shade=0.0, wind=0.0, age=10 ** 9, hunger_rate=1 / 100)      # a small room, half the plants good; a fruit lies there again after 60 steps


class LateLand(Land):
    def __init__(self, seed: int, after, given=None, laws: Laws = ROOM):
        super().__init__(seed, "none", 1, laws)
        self.seed, self.after, self.given = seed, (after, after) if np.isscalar(after) else tuple(after), given and {}
        for t, good, *_ in given or ():
            self.given.setdefault(int(t), []).append(int(good))
        self.wait_dice, self.came = np.random.default_rng([seed, 61]), []   # what came, when, and how hungry he was just before: only for counting, and for `given`
        self.bodies = [LateBody(self, 0)]


class LateBody(Dweller):
    def reset(self, seed):
        self.due = []
        return super().reset(seed)

    def _move(self, a):
        L, was = self.land, self.hunger
        super()._move(a)
        now = L.t + 1                                                       # the step of the whole life, over all his bodies
        if self.ate >= 0:
            self.hunger, self.ended = min(1.0, was + L.laws.hunger_rate), False
            if L.given is None:
                self.due.append((now + int(L.wait_dice.integers(L.after[0], L.after[1] + 1)), self.ate))
        if L.given is None:
            here, self.due = [q[1] for q in self.due if q[0] <= now], [q for q in self.due if q[0] > now]
        else:
            here = L.given.get(now, [])
        for good in here:
            L.came.append((now, good, round(self.hunger, 3)))
            self.hunger = max(0.0, self.hunger - L.laws.meal) if good else self.hunger + L.laws.bad
        self.hunger = min(1.0, self.hunger)
        self.ended = self.hunger >= 1 - 1e-9
