"""The worm's world with knobs (design/portable_brain/worm_exam_draft_v2.md). Mixed smells (look37.py). Home and the other place each have four knobs:
  size   the room is size x size                          (7 until now)
  good   how many good foods lie in it                    (2)
  bad    how many bad foods                               (2)
  reach  "short", "normal" or "far": how far smells carry (normal)
and there is one more: `away`, how many steps he lives in the other place (6,000 until now).
`by_dice(seed)`: the practice worlds, a new one for every Bob. `CARD`: what may be written on the card of a secret world; it goes further than the practice worlds on purpose.
In a twin room every food is exchanged for one of the other kind, so guessing gives 0 in every world, also when there are more good foods than bad ones.
  python dial.py      checks of the worlds, no Bob"""
import numpy as np

import worm as W
from look37 import Mixed
from portable.worlds.two_houses import STEPS, TwoHouses

FALL = {"short": 1.5, "normal": 1.0, "far": 0.7}                            # strength = 1 / distance to this power
PLAIN = (7, 2, 2, "normal")
CARD = {"size": (5, 11), "good": (1, 4), "bad": (1, 4), "reach": tuple(FALL), "away": (3_000, 12_000)}


def by_dice(seed):
    """(home, other place), steps away."""
    d = np.random.default_rng([seed, 43])
    place = lambda: (int(d.integers(6, 10)), int(d.integers(2, 4)), int(d.integers(2, 4)), str(d.choice(tuple(FALL))))
    return (place(), place()), int(d.integers(3, 10)) * 1_000


class Dial(Mixed):
    def __init__(self, seed, places=(PLAIN, PLAIN), **k):
        super().__init__(seed, **k)
        self.places = places

    def reset(self, seed):
        self.size, good, bad, reach = self.places[self.place]
        self.good, self.stopped, self.fall = self.goods[self.place], 0.0, FALL[reach]
        self.many = (good, bad) if self.good == 0 else (bad, good)           # by kind
        self.dice2, self._dice = np.random.default_rng([seed, 5]), np.random.default_rng(seed)
        self.air = {k: [self._spot() for _ in range(self.many[k])] for k in (0, 1)}
        self.at, self.heading = (self.size // 2, self.size // 2), int(self._dice.integers(4))
        self.food, self.hunger, self.t, self.ate, self.ended = {}, 0.3, 0, -1, False
        for kind in (0, 1):
            for _ in range(self.many[kind]):
                self._lay(1 - kind if self.twin else kind)
        return self._obs()

    def step(self, a):
        was = self.at
        TwoHouses.step(self, a)
        self.stopped = float(self.at == was)
        if self.ghost and self.ate >= 0:
            self.air[self.ate][int(self.dice2.integers(self.many[self.ate]))] = self._spot()
        return self._obs()

    def raw(self):
        n = np.zeros((2, 4))
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        there = [(p, k) for k, ps in self.air.items() for p in ps] if self.ghost else list(self.food.items())
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            for (fr, fc), k in there:
                n[side, 2 * self.place + k] += 1 / max(.5, np.hypot(fr - y, fc - x)) ** self.fall
        return n

    def smells(self):
        return (self.raw() @ self.pattern).ravel() if hasattr(self, "fall") else np.zeros(12)


def nose_walker(w, seen):
    """Written by us, only to see that a world can be lived in by nose. He knows the mixtures and which food is good (Bob does not): he turns to the side where the good smell is stronger than the bad one."""
    s = np.linalg.lstsq(w.pattern.T, seen[:12].reshape(2, 6).T, rcond=None)[0].T[:, 2 * w.place:2 * w.place + 2]
    v = s[:, w.good] - .5 * s[:, 1 - w.good]
    if seen[12]:
        return 0
    return 1 if abs(v[0] - v[1]) < .02 else (0 if v[0] > v[1] else 2)


def try_world(places, walker, seeds=range(30), lives=2):
    """Good and bad bites of 1,000 steps, starved lives of 100, at home."""
    g = b = n = dead = 0
    for s in seeds:
        w, dice = Dial(s, places), np.random.default_rng(s)
        for k in range(lives):
            o = w.reset(1000 * s + k)
            while not o.done:
                o = w.step(walker(w, o.senses) if walker else int(dice.integers(3)))
                g, b, n = g + (w.ate == w.good), b + (w.ate == 1 - w.good), n + 1
            dead += w.hunger >= 1 - 1e-9
    return 1000 * g / n, 1000 * b / n, 100 * dead / (len(seeds) * lives)


if __name__ == "__main__":
    for ghost in (False, True):                                             # with the old numbers it is the old world, step by step
        for s in range(8):
            a, b, dice = Mixed(s, ghost=ghost), Dial(s, ghost=ghost), np.random.default_rng(s)
            for place in (0, 1):
                a.place = b.place = place
                for twin in (False, True):
                    a.twin = b.twin = twin
                    x, y = a.reset(s), b.reset(s)
                    while not x.done:
                        assert np.array_equal(x.senses, y.senses) and x.needs == y.needs and a.food == b.food
                        m = int(dice.integers(3))
                        x, y = a.step(m), b.step(m)
                    assert y.done
    w = Dial(1, ((9, 3, 1, "far"), PLAIN))
    w.reset(5)
    kinds = [w.food[p] == w.good for p in w.food]
    spots, w.twin = set(w.food), True
    w.reset(5)
    assert sum(kinds) == 3 and len(kinds) == 4 and set(w.food) == spots and sum(w.food[p] == w.good for p in w.food) == 1
    print("the old numbers give the old world, step by step; twins are exchanged one by one")
    print("practice worlds of the first old Bobs:", *(by_dice(s) for s in range(4096, 4100)), sep="\n  ")
    print("good bites, bad bites of 1,000 steps, starved of 100    a walker who knows everything | random moves")
    for size in (5, 7, 11):
        for good, bad in ((1, 1), (1, 4), (4, 1), (4, 4)):
            for reach in FALL:
                p = ((size, good, bad, reach), PLAIN)
                print(f"  {size:2d} good {good} bad {bad} {reach:7s}", "{:5.0f} {:4.0f} {:4.0f}".format(*try_world(p, nose_walker)), "|", "{:5.0f} {:4.0f} {:4.0f}".format(*try_world(p, None)))
