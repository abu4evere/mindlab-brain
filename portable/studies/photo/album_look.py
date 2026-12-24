"""A second look for the next draft (23 Dec 2026): does he find the right old self without being told? Not a test, no rule.

  python album_look.py 6

Chosen before this run: he walks back from now and opens the first (youngest) copy whose days look like this room; if none does, he stays as he is.
"Looks like it": the room is at least as alike to the days of that piece as the least alike LOW% of these days are to the rest. LOW = 5 is played; 1, 10 and 25 are only counted.
Seeds 4000-4011 were used for the first look (copies_look.py); 4012-4023 are fresh for this one and are the ones to read."""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from copies_look import ALL, Look
from run_photo import P, R
from analyse_houses import interval, show

LOWS = (1, 5, 10, 25)


def bob(seed):
    H = Look(seed, 15_000)
    now, me, home = H.self_now(), len(H.whole), H.first // P.PIECE
    piece, C = H.runs // P.PIECE, H.cells
    there = [b for b in np.unique(piece) if (piece == b).sum() >= 10]
    limit = {}
    for b in there:
        c = C[piece == b]
        limit[b] = np.percentile((c @ c.sum(0) - 24) / (len(c) - 1), LOWS)
    out, new = [], []
    for d in (0, 1):
        for t in (0, 1):
            for k in range(R.ROOMS):
                e = H.eye(H.see(d, t, k)[0])[0]
                fit = {b: (C[piece == b] @ e).mean() >= limit[b] for b in there}
                back = [next((b for b in there[::-1] if fit[b][i]), -1) for i in range(len(LOWS))]  # -1: no copy fits, he stays as he is
                if d == 1:  # a new place: what if he had only ever lived in house A?
                    new.append([any(fit[b][i] for b in there if b < home) for i in range(len(LOWS))])
                b = back[1]
                w = now if b < 0 or b >= me else H.whole[b]
                out.append((d, *back, H.room(w, d, t, k), H.room(now, d, t, k), H.room(H.whole[home - 1] if d == 0 else now, d, t, k)))
    return np.array(out), np.mean(new, 0), home, me


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = list(ex.map(bob, range(4000, 4024)))
    for name, Y in (("4000-4011", X[:12]), ("4012-4023, fresh", X[12:])):
        print(name)
        for i, low in enumerate(LOWS):
            f = lambda d, g: 100 * np.mean([np.mean(g(x[x[:, 0] == d][:, 1 + i], h, m)) for x, _, h, m in Y])  # noqa: E731, B023
            print(f"   limit {low:2d}%: in A a copy from home {f(0, lambda b, h, m: (b >= 0) & (b < h)):3.0f}%, one of the last three from home {f(0, lambda b, h, m: (b >= h - 3) & (b < h)):3.0f}%, none fits {f(0, lambda b, h, m: b < 0):3.0f}%;"
                  f" in B himself or one of the last three {f(1, lambda b, h, m: (b < 0) | (b >= m - 3)):3.0f}%, a copy from home {f(1, lambda b, h, m: (b >= 0) & (b < h)):3.0f}%;"
                  f" a house he never saw taken for home {100 * np.mean([n[i] for _, n, *_ in Y]):3.0f}%")
        for j, way in ((6, "walks back, 5%"), (7, "himself now"), (8 - 0, "told")):
            j = {"walks back, 5%": 5, "himself now": 6, "told": 7}[way]
            v = np.array([[100 * (np.mean(x[x[:, 0] == d][:, j] == 1) - np.mean(x[x[:, 0] == d][:, j] == 0)) for d in (0, 1)] for x, *_ in Y])
            print(f"   balance, {way:15s} home {show(interval(v[:, 0]))}  B {show(interval(v[:, 1]))}")
