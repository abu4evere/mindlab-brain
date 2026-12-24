"""Look 7 (24 Dec 2026): two selves in one room, each speaks only about what he knows. Same Bobs and houses as look 4. Not a test, no rule.
  python voices_look.py 6          Bobs 4024-4047
  python voices_look.py 6 again    24 other Bobs, 4000-4023, with one more rule added after the first table was seen: who hears nothing says nothing (look 8)

At home there are X and Y (3,000 steps), in B X and Y are the other way round and V and W are new (6,000 steps). Then he comes home and V and W are there too.
Two voices: his old self hears only the senses that ever said something at home; the one who came back from B hears only the others. Both imagine as always, the scores of each move are added, the best sum is done.
Which senses ever said something at home is all that is noted: 48 times yes or no. Learning is off in the exams."""
import copy
import os
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import bring_look as K

H, R = K.H, K.R
ROOMS = (("old foods", K.OLD), ("new foods", K.NEW), ("all four", K.BOTH))
ARMS = ("the old self, hears everything", "the old self, unknown senses silent", "the one back from B (today's Bob)", "two voices, each only what he knows", "two voices, both hear everything", "two voices, the wrong way round", "new foods at home, never away", "random moves")
AGAIN = "again" in sys.argv or os.environ.get("VOICES") == "again"  # the workers read it from here
if AGAIN:
    os.environ["VOICES"] = "again"
if AGAIN:
    ARMS += ("two voices, who hears nothing says nothing",)


class Player:
    """A copy of a Bob, learning off, who says how good each first move looks to him."""

    def __init__(self, L):
        self.day = L.day()
        c = self.c = H.brain.Bob("today", L.seed)
        assert c.attach(L.test) == 0
        c.learning = False
        w = L.self_now()
        for q in H.ALL:
            for n, a in c.parts(0)[q].items():
                a[...] = w[q][n]
        c.plan_fn = self.note

    def note(self, z, n, emb, m, v, needs, bonus, cfg, rng):
        self.said = self.c.scores(z, needs, [0.0] * n)
        return 0, 0

    def wake(self):
        for q, v in self.day[0].items():
            setattr(self.c, q, copy.deepcopy(v))

    def hear(self, o, mask):
        self.c.act(H.Obs(o.senses * mask, o.needs, o.done))
        return self.said


def exam(L, players, masks, kinds, dice, quiet=False):
    b, out = L.test, []
    b.kinds = kinds
    for k in range(R.ROOMS):
        for t in (False, True):
            for p in players:
                p.wake()
            (b.look, b.good), b.twin = L.houses[0], t
            o, r, n = b.reset(R.room(L.seed, 3, k)), -1, 0
            while not o.done and r < 0:
                if players:
                    s = [p.hear(o, m) for p, m in zip(players, masks)]
                    s = sum(x for x, m in zip(s, masks) if not quiet or (o.senses * m).any())
                    a = int(s.argmax())
                    for p in players:
                        p.c.prev_action = a
                else:
                    a = int(dice.integers(3))
                o, n = b.step(a), n + 1
                if b.ate >= 0:
                    r = int(b.right(b.ate))
            out.append((r, n))
    return np.array(out)


def bob(seed):
    L = K.Life(seed)
    film = L.live(0, 0, K.HOME, K.OLD)
    knows = np.any([f[0] for f in film] + [film[-1][3]], 0).astype(float)
    old = Player(L)
    L.live(1, 1, K.AWAY, K.BOTH)
    back, all_ = Player(L), np.ones(48)
    N = K.Life(seed)
    N.live(0, 0, K.HOME, K.OLD)
    N.live(0, 2, K.AWAY, K.BOTH)
    stay, dice = Player(N), np.random.default_rng([seed, 31])
    who = (([old], [all_]), ([old], [knows]), ([back], [all_]), ([old, back], [knows, 1 - knows]), ([old, back], [all_, all_]), ([old, back], [1 - knows, knows]), ([stay], [all_]), ([], [])) + ((([old, back], [knows, 1 - knows], True),) if AGAIN else ())
    return np.array([[exam(L, *w[:2], kinds, dice, *w[2:]) for _, kinds in ROOMS] for w in who]), int(knows.sum())


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X, n = zip(*ex.map(bob, range(4000, 4024) if AGAIN else range(4024, 4048)))
    X = np.array(X)
    B = np.array([[[H.balance(e) for e in a] for a in x] for x in X])
    print(f"{len(X)} Bobs, exams at home, 40 rooms each, three kinds of room. Balance = good minus bad first bites per 100 rooms. Senses that ever spoke at home: {min(n)} to {max(n)} of 48.")
    print(f"   {'':42s}" + "".join(f"{name:24s}" for name, _ in ROOMS) + "old and new, middle    no bite")
    for i, name in enumerate(ARMS):
        print(f"   {name:42s}" + "".join(f"{H.show(H.interval(B[:, i, e])):24s}" for e in range(3)) + f"{H.show(H.interval(B[:, i, :2].mean(1))):23s}" + " / ".join(f"{100 * np.mean(X[:, i, e, :, 0] == -1):.0f}" for e in range(3)))
    for a, b in ((3, 1), (3, 2), (3, 4), (3, 6)) + (((8, 0), (8, 1), (8, 2), (8, 3), (8, 6)) if AGAIN else ()):
        print(f"   {ARMS[a]}, minus {ARMS[b]}: middle of old and new {H.show(H.interval((B[:, a, :2] - B[:, b, :2]).mean(1)))}, all four {H.show(H.interval(B[:, a, 2] - B[:, b, 2]))}")
