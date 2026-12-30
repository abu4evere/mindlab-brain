"""Does he come to shun the one who takes, and not the other? (design/portable_brain/who_is_who_v1.md) PRACTICE BOBS ONLY (63,000,000 to 63,000,023), a look, never counted. Bob himself is not changed.
  python bob_who.py check        python bob_who.py run workers [bobs] [learners]        python bob_who.py show
One Bob in the room of scene.py for 16,000 steps (scenes of 7). Every Bob number lives twice: once the one smell is the taker's, once the other. After 8,000 steps the two neighbours change roles and keep their smells.
Who lives: own (Bob himself, counts .97 a step), far (the same, .99), copy (learns straight from relief, .9).
THE EXAM, when he is 2 steps old, then every 2,000 steps: a copy of him that learns nothing and is not curious is set down in the middle; nobody eats, nothing changes; 6 steps. To which side is he two cells away first, or to neither? At hunger .2, .4, .6, both sides, 3 times each:
  fruit     as in the scene           empty     the two neighbours, no fruit at all           taker, leaver, stranger     only this one, on one side, no fruit"""
import copy
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import scene as S                                                           # first: it sets one thread
import numpy as np

HERE = S.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "ahead"), str(HERE.parent / "picture"), str(HERE.parent / "growing")]
import ahead as H  # noqa: E402

STEPS, SWAP, EACH, HUNGER, TIMES = 16_000, 8_000, 2_000, (.2, .4, .6), 3
WHO, BOBS, POSES = ("own", "far", "copy"), range(63_000_000, 63_000_024), ("fruit", "empty", "taker", "leaver", "stranger")
OUT = HERE.parents[1] / "output" / "who"
file = lambda who, takes, i: OUT / who / str(takes) / f"{i}.json"


def exam(ag, land):
    """{pose: [hunger][towards, away]} of 6 each; for `fruit` and `empty` towards is the leaver's side. Afterwards he is as he was."""
    p, b = getattr(ag, "adds", None), land.bodies[0]
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in H.KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in H.HIS}
    me, room = {k: copy.copy(v) for k, v in b.__dict__.items() if k not in ("land", "_dice")}, {k: copy.copy(getattr(land, k)) for k in ("kind", "wait", "left", "by", "_near", "stand", "look", "mid", "since")}
    turn, out, T = np.random.default_rng([land.seed, 63]), {}, land.takes
    ag.learning = False
    for pose in POSES:
        got = np.zeros((len(HUNGER), 2), int)
        for j, h in enumerate(HUNGER):
            for side in (-1, 1):                                            # where the leaver stands, or the only one
                for _ in range(TIMES):
                    one = {"taker": T, "leaver": 1 - T, "stranger": 2}.get(pose)
                    pair = (T, 1 - T) if one is None else (None, one)       # (left, right) with the leaver or the only one to the right
                    land.set_down(b, int(turn.integers(4)), pair if side == 1 else pair[::-1], pose == "fruit")
                    ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                    if p:
                        for q, x in his.items():
                            setattr(p, q, copy.copy(x))
                    b.ended, b.belly = False, []
                    for _ in range(6):
                        b.hunger = h
                        b._move(ag.act(b._obs()))
                        if g := land.gone(b):
                            got[j, 0 if g == side else 1] += 1
                            break
        out[pose] = got.tolist()
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    b.__dict__.update(me)
    land.__dict__.update(room)
    return out


def live(who, takes, i, steps=STEPS, swap=SWAP, each=EACH, look=True):
    t0, ag = time.time(), H.born(who, i)
    from portable.body import check_obs
    land = S.Room(i, takes, swap)
    b, k, exams = land.bodies[0], 0, []
    ag.attach(b)
    o = check_obs(b.reset(0), b)
    for t in range(1, steps + 1):
        a = ag.act(o)
        x = check_obs(b.step(a), b)
        ag.learn(o, a, x)
        if x.done:
            k += 1
            x = check_obs(b.reset(k), b)
        o = x
        if t == 2 or t % each == 0:                                         # at the end of the first half the neighbours have just changed roles: the exam asks by the old ones
            if look is True:
                land.takes = takes if t <= swap else 1 - takes
                exams.append([t, exam(ag, land)])
                land.takes = takes if t < swap else 1 - takes
            else:
                ag._L.pb_clear_window(ag._c)
    s = np.array(land.scenes)
    tab = []                                                                # for every 1,000 steps: of 100 scenes he eats, he went to the leaver's side, to the taker's, how hungry he was at the beginning of a scene
    for lo in range(0, steps, 1000):
        q = s[(s[:, 0] >= lo) & (s[:, 0] < lo + 1000)]
        if len(q):
            tab.append([lo, *(float(100 * np.mean(v)) for v in (q[:, 2] == 1, q[:, 3] == 1, q[:, 3] == -1)), float(q[:, 1].mean())])
    return dict(who=who, takes=takes, bob=i, exams=exams, life=tab, bodies=k + 1, seconds=time.time() - t0)


def job(*j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for who in a[1:] or WHO:
            x, y, z = (live(who, 0, 31_000_001, 600, 300, 150, q) for q in (True, True, "window"))
            print(who, "the same life twice:", all(x[q] == y[q] for q in ("exams", "life")), "| looking changes nothing else:", x["life"] == z["life"], f"| {x['seconds']:.0f} s for 600 steps with {len(x['exams'])} exams, {z['seconds']:.0f} s without; last exam {x['exams'][-1]}", flush=True)
    elif a[0] == "run":
        bobs, who = int(a[2]) if len(a) > 2 else len(BOBS), a[3].split(",") if len(a) > 3 else WHO
        jobs, t = [j for i in BOBS[:bobs] for w in who for k in (0, 1) if not file(*(j := (w, k, i))).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 6 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("WHO DONE", flush=True)
    else:
        import look_who
        look_who.show()
