"""What does Bob do when he is full? (design/portable_brain/when_full_v1.md) Only looking: nothing in the land or in Bob is changed.
  python full.py run 2 780 792 8000 learns,newborn,random      workers, lands from, to, steps; what is done is skipped
  python full.py show 780 792
  python full.py check                                         do lives stay the same when he is watched?
Every good bite opens a window of 15 steps (the next one opens only after it has closed). Full: the bite took all his hunger away (0). Still hungry: 0.3 or more is left. Both have just eaten and stand where food was."""
import json
import sys

import numpy as np
import reach
from reach import long

OUT, SPAN, LATE = reach.HERE.parents[1] / "output" / "full", 15, 1_000
OLD_STEP, OLD_BORN = long.QuickGround.step, reach.born
file = lambda who, s: OUT / who / f"{s}.json"
WHAT = ("curiosity decides", "new ground", "how far away after", "takes", "buries", "digs", "eats good again", "eats bad", "pushes in vain", "goes straight on", "comes closer to others")


def live(who, seed, steps, watch=True):
    agents, seen, open_, done = {}, {}, {}, []

    def noted(kind, s):
        ag = OLD_BORN(kind, s)
        act, k = ag.act, s - 5_000_000 - 10_000 * seed

        def watched(obs):
            a = act(obs)
            if k in open_ and ag.learning:                                  # would he have done the same without the pull of what he may learn there?
                open_[k]["curious"] += int(np.argmax(ag.scores(ag.h, np.array(obs.needs, float), [0.0] * 4)) != a)
            return a
        ag.act = watched
        agents[k] = ag
        return ag

    def nearest(land, b):
        return min((float(np.hypot(o.at[0] - b.at[0], o.at[1] - b.at[1])) for o in land.bodies if o is not b and not o.ended), default=None)

    def step(self, moves):
        all_ = list(self.bodies)
        for b in all_:
            seen.setdefault(b.k, {b.at})
        out = OLD_STEP(self, moves)
        for b, a in zip(all_, moves):
            w, new = open_.get(b.k), b.at not in seen[b.k]
            seen[b.k].add(b.at)
            if w:
                w["n"] += 1
                w["moves"][a] += 1
                w["new"] += new
                w["good"] += b.ate == 1
                w["bad"] += b.ate == 0
                w["stopped"] += b.stopped > 0
                if b.did:
                    w[b.did] += 1
                if w["n"] == SPAN or b.ended:
                    x = open_.pop(b.k)
                    x["far"], x["near"] = float(np.hypot(b.at[0] - x["at"][0], b.at[1] - x["at"][1])), [x["near"], nearest(self, b)]
                    if x["n"] == SPAN:
                        done.append(x)
            elif b.ate == 1 and not b.ended:
                open_[b.k] = dict(who=b.k, t=b.t, left=b.hunger, at=b.at, near=nearest(self, b), pouch=int(b.pouch >= 0), n=0, moves=[0] * 4, new=0, good=0, bad=0, stopped=0, curious=0, take=0, bury=0, dig=0)
        return out
    reach.KINDS = (16, 16)
    reach.born, long.QuickGround.step = (noted, step) if watch else (OLD_BORN, OLD_STEP)
    r = reach.live({"learns": "mixed"}.get(who, who), seed, steps, read=False)
    return dict(windows=done, lives=[[x["name"], x["lived"], x["good"], x["children"], x["stored"], x["dug"]] for x in r["lives"]], bodies=r["bodies"], end=r["end"], full=r["full"], seconds=r["seconds"])


def one(job):
    who, s, steps = job
    r = live(who, s, steps)
    file(who, s).parent.mkdir(parents=True, exist_ok=True)
    file(who, s).write_text(json.dumps(r))
    return who, s, r


def values(w):
    near = 100 * (w["near"][0] - w["near"][1]) / SPAN if None not in w["near"] else np.nan
    return [100 * w["curious"] / SPAN, 100 * w["new"] / SPAN, w["far"], *(100 * w[k] / SPAN for k in ("take", "bury", "dig", "good", "bad", "stopped")), 100 * w["moves"][1] / SPAN, near]


def own(W, dice):
    """Does he have a way of his own when full? His full windows in turn to two heaps; how many of 100 other Bobs of the same land are less like his first heap than his own second heap? 50 = nobody can tell him from another."""
    P = {}
    for k in {w["who"] for w in W}:
        X = np.array([np.r_[np.array(w["moves"]) / SPAN, w["new"] / SPAN, w["far"] / SPAN] for w in W if w["who"] == k])
        if len(X) >= 6:
            P[k] = X[::2].mean(0), X[1::2].mean(0)
    if len(P) < 3:
        return []
    s = np.std([a for a, _ in P.values()], 0) + 1e-9
    d = lambda a, b: float((((a - b) / s) ** 2).sum())
    return [100 * np.mean([d(a, P[j][1]) > d(a, b) for j in P if j != k]) for k, (a, b) in P.items()]


def show(seeds):
    dice = np.random.default_rng(0)
    R = {who: {s: json.loads(file(who, s).read_text()) for s in seeds if file(who, s).exists()} for who in ("learns", "newborn", "random")}
    old = lambda who, w: who != "learns" or w["t"] >= LATE
    F = {who: {s: [w for w in r["windows"] if old(who, w) and w["left"] == 0] for s, r in q.items()} for who, q in R.items()}
    H = {who: {s: [w for w in r["windows"] if old(who, w) and w["left"] >= .3] for s, r in q.items()} for who, q in R.items()}
    for who in R:
        print(f"{who}: {len(R[who])} lands, windows full {sum(map(len, F[who].values()))}, still hungry {sum(map(len, H[who].values()))}, Bobs in them {sum(len({w['who'] for w in F[who][s] + H[who][s]}) for s in R[who])}, computer's limit reached in {sum(r['full'] > 0 for r in R[who].values())}")
    ok = [s for s in R["learns"] if all(len(q[who].get(s, [])) >= 5 for q in (F, H) for who in R)]
    print(f"{len(ok)} lands with 5 windows or more of every sort; those are read. Of 100 steps, but 'how far' in cells")
    if len(ok) < 2:
        return
    mean = lambda q: np.nanmean(np.array([values(w) for w in q], float), 0)
    M = {who: np.array([[mean(F[who][s]), mean(H[who][s])] for s in ok]) for who in R}     # lands x (full, hungry) x what
    pick = dice.integers(len(ok), size=(10_000, len(ok)))

    def says(d):
        lo, hi = np.nanpercentile(d[pick].mean(1), [.5, 99.5])
        return f"{d.mean():+7.2f} [{lo:+.2f}, {hi:+.2f}]{'*' if lo * hi > 0 else ' '}"
    print(f"{'':24s}{'learns: full':>13s}{'hungry':>8s}   full minus hungry [99 of 100]    | that, minus the same of one who never learns | and of random moves   | newborn full/hungry, random full/hungry")
    for i, n in enumerate(WHAT):
        d = {who: M[who][:, 0, i] - M[who][:, 1, i] for who in R}
        print(f"{n:24s}{M['learns'][:, 0, i].mean():13.2f}{M['learns'][:, 1, i].mean():8.2f}   {says(d['learns']):32s} | {says(d['learns'] - d['newborn']):32s} | {says(d['learns'] - d['random']):32s} | " + ", ".join(f"{M[w][:, 0, i].mean():.2f}/{M[w][:, 1, i].mean():.2f}" for w in ("newborn", "random")))
    for who in R:
        o = [own(F[who][s], dice) for s in R[who]]
        o = [np.mean(x) for x in o if x]
        n = sum(len(own(F[who][s], dice)) for s in R[who])
        if len(o) >= 2:
            x = np.array(o)
            lo, hi = np.percentile(x[dice.integers(len(x), size=(10_000, len(x)))].mean(1), [.5, 99.5])
            print(f"a way of his own when full, {who}: {x.mean():.1f} [{lo:.1f}, {hi:.1f}] (50 = nobody can tell him from another), {n} Bobs with 6 full windows or more in {len(o)} lands")
        else:
            print(f"a way of his own when full, {who}: too few ({n} Bobs)")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        a = sys.argv[2:]
        jobs = [(who, s, int(a[3])) for s in range(int(a[1]), int(a[2])) for who in a[4].split(",") if not file(who, s).exists()]
        print(len(jobs), "lands to go", flush=True)
        with reach.ProcessPoolExecutor(int(a[0]), max_tasks_per_child=1) as ex:
            for f in reach.as_completed([ex.submit(one, j) for j in jobs]):
                who, s, r = f.result()
                print(reach.time.strftime("%H:%M:%S"), who, s, "to step", r["end"], round(r["seconds"]), "s,", len(r["windows"]), "windows", flush=True)
        print("FULL LANDS DONE", flush=True)
    elif sys.argv[1] == "show":
        show(range(int(sys.argv[2]), int(sys.argv[3])))
    else:
        a, b = live("learns", 77, 300), live("learns", 77, 300, watch=False)
        print("same lives:", a["lives"] == b["lives"], len(a["lives"]), "lives;", len(a["windows"]), "windows;", round(a["seconds"]), "s watched,", round(b["seconds"]), "s not")
