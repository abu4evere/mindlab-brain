"""A sketch, with a walker of ours only (the lines of sums.py; seeds, never a Bob): food that works late. A bite changes nothing at once; what it does to his hunger (good fruit less, bad fruit more, as in his land) comes `late` steps after it, while he walks on. Would be a NEW LAW: no Bob lives in it without the creator's yes.
Asked: a good and a bad fruit 3 steps away, one to the left, one to the right, nothing else in the room: to which does he go first? 40 times at hunger .4, after 6,000 steps in a room of 15 x 15 with 24 plants.
  python slow.py workers seeds"""
import sys

import back as K
import numpy as np
from sums import Lines

from portable.worlds.seeds import STEPS, Dweller, Land, Laws

LAWS = Laws(size=15, start=24 / 225, ripen=60, shade=0.0, wind=0.0, age=10 ** 9, hunger_rate=1 / 100, meal=.35, bad=.2)


class Late(Dweller):
    late = 0

    def reset(self, seed):
        self.due = []
        return super().reset(seed)

    def _move(self, a):
        h = self.hunger
        super()._move(a)
        if self.ate >= 0 and self.late:                                     # not yet: later
            self.due.append((self.t + self.late, self.ate))
            self.hunger = h + self.land.laws.hunger_rate
        for when, good in [q for q in self.due if q[0] <= self.t]:
            self.due.remove((when, good))
            self.hunger = max(0.0, self.hunger - self.land.laws.meal) if good else self.hunger + self.land.laws.bad
        self.hunger = min(1.0, self.hunger)
        self.ended = self.hunger >= 1 - 1e-9


def one(q):
    late, back, seed, mixed = q
    land = Land(seed, "none", 1, LAWS)
    b = Late(land, 0)
    b.late, land.bodies = late, [b]
    w, k, o, eaten, toss = Lines(3, back, seed), 0, b.reset(0), [0, 0], np.random.default_rng([seed, 97])
    for t in range(6_000):
        h = b.hunger
        o = b.step(w.act(o.senses))
        g = 10 * (h ** 2 - b.hunger ** 2)
        w.felt(g, 0 if b.ended else 1)
        if t >= 4_000 and b.ate >= 0:
            eaten[b.ate] += 1
        if b.ended:
            k += 1
            o = b.reset(k)
            w.last, w.prev = None, -1
    right = wrong = 0
    for n in range(40):
        land.kind[:], land.wait[:], land._near = -1, 0, None
        b.at, b.heading, b.hunger, b.due, b.belly, b.ended, b.stopped = (7, 7), int(toss.integers(4)), .4, [], [], False, 0.0
        (dr, dc), side = STEPS[(b.heading + 1) % 4], int(toss.choice((-1, 1)))
        for kind, s in ((land.good, side), (1 - land.good, -side)):
            land._plant((7 + 3 * s * dr, 7 + 3 * s * dc), kind, 0, left=10 ** 9)
        w.last, w.prev = None, -1
        for _ in range(8):
            b.step(w.act(b._obs().senses, dice=0.0, keep=False))
            if b.ate >= 0:
                right += b.ate
                wrong += 1 - b.ate
                break
    return q, [100 * right / 40, 100 * wrong / 40, eaten[1], eaten[0], k]


if __name__ == "__main__":
    from concurrent.futures import ProcessPoolExecutor
    LATES, BACKS, n = (0, 4, 8), (0.0, .9), int(sys.argv[2])
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        R = dict(ex.map(one, [(l, b, s, 0) for l in LATES for b in BACKS for s in range(n)]))
    for l in LATES:
        for b in BACKS:
            x = np.array([R[l, b, s, 0] for s in range(n)])
            print(f"works {l} steps after the bite, b {b}: of 100 tries to the good one {x[:, 0].mean():.0f}, to the bad one {x[:, 1].mean():.0f} (good minus bad, each seed {[int(v) for v in x[:, 0] - x[:, 1]]}); last 2,000 steps: good ones eaten {x[:, 2].mean():.0f}, bad ones {x[:, 3].mean():.0f}; starved {x[:, 4].mean():.0f}", flush=True)
