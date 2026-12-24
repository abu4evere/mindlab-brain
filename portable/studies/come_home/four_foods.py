"""A house with something to bring home, only for look 4 (23 Dec 2026). Not one of our worlds, nothing is adopted. Two houses with two more kinds of food, V and W, that are the same everywhere.
X and Y as before: what is good in one house is bad in the other. Rays have six numbers now: two walls, X, Y, V, W. `kinds`: which foods are in the room."""
import numpy as np
from portable.body import Obs
from portable.worlds.two_houses import RAYS, TwoHouses


class FourFoods(TwoHouses):
    n_senses = 48

    def __init__(self, good_new=0, **k):
        super().__init__(**k)
        self.good_new, self.kinds = good_new, (0, 1)  # good_new: 0 = V is the good one, 1 = W

    def reset(self, seed):
        self._dice = np.random.default_rng(seed)
        self.at, self.heading, self.food = (self.size // 2, self.size // 2), int(self._dice.integers(4)), {}
        self.hunger, self.t, self.ate, self.ended = 0.3, 0, -1, False
        for kind in self.kinds:
            for _ in range(self.each):
                self._lay(kind ^ 1 if self.twin else kind)
        return self._obs()

    def right(self, kind):
        return kind == self.good if kind < 2 else kind - 2 == self.good_new

    def step(self, a):
        good, self.good = self.good, self.good
        f = self.food
        h = (self.heading + a - 1) % 4
        from portable.worlds.two_houses import STEPS
        at = self.at[0] + STEPS[h][0], self.at[1] + STEPS[h][1]
        kind = f.get(at, -1)
        if kind >= 2:  # the old rule compares the kind with `good`: tell it the answer for the new foods
            self.good = kind if self.right(kind) else -1
        try:
            return super().step(a)
        finally:
            self.good = good

    def _obs(self):
        s = np.zeros((8, 6))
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
