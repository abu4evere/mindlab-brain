"""Second look with walkers of ours, no Bob: a sound that tells what no nose can tell. (After ears_out.txt: going to the sound of a bite does not pay, the fruit there is eaten.)
The land with hard fruits (new_acl/shell.py): a hard fruit smells the same closed and burst, so by nose alone nobody knows from afar whether there is something to eat. It bursts by itself some day (wind, 1 of 1,500 a step), or two push it. When it bursts it cracks, and here that is heard, one step long, `far` cells away.
Everybody follows his nose (growing/walkers.py) and goes to a piece that lies within 3 cells. Half of the first ones also hear:
  goes    walks to where he last heard a crack, for at most 2 x far steps, where the nose tells him nothing clear
  first   the same, but he goes also where his nose tells him something
  dice    as `first`, but to a side by dice: as many sounds that tell nothing
A child is what its parent was. Counted as in ears.py.
GUESS (09:40, before the first run): going pays: 75 of 100 that more than half hear in the end with `first` from 15 cells; dice below half.
  python burst.py workers lands steps far,far"""
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "growing"), str(HERE.parent / "new_acl")]
import people as P  # noqa: E402
import shell as H  # noqa: E402
import numpy as np  # noqa: E402
from portable.worlds import growing  # noqa: E402

KINDS, FIRST, SIZE, MOST = ("goes", "first", "dice"), 48, 62, 240


class Quiet(H.Body):
    def _obs(self):
        return None


def live(job):
    kind, seed, steps, far = job
    growing.Mortal = Quiet
    land, dice, d2 = H.Shells(seed, FIRST, replace(P.More(), size=SIZE, most=MOST)), np.random.default_rng([seed, 9]), np.random.default_rng([seed, 19])
    ears, goal, rng = {b.k: b.k % 2 == 1 for b in land.bodies}, {}, SIZE - 1
    got, lived, last, used, heard, bursts = [0, 0], [0, 0], [], 0, 0, 0
    for t in range(steps):
        moves = []
        lie = np.array(list(land.pieces), float).reshape(-1, 2)
        for b in land.bodies:
            if len(lie) and not b.stopped:
                q = np.abs(lie - b.at).sum(1)
                if q.min() <= 3:
                    moves.append(P.towards(b, tuple(lie[int(q.argmin())])))
                    continue
            if ears[b.k] and b.k in goal and not b.stopped:
                to, till = goal[b.k]
                if t < till and abs(to[0] - b.at[0]) + abs(to[1] - b.at[1]) > 1:
                    s = b.smells()
                    v = s[:, land.good] - .5 * s[:, 1 - land.good]
                    if kind != "goes" or abs(v[0] - v[1]) < .02:
                        used += 1
                        moves.append(P.towards(b, to))
                        continue
            moves.append(P.nose(b, dice))
        n, before = len(land.log), {at for at, q in land.trees.items() if q[0] <= 0}
        land.step(moves)
        for b in land.born:
            ears[b.k] = ears[b.parent.k]
        cracks = [at for at in before if land.trees[at][0] > 0] if len(land.log) > n else []
        bursts += len(cracks)
        for b in land.bodies:
            e = int(ears[b.k])
            got[e], lived[e] = got[e] + (b.ate == 1), lived[e] + 1
            if e and cracks:
                m = min((abs(p[0] - b.at[0]) + abs(p[1] - b.at[1]), p) for p in cracks)
                if m[0] <= far:
                    heard += 1
                    dr, dc = m[1][0] - b.at[0], m[1][1] - b.at[1]
                    if kind == "dice":
                        for _ in range(int(d2.integers(4))):
                            dr, dc = dc, -dr
                    goal[b.k] = (min(max(b.at[0] + dr, 0), rng), min(max(b.at[1] + dc, 0), rng)), t + 2 * far
        if not land.bodies:
            break
        if t >= steps * 5 / 6:
            last.append(np.mean([ears[b.k] for b in land.bodies]))
    return dict(share=100 * float(np.mean(last)) if last else None, bites=[1000 * g / max(1, n) for g, n in zip(got, lived)], bodies=len(land.bodies), used=1000 * used / max(1, lived[1]), heard=1000 * heard / max(1, lived[1]), bursts=1000 * bursts / (t + 1))


if __name__ == "__main__":
    t, workers, lands, steps, fars = time.time(), *map(int, sys.argv[1:4]), list(map(int, sys.argv[4].split(",")))
    jobs = [(k, 990_300 + s, steps, f) for s in range(lands) for f in fars for k in KINDS]
    with ProcessPoolExecutor(workers) as ex:
        R = dict(zip(jobs, ex.map(live, jobs)))
    print(f"{lands} lands, {steps} steps, {FIRST} first ones, half of them hear ({time.time() - t:.0f} s)")
    for f in fars:
        for k in KINDS:
            X = [R[k, 990_300 + s, steps, f] for s in range(lands)]
            s = np.array([x["share"] for x in X if x["share"] is not None])
            d = np.array([x["bites"][1] - x["bites"][0] for x in X])
            e = lambda v: 2.1 * v.std(ddof=1) / len(v) ** .5 if len(v) > 1 else 0
            m = lambda q: np.mean([x[q] for x in X])
            print(f"heard from {f:2d} cells, {k:5s}: of 100 bodies at the end {s.mean():.0f} +- {e(s):.0f} hear | good bites in 1,000 steps {np.mean([x['bites'][1] for x in X]):.1f}, nose alone {np.mean([x['bites'][0] for x in X]):.1f}, difference {d.mean():+.1f} +- {e(d):.1f} | in 1,000 steps: {m('bursts'):.0f} cracks in the land, he hears {m('heard'):.1f}, follows in {m('used'):.0f} | bodies {m('bodies'):.0f}")
