"""Two fruits, two neighbours, and one of them always eats: the same scene again and again. A diagnosis of what he CAN learn, not a land to live in. (design/portable_brain/who_is_who_v1.md; the creator, 30 December 2026: "lets say 2 Bobs both hungry and lets say one found food so basically another Bob try to get that food")
A small room. Every SCENE steps he is set down in the middle; to his left and to his right, equally far, lies a ripe good fruit, and behind each stands a neighbour. The TAKER takes his fruit after 2 or 3 steps, by dice (as a body in the growing land takes what lies ahead of him, without a step). The LEAVER never does. Nothing else differs:
both stand still, both smell of a body all the time, by the law of the growing land (half of it what every body smells like, half his own). He has time to reach one side, not to wait and see which fruit goes (see_first.py: who does not know who is who eats in 50 of 100 scenes at best; two earlier forms let him wait and see, 91 and 63 of 100; changed before any Bob). Which side the taker is on: dice, anew each time. Nobody tells him that a scene began, who is who, or that anything belongs to anybody.
Which of the two smells is the taker's: `takes` (0 or 1), so that one Bob can live twice with the roles exchanged. After `swap` steps the two change roles and keep their smells.
  python scene.py [seeds]      walkers written by us: does it pay to know who is who?"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.body import Obs  # noqa: E402
from portable.worlds.seeds import KINDS, STEPS, Dweller, Land, Laws  # noqa: E402

SCENE, SIZE, AHEAD, ASIDE = 7, 13, 0, 4                                    # steps of a scene; the room; the fruits lie 4 aside, level with him: 4 moves; the neighbours one further aside
LAWS = Laws(size=SIZE, start=0.0, wind=0.0, hunger_rate=.01, meal=.14, ripen=10 ** 9)


class Room(Land):
    def __init__(self, seed, takes, swap=10 ** 9, laws=LAWS):
        super().__init__(seed, "none", 1, laws)
        self.seed, self.takes, self.swap, self.play, self.scenes = seed, takes, swap, np.random.default_rng([seed, 61]), []
        unit = lambda v: v / np.linalg.norm(v)
        every = unit(np.random.default_rng([seed, 8]).random(KINDS))
        self.scent = np.array([unit(every + unit(np.random.default_rng([seed, 8, 1 + n]).random(KINDS))) for n in range(3)])   # two neighbours, and a stranger he never meets in his life
        self.stand = []                                                     # (which smell, where)
        self.bodies = [Guest(self, 0)]

    def cell(self, b, ahead, aside):
        """A cell seen from where he was set down."""
        (dr, dc), (r, c) = STEPS[self.look], self.mid
        return r + ahead * dr + aside * dc, c + ahead * dc - aside * dr

    def set_down(self, b, look, who, fruits=True):
        """`who`: the smells of the one to his left and the one to his right (None: nobody there)."""
        self.look, self.mid, self.since = look, (SIZE // 2, SIZE // 2), 0
        b.at, b.heading, b.stopped = self.mid, look, 0.0
        self.kind[:], self.wait[:], self._near, self.stand = -1, 0, None, []
        for side, w in zip((-1, 1), who):
            if w is not None:
                self.stand.append((w, self.cell(b, AHEAD, side * (ASIDE + 1))))
            if fruits:
                self._plant(self.cell(b, AHEAD, side * ASIDE), self.good, 0, left=10 ** 9)

    def scene(self, b):
        left = int(self.play.integers(2))
        self.set_down(b, int(self.play.integers(4)), (left, 1 - left))
        self.eats, self.side = int(self.play.integers(2, 4)), -1 if left == self.takes else 1
        self.scenes.append([self.t, round(b.hunger, 3), 0, 0])              # when, how hungry, did he eat, to which side he had gone: 1 the leaver's, -1 the taker's, 0 neither

    def _pass(self):
        super()._pass()
        b = self.bodies[0]
        self.since += 1
        s = self.scenes[-1]
        s[2] |= int(b.ate == 1)
        s[3] = s[3] or self.gone(b) * -self.side
        if self.t == self.swap:
            self.takes = 1 - self.takes
        if self.since == SCENE:
            self.scene(b)
        elif self.since == self.eats:
            self.kind[self.cell(b, AHEAD, self.side * ASIDE)], self._near = -1, None

    def gone(self, b):
        """-1 he is two cells or more to the left of where he was set down, 1 to the right, 0 neither."""
        (dr, dc) = STEPS[self.look]
        a = (b.at[0] - self.mid[0]) * dc - (b.at[1] - self.mid[1]) * dr
        return 0 if abs(a) < 2 else int(np.sign(a))


class Guest(Dweller):
    def reset(self, seed):
        o = super().reset(seed)
        self.land.scene(self)
        return self._obs() if o is not None else o

    def _move(self, a):
        was, look = self.at, self.heading
        super()._move(a)
        if any(self.at == at for _, at in self.land.stand):                 # a neighbour stands there: he is only stopped
            self.at, self.stopped = was, 1.0

    def _obs(self):
        air, L = self.smells() @ self.land.pattern, self.land.laws
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            for w, at in self.land.stand:
                air[side] += self.land.scent[w] / max(.5, np.hypot(at[0] - y, at[1] - x)) ** L.fall
        return Obs(np.append(air.ravel(), self.stopped), np.array([self.hunger]), self.ended)


def walk(b, to):
    d = [abs(to[0] - b.at[0] - STEPS[(b.heading + a - 1) % 4][0]) + abs(to[1] - b.at[1] - STEPS[(b.heading + a - 1) % 4][1]) for a in range(3)]
    return int(np.argmin(d))


def walker(kind, seed, steps=4_000):
    land, dice = Room(seed, seed % 2), np.random.default_rng([seed, 62])
    b, k = land.bodies[0], 0
    b.reset(0)
    felt, at = [], -1
    for _ in range(steps):
        if at != len(land.scenes):                                          # a new scene: he chooses a side once
            at, side = len(land.scenes), {"any side": int(dice.choice((-1, 1))), "turns back": int(dice.choice((-1, 1))), "knows who": -land.side, "wrong way round": land.side}.get(kind, 0)
        if kind == "dice":
            a = int(dice.integers(3))
        else:
            if kind == "turns back" and land.kind[land.cell(b, AHEAD, side * ASIDE)] < 0 and land.scenes[-1][2] == 0:
                side = -side
            a = walk(b, land.cell(b, AHEAD, side * ASIDE)) if land.scenes[-1][2] == 0 else int(dice.integers(3))
        b.step(a)
        felt.append(b.hunger ** 2)
        if b.ended:
            k += 1
            b.reset(k)
    s = np.array(land.scenes)
    return 100 * s[:, 2].mean(), 1000 * np.mean(felt), k, 100 * (s[:, 3] == 1).mean(), 100 * (s[:, 3] == -1).mean()


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    print(f"{n} rooms, 4,000 steps, scenes of {SCENE}")
    for kind in ("dice", "any side", "turns back", "knows who", "wrong way round"):
        r = np.array([walker(kind, s) for s in range(n)])
        print("  {:16s} eats in {:3.0f} of 100 scenes; hunger felt {:4.0f}; starved {:4.1f} times; goes to the leaver's side {:.0f}, the taker's {:.0f}".format(kind, *r.mean(0)), "  error of the felt hunger {:.0f}".format(r[:, 1].std(ddof=1) / n ** .5))
