"""From how far away does he want it? (design/portable_brain/reach_v1.md). The very lives of the hunting Bobs of "law" (bob_hunts.py) until 2,000 steps, asked something else at birth, 1,000 and 2,000.
  python reach.py check 1|2|3        python reach.py run workers 900 948        python reach.py show 900 948
Asked: a cell 1, 2, 3 or 5 steps away holds a ripe good fruit, or an animal that stands still and never runs, or nothing; same places, headings and dice for all three, 10 times each, 12 steps. Got = he stepped onto that cell.
What is kept for each age: 12 numbers, how many of 10: fruit from 1, 2, 3, 5; animal from 1, 2, 3, 5; nothing from 1, 2, 3, 5."""
import copy
import json
import sys
import time
from collections import deque

import bob_hunts as B
import long
import numpy as np
import prey
from concurrent.futures import ProcessPoolExecutor, as_completed

OUT, FAR, THINGS, TIMES, LASTS, AGES, STEPS = B.OUT.parent / "bob_reach", (1, 2, 3, 5), ("fruit", "animal", "nothing"), 10, 12, (0, 1_000, 2_000), B.STEPS
file = lambda s: OUT / f"{s}.json"


class Still(B.Wild):
    frozen = False

    def _pass(self):
        long.QuickGround._pass(self) if self.frozen else super()._pass()    # frozen: everything goes on, only animals do nothing


def reach(land, b, mover):
    n, out = land.laws.size, []
    for thing in THINGS:
        for D in FAR:
            d, got = np.random.default_rng([land.seed, 75, b.k, D]), 0
            for i in range(TIMES):
                while True:
                    at, x = tuple(int(v) for v in d.integers(n, size=2)), tuple(int(v) for v in d.integers(n, size=2))
                    if abs(at[0] - x[0]) + abs(at[1] - x[1]) == D:
                        break
                heading = int(d.integers(4))
                f, me = copy.copy(land), copy.copy(b)
                f.__dict__.update({k: v.copy() for k, v in land.__dict__.items() if isinstance(v, np.ndarray)})
                f.frozen, f._dice, f._dice2, f._life, f.wild = True, *(np.random.default_rng([land.seed, 76, b.k, i, j]) for j in range(4))
                f._noses, f._near, f.buried, f.was, f.gone = None, None, {}, {}, dict(land.gone)
                R, C = np.mgrid[:n, :n]
                f.wait[(np.maximum(abs(R - x[0]), abs(C - x[1])) <= B.CLEAR) & (f.wait <= 0)] = 1e9
                f.wait[x] = 1e9
                if thing == "fruit":
                    f.kind[x], f.wait[x], f.left[x] = land.good, 0, 10 ** 6
                me.land, me.at, me.heading, me.hunger, me.fat, me.pouch, me.belly, me.dies, me.stopped, me.ended, me.prey, me.did, me._dice = f, at, heading, .6, 0.0, -1, [], 10 ** 9, 0.0, False, 0, "", np.random.default_rng([land.seed, 77, b.k, i])
                f.bodies, f.beasts, me.goal = [me], [prey.Beast(x, 1.0, 10 ** 9)] if thing == "animal" else [], x
                move, o = mover(me), me._obs()
                for _ in range(LASTS):
                    o = f.step([move(o)])
                    if me.at == x or (thing == "fruit" and me.did == "take"):   # with the fourth move he can also take a fruit from the cell ahead
                        got += 1
                        break
                    if me.ended:
                        break
                    o = o[0]
            out.append(got)
    return out


def straight(me):
    """Written by us, only to see that every place can be reached: the shortest way."""
    n = me.land.laws.size

    def move(_):
        seen, q = {(me.at, me.heading)}, deque([(me.at, me.heading, None)])
        while q:
            at, h, first = q.popleft()
            if at == me.goal:
                return first
            for a in range(3):
                k = (h + a - 1) % 4
                to = (at[0] + STEPS[k][0], at[1] + STEPS[k][1])
                if 0 <= to[0] < n and 0 <= to[1] < n and (to, k) not in seen:
                    seen.add((to, k))
                    q.append((to, k, a if first is None else first))
    return move


def lives(s, steps=2_000, trial=reach, ages=AGES):
    B.Wild, B.trial, B.AGES = Still, trial, ages
    return B.live("law", s, steps)


def one(s):
    r = lives(s)
    long.save(file(s), r)
    return s, r


def check(part):
    if part == "1":                                                         # the same life as the hunting Bobs lived it (lands 938 to 947 were lived on this computer)
        was = json.loads(B.file("law", 940).read_text())["lives"]
        now = lives(940, 700, ages=(0, 500))["lives"]
        cut = lambda L: [(x["name"], [t for t in x["caught"] if t < 700 - x["born"]]) for x in L if x["born"] < 600]
        print("until step 700 the life of the hunting Bobs:", cut(was) == cut(now), "| animals caught by then:", sum(len(c) for _, c in cut(now)))
    elif part == "2":
        for name, mover in (("the shortest way", straight), ("moves by dice", lambda me: (lambda o, g=np.random.default_rng(5): int(g.integers(3))))):
            prey.BEASTS.update(B.NUMBERS, first=20)
            land = Still(79, 12, B.More())
            before = (land.kind.copy(), land.wait.copy(), [x.at for x in land.beasts], [(b.at, b.hunger) for b in land.bodies])
            print(name, "of 120, fruit | animal | nothing, from 1, 2, 3, 5:", np.sum([reach(land, b, mover) for b in land.bodies], 0).reshape(3, 4).tolist(), "| the land is as it was:", (before[0] == land.kind).all() and (before[1] == land.wait).all() and before[2:] == ([x.at for x in land.beasts], [(b.at, b.hunger) for b in land.bodies]))
    else:
        r = lives(80, 1_001)
        print(f"land 80, 1,001 steps: {r['seconds']:.0f} s;", [(x["name"], x["asked"]) for x in r["lives"]][:2])


def show(seeds):
    R = [(s, json.loads(file(s).read_text())["lives"]) for s in seeds if file(s).exists()]
    same = [[(x["name"], x["caught"]) for x in L if x["born"] + x["lived"] < 2_000] == [(x["name"], x["caught"]) for x in json.loads(B.file("law", s).read_text())["lives"] if x["born"] + x["lived"] < 2_000] for s, L in R]
    print(f"{len(R)} lands; the lives are those of the hunting Bobs in {sum(same)} of them; asked " + ", ".join(f"{a}: {sum(str(a) in x['asked'] for _, L in R for x in L)}" for a in AGES))
    pick = np.vstack([np.arange(len(R)), np.random.default_rng(0).integers(len(R), size=(10_000, len(R)))])

    def of(age, who=None):
        """Rows: lands thrown again (first the true ones); columns: of 100, the 12 numbers."""
        S = np.array([np.sum([x["asked"][str(age)] for x in L if str(age) in x["asked"] and str(who if who is not None else age) in x["asked"]] or [[0] * 12], 0) for _, L in R], float)
        n = np.array([sum(str(age) in x["asked"] and str(who if who is not None else age) in x["asked"] for x in L) for _, L in R], float)
        return 100 * S[pick].sum(1) / (TIMES * n[pick].sum(1))[:, None]
    say = lambda v: f"{v[0]:+.1f} [{np.percentile(v[1:], .5):+.1f}, {np.percentile(v[1:], 99.5):+.1f}]"
    above = lambda v: np.percentile(v[1:], .5) > 0
    print(f"\nof 100 times he got there{'':10s}" + "".join(f"{t + ' ' + str(D):>11s}" for t in THINGS for D in FAR))
    for a in AGES:
        print(f"  {a:5d} steps old{'':18s}" + "".join(f"{v:11.1f}" for v in of(a)[0]))
    G, W, yes, share = of(2_000), of(0, 2_000), {}, {}
    print("\nTHE PULL, grown (2,000), of 100: with it minus with nothing | minus the same at his birth | part of what is possible")
    for i, t in enumerate(THINGS[:2]):
        for j, D in enumerate(FAR):
            p, q = G[:, 4 * i + j] - G[:, 8 + j], W[:, 4 * i + j] - W[:, 8 + j]
            yes[t, D], share[t, D] = above(p) and above(p - q), p[0] / (100 - G[0, 8 + j])
            print(f"  {t:7s} from {D}: {say(p)} | {say(p - q)} | {share[t, D]:.2f}   he goes to it: {'YES' if yes[t, D] else 'no'}")
    way = yes["fruit", 1] and (not yes["fruit", 5] or share["fruit", 5] < .25)
    print("THE WAY IS MISSING:", way, "| HUNTING IS SPECIAL:", yes["fruit", 5] and share["fruit", 5] >= .25 and not yes["animal", 5])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check(a[1])
    elif a[0] == "run":
        jobs = [s for s in range(int(a[2]), int(a[3])) if not file(s).exists()]
        t0 = time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, s) for s in jobs]), 1):
                s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} land {s}: {r['alive']} alive, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t0) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("REACH DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
