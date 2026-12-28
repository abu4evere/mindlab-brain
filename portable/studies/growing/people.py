"""The growing land (worlds/growing.py) with walkers written by us, no Bob: can a people live there for many generations, and does storing food pay for somebody who remembers perfectly where he put it?
  python people.py 2 4 12000 mixed 1:.5,.25:.5     workers, lands, steps, who the first ones are (mixed, wanderer, hoarder, random), climates (how fast fruits ripen in winter : part of the year that is winter)
Walkers, all with the nose of walkers.py that knows what is good: wanderer (never uses the fourth move); hoarder (when a meal would be more than he needs he takes a good fruit that is right ahead and buries it a little later; when he is hungry he walks to
his nearest store and digs). A child is what its parent was. Nobody learns anything. The hoarder's memory is perfect and costs nothing: he is the most that storing can be worth, not what a Bob can do.
GUESSES (27 Dec, before the first run), 8 first ones, half and half: a people of wanderers lives on in every land, 15 to 25 bodies. In "hides" more than half are hoarders in the end (60%), more with a winter (70%); in "rots", where what they bury is lost, few
(25%). Random moves die out.
SEEN (22:38, 4 lands, 18,000 steps): without winter a people lives on everywhere (26 bodies, generation 6 to 7), and storing does NOT pay, not even with a perfect memory: hoarders fall from half to 14% ("hides") and to 0 ("rots"). My guess was wrong.
  Random moves die out by step 2,000. What I saw with a winter then (22:38 and 22:39, five winters) is void: by a mistake of mine nothing at all got ripe in winter, whatever the number said (two different winters gave the same lives, that is how I saw it). Repaired 22:40.
AIM for choosing the winter (22:39, before the repaired winter was run; only walkers decide, no Bob has been here): the mildest winter with which (1) a people of wanderers alone lives on in both lands, and (2) hoarders are more than 60% in the end in "hides" and fewer
  than half in "rots". If there is none, that is said, and the land with winter and without are both kept as two climates.
CHOSEN (22:49, people_out.txt, 12 lands of 12,000 steps): .25 for half the year. Hoarders 65% in the end in "hides", 36% in "rots"; with .35 it is 49% and 2%, so the milder one misses the aim. Wanderers alone live on in 6 of 6 lands under both. The shares jump
  about by 10 to 20 points from one sixth to the next, so 65 is not far from 50: storing pays a little here, for somebody with a perfect memory."""
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

sys.path[:0] = [str(Path(__file__).resolve().parents[3]), str(Path(__file__).parent)]
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402
from walkers import nose  # noqa: E402


def towards(b, to):
    dr, dc = to[0] - b.at[0], to[1] - b.at[1]
    go = [dr * STEPS[(b.heading + a - 1) % 4][0] + dc * STEPS[(b.heading + a - 1) % 4][1] for a in range(3)]
    return int(np.argmax(go)) if max(go) > 0 else 0


def hoarder(b, dice):
    land, L = b.land, b.land.laws
    mine = [p for p, (_, end, who) in land.buried.items() if who == b.k and end > land.t + 40]
    if b.pouch >= 0:
        return 3 if land.kind[b.at] < 0 and b.at not in land.buried else nose(b, dice)
    if b.hunger > .5 and mine and L.ground == "hides":
        p = min(mine, key=lambda q: abs(q[0] - b.at[0]) + abs(q[1] - b.at[1]))
        far = abs(p[0] - b.at[0]) + abs(p[1] - b.at[1])
        if far == 0:
            return 3
        if far < 15 and not b.stopped:
            return towards(b, p)
    r, c = b.at[0] + STEPS[b.heading][0], b.at[1] + STEPS[b.heading][1]
    if b.hunger < L.meal and b.at not in land.buried and 0 <= r < L.size and 0 <= c < L.size and land.kind[r, c] == land.good and land.wait[r, c] <= 0:
        return 3
    return nose(b, dice)


def live(job):
    seed, laws, who, steps, first = job
    Mortal._obs = lambda self: None                                          # walkers feel nothing; saves time
    land, dice = Ground(seed, first, laws), np.random.default_rng([seed, 9])
    kind = {b.k: who if who != "mixed" else ("hoarder", "wanderer")[b.k % 2] for b in land.bodies}
    head, share, ends, ages, uses, got, lived = [], [], {"hunger": 0, "age": 0}, [], np.zeros(3), {"hoarder": 0, "wanderer": 0, "random": 0}, {"hoarder": 0, "wanderer": 0, "random": 0}
    for t in range(steps):
        if not land.bodies:
            break
        land.step([int(dice.integers(4)) if kind[b.k] == "random" else hoarder(b, dice) if kind[b.k] == "hoarder" else nose(b, dice) for b in land.bodies])
        for b in land.born:
            kind[b.k] = kind[b.parent.k]
        for b in land.bodies:
            got[kind[b.k]] += b.ate == 1
            lived[kind[b.k]] += 1
        for b in land.dead:
            ends[b.why] += 1
            ages.append(b.t)
            uses += (b.stored, b.dug, b.stolen)
        if (t + 1) % (steps // 6) == 0:
            head.append(len(land.bodies))
            share.append(100 * np.mean([kind[b.k] == "hoarder" for b in land.bodies]) if land.bodies else np.nan)
    head += [0] * (6 - len(head))
    share += [np.nan] * (6 - len(share))
    return dict(head=head, share=share, births=land.births, full=land.full, hunger=ends["hunger"], age=ends["age"], lifetime=np.mean(ages) if ages else np.nan, gen=max([b.generation for b in land.bodies], default=0),
                uses=uses / max(1, len(ages)), good=100 * (land.kind == land.good).mean(), bites={k: 1000 * got[k] / lived[k] if lived[k] else np.nan for k in got})


if __name__ == "__main__":
    t, workers, lands, steps, who = time.time(), int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    climates = [tuple(map(float, c.split(":"))) for c in sys.argv[5].split(",")] if len(sys.argv) > 5 else [(1.0, .5), (.25, .5)]
    rows = [(f"{who:9s} {g:6s} {f'winter {c:g} {w:g}' if c < 1 else 'no winter'}", [(s, replace(More(), ground=g, cold=c, winter=w), who, steps, 8) for s in range(lands)]) for c, w in climates for g in ("hides", "rots")]
    print(f"{lands} lands, {steps} steps, 8 first ones" + "\n" + f"{'':28s}{'bodies, six times':>30s}{'hoarders %':>30s}{'died out':>10s}{'births':>8s}{'starved':>9s}{'old':>5s}{'lifetime':>10s}{'gen':>5s}{'buried':>8s}{'dug':>5s}{'stolen':>8s}{'good %':>8s}{'bites h':>9s}{'w':>5s}{'limit':>7s}")
    with ProcessPoolExecutor(workers) as ex:
        R = iter(ex.map(live, [j for _, js in rows for j in js]))
        for name, js in rows:
            X = [next(R) for _ in js]
            m = lambda k: np.nanmean([x[k] for x in X], 0)
            u = m("uses")
            print(f"{name:28s}{' '.join(f'{v:4.0f}' for v in m('head')):>30s}{' '.join(f'{v:4.0f}' for v in m('share')):>30s}{sum(x['head'][-1] == 0 for x in X):10d}{m('births'):8.0f}{m('hunger'):9.0f}{m('age'):5.0f}{m('lifetime'):10.0f}{m('gen'):5.1f}"
                  f"{u[0]:8.1f}{u[1]:5.1f}{u[2]:8.1f}{m('good'):8.0f}{np.nanmean([x['bites']['hoarder'] for x in X]):9.0f}{np.nanmean([x['bites']['wanderer'] for x in X]):5.0f}{sum(x['full'] for x in X):7d}", flush=True)
    print(f"{time.time() - t:.0f} s")
