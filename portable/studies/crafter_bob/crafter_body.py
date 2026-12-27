"""Crafter (Hafner 2021, the game as it is, version 1.8.3) as a body for the portable Bob (design/portable_brain/crafter_looks_v1.md). The game's own files are not changed; only the picture is not drawn, because nobody looks at it.
What he feels, plain numbers without names, 150 of them:
  128  eight lines of sight, straight and slanting, as far as the game shows (4 cells to the sides, 3 up and down): what the line hits first, one of 16 kinds, 1 / distance. Free ground hides nothing. He sees nothing behind what he hits, and nobody tells him where water or food is
    3  the ground right in front of him (grass, sand, path)
    4  which way he looks
   13  the numbers of the game's own display: health and what he carries (/ 9)
    2  daylight, asleep
What he needs, as in all his worlds 0 = fine and 1 = worst: food, drink, energy, exactly as the game counts them. Dead = all three at their worst, the same law as a crash in Snake. Health is only a number to him; nobody says that it matters.
What he can do: the 17 moves of the game, without names. The game's points (22 achievements) are counted for us; he never gets them."""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path += [str(HERE.parents[2] / "exam_crafter" / ".venv" / "Lib" / "site-packages"), str(HERE.parents[2] / "crafter_packages")]   # last in line: numpy stays ours; the second is for Azure
import crafter  # noqa: E402
from crafter import constants, objects  # noqa: E402
from portable.body import Body, Obs  # noqa: E402

KINDS = ("water", "stone", "tree", "lava", "coal", "iron", "diamond", "table", "furnace", "cow", "zombie", "skeleton", "arrow", "plant", "ripe plant", "end of the world")
AT, GROUND = {k: i for i, k in enumerate(KINDS)}, ("grass", "sand", "path")
LINES = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))
FACING = ((-1, 0), (1, 0), (0, -1), (0, 1))
THINGS = [k for k in constants.items if k not in ("food", "drink", "energy")]
CLASS = {objects.Cow: "cow", objects.Zombie: "zombie", objects.Skeleton: "skeleton", objects.Arrow: "arrow"}
ACHIEVEMENTS = list(constants.achievements)


WORLDS = HERE.parents[1] / "output" / "crafter_worlds"
KEPT = (objects.Cow, objects.Zombie, objects.Skeleton)


class Blind(crafter.Env):
    """The same game without drawing. Making a world takes the game seconds, so worlds are made once by its own code (worlds.py) and read from the disk; what moves in them afterwards goes by dice of this life."""
    def _obs(self):
        return None

    def open(self, number, dice):
        k, w = np.load(WORLDS / f"{number}.npz"), self._world
        w.reset(seed=dice)
        self._step, self._unlocked = 0, set()
        self._update_time()
        self._player = objects.Player(w, (w.area[0] // 2, w.area[1] // 2))
        self._last_health = self._player.health
        w._mat_map[...] = k["ground"]
        w.add(self._player)
        for kind, x, y in k["living"].tolist():
            w.add(KEPT[kind](w, (x, y)) if kind == 0 else KEPT[kind](w, (x, y), self._player))


class CrafterBody(Body):
    n_senses, n_needs, n_actions = 8 * len(KINDS) + 3 + 4 + len(THINGS) + 2, 3, len(constants.actions)

    def __init__(self, life=10_000):
        self.life, self.env, self.done, self.why = life, None, True, None

    def reset(self, seed):
        """seed = (which world, dice of this life); one number: a world made now, slow."""
        if isinstance(seed, tuple):
            self.env = self.env or Blind(seed=0, length=self.life)
            self.env.open(*seed)
        else:
            self.env = Blind(seed=int(seed), length=self.life)
            self.env.reset()
        self.p, self.done, self.why = self.env._player, False, None
        return self._obs()

    def step(self, a):
        if self.done:
            raise RuntimeError("the life has ended")
        self.env._sem_view = lambda: None                                   # not needed, and slow
        _, _, self.done, _ = self.env.step(int(a))
        self.why = None if not self.done else "dead" if self.p.health <= 0 else "time"
        return self._obs()

    def _kind(self, pos):
        material, obj = self.env._world[pos]
        if material is None:
            return "end of the world"
        if obj is not None and obj is not self.p:
            return CLASS.get(type(obj)) or ("ripe plant" if getattr(obj, "ripe", False) else "plant")
        return material

    def _obs(self):
        p, x = self.p, np.zeros(self.n_senses)
        px, py = int(p.pos[0]), int(p.pos[1])
        for k, (dx, dy) in enumerate(LINES):
            for d in range(1, (3 if dy else 4) + 1):
                what = self._kind((px + d * dx, py + d * dy))
                if what not in GROUND:
                    x[k * len(KINDS) + AT[what]] = 1 / d
                    break
        n = 8 * len(KINDS)
        front = self._kind((px + p.facing[0], py + p.facing[1]))
        if front in GROUND:
            x[n + GROUND.index(front)] = 1
        x[n + 3 + FACING.index(tuple(int(v) for v in p.facing))] = 1
        x[n + 7:n + 7 + len(THINGS)] = [p.inventory[t] / 9 for t in THINGS]
        x[-2], x[-1] = float(self.env._world.daylight), float(p.sleeping)
        needs = np.ones(3) if self.why == "dead" else np.array([(9 - p.inventory[k]) / 9 for k in ("food", "drink", "energy")])
        return Obs(x, needs, self.done)

    def achieved(self):
        return [int(p > 0) for p in (self.p.achievements[a] for a in ACHIEVEMENTS)]
