"""Look 69 (design/portable_brain/growing_land_v1.md): can a people of Bobs live on in the growing land? Every Bob is born with new dice and learns everything himself; all are built the same, nothing changes from parent to child. A hint, no test.
  python survive.py run 6 0 6 48000 [arm,arm]     workers, lands from, to, steps; what is done is skipped
  python survive.py show 0 6
  hides        the Bob "told small" (one_bob/repair.py); what is buried stays food and smells only from very near
  rots         the same, but what is buried is lost as food
  no scent     as "hides", but bodies do not smell: nobody can notice another one except by running into him
  no learning  as "hides", but no Bob ever learns
  lying        as "hides", but whether a bite helps or harms is by dice
  random       as "hides", random moves"""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "one_bob")]
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import Ground, More, Mortal  # noqa: E402

PART, LOOK = 2_000, os.environ.get("LOOK", "69")                             # LOOK=70 python survive.py ...
OUT = HERE.parents[1] / "output" / f"growing_look{LOOK}"
FIRST, SIZE, MOST = (12, 31, 60) if LOOK == "69" else (48, 62, 240)          # look 70: four times the land and four times the first ones, all else the same
ARMS = {"hides": "hides", "rots": "rots", "no scent": "hides", "no learning": "hides", "lying": "hides", "random": "hides"} if LOOK == "69" else {
    "hides": "hides", "spoils soon": "hides", "no scent": "hides", "no learning": "hides", "random": "hides"}   # spoils soon: buried food keeps 50 steps, not 3,000
file = lambda arm, s: OUT / arm.replace(" ", "_") / f"{s}.json"


class Lying(Mortal):
    def _swallow(self, kind):
        super()._swallow(self.land.good if self._dice.random() < .5 else 1 - self.land.good)


def one(arm, seed, steps):
    growing.Mortal = Lying if arm == "lying" else Mortal
    if arm != "random":
        import repair                                                       # first of all it sets the paths and the engine
    t0, land, dice, brains, now = time.time(), Ground(seed, FIRST, replace(More(), ground=ARMS[arm], scent=0.0 if arm == "no scent" else More().scent, keep=50 if arm == "spoils soon" else More().keep, size=SIZE, most=MOST)), np.random.default_rng([seed, 99]), {}, {}

    def wake(b):
        if arm != "random":
            ag = brains[b.k] = repair.N.born("told small", 1_000_000 + 10_000 * seed + b.k)     # numbers of their own: none of the Bobs kept for tests is used up
            ag.attach(b)
            ag.learning = arm != "no learning"
        now[b.k] = b._obs()
    for b in land.bodies:
        wake(b)
    parts, lives, c, close, lot = [], [], np.zeros(8), {}, np.random.default_rng([seed, 98])
    how = lambda b: (lambda q: [q[0] / q[2], q[1] / q[2], q[2]])(close[b.k]) if b.k in close else None
    for t in range(1, steps + 1):
        who = list(land.bodies)
        a = [brains[b.k].act(now[b.k]) if arm != "random" else int(dice.integers(4)) for b in who]
        out = land.step(a)
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b, m in zip(who, a):
            c += (1, b.ate == 1, b.ate == 0, b.hunger, b.fat, b.did == "bury", b.did == "dig", b.did == "take")
            if b.parent and not b.parent.ended and b.t <= 1_000:            # how far a child is from its parent, and from somebody taken by lot
                others = [q for q in who if q is not b and q is not b.parent]
                if others:
                    o = others[int(lot.integers(len(others)))]
                    close.setdefault(b.k, np.zeros(3))
                    close[b.k] += (*(abs(b.at[0] - q.at[0]) + abs(b.at[1] - q.at[1]) for q in (b.parent, o)), 1)
            if b.ended:
                lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, died=t, why=b.why, children=b.children, stored=b.stored, dug=b.dug, stolen=b.stolen, late=b.late, close=how(b)))
                brains.pop(b.k, None)
                now.pop(b.k)
            else:
                if arm not in ("random", "no learning"):
                    brains[b.k].learn(now[b.k], m, obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % PART == 0:
            parts.append([len(land.bodies), *(c / max(1, c[0])).tolist()[1:], c[0], float((land.kind == land.good).mean()), float((land.kind >= 0).mean()), max((b.generation for b in land.bodies), default=-1)])
            c = np.zeros(8)
        if not land.bodies:
            break
    lives += [dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, died=None, why="", children=b.children, stored=b.stored, dug=b.dug, stolen=b.stolen, late=b.late, close=how(b)) for b in land.bodies]
    return dict(parts=parts, lives=lives, end=t, alive=len(land.bodies), births=land.births, full=land.full, seconds=time.time() - t0)


def keep(arm, seed, steps):
    r, p = one(arm, seed, steps), file(arm, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".part"), "w") as f:
        json.dump(r, f)
    os.replace(p.with_suffix(".part"), p)
    return arm, seed, r["end"], r["alive"], r["seconds"]


def show(seeds):
    print(f"{'':12s}{'lands':>6s}{'alive':>7s}{'end':>8s}{'bodies':>8s}{'births':>8s}{'starved':>9s}{'old':>5s}{'lifetime':>10s}{'by 1,000':>10s}{'children':>10s}{'gen':>5s}  of 1,000 steps:{'good':>6s}{'bad':>6s}{'hunger':>8s}{'took':>6s}{'buried':>8s}{'dug':>6s}{'limit':>7s}")
    for arm in ARMS:
        R = [json.loads(file(arm, s).read_text()) for s in seeds if file(arm, s).exists()]
        if not R:
            continue
        L = [x for r in R for x in r["lives"] if x["why"]]
        life = np.array([x["died"] - x["born"] for x in L]) if L else np.array([np.nan])
        w = [np.average([p[1:9] for p in r["parts"][-6:]], axis=0, weights=[p[8] + 1e-9 for p in r["parts"][-6:]]) if r["parts"] else np.full(8, np.nan) for r in R]
        w = np.nanmean(w, 0)
        print(f"{arm:12s}{len(R):6d}{sum(r['alive'] > 0 for r in R):7d}{np.mean([r['end'] for r in R]):8.0f}{np.mean([r['alive'] for r in R]):8.1f}{np.mean([r['births'] for r in R]):8.1f}{np.mean([sum(x['why'] == 'hunger' for x in r['lives']) for r in R]):9.1f}"
              f"{np.mean([sum(x['why'] == 'age' for x in r['lives']) for r in R]):5.1f}{life.mean():10.0f}{100 * (life < 1000).mean():9.0f}%{np.mean([x['children'] for x in L]) if L else np.nan:10.2f}{np.mean([max(x['generation'] for x in r['lives']) for r in R]):5.1f}{'':17s}"
              f"{1000 * w[0]:6.1f}{1000 * w[1]:6.1f}{100 * w[2]:8.0f}{1000 * w[6]:6.1f}{1000 * w[4]:8.1f}{1000 * w[5]:6.1f}{sum(r['full'] for r in R):7d}")
    print("\nchildren (not the first ones) born at least 1,000 steps before the end: how many starved in their first 1,000 steps; in that time, how many cells from the parent, and from somebody taken by lot")
    for arm in ARMS:
        K = [(x, r["end"]) for s in seeds if file(arm, s).exists() for r in [json.loads(file(arm, s).read_text())] for x in r["lives"] if x["parent"] >= 0]
        K = [x for x, end in K if x["born"] <= end - 1_000]
        if K:
            early, q = [x["why"] == "hunger" and x["died"] - x["born"] < 1_000 for x in K], np.array([x["close"][:2] for x in K if x["close"] and x["close"][2] >= 100])
            print(f"  {arm:12s}{len(K):5d} children, starved early {100 * np.mean(early):3.0f}%" + (f", from the parent {q[:, 0].mean():.1f}, from another {q[:, 1].mean():.1f}" if len(q) else ""))
    print()
    for arm in ARMS:
        X = [x for s in seeds if file(arm, s).exists() for x in json.loads(file(arm, s).read_text())["lives"]]
        if X and "late" in X[0]:
            n, t = sum(x["stored"] for x in X), sum((x["died"] or 0) - x["born"] for x in X if x["died"])
            print(f"  {arm:12s}buried {n}, dug up again by himself {100 * sum(x['dug'] for x in X) / max(1, n):.0f}%, by himself after 100 steps or more {100 * sum(x['late'] for x in X) / max(1, n):.1f}%, by another {100 * sum(x['stolen'] for x in X) / max(1, n):.0f}%")
    print()
    for arm in ARMS:
        for s in seeds:
            if file(arm, s).exists():
                r = json.loads(file(arm, s).read_text())
                print(f"  {arm:12s} land {s}: bodies every {PART} steps {' '.join(str(p[0]) for p in r['parts'])}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        arms, t = a[5].split(",") if len(a) > 5 else list(ARMS), time.time()
        jobs = [(q, s, int(a[4])) for s in range(int(a[2]), int(a[3])) for q in arms if not file(q, s).exists()]
        with ProcessPoolExecutor(int(a[1])) as ex:
            for f in as_completed([ex.submit(keep, *j) for j in jobs]):
                arm, s, end, alive, sec = f.result()
                print(f"{time.strftime('%H:%M:%S')} {arm:12s} land {s}: {alive} alive at step {end} ({sec:.0f} s)", flush=True)
        print(f"ALL DONE in {time.time() - t:.0f} s")
    else:
        show(range(int(a[1]), int(a[2])))
