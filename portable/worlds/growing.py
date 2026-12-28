"""The growing land (design/portable_brain/growing_land_v1.md; the creator's yes, 27 Dec 2026: "yes go ahead build children and buried food"). The seeds land (seeds.py) with four more laws. Nature only: nobody is told any of it.

  fat        half of what a body eats beyond being full becomes fat, the other half is lost. When hunger reaches its worst, fat burns instead and he lives on; without fat he starves
  child      a body with enough fat has a child: it is born beside him and gets a part of his fat. Nobody chooses it, nobody is paid for it, no sense tells it
  age        a body dies of old age. A dead body is gone, with its brain; nobody comes back
  ground     a body has a pouch for one fruit. A fourth move, the same one for all of it: with something in the pouch he puts it into the ground where he stands; with an empty pouch he digs where he stands and eats
             what lies there, and if nothing lies there he takes the ripe fruit right ahead of him into the pouch.
             What lies in the ground can be smelled only from very near (`near` cells). After `keep` steps it is no food any more; then it may sprout, like any seed
Two lands to compare, all else equal, also the pouch and the fourth move:
  "hides"    as told
  "rots"     what is put into the ground is lost for food at once (it may still sprout later)
  stones     the land has stones that never move, each with a smell of its own, so that places can be told apart by nose. In both lands
  year       in a part of the year fruits ripen more slowly
  scent      bodies smell, by the same law as fruits: half of it is what every body smells like, half is his own, by dice (a child does not smell like its parent). Nobody smells himself, and nothing tells whose smell it is. The creator's yes, 27 Dec, about 23:01: "yes let the child smell other Bobs"

The brain never reads anything here but the `Body` contract. Who a body's parent is, how old he is, how much fat he has: only for counting."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from portable.body import Obs
from portable.worlds.seeds import KINDS, STEPS, Dweller, Land, Laws

GROUNDS = ("hides", "rots")


@dataclass(frozen=True)
class More(Laws):
    stones: int = 4
    near: float = 1.2               # from how far away one can smell what lies in the ground
    keep: int = 3000                # how long it stays food
    ground: str = "hides"
    waste: float = 0.5              # what is lost of food eaten beyond being full
    birth: float = 6.0              # so much fat, counted in whole hungers (from full to starving), and a child is born
    gift: float = 3.0               # what the child gets of it
    lost: float = 1.0               # what a birth costs besides
    scent: float = 1.0              # how strongly a body smells, against a ripe fruit; 0 = not at all
    old: tuple = (6000, 10000)      # how long a body can live
    year: int = 4000
    winter: float = 0.5             # part of the year that is winter
    cold: float = 0.25              # how fast fruits ripen in winter, against summer (1 = no winter); chosen with walkers, studies/growing/people.py
    most: int = 60                  # the computer's limit, not nature's: with so many bodies nobody is born. Must never be reached; counted


class Ground(Land):
    def __init__(self, seed: int, bodies: int = 8, laws: More = More(), rule: str = "here"):
        if laws.ground not in GROUNDS:
            raise ValueError(f"no such ground: {laws.ground}")
        self.seed = seed
        self.buried: dict[tuple[int, int], tuple[int, int, int]] = {}       # cell -> kind, when it stops being food, who put it there
        super().__init__(seed, rule, 0, laws)
        d = np.random.default_rng([seed, 4])
        p = d.random((laws.stones, KINDS))
        self.stones = d.integers(laws.size, size=(laws.stones, 2))
        self.stone_smell = p / np.sqrt((p ** 2).sum(1, keepdims=True))
        self.everybody = np.random.default_rng([seed, 7]).random(KINDS)      # what every body smells like
        self.births = self.full = self.names = 0
        self.dead: list[Mortal] = []                                        # who died in the last step
        self.born: list[Mortal] = []                                        # who was born in the last step
        self._life = np.random.default_rng([seed, 6])
        for _ in range(bodies):
            self._new(None, laws.gift)

    def _new(self, parent, fat):
        b = Mortal(self, self.names)
        self.names += 1
        b.parent, b.generation, b.fat = parent, parent.generation + 1 if parent else 0, fat
        b.dies = int(self._life.integers(*self.laws.old))
        taken = {o.at for o in self.bodies}
        if parent:
            n = self.laws.size
            free = [(r, c) for r in range(max(0, parent.at[0] - 2), min(n, parent.at[0] + 3)) for c in range(max(0, parent.at[1] - 2), min(n, parent.at[1] + 3)) if (r, c) not in taken]
            if not free:
                return None
            at = free[int(self._life.integers(len(free)))]
        else:
            while (at := self.anywhere(self._life)) in taken:
                pass
        b.start(at, int(self._life.integers(4)))
        self.bodies.append(b)
        return b

    def step(self, moves):
        """`moves`: for every body in `self.bodies`, in that order. Afterwards the dead are gone from `bodies` (see `dead`) and the newborn are there (see `born`)."""
        if len(moves) != len(self.bodies):
            raise ValueError("one move for each body")
        self.dead, self.born, now = [], [], list(self.bodies)
        k = self.t % max(1, len(now))
        for i in [*range(k, len(now)), *range(k)]:
            now[i]._move(moves[i])
        self.bodies = [b for b in now if not b.ended]
        self.dead = [b for b in now if b.ended]
        L = self.laws
        for b in list(self.bodies):
            if b.fat >= L.birth:
                if len(self.bodies) >= L.most:
                    self.full += 1
                elif (child := self._new(b, L.gift)):
                    b.fat -= L.gift + L.lost
                    b.children += 1
                    self.births += 1
                    self.born.append(child)
        self._pass()
        return [b._obs() for b in self.bodies]

    def _pass(self):
        L = self.laws
        self.pace = L.cold if self.t % L.year >= L.year * (1 - L.winter) else 1.0
        super()._pass()
        for at in [a for a, (_, end, _) in self.buried.items() if end <= self.t]:
            kind, _, who = self.buried.pop(at)
            self.seed_falls(at, kind, who)


class Mortal(Dweller):
    n_senses, n_actions = 2 * KINDS + 2, 4

    def __init__(self, land: Ground, name: int):
        super().__init__(land, name)
        p = land.everybody / np.linalg.norm(land.everybody) + (own := np.random.default_rng([land.seed, 8, name]).random(KINDS)) / np.linalg.norm(own)
        self.scent = p / np.linalg.norm(p)
        self.n_actions, self.children, self.stored, self.dug, self.stolen, self.late = 4, 0, 0, 0, 0, 0

    def reset(self, seed):
        raise RuntimeError("a body lives once")

    def step(self, a):
        raise RuntimeError("use the land's step")

    def start(self, at, heading):
        self._dice = np.random.default_rng([self.k, 3])
        self.at, self.heading, self.hunger, self.pouch = at, heading, 0.3, -1
        self.belly, self.stopped, self.ate, self.sower, self.t, self.ended, self.why = [], 0.0, -1, -1, 0, False, ""

    def _swallow(self, kind):
        L, land = self.land.laws, self.land
        self.ate = int(kind == land.good)
        if self.ate:
            self.fat += (1 - L.waste) * max(0.0, L.meal - self.hunger)
            self.hunger = max(0.0, self.hunger - L.meal)
        else:
            self.hunger += L.bad
        self.belly.append((self.t + int(self._dice.integers(*L.belly)), kind))

    def cost(self):
        """Hunger of one step; a study may make brains cost."""
        return self.land.laws.hunger_rate

    def _move(self, a):
        """`ate`: -1 nothing, 1 good, 0 bad. `did`: "", "take", "bury", "dig"."""
        if a not in range(4):
            raise ValueError(f"no such move: {a}")
        land, L = self.land, self.land.laws
        self.t, self.hunger, self.ate, self.stopped, self.did = self.t + 1, self.hunger + self.cost(), -1, 0.0, ""
        inside = lambda p: 0 <= p[0] < L.size and 0 <= p[1] < L.size
        if a < 3:
            self.heading = (self.heading + a - 1) % 4
        to = (self.at[0] + STEPS[self.heading][0], self.at[1] + STEPS[self.heading][1])
        if a < 3:
            free = inside(to) and all(b.at != to for b in land.bodies if not b.ended)
            self.stopped = float(not free)
            if free:
                self.at = to
                if land.kind[to] >= 0 and land.wait[to] <= 0:
                    kind, self.sower, land.wait[to] = int(land.kind[to]), int(land.by[to]), L.ripen
                    self._swallow(kind)
        elif self.pouch >= 0:
            if land.kind[self.at] < 0 and self.at not in land.buried:
                land.buried[self.at] = (self.pouch, land.t + L.keep, self.k)
                self.pouch, self.did = -1, "bury"
                self.stored += 1
        elif self.at in land.buried and L.ground == "hides":
            kind, end, who = land.buried.pop(self.at)
            self.did = "dig"
            self.dug += who == self.k
            self.stolen += who != self.k
            self.late += who == self.k and land.t - (end - L.keep) >= 100    # his own, and he was away for a while: he cannot stand still
            self._swallow(kind)
        elif inside(to) and land.kind[to] >= 0 and land.wait[to] <= 0:
            self.pouch, land.wait[to], self.did = int(land.kind[to]), L.ripen, "take"
        for due, kind in [s for s in self.belly if s[0] <= self.t]:
            self.belly.remove((due, kind))
            anywhere = land.anywhere(land._dice2)
            if land.rule != "none":
                land.fallen += 1
                land.sprouted += land.seed_falls(self.at if land.rule == "here" else anywhere, kind, self.k)
        if self.hunger >= 1:
            burn = min(self.fat, self.hunger - 1 + 1e-6)                    # fat keeps him just below the worst
            self.fat -= burn
            self.hunger = min(1.0, self.hunger - burn)
        if self.hunger >= 1 - 1e-9:
            self.ended, self.why = True, "hunger"
        elif self.t >= self.dies:
            self.ended, self.why = True, "age"

    def _obs(self):
        land, L = self.land, self.land.laws
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        air = self.smells() @ land.pattern
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            if len(land.stones):
                air[side] += (1 / np.maximum(.5, np.hypot(land.stones[:, 0] - y, land.stones[:, 1] - x)) ** L.fall) @ land.stone_smell
            for b in land.bodies if L.scent else ():
                if b is not self and not b.ended:
                    air[side] += L.scent * b.scent / max(.5, np.hypot(b.at[0] - y, b.at[1] - x)) ** L.fall
            if land.buried and L.ground == "hides":
                for p in ((r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if p in land.buried and np.hypot(p[0] - r, p[1] - c) <= L.near:
                        air[side] += land.pattern[land.buried[p][0]] / max(.5, np.hypot(p[0] - y, p[1] - x)) ** L.fall
        return Obs(np.append(air.ravel(), (self.stopped, float(self.pouch >= 0))), np.array([self.hunger]), self.ended)
