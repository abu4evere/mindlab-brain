"""Food that works late (worlds/late.py): does a lesson that reaches back find out which fruit is good, when what it does comes only some steps after the bite? (design/portable_brain/late_food_v1.md) PRACTICE BOBS ONLY (66,000,000 to 66,000,023), a look, never counted. Bob himself is not changed.
Who lives, 8,000 steps each, alone in a room of 15 x 15 with 12 good and 12 bad plants:
  copy     learns straight from his relief, as he was          reach9   the same, his lesson reaches back (back.py, b = .9)
  cut9     reach9, but the lesson stops where he did not do what he now thinks best (Watkins)          bob   Bob himself, the first parent
When it works: `0` at once, `4`, `8` steps after the bite, `dice` 2 to 6 steps after, thrown anew for each bite.
Ways: own    what comes to him comes from his own bites          given   it comes as it came in the life of the next Bob number (reach9, own), whatever he bites
THE EXAM, when he is 2 steps old, then every 2,000 steps: a copy of him that learns nothing and is not curious stands in the middle of the empty room; a good fruit lies to one side of him and a bad one to the other, both just as far ahead and aside: 6 places, each both ways round. 10 steps; nothing works in it. At hunger .2, .4, .6, these 12 tries each: which one does he bite first, or neither?
  SAME MOMENTS, OTHER LESSON (ChatGPT): copy and reach9 are asked twice, once with the lines he lives by and once with the lines the other lesson (b = .9, b = 0) draws from the very same moments. So that learning better can be told from living better.
  python late_food.py check        python late_food.py run workers        python late_food.py show        python late_food.py second"""
import copy
import json
import sys
import time

import reach as T                                                           # first: it sets one thread and the paths
import ahead as H  # noqa: E402
import numpy as np  # noqa: E402

from portable.worlds.late import LateLand  # noqa: E402
from portable.worlds.seeds import STEPS as GO  # noqa: E402

BOBS, STEPS, EACH, HUNGER, TRIES, LAST = range(66_000_000, 66_000_024), 8_000, 2_000, (.2, .4, .6), 12, 10
AFTER, OUT = {"0": 0, "4": 4, "8": 8, "dice": (2, 6)}, T.K.HERE.parents[1] / "output" / "late"
MID, PLACES, LINES = (7, 7), ((0, 3), (1, 2), (2, 1), (1, 3), (2, 2), (3, 1)), ("R", "mid", "wide", "known", "k", "back")
file = lambda who, after, way, i: OUT / who / f"{way}_{after}" / f"{i}.json"
beside = lambda i: BOBS[(i - BOBS[0] + 1) % len(BOBS)]
JOBS = [(w, a, "own") for a in AFTER for w in ("copy", "reach9")] + [("cut9", a, "own") for a in ("4", "dice")] + [("bob", a, "own") for a in ("0", "4")] + [("reach9", a, "given") for a in ("4", "dice")]


def born(who, i):
    return H.born("own", i) if who == "bob" else T.born(None if who == "copy" else .9, i, who == "cut9")


def asked(ag, land):
    """[hunger][good first, bad first] of TRIES. Afterwards all is as it was."""
    p, b = getattr(ag, "adds", None), land.bodies[0]
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in H.KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in H.HIS}
    me, room = {k: copy.copy(v) for k, v in b.__dict__.items() if k != "land"}, {k: copy.copy(v) for k, v in land.__dict__.items() if k != "bodies"}
    b._dice, land._dice2, land.wait_dice = (np.random.default_rng([land.seed, 62, n]) for n in range(3))
    turn, out, land.given, land.came = np.random.default_rng([land.seed, 63]), np.zeros((len(HUNGER), 2), int), None, []
    ag.learning = False
    for j, h in enumerate(HUNGER):
        for n in range(TRIES):
            land.kind, land.wait, land._near = np.full_like(land.kind, -1), np.zeros_like(land.wait), None
            look, left = int(turn.integers(4)), n % 2 == 0
            (fr, fc), (dr, dc), (on, to) = GO[look], GO[(look + 1) % 4], PLACES[n // 2]
            for kind, s in ((land.good, -to if left else to), (1 - land.good, to if left else -to)):
                land.kind[MID[0] + on * fr + s * dr, MID[1] + on * fc + s * dc] = kind
            b.at, b.heading, b.stopped, b.ended, b.belly, b.due = MID, look, 0.0, False, [], []
            ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
            if p:
                for q, x in his.items():
                    setattr(p, q, copy.copy(x))
            for _ in range(LAST):
                b.hunger = h
                b._move(ag.act(b._obs()))
                if b.ate >= 0:
                    out[j, 1 - b.ate] += 1
                    break
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    b.__dict__.update(me)
    land.__dict__.update(room)
    return out.tolist()


def other_lesson(ag, land, b):
    """The exam once more, with the lines the lesson b draws from the same moments. Afterwards he has his own lines again."""
    p = ag.adds
    lines, who, his = {q: getattr(p, q, None) for q in LINES}, p.__class__, (getattr(p, "b", None), getattr(p, "cut", None))
    p.__class__, p.b, p.cut = T.Reach, b, False
    p.lay()
    out = asked(ag, land)
    p.__class__ = who
    p.__dict__.update(lines)
    p.b, p.cut = his
    return out


def live(who, after, way, i, steps=STEPS, each=EACH, look=True):
    t0, ag = time.time(), born(who, i)
    from portable.body import check_obs
    given = json.loads(file("reach9", after, "own", beside(i)).read_text())["came"] if way == "given" else None
    land = LateLand(i, AFTER[after], given)
    b, k, exams, bites, felt, ends = land.bodies[0], 0, [], [], 0.0, []
    ag.attach(b)
    o, tab = check_obs(b.reset(0), b), []
    for t in range(1, steps + 1):
        a = ag.act(o)
        x = check_obs(b.step(a), b)
        ag.learn(o, a, x)
        felt += b.hunger
        if b.ate >= 0:
            bites.append((t, b.ate))
        if x.done:
            k += 1
            x = check_obs(b.reset(k), b)
        o = x
        if t % 1000 == 0:
            tab.append([t, sum(g for s, g in bites if s > t - 1000), sum(1 - g for s, g in bites if s > t - 1000), felt / 1000, k])
            felt = 0.0
        if t == 2 or t % each == 0:
            if look is True:
                e = [t, asked(ag, land)]
                if t > 2 and who in ("copy", "reach9"):
                    e.append(other_lesson(ag, land, .9 if who == "copy" else 0.0))
                exams.append(e)
            else:
                ag._L.pb_clear_window(ag._c)
    return dict(who=who, after=after, way=way, bob=i, exams=exams, life=tab, came=land.came, bodies=k + 1, seconds=time.time() - t0)


def job(j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for who in a[1:]:
            x, y, z = (live(who, "4", "own", 31_000_002, 900, 300, q) for q in (True, True, "window"))
            print(who, "| the same life twice:", all(x[q] == y[q] for q in ("exams", "life", "came")), "| looking changes nothing else:", all(x[q] == z[q] for q in ("life", "came")), f"| {x['seconds']:.0f} s for 900 steps with {len(x['exams'])} exams, {z['seconds']:.0f} s without; last exam {x['exams'][-1]}", flush=True)
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs = [(w, f, y, i) for w, f, y in JOBS for i in BOBS if not file(w, f, y, i).exists()]
        n, t, total = 0, time.time(), len(jobs)
        print(total, "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for part in ([j for j in jobs if j[2] == "own"], [j for j in jobs if j[2] == "given"]):      # what is given must have been lived first
                for q in as_completed([ex.submit(job, j) for j in part]):
                    (j, sec), n = q.result(), n + 1
                    if n % 12 == 0:
                        print(f"{time.strftime('%H:%M:%S')} {n} of {total}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (total - n) / 60:.0f} min to go", flush=True)
        print("LATE DONE", flush=True)
    else:
        import look_late
        getattr(look_late, a[0])()
