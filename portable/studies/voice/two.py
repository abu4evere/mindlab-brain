"""A copy with a voice: two bodies, one hard fruit that opens only for two, one sound. (design/portable_brain/voice_v1.md; the creator, 30 December 2026: "yes build the voice copy after smell test, ask council first", and "Yes" to the one new law here: a closed hard fruit is noticed only from close by.)
The laws of this room, the same for both bodies:
  hard      one closed fruit lies somewhere, in the way like a wall. Walking against it is a push: one more crack; every step one crack heals; at 3 it bursts (shell.py). So one alone never opens it, two in two steps. Nowhere is written "two"
  shell     NEW: closed, it is smelled only from `NEAR` cells away or less; burst, its two pieces lie within 2 cells around for 50 steps, smell of the same as everywhere, and are a meal each for whoever walks there. The next closed fruit lies somewhere else at once
  voice     NEW, a fourth move: he does not walk in this step and makes a sound; the step costs what any step costs. Both hear it in this step, louder on the side that is nearer, weaker with distance by the same law as smells. It does not tell who called. He hears himself
Bodies smell all the time, as in the growing land. Nobody is told that there is another, what a sound is for, or that a fruit needs two.
  python two.py rooms      walkers of ours in both places: does calling pay, does coming pay, in these laws?"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.body import Obs  # noqa: E402
from portable.worlds.seeds import KINDS, STEPS, Dweller, Land, Laws  # noqa: E402

SIZE, NEAR, CRACKS, PIECES, LIE, PATIENCE = int(os.environ.get("ROOM", 15)), int(os.environ.get("NEAR", 2)), 3, 2, 50, 60
LAWS = Laws(size=SIZE, start=0.0, wind=0.0, rest=1 / 200, ripen=10 ** 9)
far = lambda a, b: max(abs(a[0] - b[0]), abs(a[1] - b[1]))
walk_ = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])


class Two(Land):
    def __init__(self, seed, near=NEAR, laws=LAWS, reach=("now", "now")):
        """`reach`: when the other's voice reaches the first and the second body: "now", "late" (the same calls, each 100 to 300 steps later, from where he is then) or "never"."""
        super().__init__(seed, "none", 1, laws)
        self.reach, self.due, self.wait_, self.alone = reach, [set(), set()], np.random.default_rng([seed, 83]), None
        self.seed, self.near, self.play, self.log, self.cracks = seed, near, np.random.default_rng([seed, 81]), [], 0
        unit = lambda v: v / np.linalg.norm(v)
        every = unit(np.random.default_rng([seed, 8]).random(KINDS))
        self.scent = [unit(every + unit(np.random.default_rng([seed, 8, 1 + n]).random(KINDS))) for n in range(2)]
        self.bodies = [Voice(self, 0), Voice(self, 1)]
        for k, b in enumerate(self.bodies):
            b.reset(k)
        self.lay()

    def lay(self):
        """The next closed fruit: anywhere where nothing is, five cells or more from both."""
        while True:
            q = tuple(int(x) for x in self.play.integers(1, SIZE - 1, size=2))
            if self.kind[q] < 0 and all(far(q, b.at) >= 5 for b in self.bodies):
                self.hard, self.cracks, self.since = q, 0, self.t
                return

    def hears(self, k):
        """Does the other's voice reach body k in this step?"""
        return self.reach[k] == "now" and self.bodies[1 - k].loud or self.t in self.due[k]

    def _pass(self):
        super()._pass()
        for k in (0, 1):
            self.due[k].discard(self.t - 1)
            if self.bodies[1 - k].loud and self.reach[k] == "late":
                self.due[k].add(self.t + int(self.wait_.integers(100, 301)))
        if self.cracks >= CRACKS:
            r, c = self.hard
            around = [q for i in range(-2, 3) for j in range(-2, 3) if (i or j) and 0 <= (q := (r + i, c + j))[0] < SIZE and 0 <= q[1] < SIZE and self.kind[q] < 0 and all(b.at != q for b in self.bodies)]
            for k in self.play.permutation(len(around))[:PIECES]:
                self._plant(around[k], self.good, 0, left=LIE)
            self.log.append([self.t, self.t - self.since])
            self.lay()
        elif self.cracks:
            self.cracks -= 1
        gone = (self.kind >= 0) & (self.wait > 0)                            # an eaten piece is gone for good
        if gone.any():
            self.kind[gone], self._near = -1, None


class Voice(Dweller):
    n_senses = 2 * KINDS + 3

    def reset(self, seed):
        self.loud, self.pushed = False, False
        o = super().reset(seed)
        while self.at == getattr(self.land, "hard", None) or any(b is not self and b.at == self.at for b in getattr(self.land, "bodies", ())):
            self.at = self.land.anywhere(self._dice)
        return self._obs() if o is not None else None

    def _move(self, a):
        L, h = self.land, (self.heading + a - 1) % 4
        self.loud = a == 3
        self.pushed = a < 3 and (self.at[0] + STEPS[h][0], self.at[1] + STEPS[h][1]) == L.hard
        if self.pushed:                                                     # as against a wall
            L.cracks += 1
            self.heading, self.t, self.hunger, self.ate, self.stopped = h, self.t + 1, min(1.0, self.hunger + L.laws.hunger_rate), -1, 1.0
            self.ended = self.hunger >= 1 - 1e-9
        else:
            super()._move(a)

    def _obs(self):
        L = self.land
        if not hasattr(L, "hard"):
            return None
        air, ear, f = self.smells() @ L.pattern, np.zeros(2), L.laws.fall
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            near = lambda q: 1 / max(.5, np.hypot(q[0] - y, q[1] - x)) ** f
            if L.near == 0 or far(L.hard, self.at) <= L.near:
                air[side] += near(L.hard) * L.pattern[L.good]
            if L.alone is not None:                                         # an exam: a sound from an empty place, no matter who is where
                ear[side] += near(L.alone)
            for k, (b, s) in enumerate(zip(L.bodies, L.scent)):
                if b is not self:
                    air[side] += near(b.at) * s
                if b.loud if b is self else L.hears(1 - k):
                    ear[side] += near(b.at)
        return Obs(np.concatenate([air.ravel(), ear, (self.stopped,)]), np.array([self.hunger]), self.ended)


class Walker:
    """A body moved by us. It knows what we know, not more than its senses could tell: the closed fruit only from near, a call only when it is made, the other's place always.
    calls: at a closed fruit while the other is not near, every third step ("no", "fruit", or a chance a step: at any moment)
    comes: "no", "call" goes to where a call came from, "always" goes to the other, "still" goes to a body that has not moved for 5 steps"""
    def __init__(self, land, k, calls="no", comes="no"):
        self.land, self.b, self.o, self.calls, self.comes = land, land.bodies[k], land.bodies[1 - k], calls, comes
        self.d, self.goal, self.heard, self.waited, self.done, self.still, self.last, self.seen = np.random.default_rng([land.seed, 82, k]), None, None, 0, None, 0, None, None

    def to(self, q):
        b, L, best = self.b, self.land, []
        for a in range(3):
            h = STEPS[(b.heading + a - 1) % 4]
            n = (b.at[0] + h[0], b.at[1] + h[1])
            wall = not (0 <= n[0] < SIZE and 0 <= n[1] < SIZE) or n == self.o.at or (n == L.hard and q != L.hard)
            best.append(walk_(n, q) + 50 * wall + .3 * self.d.random())
        return int(np.argmin(best))

    def move(self):
        b, o, L = self.b, self.o, self.land
        self.still = self.still + 1 if o.at == self.last else 0
        self.last = o.at
        if L.hears(b.k) and self.comes == "call":
            self.heard = o.at
        if type(self.calls) is float and self.d.random() < self.calls:
            return 3
        if self.seen != L.hard:                                             # another one now
            self.seen, self.done, self.waited, self.heard = L.hard, None, 0, None
        p = L.ripe()
        if len(p):                                                          # pieces: first of all he eats
            return self.to(tuple(p[int(np.argmin([walk_(q, b.at) for q in p]))]))
        if self.done != L.hard and far(L.hard, b.at) <= max(L.near, SIZE * (L.near == 0)):
            if walk_(L.hard, b.at) == 1:
                self.waited += 1
                if self.waited > PATIENCE:
                    self.done, self.waited, self.goal = L.hard, 0, None    # enough of it: he goes somewhere else first
                if self.calls == "fruit" and self.waited % 3 == 1 and far(o.at, L.hard) > 2:
                    return 3
            return self.to(L.hard)
        if self.heard:
            if walk_(self.heard, b.at) <= 1:                                # beside him the fruit is near enough to be smelled, if there is one
                self.heard = None
            else:
                return self.to(self.heard)
        if self.comes == "always" or self.comes == "still" and self.still >= 5 and walk_(o.at, b.at) > 3:
            return self.to(o.at)
        if self.goal is None:
            self.goal = L.anywhere(self.d)
        elif walk_(self.goal, b.at) <= 1:
            self.goal, self.done, self.waited = L.anywhere(self.d), None, 0
        return self.to(self.goal)


def meet(seed, one, two, steps=3_000, near=NEAR, reach=("now", "now")):
    """Two walkers: meals each in 1,000 steps, hunger felt by the first, calls of 100 steps."""
    was, Voice._obs = Voice._obs, lambda self: None
    try:
        land = Two(seed, near, reach=reach)
        w, eaten, felt, calls, starved = [Walker(land, 0, *one), Walker(land, 1, *two)], np.zeros(2), 0.0, np.zeros(2), 0
        for _ in range(steps):
            land.step([x.move() for x in w])
            for k, b in enumerate(land.bodies):
                eaten[k] += b.ate == 1
                calls[k] += b.loud
                if b.ended:
                    starved += k == 0
                    b.hunger, b.ended = .3, False
            felt += land.bodies[0].hunger ** 2
        return [*(1000 * eaten / steps), 1000 * felt / steps, *(100 * calls / steps), starved, 1000 * len(land.log) / steps]
    finally:
        Voice._obs = was


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print(f"{n} rooms {SIZE} x {SIZE}, closed fruit noticed from {NEAR} cells, 3,000 steps. The first one's meals in 1,000 steps; hunger felt; starved; fruits opened in 1,000 steps; calls of 100 steps (first, second)")
    for name, one, two in (("nobody calls, both search", ("no", "no"), ("no", "no")), ("he follows the other", ("no", "always"), ("no", "no")), ("he goes to who stands still", ("no", "still"), ("no", "no")),
                           ("THE OTHER CALLS; he does not care", ("no", "no"), ("fruit", "no")), ("... he follows him", ("no", "always"), ("fruit", "no")), ("... he goes to who stands still", ("no", "still"), ("fruit", "no")), ("... he comes to calls", ("no", "call"), ("fruit", "no")), ("... he comes, calls at any moment", ("no", "call"), (.03, "no")),
                           ("THE OTHER COMES; he never calls", ("no", "no"), ("no", "call")), ("... he calls at a fruit", ("fruit", "no"), ("no", "call")), ("... he calls at any moment", (.03, "no"), ("no", "call")), ("... he calls every third step", (.33, "no"), ("no", "call")),
                           ("both call and come", ("fruit", "call"), ("fruit", "call")), ("smelled from everywhere, nobody calls", ("no", "no"), ("no", "no"))):
        if len(sys.argv) > 2 and not (sys.argv[2] == "a") == (name[0] in "nhs." and "call" not in name.split(",")[0] or name.startswith("THE OTHER CALLS")):
            continue
        r = np.array([meet(s, one, two, near=0 if name.startswith("smelled") else NEAR) for s in range(n)])
        m = r.mean(0)
        print(f"  {name:38s} {m[0]:5.1f} (error {r[:, 0].std(ddof=1) / n ** .5:.1f})   felt {m[2]:4.0f}   starved {m[5]:.1f}   opened {m[6]:5.1f}   calls {m[3]:.1f}, {m[4]:.1f}", flush=True)
