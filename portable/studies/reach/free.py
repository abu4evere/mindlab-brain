"""What does Bob do when he stays full for a long time? (design/portable_brain/stays_full_v1.md; the creator, 29 Dec 2026: "yes make the copy where Bob stays full") A COPY of the growing land; the growing land and Bob himself are not changed.
  python free.py run 2 800 816         workers, lands from, to; what is done is skipped
  python free.py show 800 816
  python free.py check                 until the turn the copy is the growing land, and the arms are one and the same land
Every land runs the ordinary way for 2,000 steps, the same in all arms. At this turn, for 3,000 steps more:
  goes on    nothing changes (only no more children are born, in every arm)
  freed      a step costs no hunger any more and bad fruit does no harm. He eats himself full once, and stays full
  silent     freed, and his curiosity is switched off too: neither pull is left
  dice       freed bodies in the same places, moved by dice
  never      freed bodies in the same places, each with the brain of a newborn who never learns"""
import json
import sys
import time
from copy import deepcopy
from dataclasses import replace

import numpy as np
import reach
from reach import DIDS, long, slope
from portable.worlds import growing

OUT, TURN, AFTER, ASK = reach.HERE.parents[1] / "output" / "free", 2_000, 3_000, 5
HEAVY, LIGHT = ("goes on", "freed", "silent"), ("dice", "never")
LOG = ("row", "col", "head", "act", "did", "ate", "vain", "near", "hunger", "error", "curious")
file = lambda arm, s: OUT / arm / f"{s}.npz"


def born(seed, land, k, learning=True):
    ag = reach.born(16, 5_000_000 + 10_000 * seed + k)
    ag.learning = learning
    return ag


def line(b, a, land, ag, asked):
    near = min((float(np.hypot(o.at[0] - b.at[0], o.at[1] - b.at[1])) for o in land.bodies if o is not b), default=99.0)
    return b.at[0], b.at[1], b.heading, a, DIDS[b.did], b.ate, b.stopped, near, b.hunger, ag.last_err_m if ag is not None and ag.learning else np.nan, asked


def go(land, brains, now, t0, t1, log, dice=None):
    for t in range(t0 + 1, t1 + 1):
        all_, moves, asked = list(land.bodies), [], {}
        for b in all_:
            ag = brains.get(b.k)
            a = int(dice.integers(4)) if ag is None else ag.act(now[b.k])
            asked[b.k] = np.nan
            if ag is not None and ag.learning and b.t % ASK == 0:            # would he have done the same without the pull of what he may learn there?
                asked[b.k] = float(np.argmax(ag.scores(ag.h, np.array(now[b.k].needs, float), [0.0] * 4)) != a)
            moves.append(a)
        out = land.step(moves)
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b, a in zip(all_, moves):
            ag = brains.get(b.k)
            if b.ended:
                brains.pop(b.k, None)
                now.pop(b.k)
            else:
                if ag is not None and ag.learning:
                    ag.learn(now[b.k], a, obs[b.k])
                now[b.k] = obs[b.k]
            log.setdefault(b.k, []).append(line(b, a, land, ag, asked[b.k]))
        for b in land.born:
            brains[b.k] = born(land.seed, land, b.k)
            brains[b.k].attach(b)
            now[b.k] = b._obs()
        if t % 1_000 == 0:
            long.gc.collect()
        if not land.bodies:
            break


def turn(land, arm):
    land.laws = replace(land.laws, birth=1e9) if arm == "goes on" else replace(land.laws, birth=1e9, hunger_rate=0.0, bad=0.0)


def save(arm, s, log, before, seconds):
    file(arm, s).parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(file(arm, s), **{f"b{k}": np.array(v[-1_000:], np.float32) for k, v in before.items() if k in log}, **{f"a{k}": np.array(v, np.float32) for k, v in log.items()}, seconds=seconds)


def one(job):
    arm, s, turn_at, after = job
    growing.Mortal = long.Quick
    t0, land = time.time(), long.QuickGround(s, reach.FIRST, replace(growing.More(), size=slope.SIZE, most=slope.MOST))
    brains, now, before, log = {}, {}, {}, {}
    for b in land.bodies:
        brains[b.k] = born(s, land, b.k)
        brains[b.k].attach(b)
        now[b.k] = b._obs()
    go(land, brains, now, 0, turn_at, before)
    copies = {a: deepcopy(land) for a in LIGHT} if arm == "freed" else {}
    turn(land, arm)
    if arm == "silent":
        for ag in brains.values():
            lp = ag._bundles[ag._attached_id].lp
            old = lp.observe
            lp.bonus, lp.observe = (lambda region, a: 0.0), (lambda *x, old=old: 0.0 * old(*x))
    go(land, brains, now, turn_at, turn_at + after, log)
    save(arm, s, log, before, time.time() - t0)
    told = [(arm, s, len(log), sum(len(v) == after for v in log.values()), round(time.time() - t0))]
    for a, l in copies.items():
        t1, log = time.time(), {}
        turn(l, a)
        other = {}
        for b in l.bodies if a == "never" else ():
            other[b.k] = reach.born(16, 5_000_000 + 10_000 * s + 5_000 + b.k)
            other[b.k].attach(b)
            other[b.k].learning = False
        go(l, other, {b.k: b._obs() for b in l.bodies}, turn_at, turn_at + after, log, np.random.default_rng([s, 99]))
        save(a, s, log, before, time.time() - t1)
        told.append((a, s, len(log), sum(len(v) == after for v in log.values()), round(time.time() - t1)))
    return told


LINES = ("curiosity decides", "different cells", "in a small loop", "pushes in vain", "eats good", "takes", "buries", "digs", "others within 3 cells", "goes straight on", "comes back to his place")
EMPTY = ("curiosity decides", "in a small loop", "pushes in vain")            # never read as something of his own
ARMS = HEAVY + LIGHT


def loops(x):
    """Steps that lie in a small loop: the last p places and headings are the same as the p before them, p up to 12."""
    q = x[:, 0] * 1_000 + x[:, 1] * 10 + x[:, 2]
    out = np.zeros(len(q), bool)
    for p in range(1, 13):
        same = np.concatenate([np.zeros(p, bool), q[p:] == q[:-p]])
        run = np.convolve(same, np.ones(p), "full")[:len(q)] == p
        out |= run
    return out


def reads(x, k):
    """One Bob, his last third after the turn (or his last 1,000 steps before it), in the order of LINES; `x` holds the third before it too when there is one."""
    n = len(x) if k is None else k
    y, at = x[-n:], x[:, :2]
    c = y[:, 10][np.isfinite(y[:, 10])]
    per = lambda v: 100 * float(np.mean(v))
    place = np.nan
    if len(x) >= 2 * n and k is not None:
        old = x[-2 * n:-n, :2].astype(int)
        full = np.zeros((70, 70))
        np.add.at(full, (old[:, 0] + 2, old[:, 1] + 2), 1)
        round_ = sum(np.roll(full, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3))
        his = np.array(np.unravel_index(round_.argmax(), round_.shape)) - 2      # the middle of the 5 x 5 cells where he was most
        else_ = [v for v in old[::25] if np.hypot(*(v - his)) > reach.AWAY]
        back = lambda v: reach.returns(at, len(at) - n, len(at), v)
        place = 1_000 / n * (back(his) - np.mean([back(v) for v in else_])) if else_ else 0.0
    return [per(c) if len(c) else 0.0, 1_000 / n * len(np.unique(y[:, 0] * 100 + y[:, 1])), per(loops(y)), per(y[:, 6] > 0), per(y[:, 5] == 1), per(y[:, 4] == 1), per(y[:, 4] == 2), per(y[:, 4] == 3), per(y[:, 7] <= 3), per(y[:, 3] == 1), place]


def show(seeds, out=OUT, after=AFTER):
    k = after // 3
    R, own = {a: {} for a in (*ARMS, "before")}, {a: [] for a in ARMS}
    full, late = [], []
    for s in seeds:
        for a in ARMS:
            f = out / a / f"{s}.npz"
            if not f.exists():
                continue
            z = np.load(f)
            who = [int(n[1:]) for n in z.files if n[0] == "a"]
            for w in who:
                x = z[f"a{w}"]
                if a != "goes on":
                    h = np.flatnonzero(x[:, 8] > 0)
                    if a == "freed":
                        full.append(h[-1] + 1 if len(h) else 0)
                    if len(x) < after or (x[-k:, 8] > 0).any():              # not full for the whole last third
                        continue
                if len(x) == after:
                    R[a][s, w] = np.array(reads(x, k))
                if a == "freed":
                    R["before"][s, w] = np.array(reads(z[f"b{w}"], None))
    print(f"{len({s for s, _ in R['freed']})} lands. Freed bodies {len(full)}; full for the whole last third {len(R['freed'])}; steps after the turn until full for good, median {np.median(full):.0f}. Goes on: {len(R['goes on'])} alive to the end")
    dice = np.random.default_rng(0)

    def diff(a, b):
        both = sorted(R[a].keys() & R[b].keys())
        lands = sorted({s for s, _ in both})
        d = np.array([np.nanmean([R[a][q] - R[b][q] for q in both if q[0] == s], 0) for s in lands])
        m = np.nanmean(d[dice.integers(len(d), size=(10_000, len(d)))], 1)
        return np.nanmean(d, 0), *np.nanpercentile(m, [.5, 99.5], axis=0), len(both), len(lands)
    pairs = (("freed", "goes on"), ("silent", "goes on"), ("freed", "silent"), ("freed", "dice"), ("freed", "never"), ("silent", "dice"), ("silent", "never"), ("freed", "before"))
    D = {p: diff(*p) for p in pairs if R[p[0]].keys() & R[p[1]].keys()}
    mean = {a: np.nanmean(list(v.values()), 0) for a, v in R.items() if v}
    print("last third; of 100 steps, but cells and coming back in 1,000 steps\n" + f"{'':26s}" + "".join(f"{a:>9s}" for a in mean))
    for i, n in enumerate(LINES):
        print(f"{n:26s}" + "".join(f"{v[i]:9.2f}" for v in mean.values()))
    for p, (d, lo, hi, n, m) in D.items():
        print(f"\n{p[0]} minus {p[1]}, the same Bobs: {n} pairs in {m} lands")
        for i, name in enumerate(LINES):
            print(f"  {name:26s}{d[i]:+8.2f} [{lo[i]:+.2f}, {hi[i]:+.2f}]{'*' if lo[i] * hi[i] > 0 else ''}")
    side = lambda p, i: 0 if p not in D else int(D[p][1][i] > 0) - int(D[p][2][i] < 0)
    print("\nTHE WORDS")
    print("  readable:", ("freed", "goes on") in D and D["freed", "goes on"][3] >= 40 and D["freed", "goes on"][4] >= 10)
    for i, n in enumerate(LINES):
        a = side(("freed", "goes on"), i)
        if a:
            print(f"  free, he does {'more' if a > 0 else 'less'}: {n}" + ("; his curiosity does it" if side(("freed", "silent"), i) == a else "") + ("; NEITHER PULL ASKS FOR IT" if n not in EMPTY and all(side(p, i) == a for p in (("silent", "goes on"), ("freed", "dice"), ("freed", "never"), ("silent", "dice"), ("silent", "never"))) else ""))
    print("  he falls into empty loops:", side(("freed", "goes on"), 2) == 1 and mean["freed"][2] >= 20)


if __name__ == "__main__":
    if sys.argv[1] == "run":
        jobs = [(arm, s, TURN, AFTER) for s in range(int(sys.argv[3]), int(sys.argv[4])) for arm in ("freed", "goes on", "silent") if not file(arm, s).exists()]
        print(len(jobs), "jobs", flush=True)
        with reach.ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
            for f in reach.as_completed([ex.submit(one, j) for j in jobs]):
                for arm, s, n, end, sec in f.result():
                    print(time.strftime("%H:%M:%S"), f"{arm} {s}: {n} bodies at the turn, {end} to the end, {sec} s", flush=True)
        print("FREE LANDS DONE", flush=True)
    elif sys.argv[1] == "show":
        show(range(int(sys.argv[2]), int(sys.argv[3])))
    elif sys.argv[1] == "check":
        which = sys.argv[2]
        OUT = OUT.parent / "free_check"
        if which == "land":                                                 # the same land as reach.py gives, as long as nothing has turned
            reach.KINDS = (16, 16)
            r = reach.live("mixed", 77, 200, read=False)
            print("reach:", sorted((x["name"], x["lived"], x["good"], x["stored"]) for x in r["lives"])[:60])
        else:
            print(one((which, 77, 200, 60)))
