"""The growing land with animals that run away, a copy with walkers written by us, no Bob (design/portable_brain/hunting_sketch_v1.md): do the animals live on beside hunters, can people who only eat fruit live there too, and does skill pay?
  python prey.py 4 4 12000        workers, lands, steps
THE ANIMAL. It eats the ripe fruits that are bad for people, and their seeds fall where it goes. Full enough it has a young one. It dies of hunger or age. A body within 2 cells frightens it: it steps to the free cell farthest from him,
  but it knows only where he was one step ago (prey_arena.cpp: only that makes hunting a skill). Not frightened it goes to a ripe fruit beside it, else stands or, one step in four, wanders. Whoever steps onto it has caught it and eats.
Walkers: eater (never goes for an animal; if he steps onto one by chance he eats it), runner (an animal within 6 cells: straight at it), knower (the same, but knows the law and thinks 6 steps ahead). A child is what its parent was.
THE AIM (hunting_sketch_v1.md, before this was written): the animals live on beside hunters, and so do people who only eat fruit. Here for `steps` steps, in every land; at the end once for 48,000.
CHOSEN BY US, the first try (12:38, before any run): 20 animals to begin with, hunger 1/300 a step, a fruit gives .35, a young one at 2 gets 1, 3,000 to 6,000 steps of life, a caught animal is a meal of 1.0 (a fruit .35).
SEEN (12:39): with these numbers the animals are gone within 400 steps even where nobody hunts: people step on them by accident (they react late), and who hunts kills them all. Finding fruit from farther, needing less, having young sooner only delays it.
  Tried next (12:39): the land has an edge, and now and then an animal walks in from outside (`comes`), as the wind brings seeds. Beside eaters they live on; hunters catch every one that comes, whether they are skilled or not: in a closed land nobody escapes in the end.
  So (12:41) the edge is open both ways: a frightened animal may run out over it. And it has a habit: of ways equally good it takes the one most to its right. In the arena running straight then catches 9 of 100, knowing the law 50.
  SEEN (12:42, one land each, four rates from 1/200 to 1/25): people who only eat fruit live on; knowers catch about twice as many as runners under every rate. So the same once more with 8 lands (0 to 7, as in people.py) and 12,000 steps, nose=3 cost=1/600, comes 1/25 and 1/50.
  GUESSES for that (12:42): knowers catch at least 1.5 times what runners catch 85%; beside eaters knowers have more children than runners do beside eaters 60%; eaters' people live on in 8 of 8 80%.
  SEEN (12:47, prey_land_out.txt): all three guesses right. Knowers catch 2.5 times what runners catch (31 against 13 and 18 against 7 in 1,000 steps). Beside eaters knowers have 0.93 children a life, the eaters 0.04 and 0.16; runners beside eaters 0.80 against 0.53 and 0.66 against 0.70. Eaters alone live on in 8 of 8.
  Said openly: the animals do not hold out by themselves; where people hunt there are one or two at a time, and it is the open edge that brings new ones.
  LAST CHECK of the aim, 48,000 steps in 8 new lands (8 to 15), eaters alone, knowers alone, half and half, comes 1/50 (there running gains nothing over eating, so only skill pays). GUESSES (12:47): people live on in 8 of 8 lands for eaters 75%, for knowers 75%; animals there at the end in at least 4 of 8 beside knowers 60%; in the mixed lands the eaters are gone in at least 6 of 8 80%.
  SEEN (12:53, prey_long_out.txt): people live on in 8 of 8 alone, eaters and knowers; animals at the end in 4 of 8 beside knowers; eaters gone in 8 of 8 mixed lands. All right. But the bad plants, their food, are nearly gone at the end.
  ONE MORE (12:48): "short" knows the law too, but thinks only 3 steps ahead, as far as Bob imagines. 8 lands, 12,000 steps, comes 1/50, lands 16 to 23: runner, short, knower, eater+short. GUESSES: short catches 1.3 to 2 times what runners catch 60%, less than knowers 90%; beside eaters short have more children 80%.
  SEEN (12:55, prey_short_out.txt): short 14.5 caught in 1,000 steps, runners 6.8, knowers 16.5; beside eaters 0.80 children against 0.45. Three steps are enough.
  AND BY THE NOSE ALONE (13:09): until here the hunters saw the animal. A Bob only smells it, with two nostrils. "nose_runner" and "nose_short" guess from the strength of the animals' smell on both sides where it is; nose_short does not know its habit's last step either. If nobody can hunt by nose, no Bob may be asked to.
  8 lands, 12,000 steps, comes 1/50, lands 24 to 31. GUESSES: nose_short catches at least 1.5 times what nose_runner catches 65%; at least 10 in 1,000 steps 55%; more children than eaters beside them 65%.
  SEEN (13:11, prey_nose_out.txt): all three wrong. By the nose alone, with this simple guess, skill is worth almost nothing: 7.5 caught against 5.8, no more than eaters step on by accident, and no more children than eaters (0.67 and 0.66).
  Is it the nose, or my guess? The guess finds the cell in 4 of 10. "track" (13:11) has the same nose, but remembers: it carries along how likely the animal is in every cell and moves that by the law of its flight. It is about the best anybody could do with this nose.
  Tried in single chases (13:12): with one animal about it finds the cell in 86 of 100 (the simple guess 74), with two 40, with four 25: all animals smell the same, so two are one blur. In this land bodies have half a smell of their own already.
  "owned" (13:12) has the same nose and memory in a land where animals smell by that same law: it follows the one that smells strongest. GUESSES: owned_short at least 10 in 1,000 steps 70%, more children than eaters beside it 70%.
  The same 8 lands: track_short (3 steps ahead), eater+track_short, owned_short, eater+owned_short. GUESSES: track_short catches at least 10 in 1,000 steps 60%; more children than eaters beside it 65%.
  SEEN (13:20, prey_track_out.txt): track_short 13.1 caught, owned_short 13.0; beside eaters 0.79 children against 0.25, and 0.71 against 0.64. All guesses right. A nose that remembers can hunt; a smell of its own for each animal is not needed.
GUESSES (before any run): animals live on in all lands beside eaters 75%, runners 65%, knowers 40%. Eaters' people live on in all lands 85%. In half and half land knowers have more children than eaters 75%, runners more than eaters 45%."""
import ctypes
import os
import subprocess
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "growing")]
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402
from walkers import nose  # noqa: E402

AHEAD = dict(knower=6, short=3)                                             # how many steps they think ahead; Bob imagines 3
LIB = Path(os.environ.get("TEMP", "/tmp")) / ("prey_arena.dll" if sys.platform == "win32" else "prey_arena.so")
SEE, NEAR, BEASTS = 2, 6, dict(first=20, cost=1 / 300, fruit=.35, birth=2.0, gift=1.0, old=(3000, 6000), meal=1.0, nose=1, comes=0.)


def build():
    gxx = "D:/msys64/ucrt64/bin/g++.exe" if sys.platform == "win32" else "g++"
    env = dict(os.environ, PATH=str(Path(gxx).parent) + os.pathsep + os.environ.get("PATH", ""))
    subprocess.run([gxx, "-O3", "-march=native", "-shared", *(["-static"] if sys.platform == "win32" else ["-fPIC"]), "-o", str(LIB), str(HERE / "prey_arena.cpp")], check=True, env=env)


class Beast:
    __slots__ = ("at", "fat", "dies", "belly", "dir")

    def __init__(self, at, fat, dies):
        self.at, self.fat, self.dies, self.belly, self.dir = at, fat, dies, [], 0


class Wild(Ground):
    def __init__(self, seed, bodies, laws):
        self.beasts, self.wild, self.was, self.caught, self.gone = [], np.random.default_rng([seed, 31]), {}, 0, dict(hunger=0, age=0, out=0)
        super().__init__(seed, bodies, laws)
        for _ in range(BEASTS["first"]):
            self.beasts.append(Beast(self.anywhere(self.wild), 1.0, int(self.wild.integers(1, BEASTS["old"][1]))))

    def _new(self, parent, fat):
        real, growing.Mortal = growing.Mortal, Hunter
        try:
            return super()._new(parent, fat)
        finally:
            growing.Mortal = real

    def step(self, moves):
        self.was = {b.k: b.at for b in self.bodies}                         # what an animal knows of the bodies when it moves: where they were before this step
        return super().step(moves)

    def flees(self, x, near, now):
        """Which way a frightened animal goes: farther from where he was (`near`); of ways as good the one most to its right; over the edge it is out of the land. None: it stays."""
        (r, c), best = x.at, (abs(x.at[0] - near[0]) + abs(x.at[1] - near[1]), 0, None)
        for k in range(4):
            to = (r + STEPS[k][0], c + STEPS[k][1])
            if to not in now:
                best = max(best, (abs(to[0] - near[0]) + abs(to[1] - near[1]), 4 - (k - x.dir - 1) % 4, k))
        return best[2]

    def _pass(self):
        super()._pass()
        L, g, n = self.laws, self.wild, self.laws.size
        bodies, now = [self.was.get(b.k, b.at) for b in self.bodies], {b.at for b in self.bodies}
        young, left = [], []
        if g.random() < BEASTS["comes"]:                                    # the land has an edge, and outside there are animals too: now and then one walks in
            k, side = int(g.integers(n)), int(g.integers(4))
            at = ((0, k), (k, n - 1), (n - 1, k), (k, 0))[side]
            if at not in now:
                young.append(Beast(at, BEASTS["gift"], self.t + int(g.integers(*BEASTS["old"]))))
        for x in self.beasts:
            x.fat -= BEASTS["cost"]
            if x.fat <= 0 or self.t >= x.dies:
                self.gone["hunger" if x.fat <= 0 else "age"] += 1
                continue
            r, c = x.at
            free = [(r + i, c + j) for i, j in STEPS if 0 <= r + i < n and 0 <= c + j < n and (r + i, c + j) not in now]
            near = min(bodies, key=lambda b: abs(b[0] - r) + abs(b[1] - c), default=None)
            if near is not None and abs(near[0] - r) + abs(near[1] - c) <= SEE:
                way = self.flees(x, near, now)
                if way is not None:
                    x.dir, x.at = way, (r + STEPS[way][0], c + STEPS[way][1])
                    if not (0 <= x.at[0] < n and 0 <= x.at[1] < n):
                        self.gone["out"] += 1
                        continue
            else:
                w = BEASTS["nose"]                                          # from how far away (steps to walk) it finds a ripe fruit
                R, C = slice(max(0, r - w), r + w + 1), slice(max(0, c - w), c + w + 1)
                ripe = np.argwhere((self.kind[R, C] == 1 - self.good) & (self.wait[R, C] <= 0)) + (R.start, C.start)
                k = int(g.integers(16))
                was = x.at
                d = np.abs(ripe - x.at).sum(1) if len(ripe) else np.ones(1) * 99
                if d.min() <= w and free:
                    to = ripe[int(d.argmin())]
                    x.at = min(free, key=lambda p: abs(p[0] - to[0]) + abs(p[1] - to[1]) + 1e-3 * g.random())
                elif k < 4 and (to := (r + STEPS[k][0], c + STEPS[k][1])) in free:
                    x.at = to
                if x.at != was:
                    x.dir = STEPS.index((x.at[0] - r, x.at[1] - c))
            if self.kind[x.at] == 1 - self.good and self.wait[x.at] <= 0:
                self.wait[x.at] = L.ripen
                x.fat += BEASTS["fruit"]
                x.belly.append(self.t + int(g.integers(*L.belly)))
            for due in [d for d in x.belly if d <= self.t]:
                x.belly.remove(due)
                self.seed_falls(x.at, 1 - self.good)
            if x.fat >= BEASTS["birth"]:
                x.fat -= BEASTS["gift"]
                young.append(Beast(x.at, BEASTS["gift"], self.t + int(g.integers(*BEASTS["old"]))))
            left.append(x)
        self.beasts = left + young


class Hunter(Mortal):
    prey = 0

    def _move(self, a):
        super()._move(a)
        for x in self.land.beasts:
            if x.at == self.at and not self.ended:
                self.land.beasts.remove(x)
                self.land.caught += 1
                self.prey += 1
                self.fat += (1 - self.land.laws.waste) * max(0.0, BEASTS["meal"] - self.hunger)
                self.hunger = max(0.0, self.hunger - BEASTS["meal"])
                break


def where(b):
    """Where the animal seems to be, by the nose alone: the cell that explains best how strongly both nostrils smell animals (every animal like one ripe fruit), and of cells as good the one nearest to where it seemed to be a step ago."""
    land, (r, c), (dr, dc), f = b.land, b.at, STEPS[b.heading], b.land.laws.fall
    if not land.beasts:
        b.seems = None
        return None
    at, S = np.array([x.at for x in land.beasts], float), []
    A, B = np.mgrid[r - NEAR:r + NEAR + 1, c - NEAR:c + NEAR + 1]
    err = np.where((A == r) & (B == c), 99.0, 0.0)
    for sg in (-1, 1):
        y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
        s = (1 / np.maximum(.5, np.hypot(at[:, 0] - y, at[:, 1] - x)) ** f).sum()
        err = err + np.abs(np.log(s * np.maximum(.5, np.hypot(A - y, B - x)) ** f))
    old = getattr(b, "seems", None) or (r + dr, c + dc)
    i = np.unravel_index(np.argmin(np.round(err, 2) + 1e-3 * (np.abs(A - old[0]) + np.abs(B - old[1]))), err.shape)
    b.seems = (int(A[i]), int(B[i])) if err[i] < .7 else None
    return b.seems


class Belief:
    """A nose that remembers and knows the law: how likely the animal is in each cell, and which way it went last. Every step: where can it have gone (the law of its flight, he himself being who frightens it), then what do both nostrils say."""
    def __init__(self, n):
        self.n, self.P, self.was, self.who = n, np.full((n, n, 4), 1 / (4 * n * n)), None, None
        self.A, self.B = np.mgrid[:n, :n]

    def step(self, b, own=False):
        """own: every animal has a smell of its own (as bodies have in this land already), so it follows the one that smells strongest; else all are one sum."""
        land, n, (r, c), (dr, dc), f = b.land, self.n, b.at, STEPS[b.heading], b.land.laws.fall
        beasts = land.beasts
        if own and beasts:
            beasts = [min(beasts, key=lambda q: np.hypot(q.at[0] - r - .5 * dr, q.at[1] - c - .5 * dc))]
            if beasts[0] is not self.who:
                self.who, self.P = beasts[0], np.full_like(self.P, 1 / self.P.size)
        P, new = self.P, np.zeros_like(self.P)
        if self.was is not None:
            y, x = self.was
            afraid = np.abs(self.A - y) + np.abs(self.B - x) <= SEE
            U = P * ~afraid[..., None]
            new += .7 * U
            S = .075 * U.sum(2)
            for k, (i, j) in enumerate(STEPS):
                M = np.zeros((n + 2, n + 2))
                M[1 + i:n + 1 + i, 1 + j:n + 1 + j] = S
                new[..., k] += M[1:-1, 1:-1]
            for u, v in zip(*np.nonzero(afraid)):
                for d in range(4):
                    if P[u, v, d] > 1e-7:
                        best = (abs(u - y) + abs(v - x), 0, None)
                        for k, (i, j) in enumerate(STEPS):
                            if (u + i, v + j) != (r, c):
                                best = max(best, (abs(u + i - y) + abs(v + j - x), 4 - (k - d - 1) % 4, k))
                        if best[2] is None:
                            new[u, v, d] += P[u, v, d]
                        else:
                            i, j = STEPS[best[2]]
                            if 0 <= u + i < n and 0 <= v + j < n:
                                new[u + i, v + j, best[2]] += P[u, v, d]
        else:
            new = P
        new[r, c] = 0
        new = new / max(1e-12, new.sum()) * .98 + .02 / new.size
        self.was = (r, c)
        if not beasts:
            self.P = np.full_like(P, 1 / P.size)
            return None
        at, err = np.array([q.at for q in beasts], float), 0
        for sg in (-1, 1):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            s = (1 / np.maximum(.5, np.hypot(at[:, 0] - y, at[:, 1] - x)) ** f).sum()
            err = err + np.log(s * np.maximum(.5, np.hypot(self.A - y, self.B - x)) ** f) ** 2
        new = new * (np.exp(-err / (2 * .2 ** 2)) + 1e-4)[..., None]
        self.P = new / new.sum()
        u, v, d = np.unravel_index(np.argmax(self.P), self.P.shape)
        return (int(u), int(v)), int(d), float(self.P[max(0, u - 1):u + 2, max(0, v - 1):v + 2].sum())


def walk(b, dice, kind, lib):
    land = b.land
    if kind[:6] in ("track_", "owned_"):
        if not hasattr(b, "belief"):
            b.belief = Belief(land.laws.size)
        w = b.belief.step(b, kind[:6] == "owned_")
        if w and not b.stopped and w[2] > .3 and abs(w[0][0] - b.at[0]) + abs(w[0][1] - b.at[1]) <= NEAR:
            return lib.next_move(*w[0], w[1], *b.at, b.heading, SEE, 3 if kind[6:] == "short" else 6, int(dice.integers(1 << 62)))
        return nose(b, dice)
    if kind[:5] == "nose_" and not b.stopped:
        at = where(b)
        if at and abs(at[0] - b.at[0]) + abs(at[1] - b.at[1]) <= NEAR:
            if kind == "nose_short":
                return lib.next_move(*at, 0, *b.at, b.heading, SEE, 3, int(dice.integers(1 << 62)))
            return int(np.argmin([abs(at[0] - b.at[0] - STEPS[(b.heading + a - 1) % 4][0]) + abs(at[1] - b.at[1] - STEPS[(b.heading + a - 1) % 4][1]) + .01 * dice.random() for a in range(3)]))
        return nose(b, dice)
    if kind != "eater" and land.beasts and not b.stopped:
        r, c = b.at
        x = min(land.beasts, key=lambda q: abs(q.at[0] - r) + abs(q.at[1] - c))
        if abs(x.at[0] - r) + abs(x.at[1] - c) <= NEAR:
            if kind in AHEAD:
                return lib.next_move(*x.at, x.dir, r, c, b.heading, SEE, AHEAD[kind], int(dice.integers(1 << 62)))
            far = []
            for a in range(3):
                i, j = STEPS[(b.heading + a - 1) % 4]
                far.append(abs(x.at[0] - r - i) + abs(x.at[1] - c - j) + .01 * dice.random())
            return int(np.argmin(far))
    return nose(b, dice)


def live(job):
    seed, who, steps, change = job
    BEASTS.update(change)
    lib = ctypes.CDLL(str(LIB))
    lib.next_move.argtypes = [ctypes.c_int] * 8 + [ctypes.c_uint64]
    Mortal._obs = lambda self: None                                          # walkers feel nothing; saves time
    land, dice = Wild(seed, 12, More()), np.random.default_rng([seed, 9])
    kinds = who.split("+")
    kind = {b.k: kinds[b.k % len(kinds)] for b in land.bodies}
    people, beasts, done = [], [], {k: [0, 0, 0] for k in kinds}             # lives, children, animals caught
    for t in range(steps):
        if land.bodies:
            land.step([walk(b, dice, kind[b.k], lib) for b in land.bodies])
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
        for b in land.dead:
            for i, v in enumerate((1, b.children, b.prey)):
                done[kind[b.k]][i] += v
        if not land.bodies:
            break
        if (t + 1) % (steps // 6) == 0:
            people.append([sum(kind[b.k] == k for b in land.bodies) for k in kinds])
            beasts.append(len(land.beasts))
    pad = 6 - len(people)
    return dict(people=people + [[0] * len(kinds)] * pad, beasts=beasts + [0] * pad, done=done, n=land.caught, caught=1000 * land.caught / max(1, land.t), full=land.full, good=100 * (land.kind == land.good).mean(), bad=100 * (land.kind == 1 - land.good).mean(), gone=land.gone)


if __name__ == "__main__":
    if not LIB.exists() or LIB.stat().st_mtime < (HERE / "prey_arena.cpp").stat().st_mtime:
        build()
    t, workers, lands, steps = time.time(), int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
    change = {k: eval(v) for k, v in (x.split("=") for x in sys.argv[5:])}    # other numbers for the animals, as nose=3 cost=1/600
    first = int(change.pop("land", 0))                                       # the first land's number, as land=8
    arms = sys.argv[4].split(",") if len(sys.argv) > 4 else ["eater", "runner", "knower", "eater+runner", "eater+knower"]
    print(f"{lands} lands, {steps} steps, 12 first ones; six counts on the way, means over lands   " + str({**BEASTS, **change}))
    with ProcessPoolExecutor(workers) as ex:
        R = iter(ex.map(live, [(s, who, steps, change) for who in arms for s in range(first, first + lands)]))
        for who in arms:
            X = [next(R) for _ in range(lands)]
            P, B, ks = np.array([x["people"] for x in X]), np.array([x["beasts"] for x in X]), who.split("+")
            print(f"{who:14s} animals " + " ".join(f"{v:4.0f}" for v in B.mean(0)) + f"  alive in {(B[:, -1] > 0).sum()} of {lands}   people " + "   ".join(f"{k} " + " ".join(f"{v:3.0f}" for v in P[:, :, i].mean(0)) for i, k in enumerate(ks))
                  + f"  live on in {(P[:, -1].sum(1) > 0).sum()}   caught in 1,000 steps {np.mean([x['caught'] for x in X]):.1f}   children a life " + " ".join(f"{k} {np.sum([x['done'][k][1] for x in X]) / max(1, np.sum([x['done'][k][0] for x in X])):.2f}" for k in ks)
                  + f"   animals gone: hunger {sum(x['gone']['hunger'] for x in X)} age {sum(x['gone']['age'] for x in X)} out {sum(x['gone']['out'] for x in X)} caught {np.sum([x['n'] for x in X])}   good plants {np.mean([x['good'] for x in X]):.0f} bad {np.mean([x['bad'] for x in X]):.0f} of 100 cells   limit {sum(x['full'] for x in X)}", flush=True)
    print(f"{time.time() - t:.0f} s")
