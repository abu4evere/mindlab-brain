"""One Bob alone in a small room with stones he can carry (design/portable_brain/stone_room_v1.md; the creator's yes, 31 December 2026, about 12:10: "yea"). Does he find out by himself what a stone is for? PRACTICE BOBS ONLY (990,000 to 990,023), a look, never counted. Bob himself and the land of the people are not changed.
The laws are those of shell.py and stone.py, nothing else: a push is one crack more, one heals in every step, three open the hard fruit; a stone is taken from right ahead and put down where he stands with the fourth move, the one he already has for fruits; who carries it burns 15 of 100 more hunger; who pushes with it pushes one crack more. The one sense that his pouch is full is there already, the same for a fruit.
The room: 5 x 5 cells, two hard-fruit trees, eight loose stones, two good and two bad plants (why so crowded: see the plan). No winter, no old age, no children, no fat, no wind. Who starves drops the stone where he falls and gets a new body in the same room, with the same brain.
  helps     the stone adds to the push
  easy      (only for stone_kinds.py) the stone adds two: open at the first push
  useless   it weighs the same and adds nothing. Alone he can never open a hard fruit there
  given     it adds nothing, but the hard fruits burst by themselves at the moments at which they burst in ANOTHER Bob's room in `helps` (the next one's): as much to eat, and not his doing
            (until 31 December, 13:50 these were his own twin's moments. The same dice and the same moments made the same life to the last digit, so that room was no comparison: void, kept in output/stone_room_void)
Who lives: bob (as he is), reach5 (the copy that learns from his relief, .5 of what really came after), newborn (bob, never learns), random (moves by dice)
THE EXAM, when he is 2 steps old and every 1,000 steps: a copy of him that learns nothing and is not curious, his first move only. He stands in his own room as he left it, but both trees bear a ripe hard fruit, no other fruit is ripe and no pieces lie about; up to 12 places (all there are, or 12 by dice), hunger .2, .4, .6:
  A empty pouch, one of his stones right ahead      B the same place without that stone                    -> how often the fourth move
  C a stone in his pouch, a ripe hard fruit right ahead      D the same place, empty pouch                 -> how often he goes straight at it
  E the places of B, a stone in his pouch                                                                  -> how often he puts it down
  python stone_room.py walkers | check who | run workers [who,...] [room,...] | state"""
import copy
import json
import sys
import time
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "trace"), str(HERE)]
import reach as T  # noqa: E402  the relief copy; first: it sets one thread and the paths
import ahead as AH  # noqa: E402
import numpy as np  # noqa: E402

REACH = sys.modules.pop("reach")                                            # two studies have a file of this name; shell.py wants the other one
sys.path.insert(0, str(HERE.parent / "reach"))
import shell as H  # noqa: E402
from portable.body import Obs, check_obs  # noqa: E402
from portable.worlds import growing  # noqa: E402
from portable.worlds.seeds import KINDS, STEPS as GO  # noqa: E402

STONE, SIZE, TREES, STONES, AGAIN, PLANTS, RIPEN, COST = 99, 5, 2, 8, 200, 4 / 25, 100, .15
BOBS, LONG, EACH, HUNGER, TRIES = range(990_000, 990_024), 12_000, 1_000, (.2, .4, .6), 12
ROOMS, WHO, OUT = ("helps", "given", "useless"), ("bob", "reach5"), HERE.parents[1] / "output" / "stone_room"
file = lambda who, room, i: OUT / who / room / f"{i}.json"
LAWS = replace(growing.More(), size=SIZE, start=PLANTS, ripen=RIPEN, stones=0, wind=0.0, winter=0.0, age=10 ** 9, old=(10 ** 9, 10 ** 9 + 1), birth=1e9, gift=0.0, waste=1.0, keep=10 ** 9)
inside = lambda p: 0 <= p[0] < SIZE and 0 <= p[1] < SIZE


class Room(H.Shells):
    trees_in = SIZE * SIZE // TREES

    def __init__(self, seed, room, given=()):
        H.RIPEN, growing.Mortal = AGAIN, Body
        self.loose, self.force, self.room = set(), {"helps": 1, "easy": 2}.get(room, 0), room
        super().__init__(seed, 1, LAWS)
        self.given, mine = {}, sorted(self.trees)
        for t, which in given:
            self.given.setdefault(t, []).append(mine[which])
        self.rule, d = "none", np.random.default_rng([seed, 23])
        bare = [(int(c) // SIZE, int(c) % SIZE) for c in d.permutation(SIZE * SIZE)]
        self.loose = set([p for p in bare if p not in self.trees and self.kind[p] < 0][:STONES])
        e = d.random(KINDS)
        self.stone_smell_, self.burst, self.me = e / np.linalg.norm(e), [], self.bodies[0]

    def step(self, moves):
        for at in self.given.get(self.t, ()):                               # the moments of another Bob
            self.trees[at][:2] = [0.0, H.CRACKS + 1]
        was = {at: q[0] for at, q in self.trees.items()}
        out = super().step(moves)
        self.burst += [(self.t - 1, *at) for at, q in self.trees.items() if was[at] <= 0 < q[0]]
        if not out:                                                         # this body has just ended: its last moment
            self.bodies, self._noses = [self.me], None
            out = [self.me._obs()]
        return out

    def new_body(self, dice):
        b = self.me
        if b.pouch == STONE:
            self.drop(b.at)
        b.start(tuple(int(x) for x in dice.choice([p for p in np.ndindex(SIZE, SIZE) if p not in self.trees])), int(dice.integers(4)))
        b.fat, self.bodies, self._noses = 0.0, [b], None
        return b._obs()

    def drop(self, at):
        free = [p for p in np.ndindex(SIZE, SIZE) if p not in self.trees and p not in self.loose]
        self.loose.add(min(free, key=lambda p: (abs(p[0] - at[0]) + abs(p[1] - at[1]), p)))


class Body(H.Body):
    heavy = False

    def cost(self):
        return super().cost() * (1 + COST * self.heavy)

    def ahead(self):
        return self.at[0] + int(H.DIR[self.heading][0]), self.at[1] + int(H.DIR[self.heading][1])

    def _still(self):
        """One step in which the fourth move does nothing to fruits."""
        land, to = self.land, self.ahead()
        pouch, buried, land.buried = self.pouch, land.buried, {}
        kind = land.kind[to] if inside(to) else None
        self.pouch = -1
        if kind is not None:
            land.kind[to] = -1
        super()._move(3)
        self.pouch, land.buried = pouch, buried
        if kind is not None:
            land.kind[to] = kind

    def _move(self, a):
        land, self.heavy = self.land, self.pouch == STONE
        if a == 3 and self.heavy:
            self._still()
            if self.at not in land.loose and self.at not in land.trees:
                self.pouch, self.did = -1, "put"
                land.loose.add(self.at)
        elif a == 3 and self.pouch < 0 and self.at not in land.buried and self.ahead() in land.loose:
            to = self.ahead()
            self._still()
            land.loose.discard(to)
            self.pouch, self.did = STONE, "lift"
        else:
            if a < 3 and self.heavy:
                d = H.DIR[(self.heading + a - 1) % 4]
                q = land.trees.get((self.at[0] + int(d[0]), self.at[1] + int(d[1])))
                if q is not None and q[0] <= 0:
                    q[1] += land.force
            super()._move(a)

    def _obs(self):
        o, land = super()._obs(), self.land
        if not land.loose:
            return o
        P, (dr, dc), (r, c), s = np.array(sorted(land.loose), float), H.DIR[self.heading], self.at, o.senses.copy()
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            s[side * KINDS:(side + 1) * KINDS] += land.stone_smell_ * (1 / np.maximum(.5, np.hypot(P[:, 0] - y, P[:, 1] - x)) ** land.laws.fall).sum()
        return Obs(s, *o[1:])


def born(who, i):
    if who == "random":
        return None
    if who == "reach5":
        return T.born(.5, i)
    return AH.born("newborn" if who == "newborn" else "own", i)


def places(land):
    """Beside his loose stones, and beside his trees: where he stands and looks. The same rule in every room."""
    d, bare = np.random.default_rng([land.seed, 63, land.t]), lambda p: inside(p) and p not in land.trees and p not in land.buried
    sides = lambda things: [((p[0] - GO[k][0], p[1] - GO[k][1]), k, p) for p in sorted(things) for k in range(4) if bare((p[0] - GO[k][0], p[1] - GO[k][1]))]
    some = lambda x: [x[i] for i in d.permutation(len(x))[:TRIES]]
    return some(sides(p for p in land.loose if land.kind[p] < 0)), some(sides(land.trees))


def asked(ag, land, told=None):
    """[scene A..E, then F and G = A and B with no hard fruit ripe anywhere][hunger][which move], counts. Afterwards all is as it was (late_food.py)."""
    p, b = getattr(ag, "adds", None), land.me
    was, dice, his = {k: copy.copy(getattr(ag, k)) for k in AH.KEEP}, ag.rng.bit_generator.state, p and {q: copy.copy(getattr(p, q, None)) for q in AH.HIS}
    me, room = {k: copy.copy(v) for k, v in b.__dict__.items() if k != "land"}, {k: copy.copy(v) for k, v in land.__dict__.items() if k not in ("bodies", "me")}
    (stones, trees), out, loose = places(land), np.zeros((7, len(HUNGER), 4), int), set(land.loose)
    ag.learning = False
    land.wait, land.pieces, land._air, land.trees = np.full_like(land.wait, 1e9), {}, None, {at: [0.0, 0, set()] for at in land.trees}
    for s in range(7):
        if s == 5:
            land.trees, land._air = {at: [1e9, 0, set()] for at in land.trees}, None
        for at, look, to in trees if s in (2, 3) else stones:
            land.loose = loose - {to} if s in (1, 4, 6) else loose
            for j, h in enumerate(HUNGER):
                b.at, b.heading, b.hunger, b.stopped, b.ended, b.belly, b.pouch = at, look, h, 0.0, False, [], STONE if s in (2, 4) else -1
                ag.h, ag.h_slow, ag.prev_action, ag.prev_needs = was["h"].copy(), was["h_slow"].copy(), 1, np.array([h])
                if p:
                    for q, x in his.items():
                        setattr(p, q, copy.copy(x))
                out[s, j, ag.act(b._obs())] += 1
                if told is not None:                                        # what each move is worth to him there, and (C, D) what he does after one push that did not open it
                    told["worth"][s, j] += told["read"]()
                    if s in (2, 3):
                        b.stopped, b.hunger, ag.prev_action = 1.0, h + LAWS.hunger_rate * (1 + COST * (s == 2)), 1
                        if p:
                            p.prev = 1
                        told["again"][s - 2, j, ag.act(b._obs())] += 1
                        told["worth again"][s - 2, j] += told["read"]()
    for k, v in was.items():
        setattr(ag, k, v)
    if p:
        p.__dict__.update(his)
    ag.rng.bit_generator.state = dice
    b.__dict__.update(me)
    land.__dict__.update(room)
    return out.tolist()


NAMES = ("steps", "hunger", "starved", "carries", "good", "bad", "pieces", "opened", "burst", "lifts", "puts", "fruit in", "fruit out", "stone ahead", "takes it", "nothing ahead", "fourth", "at it with", "pushes with", "at it without", "pushes without")


def live(who, room, i, steps=LONG, each=EACH, look=True, walker=None):
    t0, ag = time.time(), None if walker else born(who, i)
    given = ()
    if room == "given":                                                     # another Bob's moments: the first of his two trees for the first of mine
        other = BOBS[(BOBS.index(i) + 1) % len(BOBS)]
        his = sorted(Room(other, "helps").trees)
        given = [(t, his.index(tuple(at))) for t, *at in json.loads(file(who, "helps", other).read_text())["burst"]]
    land, dice, new = Room(i, room, given), np.random.default_rng([i, 9]), np.random.default_rng([i, 64])
    b, tab, exams = land.me, [], []
    if ag:
        ag.attach(b)
    o = check_obs(b._obs(), b)
    for t in range(1, steps + 1):
        if (t - 1) % each == 0:
            tab.append(dict.fromkeys(NAMES, 0.0))
        q, ahead, near = tab[-1], b.ahead(), [k for k in range(3) if (x := land.trees.get((b.at[0] + int(H.DIR[(b.heading + k - 1) % 4][0]), b.at[1] + int(H.DIR[(b.heading + k - 1) % 4][1])))) and x[0] <= 0]
        a = walker(b, dice) if walker else ag.act(o) if ag else int(dice.integers(4))
        if b.pouch < 0 and b.at not in land.buried:
            stone, fruit = ahead in land.loose, inside(ahead) and land.kind[ahead] >= 0 and land.wait[ahead] <= 0
            if stone or not fruit:
                q["stone ahead" if stone else "nothing ahead"] += 1
                q["takes it" if stone else "fourth"] += a == 3
        if near:
            w = "with" if b.pouch == STONE else "without"
            q["at it " + w] += 1
            q["pushes " + w] += a in near
        had, n, own = sum(land.ate_pieces.values()), len(land.burst), len([1 for x in land.log if x[1]])
        x = check_obs(land.step([a])[0], b)
        if ag and ag.learning:                                              # the newborn never does
            ag.learn(o, a, x)
        got = sum(land.ate_pieces.values()) - had
        for k, v in (("steps", 1), ("hunger", b.hunger), ("starved", b.ended), ("carries", b.pouch == STONE), ("good", b.ate == 1 and not got), ("bad", b.ate == 0), ("pieces", got), ("burst", len(land.burst) - n),
                     ("opened", land.force > 0 and len([1 for x in land.log if x[1]]) - own), ("lifts", b.did == "lift"), ("puts", b.did == "put"), ("fruit in", b.did == "take"), ("fruit out", b.did == "bury")):
            q[k] += float(v)
        if x.done:
            x = check_obs(land.new_body(new), b)
        o = x
        if ag and (t == 2 or t % each == 0):
            if look is True:
                exams.append([t, asked(ag, land)])
            else:
                ag._L.pb_clear_window(ag._c)
    return dict(who=who, room=room, bob=i, exams=exams, life=tab, burst=land.burst, seconds=time.time() - t0)


def job(j):
    r, p = live(*j), file(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


# our walkers: they know everything, only to see what the room is worth
def steer(b, dice, stones):
    land, far = b.land, lambda p: abs(p[0] - b.at[0]) + abs(p[1] - b.at[1])
    ripe = [p for p, q in land.trees.items() if q[0] <= 0]
    good = [tuple(p) for p in np.argwhere((land.kind == land.good) & (land.wait <= 0))]
    bad = {tuple(p) for p in np.argwhere((land.kind == 1 - land.good) & (land.wait <= 0))}
    goal = None
    if stones and b.pouch == STONE and ripe:
        goal = min(ripe, key=far)
    elif b.hunger > .3 and (list(land.pieces) or good):
        goal = min([*land.pieces, *good], key=far)
    elif stones and b.pouch < 0 and land.loose:
        if b.ahead() in land.loose:
            return 3
        goal = min(land.loose, key=far)
    best = []
    for a in range(3):
        d = H.DIR[(b.heading + a - 1) % 4]
        to = (b.at[0] + int(d[0]), b.at[1] + int(d[1]))
        if inside(to) and (to not in ripe or to == goal) and to not in bad:
            best.append((abs(goal[0] - to[0]) + abs(goal[1] - to[1]) if goal and far(goal) else dice.random(), dice.random(), a))
    return min(best)[2] if best and dice.random() > .1 else int(dice.integers(3))


def walkers(seeds=range(8), steps=3_000):
    for name, room, w in (("carries", "helps", lambda b, d: steer(b, d, True)), ("carries", "useless", lambda b, d: steer(b, d, True)), ("leaves stones", "helps", lambda b, d: steer(b, d, False)), ("dice", "helps", None)):
        R = [live("random", room, 990_300 + s, steps, 1_000, walker=w)["life"] for s in seeds]
        S = {k: np.mean([sum(q[k] for q in r) for r in R]) / steps * 1000 for k in NAMES}
        print(f"{name:14s} {room:8s}", " | ".join(f"{k} {S[k]:.1f}" for k in ("hunger", "starved", "carries", "good", "bad", "pieces", "opened", "lifts", "stone ahead")), flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "walkers":
        walkers()
    elif a[0] == "check":
        for who in a[1:]:
            x, y, z = (live(who, "helps", 31_000_002, 900, 300, q) for q in (True, True, "window"))
            print(who, "| the same life twice:", all(x[q] == y[q] for q in ("exams", "life", "burst")), "| looking changes nothing else:", all(x[q] == z[q] for q in ("life", "burst")), f"| {x['seconds']:.0f} s for 900 steps with {len(x['exams'])} exams, {z['seconds']:.0f} s without", flush=True)
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        jobs = [(w, r, i) for w in (a[2].split(",") if len(a) > 2 else WHO) for r in (a[3].split(",") if len(a) > 3 else ROOMS if w in WHO else ("helps",)) for i in BOBS if not file(w, r, i).exists()]
        n, t, total = 0, time.time(), len(jobs)
        print(total, "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=8) as ex:
            for part in ([j for j in jobs if j[1] != "given"], [j for j in jobs if j[1] == "given"]):        # the other one must have lived first
                for q in as_completed([ex.submit(job, j) for j in part]):
                    (j, sec), n = q.result(), n + 1
                    if n % 12 == 0:
                        print(f"{time.strftime('%H:%M:%S')} {n} of {total}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (total - n) / 60:.0f} min to go", flush=True)
        print("ROOM DONE", flush=True)
    else:
        print({(w, r): sum(file(w, r, i).exists() for i in BOBS) for w in (*WHO, "newborn", "random") for r in ROOMS})
