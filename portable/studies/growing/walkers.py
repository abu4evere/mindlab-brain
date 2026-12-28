"""The seeds land with walkers written by us, no Bob: can one live there, and can one starve?
  python walkers.py laws          the numbers of the land are chosen here, and only by this: a nose that knows what is good lives well, random moves mostly starve, the wild land neither dies nor fills up.
                                  Only with the rule "dice": whether gardens grow is not looked at while choosing
  python walkers.py gardens 2 1,4 random,nose,settler   afterwards, with the chosen numbers: the rules side by side
Walkers: random; nose (knows both smells and which is good, goes to the stronger side); homebody (the same nose, but he turns back when he is more than 3 cells from where his life began).
CHOSEN (27 Dec, 21:49, from `laws`, before `gardens` was ever run): a fruit ripens in 800 steps, 15 x 15. The nose lives (hunger 22, starves once in 2,600 steps), random moves starve every 250 steps. With 200 or 400 even random moves live.
GUESSES for `gardens` (21:49): homebody, rule "here": good plants near him at least 1.5 times those near any cell, under "dice" about 1; he starves less under "here" than under "dice". nose: about 1 under every rule, because he goes everywhere.
  random: about 1. Four in one land: all starve more than one alone; the homebody's garden is smaller, because others eat in it.
SEEN with 15 x 15, one walker (21:49, 8 lands, before any Bob): "none" is no fair twin: an eater without seeds empties the land and starves. The nose lives under both others. The homebody has 1.45 times more good plants near him, but the land is so small that the seeds of ONE eater
  fill it up to the shade's limit under any rule: there is no room for a garden to differ from the rest. So the land must be larger than what one eater can fill. `sizes` tries 23 and 31, nothing else changed. This choice is made with walkers, after seeing them, so that a garden is POSSIBLE; whether Bob makes one is not known.
GUESSES for `sizes` (21:53): the wild parts stay near 7 plants of 100 cells; homebody "here" 2.5 times more good plants near him than near any cell, "dice" 1; he starves less than half as often under "here".
SEEN (21:52, 6 lands each): mostly wrong. Homebody near him / near any cell: 1.8 (23) and 1.6 (31) under "here", 1.4 and 1.3 under "dice"; he starves as often under both (4 to 5 of 1,000 steps). Reason, by counting: he needs 14 good fruits in 1,000 steps; 49 cells around his home,
  even full to the shade's limit (3 of 10 cells), bear about 13. So here no garden could ever feed anybody. And his home moves with every death, so he never sows the same place for long.
`gardens`: therefore ripen 400 and wind 1/1500: by counting, a full garden of 49 cells bears about 23 good fruits in 1,000 steps (feeds one, not two), the wild land about 3 on the same cells (feeds nobody who stays). A garden is worth it, and too small for many. Size 31.
  New walker "settler": he has one place in the land, also after a death. When he is not hungry (below .5) he goes back there when he is more than 3 cells away; when he is hungry he goes wherever his nose leads. That is all: he knows nothing about seeds.
GUESSES (21:55): settler, last third, good plants near him / near any cell: "here" 2, "dice" 1.1. He is less hungry under "here" (25) than under "dice" (35). nose: "here" 1.3, "dice" 1, less hungry under "dice", since seeds thrown wide fill the whole land. random: 1.1 and 1, starves at least twice in 1,000 steps.
SEEN (21:53, 6 lands each, one body): settler 3.8 times under "here" (5.2 good plants near him, 1.4 near any cell), 1.5 under "dice"; hunger 21 and 26. So a garden is possible here, and it pays the one who stays. nose 1.15 and 1.04, random 1.1 and .95. Two guesses were too careful, none had the wrong direction.
GUESSES for four in one land (21:58), rule "here". Four settlers, each with a place of his own: 3 times, hunger 25. "half" = two settlers and two who only follow their nose: the two others eat more good fruits than the settlers (they are the lazy ones, they find the gardens), and the settlers are hungrier than in a land of settlers only."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from portable.worlds.seeds import STEPS, Land, Laws  # noqa: E402


def nose(b, dice, home=None):
    if b.stopped:
        return int(dice.choice((0, 2)))
    if home is not None and max(abs(b.at[0] - home[0]), abs(b.at[1] - home[1])) > 3:
        dr, dc = home[0] - b.at[0], home[1] - b.at[1]
        go = [dr * STEPS[(b.heading + a - 1) % 4][0] + dc * STEPS[(b.heading + a - 1) % 4][1] for a in range(3)]
        return int(np.argmax(go)) if max(go) > 0 else 0
    s = b.smells()
    v = s[:, b.land.good] - .5 * s[:, 1 - b.land.good]
    if abs(v[0] - v[1]) < .02:
        return 1 if dice.random() < .8 else int(dice.integers(3))
    return 0 if v[0] > v[1] else 2


def settler(b, dice, home):
    return nose(b, dice, home if b.hunger < .5 else None)


def live(job):
    """Per 1,000 steps: good bites, bad bites, starved; mean hunger. At the end of each third: plants, good ones, plants from bellies; how many good plants within 2 cells of where he was in the last 1,000 steps, and of cells taken by dice."""
    seed, rule, who, laws, bodies, steps = job
    land, dice = Land(seed, rule, bodies, laws), np.random.default_rng([seed, 9])
    home, n = {}, laws.size

    def born(b, k):
        b.reset(seed * 1000 + k)
        home.setdefault(b.k, b.at)
        if who == "homebody":
            home[b.k] = b.at
    for b in land.bodies:
        born(b, 0)
    out, count, places, life, each = [], np.zeros(4), [], 0, np.zeros((bodies, 3))
    for t in range(steps):
        a = []
        for b in land.bodies:
            if b.ended:
                life += 1
                born(b, life)
            a.append(int(dice.integers(3)) if who == "random" else settler(b, dice, home[b.k]) if who == "settler" or who == "half" and b.k % 2 == 0 else nose(b, dice, home[b.k] if who == "homebody" else None))
        land.step(a)
        for b in land.bodies:
            count += (b.ate == 1, b.ate == 0, b.ended, b.hunger)
            each[b.k] += (b.ate == 1, b.ended, b.hunger)
            places.append(b.at)
        if (t + 1) % (steps // 3) == 0:
            good = land.kind == land.good
            g = np.pad(good.astype(int), 2)
            near = np.array([[g[r:r + 5, c:c + 5].sum() for c in range(n)] for r in range(n)])
            last = np.array(places[-1000 * bodies:])
            out.append([*(count[:3] * 1000 / (steps // 3) / bodies), 100 * count[3] / (steps // 3) / bodies, 100 * (land.kind >= 0).mean(), 100 * good.mean(), 100 * (land.by >= 0)[land.kind >= 0].mean() if (land.kind >= 0).any() else 0,
                        near[last[:, 0], last[:, 1]].mean(), near.mean()])
            thirds = each * 1000 / (steps // 3) * (1, 1, .1)
            count, places, each = np.zeros(4), [], np.zeros((bodies, 3))
    return out if who != "half" else (out[-1], thirds[::2].mean(0), thirds[1::2].mean(0))


OLD = replace(Laws(), size=15, ripen=800, wind=1 / 1000)                      # the numbers before 21:55
HEAD = f"{'good bites':>11s}{'bad':>6s}{'starved':>9s}{'hunger':>8s}{'plants %':>10s}{'good %':>8s}{'by belly %':>12s}{'good near him':>15s}{'near any cell':>15s}"
line = lambda x: f"{x[0]:11.1f}{x[1]:6.1f}{x[2]:9.2f}{x[3]:8.0f}{x[4]:10.0f}{x[5]:8.0f}{x[6]:12.0f}{x[7]:15.2f}{x[8]:15.2f}"

if __name__ == "__main__":
    t, workers = time.time(), int(sys.argv[2]) if len(sys.argv) > 2 else 2
    if sys.argv[1] == "laws":
        rows = [(f"{who:9s} {'; '.join(f'{k} {v}' for k, v in c.items()) or 'as written'}", [(s, "dice", who, replace(OLD, **c), 1, 6_000) for s in range(8)])
                for c in (dict(ripen=800), dict(ripen=200), dict(ripen=400), dict(ripen=400, size=11), dict(ripen=800, size=11)) for who in ("random", "nose")]
    elif sys.argv[1] == "sizes":
        rows = [(f"{who:9s} {rule:5s} {n} x {n}", [(s, rule, who, replace(OLD, size=n), 1, 9_000) for s in range(6)]) for n in (int(sys.argv[3]),) for who in ("random", "nose", "homebody") for rule in ("here", "dice")]
    else:
        rows = [(f"{who:9s} {rule:5s} {n} bodies", [(s, rule, who, Laws(), n, 12_000) for s in range(6)]) for n in map(int, sys.argv[3].split(",")) for who in sys.argv[4].split(",") for rule in ("here", "dice")]
    with ProcessPoolExecutor(workers) as ex:
        R = iter(ex.map(live, [j for _, js in rows for j in js]))
        print(f"{'of 1,000 steps, the last third':44s}{HEAD}")
        for name, js in rows:
            X = [next(R) for _ in js]
            print(f"{name:44s}{line(np.mean([x[0] if js[0][2] == 'half' else x[-1] for x in X], 0))}", flush=True)
            if js[0][2] == "half":
                for i, q in ((1, "the settlers"), (2, "the others, by nose")):
                    print("{:44s}{:11.1f}{:6s}{:9.2f}{:8.0f}".format("   " + q, *np.insert(np.mean([x[i] for x in X], 0).astype(object), 1, "")), flush=True)
    print(f"{time.time() - t:.0f} s")
