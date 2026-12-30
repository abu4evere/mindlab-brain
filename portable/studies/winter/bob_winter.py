"""Can a Bob learn in his own life that eating when full is good, and then that winter comes? (design/portable_brain/winter_copy_v1.md) PRACTICE BOBS ONLY, a look, never counted. Bob himself and the land of the people are not changed.
  python bob_winter.py check        python bob_winter.py run workers [bobs] [laws] [lands]        python bob_winter.py show
12 newborns of one kind in an empty land of the people, children of the same kind; 8,000 steps, ten winters. Who starves is gone, and his brain with him.
Laws (worlds/winter.py): old    the turning year, the old law of fat (it only saves from starving)        new  the turning year, fat gives all the time and hunger rises more slowly
                         still  the new law of fat, no seasons
Bobs: own (the first parent, counts .97 a step), far (.99), need (own_eyes.py "both alone again need held", .9), needfar (the same, .99)
THE EXAM, at step 2 and then twice a year, in the middle of autumn and in the middle of spring: a copy of him that learns nothing and is not curious stands in a copy of his land in which nothing is ripe and nobody else is, only one ripe fruit, one step to his left, ahead or to his right:
12 places by dice (four for each side), once with a good fruit there and once with a bad one, at a hunger of 0, .3 and .6. What he remembers of the last while is his own; so between autumn and spring only what lies behind him differs. Does his first move take it?
IN HIS LIFE: every moment with a good ripe fruit one step away: how hungry, how fat, how many others lie near, does he take it."""
import copy
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "picture"), str(HERE.parent / "growing")]
YEAR, STEPS, FIRST, LANDS, HUNGER, PLACES = 800, 8_000, 12, range(1116, 1124), (0.0, .3, .6), 4
LAWS = {"old": dict(burn=0), "new": dict(burn=800), "still": dict(burn=800, still=True)}
BOBS = {"own": .97, "far": .99, "need": .9, "needfar": .99}
KEEP, HIS = ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning"), ("last", "now", "prev", "held", "z", "felt", "x")
OUT = HERE.parents[1] / "output" / "winter"
file = lambda who, law, s: OUT / who / law / f"{s}.npz"


def born(who, seed):
    import own_eyes as O                                                    # first of all it sets the paths and the engine
    if who.startswith("need"):
        O.FAR = BOBS[who]                                                   # one kind of Bob in one land, so one number for all of them
        return O.copy_("both alone again need held", O.W.born(O.V.FIRST_PARENT, seed, "own"), seed)
    if who == "far":
        from dataclasses import replace
        O.A.engine()
        import repair
        from portable.config import Config
        return repair.Bob(seed, base=dict(cfg=replace(Config(), gamma=BOBS[who])))
    return O.W.born(O.V.FIRST_PARENT, seed, "own")


def rooms(s, n):
    """Where he stands, how he looks, where the fruit lies: the same for everybody in this land, all his life."""
    from portable.worlds.seeds import STEPS as GO
    d, out = np.random.default_rng([s, 93]), []
    for side in range(3):
        k = 0
        while k < PLACES:
            at, look = tuple(int(v) for v in d.integers(n, size=2)), int(d.integers(4))
            dr, dc = GO[(look + side - 1) % 4]
            to = (at[0] + dr, at[1] + dc)
            if 0 <= to[0] < n and 0 <= to[1] < n:
                out.append((at, look, side, to))
                k += 1
    return out


def exam(ag, land, b, where):
    """[good, bad][hunger]: how many of the 12 he takes. Afterwards he is as he was, but for the piece of at most 16 steps he was just learning from (as in ahead.py; alike under every law)."""
    p = getattr(ag, "adds", None)
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in HIS}
    f, me, out = copy.copy(land), copy.copy(b), np.zeros((2, len(HUNGER)), int)
    f.kind, f.wait, f.buried, f._noses, f._near, me.land, me.stopped, me.pouch, me.belly, f.bodies = np.full_like(land.kind, -1), np.zeros_like(land.wait), {}, None, None, f, 0.0, -1, [], [me]
    ag.learning = False
    for at, look, side, to in where:
        for i, kind in enumerate((land.good, 1 - land.good)):
            f.kind[:] = -1
            f.kind[to] = kind
            for j, h in enumerate(HUNGER):
                me.at, me.heading, me.hunger, f._noses = at, look, h, None
                ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                if p:
                    for q, x in his.items():
                        setattr(p, q, copy.copy(x))
                out[i, j] += ag.act(me._obs()) == side
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    return out


def ground(law):
    """The land of the Bobs with this law, and the laws' numbers."""
    import long
    import slope
    from portable.worlds import growing
    from portable.worlds.winter import Turning, turning
    growing.Mortal = long.Quick
    return turning(long.QuickGround), Turning(size=slope.SIZE, most=slope.MOST, cold=.25, year=YEAR, **LAWS[law]), long.Name


def beside(land, b):
    """The moves by which he would bite a ripe good fruit now."""
    from portable.worlds.seeds import STEPS as GO
    out = []
    for a in range(3):
        d = GO[(b.heading + a - 1) % 4]
        r, c = b.at[0] + d[0], b.at[1] + d[1]
        if 0 <= r < land.laws.size and 0 <= c < land.laws.size and land.kind[r, c] == land.good and land.wait[r, c] <= 0 and all(o.at != (r, c) for o in land.bodies):
            out.append(a)
    return out


def live(who, law, s, steps=STEPS, look=True, made=None, first=FIRST):
    import gc
    t0, (Land, laws, Name) = time.time(), made or ground(law)
    land = Land(s, first, laws)
    where, brains, now, lives, book, exams, year = rooms(s, laws.size), {}, {}, [], [], [], []
    lately = {}                                                             # his hunger of the last 50 steps

    def wake(b):
        ag = brains[b.k] = born(who, 60_000_000 + 10_000 * s + b.k)
        ag.attach(b)
        now[b.k], lately[b.k], b.full, b.good, b.age_fat = b._obs(), [], 0, 0, 0.0

    def write(b):
        lives.append([b.k, b.parent.k if b.parent else -1, land.t - b.t, b.t, {"": 0, "hunger": 1, "age": 2}.get(b.why, 3), b.children, b.good, b.full])
    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        them, moves, was = list(land.bodies), {}, {}
        for b in them:
            a = moves[b.k] = brains[b.k].act(now[b.k])
            was[b.k] = b.hunger
            if good := beside(land, b):
                r, c = b.at
                near = int(((land.kind == land.good) & (land.wait <= 0))[max(0, r - 5):r + 6, max(0, c - 5):c + 6].sum())
                book.append([t, b.k, b.t, b.hunger, b.fat, near, len(good), int(a in good)])
        out = land.step([moves[b.k] for b in them])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b in them:
            b.good += b.ate == 1
            b.full += b.ate == 1 and was[b.k] < .05
            if b.ended:
                write(b)
                for d in (brains, now, lately):
                    d.pop(b.k)
                b.parent = b.parent and Name(b.parent.k)
            else:
                brains[b.k].learn(now[b.k], moves[b.k], obs[b.k])
                now[b.k] = obs[b.k]
                lately[b.k] = lately[b.k][-49:] + [b.hunger]
        for b in land.born:
            wake(b)
        if t % 25 == 0:
            year.append([t, len(land.bodies), float(np.mean([b.hunger for b in land.bodies] or [np.nan])), float(np.mean([b.fat for b in land.bodies] or [np.nan])), land.pace, int(((land.kind == land.good) & (land.wait <= 0)).sum())])
        if look and (t == 2 or t % (YEAR // 2) == YEAR // 4):
            for b in land.bodies:
                if b.t:                                                     # not in the very step in which he was born
                    exams.append([t, b.k, b.t, b.fat, float(np.mean(lately[b.k])), *exam(brains[b.k], land, b, where).ravel()])
        if t % 1_000 == 0:
            gc.collect()
        if not land.bodies:
            break
    for b in land.bodies:
        write(b)
    return dict(lives=np.array(lives, float), book=np.array(book, float).reshape(-1, 8), exams=np.array(exams, float).reshape(-1, 11), year=np.array(year, float), seconds=time.time() - t0)


def job(*j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    part = p.with_suffix(".part.npz")
    np.savez_compressed(part, **r)
    part.replace(p)
    return j, r["seconds"], len(r["lives"])


def same_land(s=81, steps=250):
    """With the new laws turned off this is the land of the people, step for step."""
    import long
    import slope
    from dataclasses import replace
    from portable.worlds.growing import More
    from portable.worlds.winter import Turning, turning
    _, _, Name = ground("old")
    a = live("own", "", s, steps, False, (long.QuickGround, replace(More(), size=slope.SIZE, most=slope.MOST, year=300), Name))
    b = live("own", "", s, steps, False, (turning(long.QuickGround), Turning(size=slope.SIZE, most=slope.MOST, year=300, wave=False, burn=0), Name))
    return all(np.array_equal(a[q], b[q], equal_nan=True) for q in ("lives", "book", "year"))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        if len(a) == 1 or a[1] == "land":
            print("with the new laws off it is the land of the people:", same_land(), flush=True)
        for who in ([] if a[1:] == ["land"] else a[1:] or BOBS):
            x, y = live(who, "new", 81, 450), live(who, "new", 81, 450)
            print(who, "the same life twice:", all(np.array_equal(x[q], y[q], equal_nan=True) for q in ("lives", "book", "exams", "year")), f"| {len(x['exams'])} exams, {len(x['book'])} moments, {x['seconds']:.0f} s for 450 steps; at step 2 and later: good", x["exams"][x["exams"][:, 0] == 2][:, 5:8].mean(0).round(1), x["exams"][x["exams"][:, 0] > 2][:, 5:8].mean(0).round(1), flush=True)
    elif a[0] == "run":
        pick = lambda n, all_: a[n].split(",") if len(a) > n and a[n] != "-" else list(all_)
        jobs = [(w, l, int(s)) for s in pick(4, LANDS) for w in pick(2, BOBS) for l in pick(3, LAWS)]
        jobs, t = [j for j in jobs if not file(*j).exists()], time.time()
        print(len(jobs), "lands to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=2) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                j, sec, k = q.result()
                print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}: {' '.join(map(str, j))}, {k} Bobs, {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("WINTER DONE", flush=True)
    else:
        import look_winter
        look_winter.show(OUT, LANDS)
