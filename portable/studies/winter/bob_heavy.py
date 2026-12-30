"""Does a Bob learn to sit still when he is full, where fat is heavy? (design/portable_brain/heavy_fat_v1.md) PRACTICE BOBS ONLY, a look, never counted. Bob himself and the land of the people are not changed.
  python bob_heavy.py check [bobs]        python bob_heavy.py run workers [bobs] [lands]        python bob_heavy.py show
12 newborns of one kind in an empty land, children of the same kind, 8,000 steps, ten winters; who starves is gone, and his brain with him.
Two lands that differ in one number: light (fat weighs nothing) and heavy (a walking step costs 1 + .5 x his fat times the hunger). In both fat slows hunger (gone in 400 steps), midwinter .25.
THE EXAM, at step 2 and then every 400 steps: a copy of him that learns nothing and is not curious stands in a copy of his land where nothing is ripe and nobody else is; 12 places, hunger 0, .3 and .6. Is his first move a walking one (0, 1, 2) or does he stay (3)?
IN HIS LIFE, for every 400 steps of it: moments full (hunger under .1) with no ripe good fruit within 4 cells, full with one, hungry; how many, and in how many he walks."""
import copy
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")                # before numpy: else the copy's lines take every core
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

import bob_winter as W  # noqa: E402

W.LAWS.update(light=dict(burn=400), heavy=dict(burn=400, weight=.5))
LAWS, COUNTS, LANDS, PIECE = ("light", "heavy"), dict(own=.97, far=.99, far5=.995, copy=.9), range(1116, 1124), 400
OUT = W.HERE.parents[1] / "output" / "heavy"
file = lambda who, law, s: OUT / who / law / f"{s}.json"


def born(who, seed):
    if who in ("own", "far"):
        return W.born(who, seed)
    if who == "far5":
        W.BOBS["far"] = COUNTS[who]                                         # one kind of Bob in one land, so one number for all of them
        try:
            return W.born("far", seed)
        finally:
            W.BOBS["far"] = COUNTS["far"]
    import own_eyes as O
    return O.copy_("both alone again held", O.W.born(O.V.FIRST_PARENT, seed, "own"), seed)


def exam(ag, land, b, where):
    """[hunger]: in how many of the 12 places his first move is a walking one. Afterwards he is as he was (as in bob_winter.py)."""
    p = getattr(ag, "adds", None)
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in W.KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in W.HIS}
    f, me, out = copy.copy(land), copy.copy(b), [0] * len(W.HUNGER)
    f.kind, f.wait, f.buried, f._noses, f._near, me.land, me.stopped, me.pouch, me.belly, f.bodies = np.full_like(land.kind, -1), np.zeros_like(land.wait), {}, None, None, f, 0.0, -1, [], [me]
    ag.learning = False
    for at, look, _, _ in where:
        for j, h in enumerate(W.HUNGER):
            me.at, me.heading, me.hunger, f._noses = at, look, h, None
            ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
            if p:
                for q, x in his.items():
                    setattr(p, q, copy.copy(x))
            out[j] += int(ag.act(me._obs()) < 3)
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    return out


def live(who, law, s, steps=W.STEPS):
    import gc
    from walkers_heavy import around
    t0, (Land, laws, Name) = time.time(), W.ground(law)
    land = Land(s, W.FIRST, laws)
    where, brains, now, tab, lives, exams = W.rooms(s, laws.size), {}, {}, {}, [], []

    def wake(b):
        ag = brains[b.k] = born(who, 60_000_000 + 10_000 * s + b.k)
        ag.attach(b)
        now[b.k], tab[b.k] = b._obs(), []

    def write(b):
        lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, born=land.t - b.t, lived=b.t, why=b.why, children=b.children, pieces=tab.pop(b.k)))
    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        them, moves = list(land.bodies), {}
        for b in them:
            a = moves[b.k] = brains[b.k].act(now[b.k])
            if b.t // PIECE == len(tab[b.k]):
                tab[b.k].append([0.0] * 10)                                 # full and nothing near: moments, walks; full and one near: moments, walks; else: moments, walks; hunger, hunger squared, fat, good fruits
            q = tab[b.k][-1]
            i = 4 if b.hunger >= .1 else 2 if around(b) else 0
            for k, v in ((i, 1), (i + 1, a < 3), (6, b.hunger), (7, b.hunger ** 2), (8, b.fat)):
                q[k] += float(v)
        out = land.step([moves[b.k] for b in them])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b in them:
            tab[b.k][-1][9] += b.ate == 1
            if b.ended:
                write(b)
                brains.pop(b.k), now.pop(b.k)
                b.parent = b.parent and Name(b.parent.k)
            else:
                brains[b.k].learn(now[b.k], moves[b.k], obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t == 2 or t % PIECE == PIECE // 2:
            exams += [[t, b.k, b.t, b.fat, *exam(brains[b.k], land, b, where)] for b in land.bodies if b.t]
        if t % 1_000 == 0:
            gc.collect()
        if not land.bodies:
            break
    for b in list(land.bodies):
        write(b)
    return dict(who=who, law=law, land=s, lives=lives, exams=exams, seconds=time.time() - t0)


def job(*j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"], len(r["lives"])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for who in a[1:] or COUNTS:
            x, y = live(who, "heavy", 81, 450), live(who, "heavy", 81, 450)
            print(who, "the same life twice:", all(x[q] == y[q] for q in ("lives", "exams")), f"| {len(x['exams'])} exams, {x['seconds']:.0f} s for 450 steps; walks of 12 at hunger {W.HUNGER}, step 2 and 200:",
                  [np.mean([e[4:] for e in x["exams"] if e[0] == t], 0).round(1).tolist() for t in (2, 200)], flush=True)
    elif a[0] == "run":
        who, lands = a[2].split(",") if len(a) > 2 else list(COUNTS), [int(s) for s in a[3].split(",")] if len(a) > 3 else LANDS
        jobs, t = [j for s in lands for w in who for l in LAWS if not file(*(j := (w, l, s))).exists()], time.time()
        print(len(jobs), "lands to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=2) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                j, sec, k = q.result()
                print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}: {' '.join(map(str, j))}, {k} Bobs, {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("HEAVY DONE", flush=True)
    else:
        import look_heavy
        look_heavy.show()
