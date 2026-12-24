"""A look for the next draft (old copies of himself, 23 Dec 2026). 12 of the old Bobs only (4000-4011). Not a test, no rule.

  python copies_look.py 6

He lives as in step 1. Every 1,000 steps a copy of him is put away. On the day he comes home a copy is opened for every exam room, learning off, up to the first bite.
Two questions: WHICH copy (by the picture, by dice, or told by us), and HOW MUCH of him (only his know-how, or all of him with the senses)."""
import copy
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import run_photo as Q
from run_photo import P, R
from analyse_houses import interval, show

ALL = R.SENSES + R.KNOWHOW
RULES = ("now", "told: last copy of the house", "dice: any copy", "count (as in part 1)", "mean: most alike", "young: youngest of the alike")


class Look(Q.Home):
    def live(self, part, k, house):
        self.whole = getattr(self, "whole", [])
        ag, w = self.ag, self.world
        (w.look, w.good), w.twin, n = house, False, 0
        o = w.reset(R.room(self.seed, {0: 0, 3: 1, 8: 2}[part], k))
        while not o.done:
            a = ag.act(o)
            x = w.step(a)
            ag.learn(o, a, x)
            o, n, self.n = x, n + 1, self.n + 1
            if self.n % P.PIECE == 0:
                self.whole.append(self.self_now())
        return n

    def self_now(self):
        return {q: {i: v.copy() for i, v in self.ag.parts(0)[q].items()} for q in ALL}

    def room(self, w, d, t, k):
        """First bite in one room: 1 good, 0 bad, -1 none."""
        c, b = self.c, self.test
        self.give(c, w, ALL)
        for q, v in self.day[0].items():
            setattr(c, q, copy.deepcopy(v))
        c.rng.bit_generator.state = copy.deepcopy(self.day[1])
        o = self.see(d, t, k)[1]
        while not o.done:
            o = b.step(c.act(o))
            if b.ate >= 0:
                return int(b.ate == b.good)
        return -1


def bob(seed):
    H = Look(seed, 15_000)
    now, me = H.self_now(), len(H.whole)
    selves = H.whole + [now]
    piece, told = H.runs // P.PIECE, (H.first // P.PIECE - 1, me)  # the last copy that is all from home; himself now
    there, dice, out, size = np.unique(piece), np.random.default_rng([seed, 11]), [], sum(v.size for q in ALL for v in now[q].values())
    for d in (0, 1):
        for t in (0, 1):
            for k in range(R.ROOMS):
                like = H.cells @ H.eye(H.see(d, t, k)[0])[0]
                p = P.pick(P.PHOTO, H.runs, np.random.default_rng([seed, 7, P.PHOTO, (d + 1) * 1000 + (t + 1) * 100 + k]), H.first, H.end, like=like)
                n = np.bincount(p // P.PIECE, minlength=me + 1)
                mean = np.array([like[piece == b].mean() for b in there])
                pick = (me, told[d], int(dice.integers(me + 1)), int(np.flatnonzero(n == n.max())[-1]), int(there[mean.argmax()]), int(there[mean > mean.mean()][-1]))
                done = {}
                for r, i in enumerate(pick):
                    i = min(i, me)
                    for form, w in enumerate((selves[i] | {q: now[q] for q in R.SENSES}, selves[i])):
                        if (i, form) not in done:
                            done[i, form] = H.room(w, d, t, k)
                        out.append((r, form, d, i, (i < H.first // P.PIECE) == (d == 0), done[i, form]))
    return np.array(out), size, sum(v.size for q in R.KNOWHOW for v in now[q].values())


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = list(ex.map(bob, range(4000, 4012)))
    print(f"{len(X)} old Bobs; all of him {X[0][1]:,} numbers, his know-how {X[0][2]:,}. Balance of first bites, 40 rooms per house. Bobs drawn whole.")
    for r, name in enumerate(RULES):
        for form in (0, 1):
            v, s = [], []
            for x, *_ in X:
                y = x[(x[:, 0] == r) & (x[:, 1] == form)]
                v.append([100 * (np.mean(y[y[:, 2] == d][:, 5] == 1) - np.mean(y[y[:, 2] == d][:, 5] == 0)) for d in (0, 1)])
                s.append([100 * np.mean(y[y[:, 2] == d][:, 4]) for d in (0, 1)] + [np.median(y[y[:, 2] == d][:, 3]) for d in (0, 1)] + [100 * np.mean(y[y[:, 2] == d][:, 5] == -1) for d in (0, 1)])
            v, s = np.array(v), np.mean(s, 0)
            print(f"   {name:30s} {('know-how', 'all of him')[form]:10s} home {show(interval(v[:, 0])):24s} B {show(interval(v[:, 1])):24s} right house opened {s[0]:3.0f}% / {s[1]:3.0f}%, middle copy {s[2]:4.0f} / {s[3]:4.0f}, no bite {s[4]:3.0f}% / {s[5]:3.0f}%")
