"""The worm's world (design/portable_brain/worm_exam_draft_v1.md): the room of the two houses (7 x 7, two good foods, two bad ones, a wall only stops him), but he has no eyes.
What he feels: how strong four smells are at the left and at the right side of his nose (8 numbers), and whether something stopped his last step (1 number, touch). And his hunger. To him they are numbers like all others.
Every kind of food has its own smell, 1 / distance, summed over the foods of that kind. At home there are smells 0 and 1, in the other place smells 2 and 3; which of the two is good is by dice, Bob by Bob.
`ghost`: the smells come from invisible foods that lie somewhere else and feed nobody. The two-houses world itself (portable/worlds) is not changed."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.body import Obs  # noqa: E402
from portable.worlds.two_houses import STEPS, TwoHouses  # noqa: E402

HOME, AWAY = 0, 1


class Worm(TwoHouses):
    n_senses, n_needs, n_actions = 9, 1, 3

    def __init__(self, goods=(0, 0), ghost=False, **k):
        super().__init__(**k)
        self.goods, self.ghost, self.place, self.stopped, self.air = goods, ghost, HOME, 0.0, {}

    def reset(self, seed):
        self.good, self.stopped = self.goods[self.place], 0.0
        self.dice2 = np.random.default_rng([seed, 5])
        n = range(self.each)
        self.air = {k: [self._spot() for _ in n] for k in (0, 1)}
        return super().reset(seed)

    def _spot(self):
        return tuple(int(x) for x in self.dice2.integers(self.size, size=2))

    def step(self, a):
        was, self.stopped = self.at, 0.0
        o = super().step(a)
        self.stopped = float(self.at == was)
        if self.ghost and self.ate >= 0:                                    # when a food is eaten, a ghost of its kind moves too
            self.air[self.ate][int(self.dice2.integers(self.each))] = self._spot()
        return self._obs()

    def smells(self):
        n = np.zeros((2, 4))
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        there = [(p, k) for k, ps in self.air.items() for p in ps] if self.ghost else list(self.food.items())
        for side, sg in enumerate((-1, 1)):                                 # half a cell ahead, half a cell to the left and to the right
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            for (fr, fc), k in there:
                n[side, 2 * self.place + k] += 1 / max(.5, np.hypot(fr - y, fc - x))
        return n.ravel()

    def _obs(self):
        return Obs(np.append(self.smells(), self.stopped), np.array([self.hunger]), self.ended)


def goods(seed):
    """Which food is good at home and which in the other place; the four kinds of life take turns."""
    return seed % 2, seed // 2 % 2


if __name__ == "__main__":                                                 # small checks of the world, no Bob
    w = Worm((0, 1))
    o = w.reset(7)
    w.food, w.at, w.heading = {(3, 5): 0}, (3, 3), 0                        # he looks up, the food is at his right
    left, right = w.smells()[0], w.smells()[4]
    assert right > left > 0 and w.smells()[1:4].sum() == 0
    w.place = AWAY
    assert w.smells()[2] > 0 and w.smells()[0] == 0
    w.place = HOME
    w.food = {(3, 4): 0}
    o = w.step(2)
    assert w.ate == 0 and w.hunger < .3 and o.senses.shape == (9,) and o.senses[8] == 0
    w.at, w.heading, w.food = (0, 3), 0, {}
    w.food = {(6, 6): 1}
    assert w.step(1).senses[8] == 1 and w.at == (0, 3)                      # a wall stops him, and he feels it
    dice, x = np.random.default_rng(0), []
    for s in range(200):
        w = Worm((s % 2, 0))
        o = w.reset(s)
        while not o.done:
            o = w.step(int(dice.integers(3)))
            x.append(o.senses)
    x = np.array(x)
    print("ok; how loud:", "home smells mean", x[:, [0, 1, 4, 5]].mean().round(2), "spread", x[:, [0, 1, 4, 5]].std().round(2), "| left minus right", (x[:, 0] - x[:, 4]).std().round(2), "| stopped", x[:, 8].mean().round(2))
