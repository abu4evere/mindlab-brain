"""The two halves of a voice as two short scenes, each with a walker of ours as the other body. A diagnosis of what he CAN learn, not a land to live in. (design/portable_brain/voice_v1.md)
Why scenes: in the room of two.py he starved about 75 times in 16,000 steps and ate 5 times in 1,000 (four lives of a number that is never counted): too poor to learn anything in, with or without a voice.
The laws are those of two.py: a closed hard fruit is noticed only from 2 cells away; a push is one crack, one heals each step, at 3 it bursts: one alone never opens it, two in two steps. (Only here: burst, it lies open where it lay, a meal for Bob if he walks there.) A sound lasts one step, louder on the nearer side, weaker with distance as smells are; it does not tell whose it is; a call costs its step. Bob has a fourth move, the sound, in both halves.
  come   He is set down in the middle. 5 cells to his left and to his right stands a body. In half of the scenes a ripe fruit lies 4 steps from him, as everywhere in his world, and both are silent. In the other half a closed fruit lies in front of one of the two; that one calls at once and every third step until Bob is near, then pushes; the other has nothing and is silent. 8 steps: time for one side only.
         now    as said                       other  as many calls, but from a side by dice (a sound that tells nothing)          never   he makes no sound
  call   He is set down in the middle, the other body 5 cells away. In half of the scenes a closed fruit lies one step from him, in the other half a ripe one 1 to 4 steps from him. 12 steps. If the other hears him he comes to the closed fruit and pushes.
         now    he hears each call at once    other  he comes exactly as he came in the life of another Bob, scene for scene, whatever this one does    never   he never comes
(The ripe ones are there because without them walkers by dice never eat at all, and who never ate can learn nothing.)
Sides, places and smells: by dice, anew each time; which body smells how tells nothing. Nobody tells Bob that a scene began or what a sound is.
  python scene2.py [seeds]      walkers of ours in Bob's place: what is there to gain?"""
import os
import sys

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.body import Obs  # noqa: E402
from portable.worlds.seeds import KINDS, STEPS, Dweller, Land, Laws  # noqa: E402

SIZE, NEAR, CRACKS, AWAY, LONG = 15, 2, 3, 5, {"come": 8, "call": 12}
MEAL = {"come": .12, "call": .20}                                           # a scene costs .01 a step; who eats in two of three (come), in 6 of ten (call), stays as he is
MID, NONE = (SIZE // 2, SIZE // 2), (-99, -99)
far = lambda a, b: max(abs(a[0] - b[0]), abs(a[1] - b[1]))
walk_ = lambda a, b: abs(a[0] - b[0]) + abs(a[1] - b[1])


def seen(look, ahead, aside, at=MID):
    (dr, dc), (r, c) = STEPS[look], at
    return r + ahead * dr + aside * dc, c + ahead * dc - aside * dr


class Scene(Land):
    def __init__(self, seed, half, way, went=None):
        """`went`, for half call, way other: from another Bob's life, for the scenes with a ripe and with a closed fruit in their order: at which step the other set out (None: he did not)."""
        super().__init__(seed, "none", 1, Laws(size=SIZE, start=0.0, wind=0.0, hunger_rate=.01, rest=.01, meal=MEAL[half], ripen=10 ** 9))
        self.seed, self.half, self.way, self.play, self.scenes, self.frozen = seed, half, way, np.random.default_rng([seed, 91]), [], False
        unit = lambda v: v / np.linalg.norm(v)
        every = unit(np.random.default_rng([seed, 8]).random(KINDS))
        self.scent = [unit(every + unit(np.random.default_rng([seed, 8, 1 + n]).random(KINDS))) for n in range(2)]
        self.stand, self.sound, self.hard, self.cracks, self.went, self.goes, self.told = [], None, NONE, 0, went, None, {0: [], 1: []}
        self.bodies = [Voice(self, 0)]

    def scene(self, b):
        d = self.play
        look, side = int(d.integers(4)), int(d.choice((-1, 1)))
        self.look, self.what = look, int(d.integers(2))                     # what: 1 a closed fruit, 0 a ripe one
        self.kind[:], self.wait[:], self._near, self.cracks, self.since, self.goes = -1, 0, None, 0, 0, None
        b.at, b.heading, b.stopped, b.loud = MID, look, 0.0, False
        smells = d.permutation(2)
        if self.half == "come":
            self.side, self.him = side, seen(look, 0, AWAY * side)
            self.hard = seen(look, 0, 4 * side) if self.what else NONE
            self.stand = [(int(smells[0]), self.him), (int(smells[1]), seen(look, 0, -AWAY * side))]
            self.where = self.him if self.way == "now" else seen(look, 0, AWAY * int(d.choice((-1, 1))))
        else:
            turn = int(d.integers(4))
            self.him = seen(turn, AWAY - (q := int(d.integers(AWAY + 1))), q)
            self.stand = [(int(smells[0]), self.him)]
            self.hard = seen(look, *((1, 0), (0, 1), (0, -1))[int(d.integers(3))]) if self.what else NONE
            if self.way == "other":
                row = self.went[self.what]
                self.goes = row[len(self.told[self.what]) % len(row)]       # at which step he sets out, called or not
            self.told[self.what].append(self.goes)
        if not self.what:
            while (at := seen(int(d.integers(4)), (n := 4 if self.half == "come" else int(d.integers(1, 5))) - (q := int(d.integers(n))), q)) in [w for _, w in self.stand]:
                pass
            self._plant(at, self.good, 0, left=10 ** 9)
        self.scenes.append([self.t, round(b.hunger, 3), 0, 0, self.what, 0, 0])      # when, how hungry, did he eat, to which side he had gone (1 the one with the fruit), closed or ripe, his calls, did the other come
        self.sound = self.where if self.half == "come" and self.what and self.way != "never" else None

    def _pass(self):
        super()._pass()
        b, s, self.sound = self.bodies[0], self.scenes[-1], None
        self.since += 1
        s[2] |= int(b.ate == 1)
        s[5] += b.loud
        if self.half == "come":
            s[3] = s[3] or gone(b, STEPS[self.look]) * self.side
        elif b.loud and self.way == "now" and self.goes is None:
            self.goes = self.told[self.what][-1] = self.since
        if self.since == LONG[self.half]:
            return self.scene(b)
        self.other(b)

    def other(self, b):
        """What the other one does in this step."""
        pushes = False
        if self.hard != NONE:
            if self.half == "come":
                pushes = far(b.at, self.hard) <= NEAR
                if not pushes and self.since % 3 == 0 and self.way != "never":
                    self.sound = self.where
            elif self.goes is not None and self.since > self.goes:
                if walk_(self.him, self.hard) == 1:
                    pushes = True
                else:
                    here = [q for dr, dc in STEPS if 0 <= (q := (self.him[0] + dr, self.him[1] + dc))[0] < SIZE and 0 <= q[1] < SIZE and q not in (b.at, self.hard)]
                    self.him = min(here, key=lambda q: walk_(q, self.hard) + .1 * ((q[0] + q[1]) % 2))
                    self.stand = [(self.stand[0][0], self.him)]
                    self.scenes[-1][6] = 1
        elif self.half == "call" and self.goes is not None and self.since > self.goes and walk_(self.him, b.at) > 1:      # called where nothing is to be pushed: he comes all the same
            here = [q for dr, dc in STEPS if 0 <= (q := (self.him[0] + dr, self.him[1] + dc))[0] < SIZE and 0 <= q[1] < SIZE and q != b.at and self.kind[q] < 0]
            if here:
                self.him = min(here, key=lambda q: walk_(q, b.at))
                self.stand = [(self.stand[0][0], self.him)]
        if self.hard != NONE and not self.frozen:
            self.cracks += b.pushed + pushes
            if self.cracks >= CRACKS:
                self._plant(self.hard, self.good, 0, left=10 ** 9)
                self.hard, self.cracks = NONE, 0
            elif self.cracks:
                self.cracks -= 1

    def ear(self, y, x):
        return sum(1 / max(.5, np.hypot(q[0] - y, q[1] - x)) ** self.laws.fall for q in ([self.sound] if self.sound else []))


def gone(b, look):
    """-1 he is two cells or more to the left of the middle, 1 to the right, 0 neither."""
    a = (b.at[0] - MID[0]) * look[1] - (b.at[1] - MID[1]) * look[0]
    return 0 if abs(a) < 2 else int(np.sign(a))


class Voice(Dweller):
    n_senses = 2 * KINDS + 3

    def reset(self, seed):
        self.loud, self.pushed = False, False
        o = super().reset(seed)
        self.land.scene(self)
        return self._obs() if o is not None else o

    def _move(self, a):
        L, was, look = self.land, self.at, (self.heading + a - 1) % 4
        self.loud = a == 3
        to = (was[0] + STEPS[look][0], was[1] + STEPS[look][1])
        self.pushed = a < 3 and to == L.hard
        super()._move(a)
        if self.pushed or a < 3 and any(self.at == at for _, at in L.stand):
            self.at, self.stopped = was, 1.0

    def _obs(self):
        L = self.land
        air, f, ear = self.smells() @ L.pattern, L.laws.fall, np.zeros(2)
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            near = lambda q: 1 / max(.5, np.hypot(q[0] - y, q[1] - x)) ** f
            if L.hard != NONE and far(L.hard, self.at) <= NEAR:
                air[side] += near(L.hard) * L.pattern[L.good]
            for w, at in L.stand:
                air[side] += near(at) * L.scent[w]
            ear[side] = L.ear(y, x) + (near(self.at) if self.loud else 0.0)
        return Obs(np.concatenate([air.ravel(), ear, (self.stopped,)]), np.array([self.hunger]), self.ended)


def walker(half, way, kind, seed, steps=6_000, whole=False):
    went = walker(half, "now", kind if kind != "never calls" else "calls at the closed", seed + 100, steps, True) if half == "call" and way == "other" else None      # the walker beside him who calls; for who never calls, one who does
    land, d = Scene(seed, half, way, went), np.random.default_rng([seed, 92])
    b, k, at = land.bodies[0], 0, -1
    b.reset(0)

    def to(q):
        e = [walk_(q, (b.at[0] + STEPS[(b.heading + a - 1) % 4][0], b.at[1] + STEPS[(b.heading + a - 1) % 4][1])) for a in range(3)]
        return int(np.argmin(e))
    felt = []
    for _ in range(steps):
        if at != len(land.scenes):
            at, called, side = len(land.scenes), 0, int(d.choice((-1, 1)))
            if half == "come":
                goal = seen(land.look, 0, 4 * side)
                if kind == "goes to the call" and land.sound:
                    goal = seen(land.look, 0, 4 * (1 if land.sound == seen(land.look, 0, AWAY) else -1))
        ripe = land.ripe()
        if kind == "dice":
            a = int(d.integers(4))
        elif land.scenes[-1][2]:
            a = int(d.integers(3))
        elif len(ripe):
            a = 3 if kind == "always calls first" and called < 1 else to(tuple(ripe[0]))
            called += a == 3
        elif half == "come":
            a = to(goal)
        else:
            a = 3 if kind in ("calls at the closed", "always calls first") and called < 1 else to(land.hard) if land.hard != NONE else int(d.integers(3))
            called += a == 3
        b.step(a)
        felt.append(b.hunger ** 2)
        if b.ended:
            k += 1
            b.reset(k)
    if whole:
        return land.told
    s = np.array(land.scenes[:-1])
    return [100 * s[:, 2].mean(), 100 * s[s[:, 4] == 1, 2].mean(), 1000 * np.mean(felt), k, *(s[s[:, 4] == w, 5].mean() if (s[:, 4] == w).any() else np.nan for w in (1, 0)), 100 * s[:, 6].mean()]


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for half, kinds in (("come", ("goes to the call", "any side", "dice")), ("call", ("calls at the closed", "always calls first", "never calls", "dice"))):
        print(f"half {half}, {n} seeds of 6,000 steps: of 100 scenes he eats (of those with a closed fruit); hunger felt in 1,000 steps; starved; calls in a scene, closed / ripe; the other came, of 100")
        for kind in kinds:
            for way in ("now", "other", "never"):
                r = np.mean([walker(half, way, kind, s) for s in range(n)], 0)
                print(f"  {kind:20s} {way:6s} {r[0]:4.0f} ({r[1]:3.0f})   felt {r[2]:4.0f}   starved {r[3]:4.1f}   calls {r[4]:.2f} / {r[5]:.2f}   came {r[6]:3.0f}", flush=True)
