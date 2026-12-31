"""Would ears pay at all in the growing land? Walkers of ours, no Bob, no brain (design/portable_brain/council_ears.txt; the creator, 31 Dec 2026: "sending signals ... the voice ... hearing smelling"). A look before any plan and before any new law is asked for.
A bite makes a sound, for good and bad fruits alike, one step long, heard from `far` cells away. In each land half of the first ones only follow their nose (growing/walkers.py `nose`), the other half also use the sound, and only where the nose tells them nothing (no side smells clearly better):
  goes    walks to where he last heard somebody else bite, for at most 2 x far steps
  flees   walks away from there
  dice    walks to a place as far away as the bite, but to a side by dice: as many sounds, that tell nothing
A child is what its parent was. Counted: how many of 100 bodies are of the hearing kind in the last sixth (50 = ears are worth nothing), and good bites in 1,000 steps for both kinds.
GUESS (09:16, after two lands of 1,500 steps to see that it runs, before the look itself): going does not pay (the fruit there is eaten and the other one is a rival): 30 of 100 that more than half hear in the end; fleeing 40.
  python ears.py workers lands steps far,far"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / "growing")]
import people as P  # noqa: E402  sets the paths and one thread
import numpy as np  # noqa: E402

KINDS, FIRST, SIZE, MOST = ("goes", "flees", "dice"), 48, 62, 240


def live(job):
    kind, seed, steps, far = job
    P.Mortal._obs = lambda self: None
    land, dice, d2 = P.Ground(seed, FIRST, replace(P.More(), size=SIZE, most=MOST)), np.random.default_rng([seed, 9]), np.random.default_rng([seed, 19])
    ears, goal, rng = {b.k: b.k % 2 == 1 for b in land.bodies}, {}, SIZE - 1
    got, lived, last, used = [0, 0], [0, 0], [], 0
    for t in range(steps):
        moves = []
        for b in land.bodies:
            if ears[b.k] and b.k in goal and not b.stopped:
                s = b.smells()
                v = s[:, land.good] - .5 * s[:, 1 - land.good]
                to, till = goal[b.k]
                if t < till and to != b.at and abs(v[0] - v[1]) < .02:
                    used += 1
                    moves.append(P.towards(b, to))
                    continue
            moves.append(P.nose(b, dice))
        land.step(moves)
        for b in land.born:
            ears[b.k] = ears[b.parent.k]
        bites = [(b.k, b.at) for b in land.bodies if b.ate >= 0]
        for b in land.bodies:
            e = int(ears[b.k])
            got[e], lived[e] = got[e] + (b.ate == 1), lived[e] + 1
            if e and bites:
                near = [(abs(p[0] - b.at[0]) + abs(p[1] - b.at[1]), p) for k, p in bites if k != b.k]
                if near and (m := min(near))[0] <= far:
                    dr, dc = m[1][0] - b.at[0], m[1][1] - b.at[1]
                    if kind == "flees":
                        dr, dc = -dr, -dc
                    elif kind == "dice":
                        for _ in range(int(d2.integers(4))):
                            dr, dc = dc, -dr
                    goal[b.k] = (min(max(b.at[0] + dr, 0), rng), min(max(b.at[1] + dc, 0), rng)), t + 2 * far
        if not land.bodies:
            break
        if t >= steps * 5 / 6:
            last.append(np.mean([ears[b.k] for b in land.bodies]))
    return dict(share=100 * float(np.mean(last)) if last else None, bites=[1000 * g / max(1, n) for g, n in zip(got, lived)], bodies=len(land.bodies), used=1000 * used / max(1, lived[1]))


if __name__ == "__main__":
    t, workers, lands, steps, fars = time.time(), *map(int, sys.argv[1:4]), list(map(int, sys.argv[4].split(",")))
    jobs = [(k, 990_300 + s, steps, f) for f in fars for k in KINDS for s in range(lands)]
    with ProcessPoolExecutor(workers) as ex:
        R = dict(zip(jobs, ex.map(live, jobs)))
    print(f"{lands} lands, {steps} steps, {FIRST} first ones, half of them hear ({time.time() - t:.0f} s)")
    for f in fars:
        for k in KINDS:
            X = [R[k, 990_300 + s, steps, f] for s in range(lands)]
            s = np.array([x["share"] for x in X if x["share"] is not None])
            d = np.array([x["bites"][1] - x["bites"][0] for x in X])
            e = lambda v: 2.1 * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else 0
            print(f"heard from {f:2d} cells, {k:5s}: of 100 bodies at the end {s.mean():.0f} +- {e(s):.0f} hear | good bites in 1,000 steps {np.mean([x['bites'][1] for x in X]):.1f}, nose alone {np.mean([x['bites'][0] for x in X]):.1f}, difference {d.mean():+.1f} +- {e(d):.1f} | he follows the sound in {np.mean([x['used'] for x in X]):.0f} of 1,000 steps | bodies {np.mean([x['bodies'] for x in X]):.0f}")
