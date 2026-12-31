"""Records a piece of life in each of Bob's worlds, so that it can be watched (the creator, 31 Dec 2026: "for each world can we create like visible world where i can see it just like acl"). Only for looking: practice lands and numbers of their own (9,400,000 and up), never counted.
  python record.py world [steps]      home, late, hard, winter, holes, buttons, snake; writes ../output/view/world.json
  python build.py                     puts all recorded worlds into one page
Nothing here changes a world or a Bob: after each step it writes down what is there."""
import json
import os
import sys
import time
from dataclasses import replace
from pathlib import Path

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1])] + [str(HERE.parent / "studies" / q) for q in ("growing", "trace", "picture", "one_bob")]
import numpy as np  # noqa: E402

OUT = HERE.parent / "output" / "view"


class Tape:
    """What stands on the land, written as changes; and each body's way, one letter a step."""
    def __init__(self, land):
        self.land, self.was, self.changes = land, None, []
        self.trees, self.lying, self.tree_changes, self.piece_changes = None, set(), [], []
        self.people, self.pace, self.stored, self.store_changes = {}, [], set(), []
        self.see(0)
        self.first = [[int(i), int(c)] for i, c in enumerate(self.was) if c]

    def plants(self):
        L = self.land
        ripe = (L.wait <= 0).astype(int)
        return np.where(L.kind < 0, 0, np.where(L.kind == L.good, 1, 3) + ripe).ravel()          # 0 nothing, 1 good not ripe, 2 good ripe, 3 bad not ripe, 4 bad ripe

    def see(self, t):
        now, n = self.plants(), self.land.laws.size
        cell = lambda a: int(a[0]) * n + int(a[1])
        news = lambda here, was: [x for a in sorted(here - was) for x in (t, cell(a), 1)] + [x for a in sorted(was - here) for x in (t, cell(a), 0)]
        if self.was is not None:
            for i in np.flatnonzero(now != self.was):
                self.changes += [t, int(i), int(now[i])]
        self.was = now
        if hasattr(self.land, "trees"):
            ripe = {a: q[0] <= 0 for a, q in self.land.trees.items()}
            for a, v in ripe.items():
                if (v if self.trees is None else self.trees[a] != v):
                    self.tree_changes += [t, cell(a), int(v)]
            self.trees, lying = ripe, set(self.land.pieces)
            self.piece_changes += news(lying, self.lying)
            self.lying = lying
        if hasattr(self.land, "buried"):
            here = set(self.land.buried)
            self.store_changes += news(here, self.stored)
            self.stored = here
        if t % 20 == 0:
            self.pace.append(round(float(getattr(self.land, "pace", 1.0)), 2))

    def born(self, k, b, t, parent=-1, generation=0):
        self.people[k] = dict(k=k, p=parent, g=generation, b=t, r=int(b.at[0]), c=int(b.at[1]), h=int(b.heading), way=[], hunger=[], fat=[], ate=[], jumps=[], under=[], why="", kids=0, at=b.at)

    def moved(self, k, b):
        q = self.people[k]
        d, step = (b.at[0] - q["at"][0], b.at[1] - q["at"][1]), len(q["way"])
        if d == (0, 0):
            q["way"].append("efgh"[b.heading])                              # stayed, looking north, east, south, west
        elif abs(d[0]) + abs(d[1]) == 1:
            q["way"].append("abcd"[b.heading])                              # one cell that way
        else:
            q["way"].append("j")                                            # carried somewhere else
            q["jumps"] += [step, int(b.at[0]), int(b.at[1])]
        q["at"] = b.at
        if step % 10 == 0:
            q["hunger"].append(min(100, int(100 * b.hunger)))
            q["fat"].append(round(float(getattr(b, "fat", 0.0)), 1))
        if b.ate >= 0:
            q["ate"] += [step, int(b.ate)]
        if getattr(b, "under", 0):
            q["under"].append(step)

    def out(self, **more):
        L, people = self.land, []
        for q in self.people.values():
            q = dict(q)
            q.pop("at")
            q["way"] = "".join(q["way"])
            people.append(q)
        n = L.laws.size
        r = dict(size=n, first=self.first, changes=self.changes, pace=self.pace, people=people, fall=L.laws.fall, scent=getattr(L.laws, "scent", 1.0), store=self.store_changes, **more)
        if self.trees is not None:
            r.update(trees=[a[0] * n + a[1] for a in L.trees], tree_changes=self.tree_changes, pieces=self.piece_changes)
        if hasattr(L, "stones"):
            r.update(stones=np.asarray(L.stones).tolist())
        if hasattr(L, "ends"):
            r.update(holes=[[*map(int, a), *map(int, b)] for a, b in L.ends.items()])
        return r


def people(land, born, steps, numbers):
    """A land with children: every body gets a Bob of its own, who learns; a child starts knowing nothing."""
    tape, brains, now = Tape(land), {}, {}

    def wake(b, t):
        ag = brains[b.k] = born(numbers + b.k)
        ag.attach(b)
        now[b.k] = b._obs()
        tape.born(b.k, b, t, b.parent.k if b.parent else -1, b.generation)
    for b in land.bodies:
        wake(b, 0)
    for t in range(1, steps + 1):
        who = list(land.bodies)
        out = land.step([brains[b.k].act(now[b.k]) for b in who])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        for b in who:
            tape.moved(b.k, b)
            if b.ended:
                tape.people[b.k].update(why=b.why, kids=b.children)
                brains.pop(b.k), now.pop(b.k)
            else:
                brains[b.k].learn(now[b.k], brains[b.k].prev_action, obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b, t)
        tape.see(t)
        if not land.bodies:
            break
    for b in land.bodies:
        tape.people[b.k]["kids"] = b.children
    return tape.out(steps=t)


def main_bob():
    from build import FIRST_PARENT, born
    return lambda seed: born(FIRST_PARENT, seed)


def land_of(kind, steps):
    import long
    import slope
    from portable.worlds import growing
    from portable.worlds.growing import More
    laws, first = replace(More(), size=slope.SIZE, most=slope.MOST), slope.FIRST
    if kind == "home":
        growing.Mortal = long.Quick
        return people(long.QuickGround(80, first, laws), main_bob(), steps, 9_400_000)
    if kind == "late":
        import choose as C
        C.Late.after, growing.Mortal = C.LATE, C.Late
        return people(long.QuickGround(81, first, laws), lambda s: C.born(*C.FIRST, s), steps, 9_410_000)
    if kind == "hard":
        sys.path.insert(0, str(HERE.parent / "studies" / "new_acl"))
        import shell as H
        growing.Mortal = H.Body
        return people(H.Shells(79, first, laws), main_bob(), steps, 9_420_000)
    if kind == "winter":
        from portable.worlds.winter import Turning, turning
        growing.Mortal = long.Quick
        return people(turning(long.QuickGround)(78, first, Turning(size=slope.SIZE, most=slope.MOST, cold=.25, year=800, burn=400, weight=.5)), main_bob(), steps, 9_430_000)
    raise ValueError(kind)


def alone(steps):
    """The ground with holes: one Bob, one land; when a body dies he goes on in a new one."""
    from portable.body import check_obs
    from portable.worlds.holes import Holed
    from portable.worlds.seeds import Laws
    seed, k = 77, 0
    land, ag = Holed(seed, 5, .10, .7, laws=Laws(ripen=1_600)), main_bob()(9_440_000)
    b = land.bodies[0]
    ag.attach(b)
    o = check_obs(b.reset(seed * 1000), b)
    tape = Tape(land)
    tape.born(0, b, 0)
    for t in range(1, steps + 1):
        a = ag.act(o)
        x = check_obs(b.step(a), b)
        ag.learn(o, a, x)
        tape.moved(k, b)
        if x.done:
            tape.people[k]["why"] = "hunger"
            k += 1
            x = check_obs(b.reset(seed * 1000 + k), b)
            tape.born(k, b, t)
        o = x
        tape.see(t)
    return tape.out(steps=steps, alone=True)


SHOWN, PRESSED = (1, 10, 40, 80), (1, 5, 10, 20)                            # which lives of the snake and which at the buttons are shown; chosen before any of them was lived


def snake():
    from portable.body import check_obs
    from portable.worlds.snake import SnakeWorld
    ag, w, lives = main_bob()(9_450_000), SnakeWorld(life=600), []
    ag.attach(w)
    row = lambda: [[x for p in w.snake for x in p], [x for p in w.apples for x in p], w.heading, min(100, int(100 * w._hunger))]
    for n in range(1, max(SHOWN) + 1):
        o = check_obs(w.reset(945_000 + n), w)
        rows = [row()]
        while not o.done:
            a = ag.act(o)
            x = check_obs(w.step(a), w)
            ag.learn(o, a, x)
            o = x
            rows.append(row())
        lives.append(dict(life=n, apples=w.apples_eaten, why=w.death_reason or "old", steps=w._step_count, rows=rows if n in SHOWN else None))
    return dict(size=w.size, apples=[q["apples"] for q in lives], lives=[q for q in lives if q["rows"]], steps=sum(q["steps"] for q in lives if q["rows"]))


def buttons():
    from portable.body import check_obs
    from portable.worlds.buttons import ButtonWorld
    ag, w, lives = main_bob()(9_460_000), ButtonWorld(), []
    ag.attach(w)
    for n in range(1, max(PRESSED) + 1):
        o = check_obs(w.reset(946_000 + n), w)
        rows, meals = [[-1, 0, 30, 0]], 0
        while not o.done:
            a, h = ag.act(o), w._hunger
            x = check_obs(w.step(a), w)
            ag.learn(o, a, x)
            o, fed = x, int(w._hunger < h)
            meals += fed
            rows.append([a, sum(1 << i for i, q in enumerate(w._lamps) if q), min(100, int(100 * w._hunger)), fed])
        lives.append(dict(life=n, apples=meals, why="hunger" if w._hunger >= 1 - 1e-9 else "old", steps=w._step_count, roles=list(w.roles), lamp=[int(q) for q in w.lamp_of], rows=rows if n in PRESSED else None))
    return dict(buttons=w.n_buttons, lamps=w.n_lamps, apples=[q["apples"] for q in lives], lives=[q for q in lives if q["rows"]], steps=sum(q["steps"] for q in lives if q["rows"]))


if __name__ == "__main__":
    what, steps, t0 = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 5_000, time.time()
    r = snake() if what == "snake" else buttons() if what == "buttons" else alone(steps) if what == "holes" else land_of(what, steps)
    s = json.dumps(r, separators=(",", ":"), default=lambda x: x.item())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{what}.json").write_text(s)
    print(what, r["steps"], "steps,", len(r.get("people", r.get("lives"))), "lives,", len(s) // 1024, "KB,", round(time.time() - t0), "s", flush=True)
