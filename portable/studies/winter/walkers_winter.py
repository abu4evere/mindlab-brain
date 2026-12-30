"""Before any Bob: does it pay in the copy with the turning year (worlds/winter.py) to eat beyond being full, and does it pay to do so in autumn only? Walkers written by us, no Bob.
  python walkers_winter.py workers lands colds burns [year]
Four kinds, three of each on every land, all with the nose that knows what is good; a child is what its parent was, nobody learns:
  always   takes every good fruit, also when full             never    leaves a good fruit as long as his hunger is below a meal (.35), so nothing is wasted and nothing becomes fat
  autumn   like always while the days get shorter (midsummer to midwinter), like never in the other half      spring   the other way round
THE RULE, written 30 December 2026 before the first of these sums. The creator: winter "should not be that deadly but harsh". Of the colds .25, .10, 0 the mildest, and with it of the burns 800, 400, 200 the slowest, for which, 8 years, on average over the lands:
  (1) harsh: of the `never` ones alive at the beginning of a winter (the half of the year around midwinter) at least 10 of 100 starve in it;  (2) not that deadly: of the `always` ones at most 10 of 100 do, and at most half as many as of the `never` ones;
  (3) there is something to learn about the season: `autumn` is less hungry than `spring` (mean hunger over the whole year), and fewer of them starve.
If there is none, that is said.
ADDED 30 December, 14:58, still before any Bob: `full` in the place of the year's end (python walkers_winter.py workers lands colds burns year full): the second to fourth kind leave a fruit only when they are really full (hunger under .1), not already when hunger is under a meal. The first form mixed two things up:
who waits until he is hungry is hungrier because he waits, not because he has no fat. And what a Bob feels is hunger times hunger, so that is shown too (x 1000)."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).resolve().parents[1] / "growing")]
from portable.worlds.growing import Ground, Mortal  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402
from portable.worlds.winter import Turning, phase, turning  # noqa: E402
from walkers import nose  # noqa: E402

WHO = ("always", "never", "autumn", "spring")


def ahead(b, a):
    """Would he bite a ripe good fruit with this move?"""
    d, L = STEPS[(b.heading + a - 1) % 4], b.land
    r, c = b.at[0] + d[0], b.at[1] + d[1]
    return 0 <= r < L.laws.size and 0 <= c < L.laws.size and L.kind[r, c] == L.good and L.wait[r, c] <= 0


def walk(b, dice, who, leaves=None):
    a, p = nose(b, dice), phase(b.land.t, b.land.laws)
    stores = who == "always" or who == "autumn" and p < .5 or who == "spring" and p >= .5
    if not stores and b.hunger < (leaves or b.land.laws.meal) and ahead(b, a):
        rest = [x for x in range(3) if not ahead(b, x)]
        return int(dice.choice(rest)) if rest else a
    return a


def live(job):
    seed, laws, steps, leaves = job
    Mortal._obs = lambda self: None
    land, dice = turning(Ground)(seed, 12, laws), np.random.default_rng([seed, 9])
    kind, n = {b.k: WHO[b.k % 4] for b in land.bodies}, len(WHO)
    at = {w: i for i, w in enumerate(WHO)}
    began, starved, hunger, count, full, kids, felt, now = np.zeros(n), np.zeros(n), np.zeros((n, 4)), np.zeros((n, 4)), np.zeros(n), np.zeros(n), np.zeros(n), set()
    for t in range(steps):
        p = phase(land.t, laws)
        if .25 <= p < .25 + 1 / laws.year:
            now = {b.k for b in land.bodies}
            for b in land.bodies:
                began[at[kind[b.k]]] += 1
        land.step([walk(b, dice, kind[b.k], leaves) for b in land.bodies])
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
            kids[at[kind[b.k]]] += 1
        for b in land.bodies:
            i = at[kind[b.k]]
            hunger[i, int(p * 4)] += b.hunger
            count[i, int(p * 4)] += 1
            full[i] += b.fat
            felt[i] += b.hunger ** 2
        for b in land.dead:
            starved[at[kind[b.k]]] += b.why == "hunger" and b.k in now and .25 <= p < .75
        if not land.bodies:
            break
    return began, starved, hunger, count, full, kids, [sum(kind[b.k] == w for b in land.bodies) for w in WHO], felt


if __name__ == "__main__":
    import slope
    a, t0 = sys.argv[1:], time.time()
    other = {k: float(v) for k, v in (x.split("=") for x in a if "=" in x)}                                   # other numbers of the land: meal=.7 waste=0 ripen=800
    a = [x for x in a if "=" not in x]
    year = int(a[4]) if len(a) > 4 else 800
    cells = [(c, u) for c in map(float, a[2].split(",")) for u in map(float, a[3].split(","))]
    with ProcessPoolExecutor(int(a[0])) as ex:
        R = iter(list(ex.map(live, [(s, Turning(size=slope.SIZE, most=slope.MOST, cold=c, burn=u, year=year, **other), 8 * year, .1 if a[5:] == ["full"] else None) for c, u in cells for s in range(int(a[1]))])))
    print(f"{a[1]} lands of {8 * year} steps, a year of {year}", other)
    for c, u in cells:
        X = [next(R) for _ in range(int(a[1]))]
        s = [np.sum([x[i] for x in X], 0) for i in range(8)]
        dead, mean = 100 * s[1] / np.maximum(1, s[0]), 100 * s[2].sum(1) / np.maximum(1, s[3].sum(1))
        d, m = dict(zip(WHO, dead)), dict(zip(WHO, mean))
        lines = (d["never"] >= 10, d["always"] <= 10 and d["always"] <= d["never"] / 2, m["autumn"] < m["spring"] and d["autumn"] < d["spring"])
        print(f"cold {c:g}, burn {u:g}:  the rule {lines}")
        for i, w in enumerate(WHO):
            print(f"    {w:7s} starved in a winter {dead[i]:5.1f} of 100 ({s[0][i]:.0f})   hunger {mean[i]:5.1f} (summer to autumn, autumn, winter, spring: {' '.join(f'{v:.0f}' for v in 100 * s[2][i] / np.maximum(1, s[3][i]))})   felt {1000 * s[7][i] / max(1, s[3][i].sum()):.0f}   fat {s[4][i] / max(1, s[3][i].sum()):.2f}   children {s[5][i]:.0f}   alive at the end {s[6][i]}", flush=True)
    print(f"{time.time() - t0:.0f} s")
