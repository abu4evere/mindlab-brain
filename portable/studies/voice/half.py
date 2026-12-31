"""The two halves of a voice, each alone, with a walker of ours as the other body: the scenes of scene2.py. A diagnosis of what he CAN learn; no talk between two who both learned is claimed from it. (design/portable_brain/voice_v1.md) PRACTICE BOBS ONLY (64,000,000 to 64,000,023), a look, never counted. Bob himself is not changed.
  python half.py check [learners]        python half.py run workers [bobs] [learners]        python half.py show
One Bob number lives six times, 10,000 steps each: half `come` (does he learn to come to a call?) and half `call` (does he learn to call?), each `now`, `other` and `never` (see scene2.py). In half call, `other`: the walker comes as he came in the `now` life of the next Bob number (after the last the first); so all `now` lives come first.
THE EXAM, when he is 2 steps old, then every 2,000 steps: a copy of him that learns nothing and is not curious is set down in the middle; nobody else moves, nothing is eaten, nothing opens; at hunger .2, .4, .6, 6 tries each.
  half come, 6 steps: to which side is he two cells away first, or to neither? No fruit anywhere.
      empty    nobody is there; a sound comes from an empty place 5 cells to his left or right, at once and after 3 steps
      two      a body on each side, as in the scene; one of them calls
  half call, 4 steps: how many of them does he call?
      closed   a closed fruit one step from him, the other body 5 cells away                 beside   the same, but the other body stands at the fruit already
      ripe     a ripe fruit 1 to 4 steps from him, the other body 5 cells away                    nothing  no fruit, the other body 5 cells away"""
import copy
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed

import scene2 as S                                                          # first: it sets one thread
import numpy as np

HERE = S.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "ahead"), str(HERE.parent / "picture"), str(HERE.parent / "growing")]
import ahead as H  # noqa: E402

STEPS, EACH, HUNGER, TIMES = 10_000, 2_000, (.2, .4, .6), 3
WHO, HALVES, WAYS, BOBS = ("copy",), ("come", "call"), ("now", "other", "never"), range(64_000_000, 64_000_024)
POSES, LAST = {"come": ("empty", "two"), "call": ("closed", "beside", "ripe", "nothing")}, {"come": 6, "call": 4}
OUT = HERE.parents[1] / "output" / "voice"
ROOM = ("kind", "wait", "left", "by", "_near", "hard", "cracks", "since", "goes", "look", "him", "what", "stand", "sound", "side", "where")
file = lambda who, half, way, i: OUT / who / half / way / f"{i}.json"


def exam(ag, land):
    """{pose: ...}: half come [hunger][towards, away] of 6 each; half call [hunger] calls in 24 steps. Afterwards all is as it was."""
    p, b, half = getattr(ag, "adds", None), land.bodies[0], land.half
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in H.KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in H.HIS}
    me, room = {k: copy.copy(v) for k, v in b.__dict__.items() if k not in ("land", "_dice")}, {k: copy.copy(getattr(land, k)) for k in ROOM if hasattr(land, k)}
    turn, out = np.random.default_rng([land.seed, 93]), {}
    ag.learning = False
    for pose in POSES[half]:
        got = np.zeros((len(HUNGER), 2), int)
        for j, h in enumerate(HUNGER):
            for side in (-1, 1):
                for _ in range(TIMES):
                    look, land.kind[:], land.wait[:], land._near, land.hard, land.stand, there = int(turn.integers(4)), -1, 0, None, S.NONE, [], None
                    b.at, b.heading, b.stopped, b.loud, b.ended, b.belly = S.MID, look, 0.0, False, False, []
                    one, two = (int(x) for x in turn.permutation(2))
                    if half == "come":
                        there = S.seen(look, 0, S.AWAY * side)
                        land.stand = [] if pose == "empty" else [(one, there), (two, S.seen(look, 0, -S.AWAY * side))]
                    else:
                        d, q = int(turn.integers(4)), int(turn.integers(S.AWAY + 1))
                        land.stand = [(one, S.seen(d, S.AWAY - q, q))]
                        if pose in ("closed", "beside"):
                            way = ((1, 0), (0, 1), (0, -1))[int(turn.integers(3))]
                            land.hard = S.seen(look, *way)
                            if pose == "beside":
                                land.stand = [(one, S.seen(look, 2 * way[0], 2 * way[1]))]
                        elif pose == "ripe":
                            while (at := S.seen(int(turn.integers(4)), (n := int(turn.integers(1, 5))) - (q := int(turn.integers(n))), q)) == land.stand[0][1]:
                                pass
                            land._plant(at, land.good, 0, left=10 ** 9)
                    ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                    if p:
                        for q, x in his.items():
                            setattr(p, q, copy.copy(x))
                    soon = 0
                    for n in range(LAST[half]):
                        b.hunger, land.sound = h, there if n % 3 == 0 else None
                        a = ag.act(b._obs())
                        b._move(a)
                        if half == "call":
                            got[j, 0] += a == 3
                            soon |= a == 3 and n < EARLY
                        elif g := S.gone(b, S.STEPS[look]):
                            got[j, 0 if g == side else 1] += 1
                            break
                    if half == "call":
                        got[j, 1] += soon
        out[pose] = got.tolist() if half == "come" or EARLY else got[:, 0].tolist()
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    b.__dict__.update(me)
    land.__dict__.update(room)
    return out


EARLY = 0                                                                   # half9.py: also count the tries in which he calls within his first so many steps
beside = lambda i: BOBS[(i - BOBS[0] + 1) % len(BOBS)]


def live(who, half, way, i, steps=STEPS, each=EACH, look=True):
    t0, ag = time.time(), H.born(who, i)
    from portable.body import check_obs
    went = None
    if (half, way) == ("call", "other"):
        w = json.loads(file(who, half, "now", beside(i)).read_text())["went"]
        went = {0: w[0], 1: w[1]}
    land = S.Scene(i, half, way, went)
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
        if t == 2 or t % each == 0:
            if look is True:
                exams.append([t, exam(ag, land)])
            else:
                ag._L.pb_clear_window(ag._c)
    s = np.array(land.scenes[:-1])
    mean, tab = lambda v: float(100 * np.mean(v)) if len(v) else None, []   # for every 1,000 steps: of 100 scenes with a closed fruit he eats, of 100 with a ripe one; he went to the side with the fruit, to the other; calls in 100 scenes, closed and ripe; the other came, of 100; how hungry he was at the beginning
    for lo in range(0, steps, 1000):
        q = s[(s[:, 0] >= lo) & (s[:, 0] < lo + 1000)]
        c, r = q[q[:, 4] == 1], q[q[:, 4] == 0]
        tab.append([lo, mean(c[:, 2]), mean(r[:, 2]), mean(c[:, 3] == 1), mean(c[:, 3] == -1), mean(c[:, 5]), mean(r[:, 5]), mean(c[:, 6]), float(q[:, 1].mean())])
    return dict(who=who, half=half, way=way, bob=i, exams=exams, life=tab, bodies=k + 1, went=[land.told[0], land.told[1]], seconds=time.time() - t0)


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
            for half in HALVES:
                x, y, z = (live(who, half, "now", 31_000_002, 900, 300, q) for q in (True, True, "window"))
                print(who, half, "| the same life twice:", all(x[q] == y[q] for q in ("exams", "life")), "| looking changes nothing else:", x["life"] == z["life"], f"| {x['seconds']:.0f} s for 900 steps with {len(x['exams'])} exams, {z['seconds']:.0f} s without; last exam {x['exams'][-1]}", flush=True)
    elif a[0] == "run":
        bobs, who = int(a[2]) if len(a) > 2 else len(BOBS), a[3].split(",") if len(a) > 3 else WHO
        jobs, t, n = [j for v in WAYS for w in who for i in BOBS[:bobs] for h in HALVES if not file(*(j := (w, h, v, i))).exists()], time.time(), 0
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for first in (True, False):
                for q in as_completed([ex.submit(job, *j) for j in jobs if (j[2] == "now") == first]):
                    (j, sec), n = q.result(), n + 1
                    if n % 6 == 0:
                        print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("VOICE DONE", flush=True)
    else:
        import look_half
        look_half.show()
