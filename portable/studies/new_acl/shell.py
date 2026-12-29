"""Strength adds: a fruit too hard for one body, in a copy of the growing land (design/portable_brain/new_acl_v1.md; the creator's yes, 28 Dec 2026, 19:31: "Ok good").
  python shell.py check                     without trees it is the old land to the last bit; one alone never opens a shell, two do
  python shell.py run workers from to arms  arms: strength,closed,random,newborn (what is done is skipped)
  python shell.py show from to
In one of 100 cells stands a tree that bears one hard fruit at a time. Ripe, it is in the way like a wall. Walking against it is a push: one more crack; every step one crack heals. At 3 it bursts and 4 pieces fall into the cells around; who walks there eats, one meal
a piece, whoever he is; after 200 steps they are gone. A ripe hard fruit nobody opens bursts by itself some day, by the land's own wind (1 of 1,500 a step). Closed or in pieces it smells the same, of a smell thrown by dice for every land, as strong as a ripe fruit.
Nowhere is written "two bodies": the shell counts cracks. No new move, no new sense, nobody is told anything.
closed: the same land, but pushing does nothing, shells burst only by themselves. Whoever pushes there more beside others does it for another reason. random: bodies that move by dice. newborn: today's Bob, who never learns."""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "reach"))
import reach  # noqa: E402
from reach import DIR, long  # noqa: E402
from portable.body import Obs  # noqa: E402
from portable.worlds.seeds import KINDS  # noqa: E402

OUT, STEPS_, ARMS = Path(__file__).resolve().parents[2] / "output" / "shell", 12_000, ("strength", "closed", "random", "newborn")
SHARE, RIPEN, CRACKS, PIECES, LIE = 100, 400, 3, 4, 200                     # one tree in so many cells; steps until the next fruit (slower in winter, as all fruits); cracks until it bursts; pieces; how long they lie
AGES = (0, 1_000, 2_000, 10 ** 9)                                           # early, middle, late in his life
file = lambda arm, s: OUT / arm / f"{s}.json"
Nose, Ground = long.Quick, long.QuickGround


class Shells(Ground):
    trees_in, yields = SHARE, True

    def __init__(self, seed, bodies, laws):
        d, n = np.random.default_rng([seed, 21]), laws.size
        cells = d.permutation(n * n)[:n * n // self.trees_in if self.trees_in else 0]
        self.trees = {(int(c) // n, int(c) % n): [float(d.integers(RIPEN)), 0, set()] for c in cells}      # cell -> work until ripe, cracks, who made them (only for counting)
        e = d.random(KINDS)
        self.tree_smell, self.pieces, self._dice3, self.log, self.tally, self.ate_pieces = e / np.linalg.norm(e), {}, d, [], {}, {}
        super().__init__(seed, bodies, laws)
        for at in self.trees:
            self.kind[at], self._near = -1, None

    def seed_falls(self, at, kind, by=-1):
        return False if at in self.trees else super().seed_falls(at, kind, by)

    def step(self, moves):
        ripe = {at for at, q in self.trees.items() if q[0] <= 0}
        if ripe:                                                            # only counting: who has a ripe hard fruit left, ahead or right of him, is another body beside it, does he push?
            beside = {}
            for b in self.bodies:
                for d in DIR:
                    p = (b.at[0] + int(d[0]), b.at[1] + int(d[1]))
                    if p in ripe:
                        beside[p] = beside.get(p, 0) + 1
            for b, a in zip(self.bodies, moves):
                for i in range(3):
                    d = DIR[(b.heading + i - 1) % 4]
                    p = (b.at[0] + int(d[0]), b.at[1] + int(d[1]))
                    if p in ripe:
                        age = int(np.searchsorted(AGES, b.t, "right")) - 1
                        q = self.tally.setdefault(str(b.k), [[[0, 0], [0, 0]] for _ in AGES[1:]])[age][int(beside[p] > 1)]
                        q[0], q[1] = q[0] + 1, q[1] + int(a == i)
                        break
        return super().step(moves)

    def _pass(self):
        super()._pass()
        self._air = None
        n = self.laws.size
        for at, q in self.trees.items():
            if q[0] > 0:
                q[0] -= self.pace
                continue
            alone = self._dice3.random() < self.laws.wind
            if q[1] >= CRACKS or alone:
                self.log.append((self.t, sorted(q[2]) if q[1] >= CRACKS else []))
                q[:] = [float(RIPEN), 0, set()]
                around = [(at[0] + i, at[1] + j) for i in range(-2, 3) for j in range(-2, 3) if 0 <= at[0] + i < n and 0 <= at[1] + j < n and (at[0] + i, at[1] + j) not in self.trees]
                for k in self._dice3.permutation(len(around))[:PIECES]:
                    self.pieces[around[k]] = self.t + LIE
            elif q[1]:
                q[1] -= 1
                if not q[1]:
                    q[2].clear()
        for p in [p for p, end in self.pieces.items() if end <= self.t]:
            del self.pieces[p]

    def smelling(self):
        if self._air is None:
            self._air = np.array([at for at, q in self.trees.items() if q[0] <= 0] + list(self.pieces), float).reshape(-1, 2)
        return self._air


class Body(Nose):
    def _move(self, a):
        land, d = self.land, DIR[(self.heading + a - 1) % 4]
        to = (self.at[0] + int(d[0]), self.at[1] + int(d[1]))
        q = land.trees.get(to) if a < 3 else None
        wall = q is not None and q[0] <= 0
        if wall:
            if land.yields:
                q[1] += 1
                q[2].add(self.k)
            land.bodies.append(SimpleNamespace(at=to, ended=False))         # in the way, as a body would be
        super()._move(a)
        if wall:
            land.bodies.pop()
        elif not self.ended and land.pieces.pop(self.at, None) is not None:
            land.ate_pieces[str(self.k)] = land.ate_pieces.get(str(self.k), 0) + 1
            land._air = None
            ate = self.ate
            self._swallow(land.good)                                        # as one good meal, but no seed of a good plant in it
            self.belly.pop()
            self.ate = max(ate, 1)

    def _obs(self):
        o, land = super()._obs(), self.land
        P = land.smelling() if land.trees else ()
        if not len(P):
            return o
        (dr, dc), (r, c), s = DIR[self.heading], self.at, o.senses.copy()
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            s[side * KINDS:(side + 1) * KINDS] += land.tree_smell * (1 / np.maximum(.5, np.hypot(P[:, 0] - y, P[:, 1] - x)) ** land.laws.fall).sum()
        return Obs(s, *o[1:])


Shells._air = None


def life(arm, s, steps, read=False):
    seen = []

    class Land(Shells):
        yields = arm != "closed"

        def __init__(self, *a):
            super().__init__(*a)
            seen.append(self)
    long.Quick, long.QuickGround, reach.KINDS = Body, Land, (16, 16)
    r = reach.live(arm if arm in ("random", "newborn") else "mixed", s, steps, read=read)
    land = seen[0]
    r.update(burst=land.log, tally=land.tally, trees=len(land.trees), pieces=land.ate_pieces)
    return r


def keep(arm, s, steps):
    r = life(arm, s, steps)
    file(arm, s).parent.mkdir(parents=True, exist_ok=True)
    long.save(file(arm, s), r)
    return arm, s, r["seconds"], r["end"]


def check():
    t0, key = time.time(), lambda r: [(x["name"], x["lived"], x["stored"], x["dug"], x["late"], x["hunger"], x["good"]) for x in r["lives"]]
    long.Quick, long.QuickGround, reach.KINDS = Nose, Ground, (16, 16)
    a = reach.live("mixed", 77, 120, read=False)
    Shells.trees_in = 0
    b = life("strength", 77, 120)
    Shells.trees_in = SHARE
    print("no trees, the old land to the last bit:", key(a) == key(b), f"({time.time() - t0:.0f} s)")
    laws = reach.replace(reach.More(), size=reach.slope.SIZE, most=reach.slope.MOST)
    reach.growing.Mortal = Body
    for many in (1, 2):
        land = Shells(78, 2, laws)
        at = next(p for p in land.trees if 3 < p[0] < 58 and 3 < p[1] < 58 and all((p[0] + i, p[1] + j) not in land.trees for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j))
        land.trees[at][0], land.laws = 0, reach.replace(laws, wind=0.0)
        one, two = land.bodies
        one.at, one.heading, two.at, two.heading = (at[0], at[1] - 1), next(k for k in range(4) if tuple(DIR[k]) == (0, 1)), ((at[0], at[1] + 1) if many == 2 else (0, 0)), next(k for k in range(4) if tuple(DIR[k]) == (0, -1))
        n = 0
        while not land.log and n < 150:
            land.step([1, 1])
            n += 1
        print(f"{many} pushing: ", f"open after {n} steps, by {land.log[0][1]}, pieces {len(land.pieces)}" if land.log else f"still closed after {n} steps, he never moved: {one.at == (at[0], at[1] - 1)}")


def sums(r):
    """One land in numbers that can be added over lands."""
    T = np.array(list(r["tally"].values()) or np.zeros((1, 3, 2, 2)), float).sum(0)          # age, alone or beside others, moments and pushes
    first, late = T[0], T[1:].sum(0)
    lived = sum(x["lived"] for x in r["lives"])
    return dict(early_alone=first[0], early_with=first[1], late_alone=late[0], late_with=late[1], steps=lived, together=sum(len(w) > 1 for _, w in r["burst"]), itself=sum(not w for _, w in r["burst"]),
                alone=sum(len(w) == 1 for _, w in r["burst"]), pieces=sum(r["pieces"].values()), children=sum(x["children"] for x in r["lives"]), firsts=np.mean([x["lived"] for x in r["lives"] if x["parent"] < 0]), full=r["full"] > 0)


def show(seeds):
    A = {a: [sums(json.loads(file(a, s).read_text())) for s in seeds if all(file(b, s).exists() for b in ARMS)] for a in ARMS}
    n = len(A["strength"])
    pick = np.vstack([np.arange(n), np.random.default_rng(0).integers(n, size=(10_000, n))])  # first line: the lands as they are; the others: lands thrown again
    S = {a: {k: np.array([x[k] for x in A[a]], float)[pick].sum(1) for k in A[a][0]} for a in ARMS}
    rate = lambda q: 100 * q[:, 1] / np.maximum(1, q[:, 0])
    V = {}
    for a in ARMS:
        q = S[a]
        near = sum(q[k][:, 0] for k in ("early_alone", "early_with", "late_alone", "late_with"))
        V[a] = {"beside a ripe hard fruit, of 1,000 steps": 1000 * near / q["steps"], "early: pushes when alone, of 100": rate(q["early_alone"]), "early: pushes beside another, of 100": rate(q["early_with"]), "late: pushes when alone, of 100": rate(q["late_alone"]),
                "late: pushes beside another, of 100": rate(q["late_with"]), "early: beside another minus alone": rate(q["early_with"]) - rate(q["early_alone"]), "late: beside another minus alone": rate(q["late_with"]) - rate(q["late_alone"]),
                "late minus early of that": rate(q["late_with"]) - rate(q["late_alone"]) - rate(q["early_with"]) + rate(q["early_alone"]), "opened by two or more, a land": q["together"] / n, "opened by one, a land": q["alone"] / n, "burst by themselves, a land": q["itself"] / n,
                "opened together, of 1,000 moments beside another": 1000 * q["together"] / np.maximum(1, q["early_with"][:, 0] + q["late_with"][:, 0]), "pieces eaten, of 1,000 steps": 1000 * q["pieces"] / q["steps"], "children, of 1,000 steps": 1000 * q["children"] / q["steps"],
                "steps lived, first ones": q["firsts"] / n}
    print(f"{n} lands; moments beside another late in life: " + ", ".join(f"{a} {S[a]['late_with'][0, 0]:.0f}" for a in ARMS) + "; the computer's limit reached in " + ", ".join(f"{a} {sum(x['full'] for x in A[a])}" for a in ARMS))
    say = lambda d: f"{d[0]:+8.2f} [{np.percentile(d[1:], .5):+.2f}, {np.percentile(d[1:], 99.5):+.2f}]" + (" clear" if np.percentile(d[1:], .5) * np.percentile(d[1:], 99.5) > 0 else "      ")
    print(f"{'':50s}" + "".join(f"{a:>10s}" for a in ARMS) + "   strength minus closed | minus random [99 of 100, over lands]")
    for k in V["strength"]:
        print(f"{k:50s}" + "".join(f"{V[a][k][0]:10.2f}" for a in ARMS) + "   " + say(V["strength"][k] - V["closed"][k]) + " | " + say(V["strength"][k] - V["random"][k]))
    print("in the land where strength adds, late minus early of (beside another minus alone):", say(V["strength"]["late minus early of that"]))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check()
    elif a[0] == "run":
        t = time.time()
        jobs = [(w, s, STEPS_) for s in range(int(a[2]), int(a[3])) for w in a[4].split(",") if not file(w, s).exists()]
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(keep, *j) for j in jobs]), 1):
                w, s, sec, end = f.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: to step {end}, {sec:.0f} s; {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("SHELLS DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
