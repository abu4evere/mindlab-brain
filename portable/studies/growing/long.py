"""The long look (design/portable_brain/long_look_v1.md): does a people's brain grow when children are built like their parents, moved a little by dice, for many generations? A hint, no test.
  python long.py run 10 200 216 400000 [price,price]     workers, lands from, to, steps; what is done is skipped
  python long.py state                                   how far the lands are; no build is read
  python long.py show 200 216                            were bodies built otherwise at the end than by dice alone?
  python long.py newborns 10 400 496 8000 [price,price]  late Bobs' builds, the first parent's and builds by dice alone, all as newborns in the same new lands
  python long.py compare 400 496
  python long.py check 1|2|3|4
The land is that of looks 70 and 71 (62 x 62 cells, 48 first ones). All first ones are built like the first parent. The price is that of look 71.
By dice alone: every family tree is kept, who was whose child. On the same tree the builds are thrown again, by the same rule and new dice, 2,000 times: there nobody's build ever did anything, so that is what luck can do.
A fifth number, "nothing", is passed on in the lands like the others and never read.
Beside the prices the lands "same": every child is built exactly like the first parent, so no brain can change."""
import gc
import json
import os
import platform
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from dataclasses import astuple, replace  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[2]), str(HERE)]
import slope  # noqa: E402
from build import FIRST_PARENT, LEAST, MOST, Build, born, child, wires  # noqa: E402
from portable.body import Obs  # noqa: E402
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import Ground, More  # noqa: E402
from portable.worlds.seeds import STEPS  # noqa: E402

OUT = Path(os.environ.get("LONG_OUT", HERE.parents[1] / "output" / "growing_long"))
PRICES, CHANGE, LAST, THROWS = ("0", "0.05", "0.2"), .15, .1, 2_000           # LAST: the last tenth of the time is what is read
NAMES, GROUPS = ("cells", "memory", "speed", "curious", "nothing"), ("late", "first", "dice")
file = lambda price, s: OUT / f"price_{price}" / f"{s}.json"
newborn_file = lambda price, s: OUT / f"newborns_{price}" / f"{s}.json"


class Quick(slope.Priced):
    """The same nose, only faster: what all bodies smell like is summed in one go, in the same order. `check` compares it with look 71."""
    def _obs(self):
        land, L = self.land, self.land.laws
        (dr, dc), (r, c) = STEPS[self.heading], self.at
        air = self.smells() @ land.pattern
        at, scent = land.noses()
        other = np.array([b is not self for b in land.bodies])
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            air[side] += (1 / np.maximum(.5, np.hypot(land.stones[:, 0] - y, land.stones[:, 1] - x)) ** L.fall) @ land.stone_smell
            far = np.maximum(.5, np.hypot(at[:, 0] - y, at[:, 1] - x)) ** L.fall
            air[side] = np.vstack([air[side], (L.scent * scent / far[:, None])[other]]).sum(0)
            if land.buried:
                for p in ((r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    if p in land.buried and np.hypot(p[0] - r, p[1] - c) <= L.near:
                        air[side] += land.pattern[land.buried[p][0]] / max(.5, np.hypot(p[0] - y, p[1] - x)) ** L.fall
        return Obs(np.append(air.ravel(), (self.stopped, float(self.pouch >= 0))), np.array([self.hunger]), self.ended)


class QuickGround(Ground):
    _noses = None

    def _pass(self):
        super()._pass()
        self._noses = None

    def noses(self):
        if self._noses is None or len(self._noses[0]) != len(self.bodies):
            self._noses = np.array([b.at for b in self.bodies], float), np.array([b.scent for b in self.bodies])
        return self._noses


def live(price, seed, steps, first, numbers, change=CHANGE, laws=None, note=None):
    """One land. `first`: how each first one is built; `numbers`: where the Bobs' own dice begin."""
    growing.Mortal = Quick
    t0, dice, dice2 = time.time(), np.random.default_rng([seed, 97]), np.random.default_rng([seed, 99])
    land = QuickGround(seed, len(first), laws or replace(More(), size=slope.SIZE, most=slope.MOST))
    brains, now, built, nothing, lives, bodies = {}, {}, {}, {}, [], []

    def wake(b):
        built[b.k] = child(built[b.parent.k], dice, change) if b.parent else first[b.k]
        nothing[b.k] = nothing[b.parent.k] * float(np.exp(dice2.normal(0, change))) if b.parent else 1.0
        b.burns = 1 + float(price) * (slope.size(built[b.k]) - 1)
        ag = brains[b.k] = born(built[b.k], numbers + b.k)
        ag.attach(b)
        now[b.k] = b._obs()

    def write(b, t):
        lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, build=astuple(built[b.k]), nothing=nothing[b.k], burns=b.burns,
                          stored=b.stored, dug=b.dug, stolen=b.stolen, late=b.late))
    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        who = list(land.bodies)
        out = land.step([brains[b.k].act(now[b.k]) for b in who])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        moves = {b.k: brains[b.k].prev_action for b in who}
        for b in who:
            if b.ended:
                write(b, t)
                brains.pop(b.k)
                now.pop(b.k)
                b.parent = b.parent and Name(b.parent.k)                    # so that the bodies of the forefathers are not kept in the computer
            else:
                brains[b.k].learn(now[b.k], moves[b.k], obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % 1_000 == 0:
            bodies.append(len(land.bodies))
            gc.collect()                                                    # the dead Bobs' memories are given back to the computer
            if note:
                note(t, bodies)
        if not land.bodies:
            break
    for b in land.bodies:
        write(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), bodies=bodies, end=t, steps=steps, alive=len(land.bodies), full=land.full, good=float((land.kind == land.good).mean()), plants=float((land.kind >= 0).mean()),
                seconds=time.time() - t0, machine=platform.node() + " " + platform.processor())


class Name:
    def __init__(self, k):
        self.k = k


def save(p, r):
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".part"), "w") as f:
        json.dump(r, f)
    os.replace(p.with_suffix(".part"), p)


def keep(price, seed, steps):
    if file(price, seed).exists():                                          # come from the other PC meanwhile
        return price, seed, json.loads(file(price, seed).read_text())
    far = file(price, seed).with_suffix(".far")

    def note(t, bodies):
        if t % 5_000 == 0:
            far.parent.mkdir(parents=True, exist_ok=True)
            far.write_text(json.dumps(dict(step=t, bodies=bodies)))
    same = price == "same"
    r = live("0" if same else price, seed, steps, [FIRST_PARENT] * slope.FIRST, 3_000_000 + 10_000 * seed, change=0.0 if same else CHANGE, note=note)
    save(file(price, seed), r)
    return price, seed, r


def throw(lives, dice, n=THROWS, change=CHANGE):
    """The builds of a whole family tree thrown again n times, as `child` does it: (n, lives, 5), in the order of the names; "nothing" is thrown too."""
    lo, hi = np.array(astuple(LEAST)), np.array(astuple(MOST))
    X, row = np.empty((n, len(lives), 5)), {x["name"]: i for i, x in enumerate(lives)}
    for i, x in enumerate(lives):
        if x["parent"] < 0:
            X[:, i] = (*astuple(FIRST_PARENT), 1.0)
            continue
        y = X[:, row[x["parent"]]] * np.exp(dice.normal(0, change, (n, 5)))
        y[:, :4] = np.clip(y[:, :4], lo, hi)
        w = np.floor(y[:, :2])
        y[:, :2] = w + (dice.random((n, 2)) < y[:, :2] - w)
        X[:, i] = y
    return X


def sizes(X):
    """The size of a brain, half his wires and half his memory, against the first parent's; X (..., 5)."""
    w = np.array([wires(c) if c >= LEAST.cells else 0 for c in range(MOST.cells + 1)]) / wires(FIRST_PARENT.cells)
    return (w[X[..., 0].astype(int)] + X[..., 1] / FIRST_PARENT.memory) / 2


def logs(X):
    """How each number stands against the first parent's, in halvings and doublings; the size of the brain first."""
    return np.concatenate([np.log2(sizes(X))[..., None], np.log2(np.maximum(X, 1e-9) / (*astuple(FIRST_PARENT), 1.0))], -1)


def weight(r):
    """How many steps of the last tenth of the time each Bob lived in."""
    a = r["end"] - LAST * r["steps"]
    return np.array([max(0.0, min(r["end"], x["born"] + x["lived"]) - max(a, x["born"])) for x in r["lives"]])


def read(price, seeds):
    return [(s, json.loads(file(price, s).read_text())) for s in seeds if file(price, s).exists()]


def middle(r, L):
    w = weight(r)
    return np.tensordot(L, w / w.sum(), ([-2], [0]))


def show(seeds):
    for price in (*PRICES, "same"):
        R = read(price, seeds)
        if not R:
            continue
        on = [(s, r) for s, r in R if r["alive"]]
        gen = [max(x["generation"] for x in r["lives"]) for _, r in on]
        print(f"\nprice {price}: {len(R)} lands, {len(on)} live on at the end; died out at {[r['end'] for _, r in R if not r['alive']]}; generations {gen}; limit of bodies reached {sum(r['full'] for _, r in R)} times")
        every = lambda k: np.round(np.mean([[np.mean(b) for b in np.array_split(np.array(r["bodies"]), k)] for _, r in on], 0), 1).tolist()
        if len(on) < 2:
            continue
        print(f"  bodies in the middle, by tenths of the time: {every(10)}")
        if price == "same":
            continue
        real, luck = [], []
        for s, r in on:
            B = np.array([[*x["build"], x["nothing"]] for x in r["lives"]])
            real.append(middle(r, logs(B)))
            luck.append(middle(r, logs(throw(r["lives"], np.random.default_rng([s, int(1000 * float(price)), 5])))))
        real, luck = np.array(real), np.array(luck)                          # (lands, 6), (lands, throws, 6)
        M, D = real.mean(0), luck.mean(0)
        lo, hi = np.percentile(D, [.5, 99.5], axis=0)
        print("  at the end against the first parent, in doublings (+1 = twice, -1 = half): in the lands | by dice alone, 99 of 100 | how often dice go as far | lands above the middle of their dice")
        for i, n in enumerate(("SIZE", *NAMES)):
            p = min(1.0, 2 * (1 + min((D[:, i] >= M[i]).sum(), (D[:, i] <= M[i]).sum())) / (1 + len(D)))
            print(f"    {n:8s}{M[i]:+6.2f} | {lo[i]:+.2f} to {hi[i]:+.2f} | {p:.4f} | {(real[:, i] > np.median(luck[..., i], 1)).sum()} of {len(on)}{'   clear' if not lo[i] <= M[i] <= hi[i] else ''}")
        print("    size, land by land: " + " ".join(f"{x:+.2f}" for x in real[:, 0]))


def pick(price, home=range(200, 216), n=256, seed=11):
    """n late Bobs by lot, the same number from every land that lives on, each with a build thrown again on his own place in the same tree."""
    dice, on, out = np.random.default_rng([seed, int(1000 * float(price))]), [(s, r) for s, r in read(price, home) if r["alive"]], []
    T = [(r, weight(r), throw(r["lives"], dice, 200)) for _, r in on]
    for j in range(n):
        r, w, X = T[j % len(T)]
        i = int(dice.choice(len(w), p=w / w.sum()))
        x = X[int(dice.integers(len(X))), i]
        out.append((Build(*r["lives"][i]["build"]), Build(int(x[0]), int(x[1]), float(x[2]), float(x[3]))))
    return out


def newborns(price, seed, steps, first):
    who = [GROUPS[i % 3] for i in range(slope.FIRST)]
    who = [who[i] for i in np.random.default_rng([seed, 98]).permutation(len(who))]
    late, thrown = pick(price, n=4_096), np.random.default_rng([seed, 96])
    built = []
    for g in who:
        a, b = late[int(thrown.integers(len(late)))]
        built.append({"late": a, "first": FIRST_PARENT, "dice": b}[g])
    r = live(price, seed, steps, built, 4_000_000 + 10_000 * seed)
    for x in r["lives"]:
        x["group"] = who[x["name"]] if x["parent"] < 0 else ""
    save(newborn_file(price, seed), r)
    return price, seed, r


def compare(seeds):
    for price in PRICES:
        R = [json.loads(newborn_file(price, s).read_text()) for s in seeds if newborn_file(price, s).exists()]
        if not R:
            continue
        print(f"\nprice {price}: {len(R)} new lands")
        dice = np.random.default_rng(0)
        for what, f in (("steps lived", lambda x: x["lived"]), ("had a child", lambda x: 100.0 * (x["children"] > 0)), ("children", lambda x: x["children"])):
            m = np.array([[np.mean([f(x) for x in r["lives"] if x["parent"] < 0 and x["group"] == g]) for g in GROUPS] for r in R])
            B = m[dice.integers(len(m), size=(10_000, len(m)))].mean(1)
            line = f"  {what:12s}" + ", ".join(f"{g} {v:.2f}" for g, v in zip(GROUPS, m.mean(0)))
            for a, b in ((0, 1), (0, 2)):
                lo, hi = np.percentile(B[:, a] - B[:, b], [.5, 99.5])
                line += f" | {GROUPS[a]} - {GROUPS[b]} {(m[:, a] - m[:, b]).mean():+.2f} [{lo:+.2f}, {hi:+.2f}]{' clear' if lo * hi > 0 else ''}"
            print(line)


def state():
    for price in (*PRICES, "same"):
        for p in sorted((OUT / f"price_{price}").glob("*.far")):
            r = json.loads(p.read_text())
            print(f"price {price} land {p.stem}: step {r['step']}, bodies {r['bodies'][-1]}{', done' if p.with_suffix('.json').exists() else ''}")


def check(part):
    if part == 1:                                                           # the quick nose changes nothing: a land of look 71 once more
        old = json.loads(slope.file("0", 100).read_text())["lives"]
        T, slope.Ground, slope.Priced = 700, QuickGround, Quick
        new = slope.one("0", 100, T)["lives"]
        key = lambda x: (x["name"], x["parent"], x["born"], x["lived"], x["why"], tuple(x["build"]))
        a, b = sorted(key(x) for x in old if x["born"] + x["lived"] <= T and x["why"]), sorted(key(x) for x in new if x["why"])
        print("1. the same land as in look 71 until step", T, ":", len(b), "ends of life, the same:", a == b)
    if part == 2:                                                           # throwing a tree again is what `child` does
        dice, lives = np.random.default_rng(1), [dict(name=0, parent=-1)] + [dict(name=i, parent=i - 1) for i in range(1, 41)]
        X, Y = throw(lives, np.random.default_rng(2), 20_000), []
        for _ in range(6_000):
            q = FIRST_PARENT
            for _ in range(40):
                q = child(q, dice, CHANGE)
            Y.append(astuple(q))
        Y = np.array(Y)
        print("2. forty generations by `child` and by `throw`, in doublings, middle and spread:")
        for i in range(4):
            u, v = (np.log2(np.maximum(q, 1e-9) / astuple(FIRST_PARENT)[i]) for q in (Y[:, i], X[:, -1, i]))
            print(f"   {NAMES[i]:8s}{u.mean():+.3f} {u.std():.3f} | {v.mean():+.3f} {v.std():.3f}")
    if part == 3:                                                           # the count itself: builds by dice alone are called clear in 1 of 100
        dice = np.random.default_rng(1)
        tree = [dict(name=i, parent=-1 if i < 12 else int(dice.integers(max(0, i - 14), i)), born=i * 100, lived=1500) for i in range(400)]
        r = dict(lives=tree, end=40_000, steps=40_000)
        P, Q = middle(r, logs(throw(tree, np.random.default_rng(3), 10_000))), middle(r, logs(throw(tree, np.random.default_rng(4), 10_000)))
        lo, hi = np.percentile(P, [.5, 99.5], axis=0)
        print("3. called clear though only dice (should be about .01):", np.round(((Q < lo) | (Q > hi)).mean(0), 4).tolist())
    if part == 4:                                                           # births for nothing, so that a tree of many generations grows in a few steps
        r = live("0.2", 999, 26, [FIRST_PARENT] * 8, 9_000_000, laws=replace(More(), size=slope.SIZE, most=400, birth=.02, gift=.03, lost=0.0))
        by = {x["name"]: x for x in r["lives"]}
        K = [x for x in r["lives"] if x["parent"] >= 0]
        far = np.array([np.log(np.array([*x["build"], x["nothing"]]) / np.array([*by[x["parent"]]["build"], by[x["parent"]]["nothing"]])) for x in K])
        print(f"4. {len(K)} children, down to generation {max(x['generation'] for x in K)}; generation is the parent's and one more: {all(x['generation'] == by[x['parent']]['generation'] + 1 for x in K)}")
        print(f"   how far from the parent, middle and spread (should be 0 and {CHANGE}): {np.round(far.mean(0), 3).tolist()} {np.round(far.std(0), 3).tolist()}")
        print("   prices right:", all(abs(x["burns"] - 1 - .2 * (slope.size(Build(*x["build"])) - 1)) < 1e-12 for x in r["lives"]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("run", "newborns"):
        prices, t, new = a[5].split(",") if len(a) > 5 else list(PRICES), time.time(), a[0] == "newborns"
        jobs = [(p, s, int(a[4])) for s in range(int(a[2]), int(a[3])) for p in prices if not (newborn_file if new else file)(p, s).exists()]
        print(len(jobs), "lands to go", flush=True)
        with ProcessPoolExecutor(int(a[1])) as ex:
            for f in as_completed([ex.submit(newborns, *j, None) if new else ex.submit(keep, *j) for j in jobs]):
                p, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} price {p} land {s}: {r['alive']} alive at step {r['end']} ({r['seconds']:.0f} s)", flush=True)
        print(f"ALL DONE in {time.time() - t:.0f} s")
    elif a[0] == "show":
        show(range(int(a[1]), int(a[2])))
    elif a[0] == "compare":
        compare(range(int(a[1]), int(a[2])))
    elif a[0] == "state":
        state()
    else:
        check(int(a[1]))
