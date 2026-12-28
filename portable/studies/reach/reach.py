"""Longer stretches (design/portable_brain/longer_stretches_v1.md): two kinds of newborn Bobs side by side in the growing land, alike in everything but how far back a mistake reaches: 16 steps (today) or 128. A hint, no test.
  python reach.py run 6 600 648 12000 mixed       workers, lands from, to, steps, who lives there; what is done is skipped
  python reach.py run 6 600 606 12000 newborn,random      beside them: 48 who never learn; 48 who move by dice
  python reach.py show 600 648
  python reach.py check 1|2|3
mixed: 24 first ones of each kind in one land; a child is of its parent's kind and knows nothing. No land law is changed, nothing costs more, nobody is told anything."""
import ctypes as C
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
sys.path[:0] = [str(HERE.parents[2]), str(HERE.parent / "growing"), str(HERE)]
import build  # noqa: E402
import long  # noqa: E402
import slope  # noqa: E402
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import More  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402

OUT, KINDS, FIRST = HERE.parents[1] / "output" / "reach", (16, 128), 48
LAGS, EVERY, OLD, AWAY = (20, 50, 100, 200), 5, 100, 3                     # read out every 5th step; a hiding place is old after 100 steps; away = more than 3 cells
DIDS = {"": 0, "take": 1, "bury": 2, "dig": 3}
DIR = np.array(STEPS)
file = lambda who, s: OUT / who / f"{s}.json"


def born(reach, seed):
    ag = build.born(build.FIRST_PARENT, seed)
    from portable.fast import engine
    import engine as mine
    if engine.LIB != mine.LIB:                                              # the first call of all sets the paths; from then on this study's engine
        engine.LIB, engine._lib = mine.LIB, None
        return born(reach, seed)
    f = ag._L.pb_reach
    f.restype, f.argtypes = None, [C.c_void_p, C.c_int]
    f(ag._c, reach)
    return ag


def explained(X, Y, near):
    """How much of Y a straight-line reading of X tells about moments it was not made from: five stretches of his life, each read with what was learned from the others (`near` samples beside it left out). 1 = all, 0 = nothing."""
    n, wrong, all_ = len(X), 0.0, 0.0
    for q in range(5):
        a, b = q * n // 5, (q + 1) * n // 5
        tr = np.r_[0:max(0, a - near), min(n, b + near):n]
        m, s, my = X[tr].mean(0), X[tr].std(0) + 1e-9, Y[tr].mean(0)
        x = (X[tr] - m) / s
        w = np.linalg.solve(x.T @ x + 1e-2 * len(tr) * np.eye(x.shape[1]), x.T @ (Y[tr] - my))
        wrong += ((Y[a:b] - my - (X[a:b] - m) / s @ w) ** 2).sum()
        all_ += ((Y[a:b] - my) ** 2).sum()
    return 1 - wrong / all_


def reads(tr):
    """For one life: from his 24 numbers, and from what he senses just now: where was he 20, 50, 100, 200 steps ago, seen from where he stands and looks?"""
    at, head = np.array(tr["at"], float), np.array(tr["head"])
    T = np.arange(len(tr["h"])) * EVERY
    out = {}
    for name, X in (("numbers", np.array(tr["h"], float)), ("senses", np.array(tr["s"], float))):
        for k in LAGS:
            ok = T >= 1_000
            t = T[ok]
            d, f = at[t - k] - at[t], DIR[head[t]]
            Y = np.stack([(d * f).sum(1), d[:, 0] * f[:, 1] - d[:, 1] * f[:, 0]], 1)
            out[f"{name} {k}"] = float(explained(X[ok], Y, 200 // EVERY))
    return out


def returns(at, t0, end, place):
    """How often he comes within one cell of a place after having been away from it, between two steps of his life."""
    d = np.hypot(*(at[t0:end] - np.array(place)).T)
    n, away = 0, False
    for x in d:
        if x > AWAY:
            away = True
        elif x <= 1 and away:
            n, away = n + 1, False
    return n


def live(who, seed, steps, first=FIRST, read=True):
    growing.Mortal = long.Quick
    t0, land, dice = time.time(), long.QuickGround(seed, first, replace(More(), size=slope.SIZE, most=slope.MOST)), np.random.default_rng([seed, 98])
    brains, now, kind, tr, lives, bodies, open_, places = {}, {}, {}, {}, [], [], {}, []

    def wake(b):
        kind[b.k] = (kind[b.parent.k] if b.parent else KINDS[b.k % 2]) if who == "mixed" else who
        tr[b.k] = dict(at=[b.at], head=[b.heading], good=[], h=[], s=[], hunger=0.0)
        now[b.k] = b._obs()
        if who != "random":
            brains[b.k] = born(kind[b.k] if who == "mixed" else 16, 5_000_000 + 10_000 * seed + b.k)
            brains[b.k].attach(b)
            brains[b.k].learning = who != "newborn"

    def close(p, how, t):
        x = open_.pop(p)
        x.update(end=t, how=how)
        places.append(x)

    def finish(b, t):
        q, at = tr.pop(b.k), None
        x = dict(name=b.k, kind=kind[b.k], parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, good=len(q["good"]), hunger=q["hunger"] / max(1, b.t), stored=b.stored, dug=b.dug, stolen=b.stolen, late=b.late)
        at = np.array(q["at"], float)
        mine_ = [p for p in places if p["who"] == b.k] + [dict(p, end=t, how="his end") for p in open_.values() if p["who"] == b.k]
        old = []
        for p in mine_:
            a, e = p["t"] - x["born"], p["end"] - x["born"]                 # in steps of his life
            if e - a < OLD:                                                 # gone before it was old
                continue
            else_ = [tuple(at[u]) for u in (a - 25, a + 25) if 0 <= u < len(at) and np.hypot(*(at[u] - p["at"])) > AWAY]
            ate = [v for u, v in q["good"] if u < a + OLD and np.hypot(v[0] - p["at"][0], v[1] - p["at"][1]) > AWAY]
            old.append(dict(steps=e - a - OLD, how=p["how"], back=returns(at, a + OLD, e, p["at"]), trail=[returns(at, a + OLD, e, v) for v in else_], ate=[returns(at, a + OLD, e, v) for v in ate[-1:]]))
        x["old"] = old
        if read and who != "random" and b.t >= 2_500:
            x["reads"] = reads(q)
        lives.append(x)

    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        all_ = list(land.bodies)
        for b in all_:
            if who != "random":
                b._a = brains[b.k].act(now[b.k])
                if b.t % EVERY == 0:
                    tr[b.k]["h"].append(brains[b.k].h.astype(np.float32))
                    tr[b.k]["s"].append(np.append(now[b.k].senses, now[b.k].needs).astype(np.float32))
            else:
                b._a = int(dice.integers(4))
        out = land.step([b._a for b in all_])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b in all_:
            q = tr[b.k]
            q["at"].append(b.at)
            q["head"].append(b.heading)
            q["hunger"] += b.hunger
            if b.ate == 1:
                q["good"].append((b.t, b.at))
            if b.did == "bury":
                open_[b.at] = dict(who=b.k, at=b.at, t=t)
            elif b.did == "dig":
                close(b.at, "himself" if open_[b.at]["who"] == b.k else "another", t)
        for p in [p for p in open_ if p not in land.buried]:                # too old to be food: it sprouted or is gone
            close(p, "too old", t)
        for b in all_:
            if b.ended:
                finish(b, t)
                brains.pop(b.k, None)
                now.pop(b.k)
                b.parent = b.parent and long.Name(b.parent.k)
            elif who != "random":
                if who != "newborn":
                    brains[b.k].learn(now[b.k], b._a, obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % 1_000 == 0:
            bodies.append({str(k): sum(kind[b.k] == k for b in land.bodies) for k in sorted(set(kind.values()), key=str)})
            long.gc.collect()
        if not land.bodies:
            break
    for b in land.bodies:
        finish(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), bodies=bodies, end=t, full=land.full, seconds=time.time() - t0)


def keep(who, s, steps):
    r = live(who, s, steps)
    long.save(file(who, s), r)
    return who, s, r


def numbers(L):
    """What is read of the lives of one kind in one land."""
    f, old, rd = [x for x in L if x["parent"] < 0], [o for x in L for o in x["old"]], [x["reads"] for x in L if "reads" in x]
    lived, rate = sum(x["lived"] for x in L), lambda k: 1000 * sum(sum(o[k]) if isinstance(o[k], list) else o[k] for o in old) / max(1, sum(o["steps"] * (len(o[k]) if isinstance(o[k], list) else 1) for o in old))
    d = {"steps lived, first ones": np.mean([x["lived"] for x in f]), "children of a first one": np.mean([x["children"] for x in f]), "hunger, of 100": 100 * sum(x["hunger"] * x["lived"] for x in L) / lived,
         "good bites of 1,000 steps": 1000 * sum(x["good"] for x in L) / lived, "buried of 1,000 steps": 1000 * sum(x["stored"] for x in L) / lived, "old hiding places": len(old),
         "of 100 old ones, dug up by himself": 100 * np.mean([o["how"] == "himself" for o in old]) if old else np.nan, "comes back there, 1,000 steps": rate("back"), "  to places on his way": rate("trail"), "  to where he ate": rate("ate")}
    for w in ("numbers", "senses"):
        for k in LAGS:
            d[f"where was he {k} steps ago, {w}"] = np.median([r[f"{w} {k}"] for r in rd]) if rd else np.nan
    return d


def show(seeds):
    lands = [json.loads(file("mixed", s).read_text()) for s in seeds if file("mixed", s).exists()]
    A = {k: [numbers([x for x in r["lives"] if x["kind"] == k]) for r in lands] for k in KINDS}
    B = {w: [numbers(json.loads(file(w, s).read_text())["lives"]) for s in seeds if file(w, s).exists()] for w in ("newborn", "random")}
    print(f"{len(lands)} lands with both kinds; {len(B['newborn'])} with newborns who never learn, {len(B['random'])} with random moves; computer's limit reached in {sum(r['full'] > 0 for r in lands)}")
    print(f"{'':42s}{'16':>9s}{'128':>9s}   128 minus 16 [99 of 100, over lands]   {'never learns':>12s}{'random':>9s}")
    pick, m = np.random.default_rng(0).integers(len(lands), size=(10_000, len(lands))), lambda R, n: np.nanmean([r[n] for r in R]) if any(np.isfinite(r[n]) for r in R) else np.nan
    for n in A[16][0]:
        d = np.array([b[n] - a[n] for a, b in zip(A[16], A[128])])
        lo, hi = np.nanpercentile(np.nanmean(d[pick], 1), [.5, 99.5])
        print(f"{n:42s}{m(A[16], n):9.2f}{m(A[128], n):9.2f}   {np.nanmean(d):+8.2f} [{lo:+.2f}, {hi:+.2f}]{'  clear' if lo * hi > 0 else '       '}   {m(B['newborn'], n) if B['newborn'] else np.nan:12.2f}{m(B['random'], n) if B['random'] else np.nan:9.2f}")
    end = [r["bodies"][-1] for r in lands]
    print("bodies of kind 16 / 128 at the end, land by land:", ", ".join(f"{e.get('16', 0)}/{e.get('128', 0)}" for e in end))
    print("all together:", sum(e.get("16", 0) for e in end), "/", sum(e.get("128", 0) for e in end))


def check(n):
    if n == "1":                                                            # the same land as the long look's code gives, when both kinds are today's
        global KINDS
        KINDS = (16, 16)
        a = live("mixed", 77, 500, read=False)
        b = long.live("0", 77, 500, [build.FIRST_PARENT] * FIRST, 5_000_000 + 770_000, change=0)
        print("same lives as long.py:", [(x["name"], x["lived"], x["children"], x["stored"], x["dug"], x["late"]) for x in a["lives"]] == [(x["name"], x["lived"], x["children"], x["stored"], x["dug"], x["late"]) for x in b["lives"]], len(a["lives"]), "lives")
    if n == "2":                                                            # the reading: somebody whose numbers do hold where he was, and one whose numbers are noise
        d, at, head, tr = np.random.default_rng(0), [(30, 30)], [0], dict(h=[], s=[])
        for t in range(6_000):
            h = (head[-1] + int(d.choice((-1, 0, 1), p=(.1, .8, .1)))) % 4
            p = np.clip(np.array(at[-1]) + DIR[h], 0, 61)
            at.append(tuple(int(v) for v in p))
            head.append(h)
        for t in range(0, 6_000, EVERY):
            f = DIR[head[t]]
            v = np.array(at[max(0, t - 100)]) - at[t]
            tr["h"].append(np.r_[v @ f, v[0] * f[1] - v[1] * f[0], d.standard_normal(22)])
            tr["s"].append(d.standard_normal(19))
        print({k: round(v, 2) for k, v in reads(dict(tr, at=at, head=head)).items()}, "(numbers 100 near 1, senses near 0)")
        A = np.array([(0, 0), (0, 5), (0, 1), (0, 0), (0, 2), (0, 4), (0, 1)], float)
        print("comes back twice:", returns(A, 0, 7, (0, 0)))
    if n == "3":                                                            # counts of this file against the land's own
        for s in (78, 79, 80):
            r = live("random", s, 12_000)
            O = [o for x in r["lives"] for o in x["old"]]
            print("random moves: late digs, this file and the land:", sum(o["how"] == "himself" for o in O), sum(x["late"] for x in r["lives"]), "; old places", len(O), {h: sum(o["how"] == h for o in O) for h in sorted({o["how"] for o in O})}, f"; {r['seconds']:.0f} s")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        t = time.time()
        jobs = [(w, s, int(a[4])) for w in a[5].split(",") for s in range(int(a[2]), int(a[3])) if not file(w, s).exists()]
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(keep, *j) for j in jobs]), 1):
                w, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: to step {r['end']}, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("ALL DONE", flush=True)
    elif a[0] == "show":
        show(range(int(a[1]), int(a[2])))
    else:
        check(a[1])
