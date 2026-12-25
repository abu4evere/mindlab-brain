"""Two rooms, a nose (25 Dec 2026). The creator: "in different rooms different food looks it means his eye can tell the difference. Now we put different smell. Everything same but smells different to see if he rely on his smelling instincts to eat food or to tell the difference."
The old two-houses world (worlds/two_houses.py, not touched) with two more numbers in the body: how strong smell 1 and smell 2 are where he stands. To him they are numbers like all others: nothing tells him what a smell is, and he has no instinct for it.

Part 1, the smell of a ROOM: it is the same everywhere in the room and always there. In room A one food is good, in room B the other.
Part 2, the smell of a FOOD: one room, one rule, but both foods look alike. Each kind has its own smell, 1 / distance, summed over the foods of that kind, at the left and at the right side of his nose (four numbers)."""
import copy
import sys
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "wrong_rule")]
import mixing as M  # noqa: E402   the Bob with the fly's cells

H, R, B = M.X.H, M.X.H.R, M.B
Obs, TwoHouses = H.Obs, H.TwoHouses
LOUD, QUIET = 1.5, 0.5   # set by loud_look.py, before any Bob lived here: as strong as all his 8 wall rays together (1.5), as strong as one of them (0.56)
ROOM_ARMS = ("eyes", "nose", "quiet nose", "both", "nothing", "random")
FOOD_ARMS = ("eyes tell", "nose tells", "both tell", "wrong nose", "nothing tells", "random")


class SmellRooms(TwoHouses):
    n_senses = 34

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.smell = np.zeros(2)

    def _obs(self):
        o = super()._obs()
        return Obs(np.concatenate([o.senses, self.smell]), o.needs, o.done)


class SmellFoods(TwoHouses):
    """alike: the eyes see food, not which. nose: "true" its own smell, "swapped" the smell of the other kind (only in exams), "wrong" the smell of invisible foods that lie somewhere else and feed nobody, None no smell."""
    n_senses, alike, nose = 36, False, None

    def reset(self, seed):
        self.ghost = np.random.default_rng([seed, 5])
        self.air = {}
        return super().reset(seed)

    def _obs(self):
        o = super()._obs()
        s, n = o.senses.reshape(8, 4).copy(), np.zeros(4)
        if self.alike:
            s[:, 2], s[:, 3] = s[:, 2] + s[:, 3], 0
        if self.nose:
            if self.nose == "wrong":                                       # as many ghosts as foods; when a food is eaten, a ghost of its kind moves too
                if not self.air:
                    self.air = {k: [tuple(self.ghost.integers(self.size, size=2)) for _ in range(self.each)] for k in (0, 1)}
                elif self.ate >= 0:
                    self.air[self.ate][int(self.ghost.integers(self.each))] = tuple(self.ghost.integers(self.size, size=2))
                f = [(p, k) for k, ps in self.air.items() for p in ps]
            else:
                f = [(p, 1 - k if self.nose == "swapped" else k) for p, k in self.food.items()]
            dr, dc = ((-1, 0), (0, 1), (1, 0), (0, -1))[self.heading]      # ahead; his right is (dc, -dr)
            for side, sg in enumerate((-1, 1)):
                r, c = self.at[0] + .5 * dr + sg * .5 * dc, self.at[1] + .5 * dc - sg * .5 * dr
                for (fr, fc), k in f:
                    n[2 * side + k] += 1 / max(.5, np.hypot(fr - r, fc - c))
        return Obs(np.concatenate([s.ravel(), n]), o.needs, o.done)


class Life:
    """One Bob, one life, one kind of body. The exams are taken by a copy of him, learning off, up to the first bite."""

    def __init__(self, seed, arm, World, set_room, cells="fly"):
        self.seed, self.arm, self.set, self.k = seed, arm, set_room, -1
        self.world, self.test = World(), World()
        self.chance = np.random.default_rng([seed, 98])
        if arm != "random":
            H.lib()
            M.KIND["now"] = M.KINDS[cells]
            self.ag = B.Bob("today", seed)
            assert self.ag.attach(self.world) == 0

    def go(self, steps):
        """Rows: hunger, died, good bite, bad bite."""
        w, rows, dice = self.world, [], self.arm == "random"
        while len(rows) < steps:
            self.k += 1
            self.set(w, self.k % 2)
            o = w.reset(R.room(self.seed, 0, self.k))
            while not o.done and len(rows) < steps:
                a = int(self.chance.integers(3)) if dice else self.ag.act(o)
                x = w.step(a)
                if not dice:
                    self.ag.learn(o, a, x)
                rows.append((w.hunger, x.done and w.hunger >= 1 - 1e-9, w.ate == w.good, w.ate == 1 - w.good))
                o = x
        return np.array(rows, float)

    day, self_now = H.Life.day, H.Life.self_now

    def exam(self, prepare):
        """The food of his first bite (0, 1, -1 none) in 20 rooms and their twins. `prepare(world)` sets the room; the rooms and his dice are the same in every exam."""
        if not hasattr(self, "c"):
            self.c = B.Bob("today", self.seed)
            assert self.c.attach(self.test) == 0
            self.c.learning = False
        c, b, day, out = self.c, self.test, self.day(), []
        for q, w in self.self_now().items():
            for n, a in c.parts(0)[q].items():
                a[...] = w[n]
        prepare(b)
        for k in range(R.ROOMS):
            for t in (False, True):
                for q, v in day[0].items():
                    setattr(c, q, copy.deepcopy(v))
                c.rng.bit_generator.state = copy.deepcopy(day[1])
                b.twin = t
                o = b.reset(R.room(self.seed, 3, k))
                while not o.done and b.ate < 0:
                    o = b.step(c.act(o))
                out.append(b.ate)
        return np.array(out)


def rooms(seed, arm):
    """Part 1. Room 0 and room 1, one life here, one there. Which walls and which food are the first ones is by dice."""
    look, good = R.homes(seed)[0]
    eyes, nose = arm in ("eyes", "both"), {"nose": LOUD, "both": LOUD, "quiet nose": QUIET}.get(arm, 0)

    def set_room(w, i, walls=None, smell=None):
        walls, smell = i if walls is None else walls, i if smell is None else smell
        w.look, w.good = abs(look - walls) if eyes else look, abs(good - i)
        w.smell = np.zeros(2) if smell < 0 else nose * np.eye(2)[abs(look - smell)]
    L = Life(seed, arm, SmellRooms, set_room)
    L.good = good
    return L


def foods(seed, arm):
    """Part 2. One room, one rule."""
    look, good = R.homes(seed)[0]

    def set_room(w, i=0, nose=None):
        w.look, w.good, w.alike = look, good, arm not in ("eyes tell", "both tell")
        w.nose = {"nose tells": "true", "both tell": "true", "wrong nose": "wrong"}.get(arm) if nose is None else nose
    L = Life(seed, arm, SmellFoods, set_room)
    L.good = good
    return L
