"""Where does the way get lost: in what he expects or in his picture of the next steps? (design/portable_brain/inside_v1.md). A look inside, nothing is changed.
  python inside.py check        python inside.py run workers 900 948        python inside.py show 900 948"""
import copy
import json
import sys
import time

import bob_hunts as B
import long
import numpy as np
import prey
import reach as Q
from concurrent.futures import ProcessPoolExecutor, as_completed
from portable.fast.engine import _p

OUT, WAYS, AGE = B.OUT.parent / "bob_inside", ("own", "true1", "true3"), 2_000
file = lambda s: OUT / f"{s}.json"
Q.FAR, Q.TIMES = (3, 5), 5
felt = lambda n: float(np.square(n).sum())


def twin(me):
    """A copy of him in a copy of the land, to see what would come; its dice are nobody's."""
    f, m, d = copy.copy(me.land), copy.copy(me), np.random.default_rng(0)
    f.__dict__.update({k: v.copy() for k, v in f.__dict__.items() if isinstance(v, np.ndarray)})
    f._dice = f._dice2 = f._life = f.wild = m._dice = d
    f._noses, f._near, f.buried, f.was, f.gone, f.beasts = None, None, dict(f.buried), {}, dict(f.gone), [copy.copy(x) for x in f.beasts]
    m.land, m.belly, f.bodies = f, list(m.belly), [m]
    return m


def truly(ag, me, deep, seen=None):
    """The rule of his planner (pb_plan) with true steps instead of imagined ones, nothing left out."""
    b, body, cfg, L = ag._bundles[ag._attached_id], ag._cbody[ag._attached_id], ag.cfg, ag._L

    def plan(z, n_actions, *_):
        best = np.full(n_actions, -np.inf)

        def go(m, h, hs, needs, first, depth, acc):
            for a in range(n_actions):
                k = twin(m)
                o = k.land.step([a])
                k0 = a if first is None else first
                n2 = np.array([k.hunger]) if k.ended else np.array(o[0].needs, float)
                gain = acc + cfg.gamma ** depth * cfg.reward_scale * (felt(needs) - felt(n2))
                if k.ended:
                    best[k0] = max(best[k0], gain)
                    continue
                hn, hsn = np.zeros(len(h)), np.zeros(len(h))
                L.pb_act(ag._c, body, 0, a, _p(np.array(o[0].senses, float)), _p(n2 - needs), _p(h), _p(hs), _p(hn), _p(hsn))
                best[k0] = max(best[k0], gain + cfg.gamma ** (depth + 1) * b.value.v(hn))
                if seen is not None and depth == 0:
                    seen[a] = o[0].senses.copy(), hn
                if depth + 1 < deep:
                    go(k, hn, hsn, n2, k0, depth + 1, gain)
        go(me, z.copy(), ag._hsn.copy(), np.array([me.hunger]), None, 0, 0.0)
        ties = np.flatnonzero(best == best.max())
        return int(ties[0] if len(ties) == 1 else ties[int(ag.rng.integers(len(ties)))]), 0
    return plan


def far(me):
    """Steps of the shortest way to the goal, and its first move."""
    n, seen, q = me.land.laws.size, {(me.at, me.heading)}, Q.deque([(me.at, me.heading, None, 0)])
    while q:
        at, h, first, d = q.popleft()
        if at == me.goal and d:
            return d, first
        for a in range(3):
            k = (h + a - 1) % 4
            to = (at[0] + Q.STEPS[k][0], at[1] + Q.STEPS[k][1])
            if 0 <= to[0] < n and 0 <= to[1] < n and (to, k) not in seen:
                seen.add((to, k))
                q.append((to, k, a if first is None else first, d + 1))


def asked(ag, land, b):
    was = {k: copy.copy(getattr(ag, k)) for k in ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")}
    dice, plan, out = ag.rng.bit_generator.state, ag.plan_fn, {}
    v, ag.learning = ag._bundles[ag._attached_id].value.v, False

    def fresh():
        for k in ("h", "h_slow", "prev_action", "prev_needs"):
            setattr(ag, k, copy.copy(was[k]))

    def mover(way):
        def start(me):
            fresh()
            ag.plan_fn = plan if way == "own" else truly(ag, me, int(way[-1]))
            return ag.act
        return start
    for way in WAYS:
        out[way] = Q.reach(land, b, mover(way))
    E = np.zeros((2, 2, 9))                                                 # what he expects on the straight way; with the fruit, with nothing; sum and number; by steps still to go

    def straight(me):
        fresh()
        thing = 0 if me.land.wait[me.goal] <= 0 and me.land.kind[me.goal] == me.land.good else 1 if not me.land.beasts else None

        def look(z, *_):
            d, a = far(me)
            if thing is not None and d < 9:
                E[thing, :, d] += v(z), 1
            return a, 0
        ag.plan_fn = look
        return ag.act
    Q.reach(land, b, straight)
    out["expects"] = E.tolist()
    ag.plan_fn = plan
    for k, x in was.items():
        setattr(ag, k, x)
    ag.rng.bit_generator.state = dice
    return out


def lives(s, steps=AGE, ages=(AGE,)):
    B.Wild, B.asked, B.AGES = Q.Still, asked, ages
    return B.live("law", s, steps)


def one(s):
    r = lives(s)
    long.save(file(s), r)
    return s, r


def check():
    prey.BEASTS.update(B.NUMBERS, first=20)
    land = Q.Still(79, 3, B.More())
    ags = {b.k: B.born(B.FIRST_PARENT, 5_790_000 + b.k) for b in land.bodies}
    for b in land.bodies:
        ags[b.k].attach(b)
    now = {b.k: b._obs() for b in land.bodies}
    for t in range(150):
        who = list(land.bodies)
        m = [ags[b.k].act(now[b.k]) for b in who]
        land.step(m)
        for b, a in zip(who, m):
            o = b._obs()
            if not b.ended:
                ags[b.k].learn(now[b.k], a, o)
            now[b.k] = o
    b = land.bodies[0]
    ag, pars = ags[b.k], lambda: np.concatenate([p.ravel() for m in (ags[b.k].value.opt, ags[b.k].model.opt, ags[b.k].encoder._core_opt()) for q in m.modules for p in q.params.values()])
    before, state, ok, same = pars().copy(), (ag.h.copy(), ag.prev_action, ag.rng.bit_generator.state), [], []
    where = (land.kind.copy(), land.wait.copy(), b.at, b.hunger, [x.at for x in land.beasts])
    t0 = time.time()
    out = asked(ag, land, b)
    print(f"one Bob asked: {time.time() - t0:.1f} s", json.dumps(out)[:200])
    print("he and the land are as before:", (before == pars()).all() and (state[0] == ag.h).all() and state[1:] == (ag.prev_action, ag.rng.bit_generator.state) and (where[0] == land.kind).all() and (where[1] == land.wait).all() and where[2:] == (b.at, b.hunger, [x.at for x in land.beasts]))
    was, ag.learning = ag.plan_fn, False                                    # what he is shown is what comes: smells and inner picture after the step he takes

    def mover(me):
        box = [{}, None]

        def move(o):
            if box[1] is not None:
                ok.append(np.allclose(box[0][box[1]][0], o.senses, atol=1e-9))
            shown = box[0].get(box[1])
            box[0] = {}
            ag.plan_fn = truly(ag, me, 1, box[0])
            box[1] = ag.act(o)
            if shown is not None:
                same.append(np.allclose(shown[1], ag.h, atol=1e-9))
            return box[1]
        return move
    Q.reach(land, b, mover)
    ag.plan_fn = was
    print(f"what he is shown is what comes: smells {sum(ok)} of {len(ok)}, inner picture {sum(same)} of {len(same)}")


def show(seeds):
    R = [json.loads(file(s).read_text())["lives"] for s in seeds if file(s).exists()]
    G = [[x["asked"][str(AGE)] for x in L if str(AGE) in x["asked"]] for L in R]
    n = np.array([len(g) for g in G], float)
    pick = np.vstack([np.arange(len(R)), np.random.default_rng(0).integers(len(R), size=(10_000, len(R)))])
    print(f"{len(R)} lands, {int(n.sum())} grown ones\n\nof 100 times he got there" + "".join(f"{t + ' ' + str(D):>11s}" for t in Q.THINGS for D in Q.FAR) + "      part of the possible: fruit 3, fruit 5, animal 3, animal 5")
    part = {}
    for w in WAYS:
        S = np.array([np.sum([g[w] for g in q] or [[0] * 6], 0) for q in G], float)
        v = 100 * S[pick].sum(1) / (Q.TIMES * n[pick].sum(1))[:, None]
        p = part[w] = np.stack([(v[:, i] - v[:, 4 + i % 2]) / (100 - v[:, 4 + i % 2]) for i in range(4)], 1)
        print(f"  {w:24s}" + "".join(f"{x:11.1f}" for x in v[0]) + "      " + "  ".join(f"{p[0, i]:.2f} [{np.percentile(p[1:, i], .5):.2f}, {np.percentile(p[1:, i], 99.5):.2f}]" for i in range(4)))
    for a, b, i, name in (("true3", "own", 1, "fruit from 5"), ("true1", "own", 0, "fruit from 3"), ("true1", "own", 1, "fruit from 5"), ("true3", "own", 3, "animal from 5")):
        d = part[a][:, i] - part[b][:, i]
        print(f"  {name}: {a} minus {b} {d[0]:+.2f} [{np.percentile(d[1:], .5):+.2f}, {np.percentile(d[1:], 99.5):+.2f}]")
    d, p = part["true3"][:, 1] - part["own"][:, 1], part["true3"][0, 1]
    print("HE EXPECTS IT OUT THERE, HIS PICTURE IS TOO COARSE:", bool(p >= .5 and np.percentile(d[1:], .5) > 0), "| HE EXPECTS NOTHING OUT THERE:", bool(p < .25))
    E = np.array([np.sum([g["expects"] for g in q] or [np.zeros((2, 2, 9))], 0) for q in G])
    m = E[pick].sum(1)
    m = m[:, :, 0] / np.maximum(1, m[:, :, 1])
    print("\nwhat he expects on the straight way, by steps still to go (1 to 6)\n  with the fruit   " + " ".join(f"{x:7.2f}" for x in m[0, 0, 1:7]) + "\n  with nothing     " + " ".join(f"{x:7.2f}" for x in m[0, 1, 1:7]))
    d = m[:, 0] - m[:, 1]
    print("  the difference   " + " ".join(f"{d[0, k]:+.2f} [{np.percentile(d[1:, k], .5):+.2f}, {np.percentile(d[1:, k], 99.5):+.2f}]" for k in range(1, 7)))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check()
    elif a[0] == "run":
        jobs, t0 = [s for s in range(int(a[2]), int(a[3])) if not file(s).exists()], time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, s) for s in jobs]), 1):
                s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} land {s}: {r['alive']} alive, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t0) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("INSIDE DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
