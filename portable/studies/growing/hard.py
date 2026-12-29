"""Strength adds: a fruit too hard for one body. Does it pay to push at it, when anybody may eat what falls out? Walkers written by us, no Bob; a sum to think with, no change of the land (design/portable_brain/roundtable_need_2026-12-28.md).
  python hard.py 3 6 12000        workers, lands, steps
  The land is the growing land (31 x 31, 12 first ones), and in one of 100 cells stands a tree with one hard fruit. A ripe hard fruit is in the way like a wall. Walking against it is a push: +1. Every step the shell heals by 1 (never below 0).
  So one body alone never gets on, two who push in the same steps do. At 3 it bursts, and `worth` good fruits lie in the cells around, for anybody; they rot after 200 steps. The next hard fruit is ripe after 400 steps.
Two kinds of walkers in one land, half and half, children are like their parent: the loner (goes for good fruit, also for pieces that lie about) and the pusher (the same, but goes to hard fruits as well, pushes `wait` times, then lets hard fruits be for 100 steps).
GUESSES (28 Dec, 19:12, before the first run): pushers have more children than loners with wait 10 30%, with wait 40 45%, worth 8 and wait 40 55%. Loners eat at least a quarter of the pieces 85%.
  Out (19:16): pushers have half as many children again to twice as many, and take over nearly all lands.
  python hard.py 3 4 12000 work    the council's objection: who pushes alone never learns that pushing helps. So here (ChatGPT's thought) shells differ, 1 to 120 pushes thrown by dice (most are thin), and heal half a push a step: one alone can do it, two are three times as quick.
  Beside it walkers who know nothing of hard fruits and only bump into them, in both lands: how often does a fruit burst by accident?
GUESSES (19:17, before it ran): pushers more children than loners 80%; of shells of 40 and more at least half are opened by two or more 60%; by accident fewer than 5 a land in the first kind 85%, more than 50 with thin shells 75%.
  Out (19:18): knowing helps no more when shells differ (0.16 against 0.19 children); by accident 1 a land in the first kind, 4 with thin shells.
  python hard.py 3 4 12000 fall    my answer to that: a ripe hard fruit left alone bursts by itself, by the land's own law of the wind (1 of 1,500 a step), so that everybody finds food there now and then.
  "none know" as before; "like the smell": they know nothing of pushing, but have learned that it smells of food there, go there and bump into it.
GUESS (19:20, before it ran): of those who like the smell, two or more open at least 10 a land by accident 50%."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402
from types import SimpleNamespace  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).parent)]
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402

WORK = "work" in sys.argv or os.environ.get("WORK") == "1"
if WORK:
    os.environ["WORK"] = "1"
FALL = "fall" in sys.argv or os.environ.get("FALL") == "1"
if FALL:
    os.environ["FALL"] = "1"
WAYS = ((4, 40, "hard", "none know"), (4, 40, "hard", "like the smell"), (4, 40, "hard", "half")) if FALL else ((4, 40, "work", "half"), (4, 40, "hard", "none know"), (4, 40, "work", "none know")) if WORK else ((4, 10, "hard", "half"), (4, 40, "hard", "half"), (8, 40, "hard", "half"))                                          # worth, wait, shells, who knows


class Hard(Ground):
    def __init__(self, seed, bodies, laws, worth, shells):
        d, n = np.random.default_rng([seed, 21]), laws.size
        self.trees = {(int(c) // n, int(c) % n): [int(d.integers(400)), 0, 3, set()] for c in d.permutation(n * n)[:n * n // 100]}     # cell -> steps until ripe, cracks
        self.pieces, self.worth, self.burst, self.dice, self.shells, self.log = {}, worth, 0, d, shells, []
        for q in self.trees.values():
            q[2] = self.shell()
        super().__init__(seed, bodies, laws)

    def shell(self):
        return 3 if self.shells == "hard" else int(np.exp(self.dice.uniform(0, np.log(121))))

    def _pass(self):
        super()._pass()
        for at, q in self.trees.items():
            if q[0] > 0:
                q[0] -= 1
            elif q[1] >= q[2] or FALL and self.dice.random() < self.laws.wind:
                self.burst += 1
                self.log.append((q[2], len(q[3]) if q[1] >= q[2] else 0))
                q[:] = [400, 0, self.shell(), set()]
                around = [(at[0] + i, at[1] + j) for i in range(-2, 3) for j in range(-2, 3) if 0 <= at[0] + i < self.laws.size and 0 <= at[1] + j < self.laws.size and (at[0] + i, at[1] + j) not in self.trees]
                for k in self.dice.permutation(len(around))[:self.worth]:
                    self.pieces[around[k]] = self.t + 200
            else:
                q[1] = max(0, q[1] - (1 if self.shells == "hard" else .5))
                if q[1] == 0:
                    q[3].clear()
        for p in [p for p, end in self.pieces.items() if end <= self.t]:
            del self.pieces[p]


class Walker(Mortal):
    pushed, tired, got = 0, 0, 0

    def _obs(self):
        return None

    def _move(self, a):
        h = (self.heading + a - 1) % 4
        to = (self.at[0] + STEPS[h][0], self.at[1] + STEPS[h][1])
        q = self.land.trees.get(to)
        wall = a < 3 and q is not None and q[0] <= 0
        if wall:
            q[1] += 1
            q[3].add(self.k)
            self.land.bodies.append(SimpleNamespace(at=to, ended=False))    # in the way, as a body would be
        super()._move(a)
        if wall:
            self.land.bodies.pop()
        elif self.at in self.land.pieces:
            del self.land.pieces[self.at]
            self.got += 1
            self._swallow(self.land.good)


def go(b, dice, pusher, wait):
    land, (dr, dc), (r, c) = b.land, STEPS[b.heading], b.at
    near = {a: (r + STEPS[(b.heading + a - 1) % 4][0], c + STEPS[(b.heading + a - 1) % 4][1]) for a in range(3)}
    hard = [a for a, p in near.items() if p in land.trees and land.trees[p][0] <= 0]
    b.tired = max(0, b.tired - 1)
    if pusher and hard and not b.tired:
        b.pushed += 1
        if b.pushed >= wait:
            b.pushed, b.tired = 0, 100
        return hard[0]
    b.pushed = 0
    if hard and not land.blind:                                             # it is in the way: around it
        return int(dice.choice([a for a in range(3) if a not in hard] or [0]))
    if b.stopped:
        return int(dice.choice((0, 2)))
    s = b.smells()
    v = s[:, land.good] - .5 * s[:, 1 - land.good]
    lie = [(p, 1.) for p in land.pieces] + ([(p, 1.) for p, q in land.trees.items() if q[0] <= 0] if land.likes or pusher and not b.tired else [])
    if lie:
        P = np.array([p for p, _ in lie], float)
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            v[side] += (1 / np.maximum(.25, (P[:, 0] - y) ** 2 + (P[:, 1] - x) ** 2)).sum()
    if abs(v[0] - v[1]) < .02:
        return 1 if dice.random() < .8 else int(dice.integers(3))
    return 0 if v[0] > v[1] else 2


def live(job):
    seed, (worth, wait, shells, who), steps = job
    growing.Mortal = Walker
    land, dice = Hard(seed, 12, More(), worth, shells), np.random.default_rng([seed, 9])
    land.blind, land.likes = who != "half", who == "like the smell"
    kind, N, many = {b.k: 0 if land.blind else b.k % 2 for b in land.bodies}, np.zeros((2, 6)), []   # body-steps, good bites from plants, children, hunger, starved, pieces
    for t in range(steps):
        if not land.bodies:
            break
        before = {b.k: b.got for b in land.bodies}
        land.step([go(b, dice, kind[b.k], wait) for b in land.bodies])
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
            N[kind[b.k], 2] += 1
        for b in land.dead:
            N[kind[b.k], 4] += b.why == "hunger"
        for b in land.bodies:
            N[kind[b.k]] += 1, b.ate == 1, 0, b.hunger, 0, b.got - before.get(b.k, 0)
        many.append(len(land.bodies))
    j = [kind[b.k] for b in land.bodies]
    return N, land.burst, np.mean(many[-steps // 4:]) if len(many) == steps else 0, np.mean(j) if j else np.nan, land.log


if __name__ == "__main__":
    t, w, n, steps = time.time(), *map(int, sys.argv[1:4])
    with ProcessPoolExecutor(w) as ex:
        R = list(ex.map(live, [(s, k, steps) for k in WAYS for s in range(420, 420 + n)]))
    print(f"{n} lands, {steps} steps; loners | pushers\n{'worth, wait, shells, who knows':>32s}{'bodies at the end':>19s}{'pushers, % at the end, land by land':>40s}{'burst / land':>14s}{'children / 1000 steps':>24s}{'good bites / 1000':>20s}{'pieces / 1000':>17s}{'starved / 1000':>17s}{'hunger %':>12s}")
    for i, k in enumerate(WAYS):
        r = R[i * n:(i + 1) * n]
        N = sum(x[0] for x in r)
        q = 1000 * N / N[:, :1]
        say = " ".join("  -" if np.isnan(x[3]) else f"{100 * x[3]:3.0f}" for x in r)
        print(f"{str(k):>32s}{np.mean([x[2] for x in r]):19.1f}{say:>40s}{np.mean([x[1] for x in r]):14.0f}{q[0, 2]:14.3f} |{q[1, 2]:6.3f}{q[0, 1]:12.2f} |{q[1, 1]:6.2f}{q[0, 5]:9.2f} |{q[1, 5]:6.2f}{q[0, 4]:9.3f} |{q[1, 4]:6.3f}{q[0, 3] / 10:6.0f} |{q[1, 3] / 10:3.0f}")
        G = [g for x in r for g in x[4]]
        for lo, hi in ((1, 4), (4, 40), (40, 121)) if k[2] == "work" else ((3, 4),):
            g = [who for T, who in G if lo <= T < hi]
            print(f"{'':32s} shells of {lo} to {hi - 1} pushes: {len(g) / n:.0f} burst a land, {100 * np.mean([w > 1 for w in g]) if g else np.nan:.0f} of 100 by two or more, {100 * np.mean([w == 0 for w in g]) if g else np.nan:.0f} by themselves")
    print(f"{time.time() - t:.0f} s")
