"""Birth and death choose how much a Bob remembers and how far back his lesson reaches (design/portable_brain/memory_reach_inherited_v1.md; the creator, 31 Dec 2026, about 08:05: "yes, I think we should try it"). A practice land, the relief copy; Bob himself and the land of the people are not changed.
Two numbers a child gets from its parent, moved a little by dice; what was learned is never passed on:
  M   how many of his last moments he can keep and draws his lesson from (250 to 10,000; the first ones 5,000)
  r   how far back a relief teaches (studies/trace/back.py: 0 = one step, near 1 = far; 0 to .98; the first ones .5)
Both are thrown back at their ends as from a wall, so that no end holds them.
Two laws of this land only:
  memory costs food     he burns 1 + price x (M / 5,000 - 1) / 2 times the usual hunger, paid for what he can keep; the law of look 71 (slope.py), price .2, and 0 = free
  late                  what a bite does comes `after` steps later, for good and bad alike (part 0: 0, 4 and 2; parts 1 and 2: 0 and LATE)
  python choose.py dose workers [after,...]             newborns, all alike, with fixed M and r
  python choose.py run workers after:price,...          the long lands; what is done is skipped
  python choose.py one after:price land                 one long land in this process (for gentle.py)
  python choose.py transplant workers                   newborns with the numbers the lands chose, at home and in the other land
  python choose.py state | dosed | show | moved | check"""
import gc
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "trace"), str(HERE.parent / "picture"), str(HERE)]
import reach as B  # noqa: E402  the relief copy, and one thread for each worker
import numpy as np  # noqa: E402
import long  # noqa: E402
import slope  # noqa: E402
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import More  # noqa: E402

A, OUT = B.O.W.A, HERE.parents[1] / "output" / "choose"
FIRST, LEAST, MOST, SPREAD = (5_000, .5), (250, 0.0), (10_000, .98), (.15, .1)
LATE = 2                                                                    # by the rule of the plan: at 4 the first ones had 40 children of 100 (part 0, 31 Dec 2026)
KINDS, LONG, LANDS, THROWS, LAST = ("0:0.2", f"{LATE}:0.2", "0:0", f"{LATE}:0"), 160_000, range(1_224, 1_240), 2_000, 9
DOSE, DOSED, NEW, NEWLANDS = [(m, r) for m in (1_000, 2_500, 5_000, 10_000) for r in (0.0, .5, .9)], range(1_136, 1_142), 12, range(1_240, 1_264)
file = lambda kind, s: OUT / kind.replace(":", "_") / f"{s}.json"
dose_file = lambda after, m, r, s: OUT / "dose" / f"{after}_{m}_{r}" / f"{s}.json"
moved_file = lambda after, whose, s: OUT / "moved" / f"{after}_{whose}" / f"{s}.json"


class Chosen(B.Reach):
    """The relief copy with a memory and a reach of his own."""
    m = 5_000

    def lay(self):
        was, A.ROOM = A.ROOM, self.m                                        # 2 x 5,000 moments have room; nobody lives 10,000 steps
        try:
            super().lay()
        finally:
            A.ROOM = was


def born(m, r, seed):
    ag = B.born(0.0, seed)
    ag.adds.__class__, ag.adds.m, ag.adds.b = Chosen, int(round(m)), float(r)
    return ag


def back(x, lo, hi):
    """As from a wall."""
    x = np.where(x < lo, 2 * lo - x, x)
    return np.clip(np.where(x > hi, 2 * hi - x, x), lo, hi)


def child(M, r, dice, n=None):
    a = back(np.log(M) + dice.normal(0, SPREAD[0], n), np.log(LEAST[0]), np.log(MOST[0]))
    return np.exp(a), back(r + dice.normal(0, SPREAD[1], n), LEAST[1], MOST[1])


class Late(long.Quick):
    after = 0

    def start(self, at, heading):
        super().start(at, heading)
        self.due = []

    def _swallow(self, kind):
        if not self.after:
            return super()._swallow(kind)
        self.ate = int(kind == self.land.good)                              # only for counting
        self.due.append((self.t + self.after, kind))
        self.belly.append((self.t + int(self._dice.integers(*self.land.laws.belly)), kind))

    def _move(self, a):
        L = self.land.laws
        for _, kind in [q for q in self.due if q[0] <= self.t + 1]:
            if kind == self.land.good:
                self.fat += (1 - L.waste) * max(0.0, L.meal - self.hunger)
                self.hunger = max(0.0, self.hunger - L.meal)
            else:
                self.hunger += L.bad
        self.due = [q for q in self.due if q[0] > self.t + 1]
        super()._move(a)


def live(after, price, seed, steps, first, numbers, change=True, note=None):
    """One land; as trust.live, with M and r in the place of the trust."""
    Late.after, growing.Mortal = int(after), Late
    t0, dice, dice2 = time.time(), np.random.default_rng([seed, 97]), np.random.default_rng([seed, 99])
    land = long.QuickGround(seed, len(first), replace(More(), size=slope.SIZE, most=slope.MOST))
    brains, now, has, luck, lives, bodies, eaten = {}, {}, {}, {}, [], [], []

    def wake(b):
        if b.parent and change:
            has[b.k], luck[b.k] = child(*has[b.parent.k], dice), child(*luck[b.parent.k], dice2)
        else:
            has[b.k] = luck[b.k] = has[b.parent.k] if b.parent else first[b.k]
        b.burns = 1 + float(price) * (has[b.k][0] / FIRST[0] - 1) / 2
        ag = brains[b.k] = born(*has[b.k], numbers + b.k)
        ag.attach(b)
        now[b.k], b.good, b.bad = b._obs(), 0, 0

    def write(b, t):
        lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, M=float(has[b.k][0]), r=float(has[b.k][1]), luck=[float(x) for x in luck[b.k]], good=b.good, bad=b.bad))
    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        who = list(land.bodies)
        out = land.step([brains[b.k].act(now[b.k]) for b in who])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        moves = {b.k: brains[b.k].prev_action for b in who}
        for b in who:
            b.good, b.bad = b.good + (b.ate == 1), b.bad + (b.ate == 0)
            if b.ended:
                write(b, t)
                brains.pop(b.k)
                now.pop(b.k)
                b.parent = b.parent and long.Name(b.parent.k)
            else:
                brains[b.k].learn(now[b.k], moves[b.k], obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % 1_000 == 0:
            bodies.append(len(land.bodies))
            eaten.append(int(((land.kind == land.good) & (land.wait <= 0)).sum()))      # ripe good fruits lying there
            gc.collect()
            if note:
                note(t, bodies)
        if not land.bodies:
            break
    for b in land.bodies:
        write(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), bodies=bodies, ripe=eaten, end=t, steps=steps, alive=len(land.bodies), full=land.full, seconds=time.time() - t0, machine=long.platform.node())


def job(j):
    what, *q = j
    if what == "dose":
        after, m, r, s = q
        p, f = dose_file(*q), lambda: live(after, .2, s, 8_000, [(m, r)] * NEW, 67_000_000 + 10_000 * s, False)
    elif what == "long":
        kind, s = q
        p, far = file(*q), file(*q).with_suffix(".far")

        def note(t, bodies):
            if t % 5_000 == 0:
                far.parent.mkdir(parents=True, exist_ok=True)
                far.write_text(json.dumps(dict(step=t, bodies=bodies)))
        f = lambda: live(*kind.split(":"), s, LONG, [FIRST] * slope.FIRST, 70_000_000 + 10_000 * (s - 1_200), True, note)
    else:
        after, whose, s = q
        p, f = moved_file(*q), lambda: live(after, .2, s, 8_000, settings(whose, s), 70_000_000 + 10_000 * (s - 1_200), False)
    if not p.exists():
        long.save(p, f())
    return j, json.loads(p.read_text())


def weight(x, r, part=LAST):
    """How many steps of one tenth of the planned time each Bob lived in."""
    a, b = part * r["steps"] / 10, (part + 1) * r["steps"] / 10
    return np.array([max(0.0, min(b, q["born"] + q["lived"]) - max(a, q["born"])) for q in x])


def settings(whose, s):
    """Twelve newborns' numbers: the first ones', or those of Bobs who lived in the last tenth of the lands of that kind (with the price), one from each of twelve lands in turn, drawn by how long they lived in it."""
    if whose == "first":
        return [FIRST] * NEW
    on = [r for r in (json.loads(file(f"{whose}:0.2", q).read_text()) for q in LANDS) if r["alive"]]
    dice, out = np.random.default_rng([s, 12, int(whose)]), []
    for j in range(NEW):
        r = on[(s + j) % len(on)]
        w = weight(r["lives"], r)
        q = r["lives"][int(dice.choice(len(w), p=w / w.sum()))]
        out.append((q["M"], q["r"]))
    return out


def run(workers, jobs):
    t, n = time.time(), 0
    print(len(jobs), "to go", flush=True)
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as ex:
        for q in as_completed([ex.submit(job, j) for j in jobs]):
            (j, r), n = q.result(), n + 1
            print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}: {j}, {r['seconds']:.0f} s, alive {r['alive']}, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
    print("CHOOSE DONE", flush=True)


ci = lambda d: 2.0 * np.std(d, ddof=1) / len(d) ** .5


def dosed():
    first = lambda r: [x for x in r["lives"] if x["parent"] < 0]
    for after in (0, 2, 4):
        print(f"\nfood works {after} steps after the bite; 12 newborns alike, 8,000 steps, memory at its price: children of 100 | steps lived | good bites and bad bites in 1,000 steps")
        for m in (1_000, 2_500, 5_000, 10_000):
            for r in (0.0, .5, .9):
                R = [first(json.loads(p.read_text())) for p in (dose_file(after, m, r, s) for s in DOSED) if p.exists()]
                if R:
                    c = np.array([100 * np.mean([x["children"] for x in q]) for q in R])
                    steps = np.mean([x["lived"] for q in R for x in q])
                    g, b = (1_000 * np.mean([sum(x[k] for x in q) / sum(x["lived"] for x in q) for q in R]) for k in ("good", "bad"))
                    print(f"  M {m:6d} r {r}: {c.mean():5.0f} +- {ci(c) if len(c) > 1 else 0:3.0f} | {steps:5.0f} | {g:4.1f} {b:4.1f}   ({len(R)} lands: {' '.join(f'{x:.0f}' for x in c)})")


def throw(lives, dice, n=THROWS):
    """The numbers of a whole family tree thrown again n times by the same rule: (n, lives), (n, lives)."""
    M, r, row = np.full((n, len(lives)), float(FIRST[0])), np.full((n, len(lives)), FIRST[1]), {x["name"]: i for i, x in enumerate(lives)}
    for i, x in enumerate(lives):
        if x["parent"] >= 0:
            j = row[x["parent"]]
            M[:, i], r[:, i] = child(M[:, j], r[:, j], dice, n)
    return M, r


def ends(kind, part=LAST):
    """land -> mean M (in halvings and doublings against 5,000) and r of the last tenth, by steps lived."""
    out = {}
    for s in LANDS:
        if file(kind, s).exists():
            r = json.loads(file(kind, s).read_text())
            w = weight(r["lives"], r, part)
            if r["alive"] and w.sum():
                out[s] = np.array([np.log2([x["M"] / FIRST[0] for x in r["lives"]]) @ w, np.array([x["r"] for x in r["lives"]]) @ w]) / w.sum()
    return out


def show():
    E = {}
    for kind in KINDS:
        R = [(s, json.loads(file(kind, s).read_text())) for s in LANDS if file(kind, s).exists()]
        if not R:
            continue
        E[kind], on = ends(kind), [(s, r) for s, r in R if r["alive"]]
        print(f"\nfood {kind.split(':')[0]} steps late, price {kind.split(':')[1]}: {len(R)} lands, {len(on)} live on; died out at {[r['end'] for _, r in R if not r['alive']]}; generations {[max(x['generation'] for x in r['lives']) for _, r in on]}; limit of bodies {sum(r['full'] for _, r in R)} times")
        if len(on) < 2:
            continue
        print("  bodies, by tenths:", np.round(np.mean([[np.mean(q) for q in np.array_split(np.array(r["bodies"]), 10)] for _, r in on], 0), 1).tolist(), "| ripe good fruits, by tenths:", np.round(np.mean([[np.mean(q) for q in np.array_split(np.array(r["ripe"]), 10)] for _, r in on], 0)).astype(int).tolist())
        T = [throw(r["lives"], np.random.default_rng([s, 5])) for s, r in on]
        W = [weight(r["lives"], r) for _, r in on]
        for i, name in enumerate(("memory, in doublings against 5,000", "reach")):
            real = np.array([E[kind][s][i] for s, _ in on])
            D = np.mean([(np.log2(t[0] / FIRST[0]) if i == 0 else t[1]) @ w / w.sum() for t, w in zip(T, W)], 0)
            lo, hi = np.percentile(D, [.5, 99.5])
            tenths = [np.mean([e[i] for e in ends(kind, p).values()]) for p in range(10)]
            print(f"  {name}: {real.mean():+.3f} | by dice alone, 99 of 100: {lo:+.3f} to {hi:+.3f}{'  ABOVE' if real.mean() > hi else '  BELOW' if real.mean() < lo else ''} | by tenths " + " ".join(f"{x:+.2f}" for x in tenths) + " | lands " + " ".join(f"{x:+.2f}" for x in real))
        L = [x for _, r in on for x in r["lives"] if x["born"] > .5 * LONG and x["born"] + x["lived"] < r["end"]]
        print(f"  of what he can keep, filled when he died (second half): {100 * np.mean([min(1, x['lived'] / x['M']) for x in L]):.0f} of 100; steps lived {np.mean([x['lived'] for x in L]):.0f}")
    dice = np.random.default_rng(0)

    def line(name, d):
        lo, hi = np.percentile(np.array(d)[dice.integers(len(d), size=(20_000, len(d)))].mean(1), [.5, 99.5])
        print(f"{name}: {np.mean(d):+.3f} [{lo:+.3f}, {hi:+.3f}] over {len(d)} lands{'  CLEAR' if lo * hi > 0 else ''}")
    print()
    if all(k in E for k in KINDS[:2]) and (S := sorted(E[KINDS[0]].keys() & E[KINDS[1]].keys())):
        line("L2 reach, late minus at once, the same land", [E[KINDS[1]][s][1] - E[KINDS[0]][s][1] for s in S])
        line("told: memory, late minus at once", [E[KINDS[1]][s][0] - E[KINDS[0]][s][0] for s in S])
    if all(k in E for k in KINDS) and (S := sorted(set.intersection(*(set(E[k]) for k in KINDS)))):
        line("L3 memory, at its price minus free, both kinds of land", [(E[KINDS[0]][s][0] - E[KINDS[2]][s][0] + E[KINDS[1]][s][0] - E[KINDS[3]][s][0]) / 2 for s in S])


def moved():
    first = lambda r: 100 * np.mean([x["children"] for x in r["lives"] if x["parent"] < 0])
    whose, L = ("first", "0", str(LATE)), LATE
    S = [s for s in NEWLANDS if all(moved_file(a, w, s).exists() for a in (0, L) for w in whose)]
    c = {(a, w): np.array([first(json.loads(moved_file(a, w, s).read_text())) for s in S]) for a in (0, L) for w in whose}
    print(len(S), "new lands; children of 100: " + "; ".join(f"land {a}, numbers of {w}: {v.mean():.0f}" for (a, w), v in c.items()))
    dice = np.random.default_rng(1)
    for name, d in (("L4 at home minus away, both lands together", c[0, "0"] - c[0, whose[2]] + c[L, whose[2]] - c[L, "0"]), ("told: chosen minus first, late land", c[L, whose[2]] - c[L, "first"]), ("told: chosen minus first, at once", c[0, "0"] - c[0, "first"])):
        lo, hi = np.percentile(d[dice.integers(len(d), size=(20_000, len(d)))].mean(1), [.5, 99.5])
        print(f"{name}: {d.mean():+.0f} [{lo:+.0f}, {hi:+.0f}]{'  CLEAR' if lo * hi > 0 else ''}")


def check(part):
    if part == 1:                                                           # M 5,000 and r 0 draw the lines of the copy as he was, from the same moments (to the last digits of the computer: the lives then part, where two moves are worth the same)
        worst, own = [], B.O.Exact.solve

        def both(self, *q):
            w = own(self, *q)
            z = B.Reach.solve(type("Other", (), dict(b=0.0, cut=False, k=self.k))(), *q)
            worst.append(np.abs(w - z).max() / np.abs(w).max())
            return w
        B.O.Exact.solve, was = both, born
        globals()["born"] = lambda m, r, seed: B.born(None, seed)
        try:
            r = live(0, 0, 80, 1_000, [FIRST] * 12, 9_300_000, False)
        finally:
            B.O.Exact.solve, globals()["born"] = own, was
        print("1. reach 0 draws the lines of the copy as he was, largest difference in", len(worst), "lessons:", f"{max(worst):.1e} of the largest worth;", f"{r['seconds']:.0f} s", flush=True)
    if part == 2:                                                           # the late law: what comes, when, and nothing lost
        Late.after, growing.Mortal = 4, Late
        land, came, dice = long.QuickGround(81, 12, replace(More(), size=slope.SIZE, most=slope.MOST)), [], np.random.default_rng(3)
        for t in range(400):
            was = {b.k: (b, b.hunger, b.t, list(b.due)) for b in land.bodies}
            land.step([int(dice.integers(4)) for _ in land.bodies])
            for b, h, bt, due in was.values():
                now = [q for q in due if q[0] == b.t]
                if b.ate >= 0 or now:
                    want = h
                    for _, kind in now:
                        want = max(0.0, want - land.laws.meal) if kind == land.good else want + land.laws.bad
                    came.append((bool(now), b.ended or abs(b.hunger - min(want + land.laws.hunger_rate, max(b.hunger, 1 - 1e-6))) < 1e-9))
        print("2. bites or arrivals", len(came), "| arrivals", sum(c[0] for c in came), "| hunger as the law says, each time:", all(c[1] for c in came), flush=True)
    if part == 3:                                                           # other numbers live other lives, children differ from their parents, the walls hold
        x = {q: live(4, .2, 80, 1_500, [q] * 12, 9_300_000, False) for q in ((5_000, .5), (1_000, .5), (5_000, 0.0))}
        print("3. three other lives:", len({json.dumps([(y["lived"], y["children"]) for y in r["lives"]]) for r in x.values()}) == 3, {q: round(r["seconds"]) for q, r in x.items()}, flush=True)
        dice, M, r = np.random.default_rng(0), np.full(20_000, 5_000.0), np.full(20_000, .5)
        for _ in range(35):
            M, r = child(M, r, dice, 20_000)
        print(f"   35 generations of dice: memory {np.log2(M / 5_000).mean():+.2f} doublings ({M.min():.0f} to {M.max():.0f}), reach {r.mean():.2f} ({r.min():.2f} to {r.max():.2f})", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        for part in map(int, a[1:] or "123"):
            check(part)
    elif a[0] == "dose":
        run(int(a[1]), [("dose", after, m, r, s) for s in DOSED for m, r in DOSE for after in (map(int, a[2].split(",")) if len(a) > 2 else (0, 4)) if not dose_file(after, m, r, s).exists()])
    elif a[0] == "run":
        run(int(a[1]), [("long", k, s) for s in LANDS for k in (a[2].split(",") if len(a) > 2 else KINDS[:2]) if not file(k, s).exists()])
    elif a[0] == "one":
        job(("long", a[1], int(a[2])))
    elif a[0] == "transplant":
        run(int(a[1]), [("moved", after, w, s) for s in NEWLANDS for after in (0, LATE) for w in ("first", "0", str(LATE)) if not moved_file(after, w, s).exists()])
    elif a[0] == "state":
        for p in sorted(OUT.glob("*/*.far")):
            if not p.with_suffix(".json").exists():
                q = json.loads(p.read_text())
                print(p.parent.name, p.stem, q["step"], "bodies", q["bodies"][-5:])
    else:
        {"dosed": dosed, "show": show, "moved": moved}[a[0]]()
