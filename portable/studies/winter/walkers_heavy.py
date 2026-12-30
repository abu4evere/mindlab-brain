"""The land where fat is heavy (worlds/winter.py, `weight`; design/portable_brain/heavy_fat_v1.md): what is there to learn in it? Walkers written by us, no Bob.
  python walkers_heavy.py workers lands weight[,weight] cold burn [first land]
Twelve kinds, one of each on every land, a child is what its parent was, nobody learns; when the last of a kind has died a new one comes. All know what is good and go to it when they are not full. Full (hunger under .1) they differ:
  busy    goes on as if hungry                 rests    stands still
  smells  goes on only if a ripe good fruit is within 4 cells of him
  trend   goes on only if there has been more of it around him in the last 50 steps than in the last 300 (ChatGPT's: he reacts to getting more and getting less, and knows no year)
  from .000 ... .875   goes on in the half of the year that begins there (0 midsummer, .25 the middle of autumn, .5 midwinter, .75 the middle of spring) and stands still in the other
Which half of the year is the best is chosen on the even lands and measured on the odd ones, else the best of eight would look good by luck.
The question: does the best calendar feel less hunger than the best of the four who have none, and does he starve less?"""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).resolve().parents[1] / "growing")]
from portable.worlds.growing import Ground, Mortal  # noqa: E402
from portable.worlds.winter import Turning, phase, turning  # noqa: E402
from walkers import nose  # noqa: E402

WHO = ["busy", "rests", "smells", "trend"] + [f"from {k / 8:.3f}" for k in range(8)]
YEAR, YEARS, FULL = 800, 9, .1


def around(b):
    L, (r, c) = b.land, b.at
    q = slice(max(0, r - 4), r + 5), slice(max(0, c - 4), c + 5)
    return int(((L.kind[q] == L.good) & (L.wait[q] <= 0)).sum())


def goes(b, who):
    if who < 2:
        return who == 0
    if who == 2:
        return around(b) > 0
    if who == 3:
        n = around(b)
        b.fast, b.slow = (x + (n - x) / k for x, k in ((getattr(b, "fast", n), 50), (getattr(b, "slow", n), 300)))
        return b.fast > b.slow
    return (phase(b.land.t, b.land.laws) - (who - 4) / 8) % 1 < .5


def live(job):
    """For each kind: steps lived, hunger, hunger squared, fat, starved, steps walked, children, good fruits; the first year is not counted."""
    seed, laws = job
    Mortal._obs = lambda self: None
    land, dice = turning(Ground)(seed, len(WHO), laws), np.random.default_rng([seed, 9])
    kind, S = {b.k: b.k for b in land.bodies}, np.zeros((len(WHO), 8))
    for t in range(YEAR * YEARS):
        moves = []
        for b in land.bodies:
            on = goes(b, kind[b.k])
            moves.append(nose(b, dice) if on or b.hunger >= FULL else 3)
        them = list(land.bodies)
        land.step(moves)
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
        if t >= YEAR:
            for b, a in zip(them, moves):
                S[kind[b.k]] += 1, b.hunger, b.hunger ** 2, b.fat, b.ended and b.why == "hunger", a < 3, 0, b.ate == 1
            for b in land.born:
                S[kind[b.k], 6] += 1
        for k in set(range(len(WHO))) - {kind[b.k] for b in land.bodies}:     # the last of a kind is gone: a new one comes, else only the lucky ones would be counted
            if (b := land._new(None, laws.gift)):
                kind[b.k] = k
    return S


def mean(S):
    return S / np.maximum(1, S[:, :1])


if __name__ == "__main__":
    import slope
    a, t0 = sys.argv[1:], time.time()
    first, lands = int(a[5]) if len(a) > 5 else 0, int(a[1])
    with ProcessPoolExecutor(int(a[0])) as ex:
        W = [float(x) for x in a[2].split(",")]
        R = iter(list(ex.map(live, [(s, Turning(size=slope.SIZE, most=slope.MOST, cold=float(a[3]), burn=float(a[4]), year=YEAR, weight=w)) for w in W for s in range(first, first + lands)])))
    for w in W:
        X = np.array([next(R) for _ in range(lands)])
        m = mean(X.sum(0))
        print(f"\nweight {w:g}, midwinter {a[3]}, fat gone in {a[4]}, {lands} lands from {first}, {YEARS - 1} years counted")
        for i, n in enumerate(WHO):
            print(f"  {n:10s} hunger {100 * m[i, 1]:5.1f}   felt {1000 * m[i, 2]:5.0f}   starved a year {YEAR * m[i, 4]:.3f}   fat {m[i, 3]:.2f}   walks {100 * m[i, 5]:3.0f} of 100   good fruits in 100 steps {100 * m[i, 7]:.2f}   children {X[:, i, 6].sum():.0f}")
        odd = [k for k in range(lands) if (first + k) % 2]
        even = [k for k in range(lands) if k not in odd]
        c, d = (1000 * mean(X[q].sum(0))[:, 2] for q in (even, odd))
        cal, no = 4 + int(np.argmin(c[4:])), int(np.argmin(c[:4]))
        per = [1000 * (mean(X[k])[cal, 2] - mean(X[k])[no, 2]) for k in odd if X[k][cal, 0] and X[k][no, 0]]
        e = np.std(per, ddof=1) / len(per) ** .5 if len(per) > 1 else np.nan
        print(f"  chosen on the even lands: {WHO[cal]} and {WHO[no]}; on the odd ones they feel {d[cal]:.0f} and {d[no]:.0f} ({100 * (d[cal] / d[no] - 1):+.0f} of 100); land by land {np.mean(per):+.0f} (error {e:.0f}, {len(per)} lands)")
    print(f"{time.time() - t0:.0f} s")
