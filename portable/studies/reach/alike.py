"""Can his nose tell a fruit in the ground under him from a ripe fruit right ahead of him? (28 Dec 2026, a check.)
  python alike.py nose            an empty land with one fruit: what he smells in both cases
  python alike.py do seed steps   today's Bobs in a check land: what they do in both cases"""
import sys
import numpy as np
import reach
from reach import growing, long, slope, More, replace, DIR

if sys.argv[1] == "nose":
    growing.Mortal = long.Quick
    for what in ("ripe fruit right ahead", "fruit in the ground under him", "fruit in the ground right ahead", "fruit in the ground right behind"):
        land = long.QuickGround(80, 1, replace(More(), size=slope.SIZE, most=slope.MOST, stones=0))
        land.kind[:], land._near = -1, None
        b = land.bodies[0]
        b.at, b.heading = (30, 30), 1
        d = {"ripe fruit right ahead": 1, "fruit in the ground under him": 0, "fruit in the ground right ahead": 1, "fruit in the ground right behind": -1}[what]
        at = (30, 30 + d)
        if "ripe" in what:
            land.kind[at], land.wait[at] = land.good, 0
        else:
            land.buried[at] = (land.good, 3000, 0)
        land._noses = None
        print(f"{what:34s}", np.round(b._obs().senses, 3))
else:
    seed, steps, N, old = int(sys.argv[2]), int(sys.argv[3]), [], long.QuickGround.step

    def step(self, moves):
        for b, a in zip(self.bodies, moves):
            f = DIR[b.heading]
            to = (b.at[0] + int(f[0]), b.at[1] + int(f[1]))
            ahead = int(self.kind[to] == self.good) if all(0 <= v < self.laws.size for v in to) and self.kind[to] >= 0 and self.wait[to] <= 0 else -1
            x = self.buried.get(b.at)
            N.append((b.t, int(b.pouch < 0), int(a), ahead, -1 if x is None else int(x[0] == self.good), 0 if x is None else self.t - (x[1] - self.laws.keep)))
        return old(self, moves)
    long.QuickGround.step = step
    reach.live("mixed", seed, steps, read=False)
    T, P, A, H, W, S = np.array(N).T
    for late in (0, 500):
        print(f"land {seed}, older than {late} steps, pouch empty; of 100: turn left, straight on, turn right, pouch move")
        for name, m in (("neither", (H < 0) & (W < 0)), ("ripe good fruit right ahead", (H == 1) & (W < 0)), ("good fruit in the ground here", (H < 0) & (W == 1) & (S >= 3)), ("ripe bad fruit right ahead", (H == 0) & (W < 0)), ("bad fruit in the ground here", (H < 0) & (W == 0) & (S >= 3))):
            m = m & (P == 1) & (T >= late)
            print(f"  {name:32s}{m.sum():7d} moments  ", *(f"{100 * (A[m] == a).mean():4.0f}" for a in (0, 1, 2, 3)))
