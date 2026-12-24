"""The third look for the next draft (23 Dec 2026): one old self per place instead of thirty by the calendar. Not a test, no rule. 24 old Bobs not used for the first two looks (4024-4047).

  python selves_look.py 6

Every copy that is put away gets a small album: 100 views of its own 1,000 steps, drawn by dice. Two questions:
1. When he puts a copy away, can he see whether these days are days in a place he already knows? (album against album)
2. When he wakes up in a room, does ONE look open the right self, if there are only two: the last one from home and himself now?"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from copies_look import Look
from run_photo import P, R
from analyse_houses import interval, show


class Album(Look):
    def live(self, part, k, house):
        ag, act = self.ag, self.ag.act
        self.seen = getattr(self, "seen", [])
        ag.act = lambda o: (self.seen.append(np.r_[o.senses, o.needs]), act(o))[1]
        try:
            return super().live(part, k, house)
        finally:
            del ag.act


def bob(seed):
    H = Album(seed, 15_000)
    now, home, X, dice = H.self_now(), H.first // P.PIECE, H.eye(np.array(H.seen)), np.random.default_rng([seed, 12])
    me = len(H.whole)
    A = np.array([X[b * P.PIECE + dice.choice(P.PIECE, 100, replace=False)] for b in range(me)])
    S = np.array([[(a @ b.T).mean() if a is not b else ((a @ a.T).sum() - 2400) / 9900 for b in A] for a in A])
    r = S / np.sqrt(np.outer(S.diagonal(), S.diagonal()))
    old, new = np.arange(me) < home, np.arange(me) * P.PIECE >= H.first
    up = np.triu(np.ones((me, me), bool), 1)
    pairs = [r[up & np.outer(old, old)], r[up & np.outer(new, new)], r[up & (np.outer(old, new) | np.outer(new, old))]]
    out = []
    for d in (0, 1):
        for t in (0, 1):
            for k in range(R.ROOMS):
                e = H.eye(H.see(d, t, k)[0])[0]
                a, b = (A[home - 1] @ e).mean(), (A[-1] @ e).mean()
                w = H.whole[home - 1] if a > b else now
                out.append((d, (a > b) == (d == 0), H.room(w, d, t, k), H.room(now, d, t, k), H.room(H.whole[home - 1], d, t, k)))
    return pairs, np.array(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = list(ex.map(bob, range(4024, 4048)))
    print("1. How alike are two albums? (1 = as alike as each is to itself)")
    for i, name in enumerate(("both from home", "both from B", "one from home, one from B")):
        v = np.concatenate([p[i] for p, _ in X])
        print(f"   {name:26s} lowest {v.min():.2f}, 1% {np.percentile(v, 1):.2f}, middle {np.median(v):.2f}, 99% {np.percentile(v, 99):.2f}, highest {v.max():.2f}")
    print("2. One look, two selves")
    for d in (0, 1):
        y = [x[x[:, 0] == d] for _, x in X]
        s = np.array([100 * np.mean(v[:, 1]) for v in y])
        print(f"   in {'AB'[d]}: the right self opened {show(interval(s))}%, lowest Bob {s.min():.0f}%")
        for j, name in ((3, "himself now"), (2, "opened by one look"), (4, "always the old self")):
            v = np.array([100 * (np.mean(z[:, j] == 1) - np.mean(z[:, j] == 0)) for z in y])
            print(f"      balance, {name:20s} {show(interval(v))}")
