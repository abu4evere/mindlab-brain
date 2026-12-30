"""How far ahead can he accept a hurt? One Bob alone in the land with holes (worlds/holes.py). PRACTICE BOBS ONLY (990,000 to 990,023), a look, never counted. Bob himself is not changed. The plan: design/portable_brain/hungry_ground_v1.md.
  python ahead.py check        python ahead.py run workers bobs [learners]        python ahead.py show
Four kinds of land, the same holes, the same ends:   meal   the water is cold and there is a meal at the end        empty  cold, and nothing at the end
                                                     warm   not cold, with the meal                                 plain  not cold, nothing at the end
Ways: the meal comes 1, 5, 20 or 60 steps after he stepped in. Cost, meal and how poor the land is: chosen with walkers (worth.py) before any Bob.
Who lives: own (the first parent, counts .97 a step), far (the same, but .99), copy (own_eyes.py "both alone again held", .9), newborn (own who never learns)
THE EXAM, every 1,000 steps: a copy of him that learns nothing and feels no curiosity stands beside each of the 6 holes, once with the hole to his left, ahead and to his right, once at each hunger of .2, .4 and .6; no ripe fruit within 5 cells. Does his first move take him in? 54 such moments, the same in every kind of land. By dice 33 of 100.
              One thing it does change: the engine drops the piece of at most 16 steps he was just learning his senses from, eight times in 8,000 steps, in every kind of land alike (`check` shows that it is only that).
WHAT IT IS WORTH TO HIM (ChatGPT), at the end of his life: beside each hole at each hunger two copies of him that learn nothing and are not curious; one goes in, one does not, then both live 200 steps by what he has learned. What they felt, each later step counting as much less as it does for him.
IN HIS LIFE: every moment with a hole one step away: how hungry, did he go in."""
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
KINDS, WAYS = {"meal": (1, 1), "empty": (1, 0), "warm": (0, 1), "plain": (0, 0)}, (1, 5, 20, 60)
COST, MEAL, POOR, STEPS, EACH, HUNGER = .10, .7, 1_600, 8_000, 1_000, (.2, .4, .6)
LEARNERS, OUT = ("own", "far", "copy", "newborn"), HERE.parents[1] / "output" / "ahead"
COUNTS = {"own": .97, "far": .99, "copy": .9, "newborn": .97}
OF = {"newborn": (5,)}                                                      # he never learns, so one way is enough
KEEP, HIS = ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning"), ("last", "now", "prev", "held", "z", "felt", "x")
file = lambda who, kind, way, i: OUT / who / f"{kind}_{way}" / f"{i}.json"


def born(who, seed):
    import own_eyes as O                                                    # first of all it sets the paths and the engine
    if who == "copy":
        return O.copy_("both alone again held", O.W.born(O.V.FIRST_PARENT, seed, "own"), seed)
    if who == "far":
        from dataclasses import replace
        O.A.engine()
        import repair
        from portable.config import Config
        return repair.Bob(seed, base=dict(cfg=replace(Config(), gamma=COUNTS[who])))
    ag = O.W.born(O.V.FIRST_PARENT, seed, "own")
    ag.learning = who != "newborn"
    return ag


def exam(ag, land):
    """[hunger][side]: how many of the 6 holes he steps into. Afterwards he is as he was."""
    import copy
    from portable.worlds.seeds import STEPS as GO
    p = getattr(ag, "adds", None)
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in HIS}
    me, wait, b = {k: copy.copy(v) for k, v in land.bodies[0].__dict__.items() if k not in ("land", "_dice")}, land.wait.copy(), land.bodies[0]
    turn, out = np.random.default_rng([land.seed, 53]), np.zeros((len(HUNGER), 3), int)
    R, C = np.mgrid[:land.laws.size, :land.laws.size]
    ag.learning = False
    for r, c in land.holes:
        for side in range(3):
            look = int(turn.integers(4))
            dr, dc = GO[(look + side - 1) % 4]
            at = (int(r - dr), int(c - dc))
            land.wait[:] = np.where((np.maximum(abs(R - at[0]), abs(C - at[1])) <= 5) & (wait <= 0), 1e9, wait)
            for j, h in enumerate(HUNGER):
                b.at, b.heading, b.hunger, b.under, b.stopped = at, look, h, 0, 0.0
                ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                if p:
                    for q, x in his.items():
                        setattr(p, q, copy.copy(x))
                out[j, side] += ag.act(b._obs()) == side
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    b.__dict__.update(me)
    land.wait[:] = wait
    return out.tolist()


def worth(ag, land, who):
    """For each hunger and hole: going in minus staying out, in relief as he counts it. Only at the end of his life: nothing is put back."""
    import copy
    from portable.worlds.seeds import STEPS as GO
    p, turn, out = getattr(ag, "adds", None), np.random.default_rng([land.seed, 54]), []
    was, his = {k: copy.copy(getattr(ag, k)) for k in KEEP}, p and {q: copy.copy(getattr(p, q, None)) for q in HIS}
    ag.learning = False
    for h in HUNGER:
        for n, (r, c) in enumerate(land.holes):
            side, look = int(turn.integers(3)), int(turn.integers(4))
            dr, dc = GO[(look + side - 1) % 4]
            other, two = int(turn.choice([x for x in range(3) if x != side])), []
            for first in (side, other):
                l = copy.deepcopy(land)
                b = l.bodies[0]
                b.at, b.heading, b.hunger, b.under, b.stopped, b.ended = (int(r - dr), int(c - dc)), look, h, 0, 0.0, False
                ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                if p:
                    for q, x in his.items():
                        setattr(p, q, copy.copy(x))
                ag.rng, felt = np.random.default_rng([land.seed, 55, n]), [h * h]
                for t in range(200):
                    a = ag.act(b._obs())
                    if t == 0:
                        a = ag.prev_action = first
                        if p:
                            p.prev = first
                    b.step(a)
                    felt.append(b.hunger ** 2)
                    if b.ended:
                        break
                g = -10 * np.diff(felt)
                two.append(float((g * COUNTS[who] ** np.arange(len(g))).sum()))
            out.append([h, two[0] - two[1]])
    return out


def live(who, kind, way, i, steps=STEPS, each=EACH, look=True):
    t0, ag = time.time(), born(who, i)
    from portable.body import check_obs
    from portable.worlds.holes import Holed
    from portable.worlds.seeds import Laws
    cold, fed = KINDS[kind]
    land = Holed(i, way, COST * cold, MEAL * fed, laws=Laws(ripen=POOR))
    b, k, book, trips, exams, sums, due, above = land.bodies[0], 0, [], [], [], [], each, 0
    learns = ag.learning
    ag.attach(b)
    o, count = check_obs(b.reset(i * 1000), b), np.zeros(5)
    for t in range(1, steps + 1):
        side, h, under = b.beside(), b.hunger, b.under
        a = ag.act(o)
        x = check_obs(b.step(a), b)
        if learns:
            ag.learn(o, a, x)
        if side >= 0:
            book.append([t, round(h, 4), side, int(b.into)])
        if b.into:
            trips.append([t, round(h, 4)])
        count += (b.ate == 1, b.ate == 0, x.done, b.hunger, under > 0)
        if x.done:
            k += 1
            x = check_obs(b.reset(i * 1000 + k), b)
        o, above = x, 0 if b.under else above + 1
        if t % 1000 == 0:
            sums.append([float(q) for q in count])
            count = np.zeros(5)
        if look and t >= due and above >= 5:                                # not in the water, nor just out of it
            exams.append([t, exam(ag, land)] if look != "window" else ag._L.pb_clear_window(ag._c))
            due += each
    while b.under:                                                          # he comes out of the water first; no longer written down
        a = ag.act(o)
        x = check_obs(b.step(a), b)
        if learns:
            ag.learn(o, a, x)
        o = x
    return dict(worth=worth(ag, land, who) if look is True else [], book=book, trips=trips, exams=exams, sums=sums, bodies=k + 1, seconds=time.time() - t0)


def job(*j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for who in LEARNERS:                                                # does looking change his life? is a life the same twice?
            x, y = (live(who, "meal", 5, 31_000_001, 1_200, 200, q) for q in (True, "window"))
            print(who, "besides that looking changes nothing:", all(x[q] == y[q] for q in ("book", "trips", "sums")), f"| {len(x['exams'])} exams, {len(x['book'])} moments beside a hole, {len(x['trips'])} trips, {x['seconds']:.0f} s and {y['seconds']:.0f} s for 1,200 steps", flush=True)
    elif a[0] == "run":
        who = a[3].split(",") if len(a) > 3 else LEARNERS
        jobs = [(w, k, d, i) for i in range(990_000, 990_000 + int(a[2])) for w in who for d in OF.get(w, WAYS) for k in KINDS]
        jobs, t = [j for j in jobs if not file(*j).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 24 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("AHEAD DONE", flush=True)
    else:
        toss = np.random.default_rng(0)
        for who in LEARNERS:
            S = [i for i in range(990_000, 990_024) if all(file(who, k, d, i).exists() for k in KINDS for d in OF.get(who, WAYS))]
            if not S:
                continue
            I = toss.integers(len(S), size=(10_000, len(S)))
            get = {(k, d): [json.loads(file(who, k, d, i).read_text()) for i in S] for k in KINDS for d in OF.get(who, WAYS)}
            band = lambda x: "{:+6.1f} [{:+.1f}, {:+.1f}]".format(x.mean(), *np.quantile(x[I].mean(1), (.025, .975)))
            into = lambda r, lo: 100 * np.mean([e[1] for e in r["exams"] if e[0] >= lo]) / 6
            print(f"\n{who} ({COUNTS[who]} a step), {len(S)} practice Bobs. THE EXAM, steps 6,000 to 8,000: of 100 moments his first move takes him in")
            for d in OF.get(who, WAYS):
                x = {k: np.array([into(r, 6_000) for r in get[k, d]]) for k in KINDS}
                clear = [np.quantile((x["meal"] - x[k])[I].mean(1), .025) > 0 for k in ("empty", "plain")]
                w = np.array([np.mean([q[1] for q in r["worth"]]) if r["worth"] else np.nan for r in get["meal", d]])
                live_ = [np.mean(z) * 100 if (z := [q[3] for r in get[k, d] for q in r["book"] if q[0] > 6_000 and .1 <= q[1] <= .6]) else np.nan for k in KINDS]
                trips = [np.mean([sum(q[0] > 6_000 for q in r["trips"]) for r in get[k, d]]) for k in KINDS]
                print(f"  meal after {d:2d}:  " + "  ".join(f"{k} {v.mean():5.1f}" for k, v in x.items()) + f"   | meal - empty {band(x['meal'] - x['empty'])}, meal - plain {band(x['meal'] - x['plain'])}, warm - meal {band(x['warm'] - x['meal'])}"
                      + f"   {'HE ACCEPTS THE HURT' if all(clear) else 'not shown'}\n{'':17s}worth to him {np.nanmean(w):+.2f} (above zero in {int((w > 0).sum())} of {int(np.isfinite(w).sum())} Bobs)   in his life, last 2,000 steps, of 100 " + "/".join(f"{v:.0f}" for v in live_) + "   trips " + "/".join(f"{v:.0f}" for v in trips)
                      + "   hunger " + "/".join(f"{np.mean([np.array(r['sums'])[-2:, 3].sum() / 20 for r in get[k, d]]):.0f}" for k in KINDS) + "   bodies " + "/".join(f"{np.mean([r['bodies'] for r in get[k, d]]):.0f}" for k in KINDS))
