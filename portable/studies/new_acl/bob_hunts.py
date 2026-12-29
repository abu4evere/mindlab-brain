"""Newborn Bobs in the hunting land, a copy of the growing land with animals that run away (design/portable_brain/bob_hunts_v1.md; the creator, 29 Dec 2026, about 16:08: "Yes i want new Bob there"). Neither the growing land nor the main Bob is changed.
  python bob_hunts.py check 1|2|3|4 [0..3]
  python bob_hunts.py run workers 900 948 [arms]     what is done is skipped
  python bob_hunts.py walkers workers 900 948        the same chases for hunters written by us, only for scale
  python bob_hunts.py show 900 948
The land, the animals and their law are those of prey.py, tried with walkers (31 x 31, 12 first ones, an animal walks in every 50 steps). New is only that an animal smells, by the same law as a ripe fruit, of a smell thrown by dice for each land.
Nobody is told that it can be eaten, that it runs away, or that it is one and the same animal that moved.
Arms, each in the same lands with the same newborn brains (all built like the first parent):
  law      as told                                         dice     a frightened animal runs any way, by dice: nothing to learn about how it runs
  none     no animals                                      still    law, a Bob without curiosity
  liar     law, but he feels the hunger of another body    newborn  law, a Bob who never learns
  random   law, moves by dice
THE CHASE (`trial`): at birth and at the ages 500, 1,000, 2,000, 4,000 a copy of him stands in a copy of his land as it is then, alone, hunger .6, one animal 4 to 6 steps away that runs by the law, no ripe fruit within 8 cells; 25 steps, 20 times, the same 20 at every age and in every arm.
  He does not learn there and curiosity is silent. Afterwards his own life goes on where it was (the moments he was just gathering for a lesson, 16 at most, are lost, in all arms alike)."""
import copy
import json
import sys
import time

import prey
import long
import numpy as np
from build import FIRST_PARENT, born
from concurrent.futures import ProcessPoolExecutor, as_completed
from portable.body import Obs
from portable.worlds.growing import More
from portable.worlds.seeds import KINDS, STEPS

OUT, LIVE, FIRST = prey.HERE.parents[1] / "output" / "bob_hunts", 8_000, 12
ARMS, AGES, CHASES, LASTS, CLEAR, BIN = ("law", "dice", "none", "still", "liar", "newborn", "random"), (0, 500, 1_000, 2_000, 4_000), 20, 25, 8, 500
NUMBERS = dict(nose=3, cost=1 / 600, comes=1 / 50)                          # the animals of prey_track_out.txt
file = lambda arm, s: OUT / arm / f"{s}.json"


class Wild(prey.Wild, long.QuickGround):
    by_dice = False

    def __init__(self, seed, bodies, laws):
        p = np.random.default_rng([seed, 32]).random(KINDS)
        self.beast_smell, self.chance = p / np.linalg.norm(p), np.random.default_rng([seed, 33])
        super().__init__(seed, bodies, laws)

    def flees(self, x, near, now):
        if not self.by_dice:
            return super().flees(x, near, now)
        ways = [k for k in range(4) if (x.at[0] + STEPS[k][0], x.at[1] + STEPS[k][1]) not in now]
        return int(self.chance.choice(ways)) if ways else None


class Body(prey.Hunter, long.Quick):
    def _obs(self):
        o, X = super()._obs(), self.land.beasts
        if not X:
            return o
        at, (dr, dc), (r, c), s = np.array([x.at for x in X], float), STEPS[self.heading], self.at, o.senses.copy()
        for side, sg in enumerate((-1, 1)):
            y, x = r + .5 * dr + sg * .5 * dc, c + .5 * dc - sg * .5 * dr
            s[side * KINDS:(side + 1) * KINDS] += self.land.beast_smell * (1 / np.maximum(.5, np.hypot(at[:, 0] - y, at[:, 1] - x)) ** self.land.laws.fall).sum()
        return Obs(s, *o[1:])


prey.Hunter = Body


def near(land, b, cells=4):
    return any(abs(x.at[0] - b.at[0]) + abs(x.at[1] - b.at[1]) <= cells for x in land.beasts)


def trial(land, b, mover):
    """One Bob, 20 chases: for each, 1 if he caught it, how near he came, how many steps it took. `mover(body)` gives a fresh chooser of moves."""
    out, d, n, comes = [], np.random.default_rng([land.seed, 71, b.k]), land.laws.size, prey.BEASTS["comes"]
    prey.BEASTS["comes"] = 0.0
    try:
        for i in range(CHASES):
            while True:
                at, x = tuple(int(v) for v in d.integers(n, size=2)), tuple(int(v) for v in d.integers(n, size=2))
                if 4 <= abs(at[0] - x[0]) + abs(at[1] - x[1]) <= 6:
                    break
            heading, way = int(d.integers(4)), int(d.integers(4))
            f, me = copy.copy(land), copy.copy(b)
            f.__dict__.update({k: v.copy() for k, v in land.__dict__.items() if isinstance(v, np.ndarray)})
            f.by_dice, f._dice, f._dice2, f._life, f.wild = False, *(np.random.default_rng([land.seed, 72, b.k, i, j]) for j in range(4))
            f._noses, f._near, f.buried, f.was, f.gone = None, None, {}, {}, dict(land.gone)
            R, C = np.mgrid[:n, :n]
            f.wait[(np.maximum(abs(R - at[0]), abs(C - at[1])) <= CLEAR) & (f.wait <= 0)] = 1e9
            me.land, me.at, me.heading, me.hunger, me.fat, me.pouch, me.belly, me.dies, me.stopped, me.ended, me.prey, me._dice = f, at, heading, .6, 0.0, -1, [], 10 ** 9, 0.0, False, 0, np.random.default_rng([land.seed, 73, b.k, i])
            a = prey.Beast(x, 1.0, 10 ** 9)
            a.dir = way
            f.bodies, f.beasts, least = [me], [a], 99
            move, o = mover(me), me._obs()
            for t in range(1, LASTS + 1):
                o = f.step([move(o)])
                if me.prey or me.ended or not f.beasts:                     # caught; or he starved (two bad fruits on the way, 16:17: the first program fell over that); or it ran out of the land
                    break
                o = o[0]
                least = min(least, abs(a.at[0] - me.at[0]) + abs(a.at[1] - me.at[1]))
            out.append((int(me.prey > 0), 0 if me.prey else least, t))
    finally:
        prey.BEASTS["comes"] = comes
    return out


def asked(ag, land, b):
    """The chases with his own brain, which afterwards is as it was."""
    was = {k: copy.copy(getattr(ag, k)) for k in ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")}
    dice = ag.rng.bit_generator.state

    def mover(_):
        for k in ("h", "h_slow", "prev_action", "prev_needs"):
            setattr(ag, k, copy.copy(was[k]))
        return ag.act
    ag.learning = False
    out = trial(land, b, mover)
    for k, v in was.items():
        setattr(ag, k, v)
    ag.rng.bit_generator.state = dice
    return out


def live(arm, seed, steps=LIVE, ask=True):
    prey.BEASTS.update(NUMBERS, first=0 if arm == "none" else 20)
    if arm == "none":
        prey.BEASTS["comes"] = 0.0
    t0 = time.time()
    land = Wild(seed, FIRST, More())
    land.by_dice = arm == "dice"
    brains, now, note, lives, bodies = {}, {}, {}, [], []

    def wake(b):
        note[b.k] = dict(asked={}, caught=[], steps=[0] * 20, near=[0] * 20, good=0)
        if arm == "random":
            brains[b.k] = np.random.default_rng([seed, 9, b.k])
        else:
            ag = brains[b.k] = born(FIRST_PARENT if arm != "still" else long.replace(FIRST_PARENT, curious=0.0), 5_000_000 + 10_000 * seed + b.k)
            ag.learning = arm != "newborn"
            ag.attach(b)

    def feel():
        """What everybody feels now. liar: the hunger of the next one in the row; the last one left feels half hungry for ever."""
        obs = {b.k: b._obs() for b in land.bodies}
        if arm == "liar":
            ks = list(obs)
            real = {k: obs[k].needs for k in ks}
            obs = {k: Obs(obs[k].senses, real[ks[(i + 1) % len(ks)]] if len(ks) > 1 else np.array([.5]), obs[k].done) for i, k in enumerate(ks)}
        return obs

    def question(b):
        if ask and b.t in AGES:
            g = brains[b.k]
            note[b.k]["asked"][str(b.t)] = trial(land, b, lambda me: lambda o: int(g.integers(4))) if arm == "random" else asked(g, land, b)

    def write(b, t):
        lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, prey=b.prey, **note[b.k]))
    for b in land.bodies:
        wake(b)
        question(b)
    now = feel()
    for t in range(1, steps + 1):
        who, moves = list(land.bodies), []
        for b in who:
            moves.append(int(brains[b.k].integers(4)) if arm == "random" else brains[b.k].act(now[b.k]))
            q, i = note[b.k], min(19, b.t // BIN)
            q["steps"][i] += 1
            q["near"][i] += near(land, b)
        had = {b.k: b.prey for b in who}
        land.step(moves)
        for b in land.born:
            wake(b)
        obs = feel()
        for b, a in zip(who, moves):
            if b.prey > had[b.k]:
                note[b.k]["caught"].append(b.t)
            note[b.k]["good"] += b.ate == 1
            if b.ended:
                write(b, t)
                brains.pop(b.k)
                b.parent = b.parent and long.Name(b.parent.k)
                continue
            if arm not in ("random", "newborn"):
                brains[b.k].learn(now[b.k], a, obs[b.k])
            question(b)
        for b in land.born:
            question(b)
        now = obs
        if t % 500 == 0:
            bodies.append((len(land.bodies), len(land.beasts)))
            long.gc.collect()
        if not land.bodies:
            break
    for b in land.bodies:
        write(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), bodies=bodies, end=t, alive=len(land.bodies), full=land.full, gone=land.gone, seconds=time.time() - t0, machine=long.platform.node())


def one(arm, s):
    r = live(arm, s)
    long.save(file(arm, s), r)
    return arm, s, r


def walker(job):
    """The hunters of prey.py in the very chases of the newborns of land s."""
    s, kind = job
    prey.BEASTS.update(NUMBERS, first=20)
    lib = prey.ctypes.CDLL(str(prey.LIB))
    lib.next_move.argtypes = [prey.ctypes.c_int] * 8 + [prey.ctypes.c_uint64]
    land, g, out = Wild(s, FIRST, More()), np.random.default_rng([s, 74]), []

    def mover(me):
        for k in ("belief", "seems"):
            me.__dict__.pop(k, None)
        return lambda o: prey.walk(me, g, kind, lib)
    for b in list(land.bodies):
        out += trial(land, b, mover)
    return s, kind, out


def check(part):
    t0, key = time.time(), lambda r: [(x["name"], x["parent"], x["lived"], x["children"]) for x in r["lives"]]
    if part == "1":
        a = live("none", 77, 400, ask=False)
        b = long.live("0", 77, 400, [FIRST_PARENT] * FIRST, 5_000_000 + 10_000 * 77, change=0.0, laws=More())
        return print("no animals, the growing land to the last bit:", key(a) == key(b), f"({time.time() - t0:.0f} s)")
    if part == "3":
        r1, r2 = live("law", 79, 300, ask=False), live("law", 79, 300, ask=True)
        return print("being asked at birth changes nothing in his life:", [(x["lived"], x["caught"], x["steps"]) for x in r1["lives"]] == [(x["lived"], x["caught"], x["steps"]) for x in r2["lives"]])
    if part == "4":
        for arm in ARMS[int(sys.argv[3])::4]:
            r = live(arm, 80, 700)
            print(f"{arm}, land 80, 700 steps: {r['seconds']:.0f} s; asked at", sorted({k for x in r["lives"] for k in x["asked"]}), "bodies and animals", r["bodies"], "limit", r["full"], flush=True)
        return
    prey.BEASTS.update(NUMBERS, first=20)
    W = [cls(78, FIRST, More()) for cls in (type("Plain", (prey.Wild, long.QuickGround), dict(beast_smell=np.zeros(KINDS))), Wild)]
    g = np.random.default_rng(1)
    same = True
    for _ in range(600):
        m = [int(v) for v in g.integers(4, size=len(W[0].bodies))]
        for w in W:
            w.step(m)
        same &= [x.at for x in W[0].beasts] == [x.at for x in W[1].beasts] and [b.at for b in W[0].bodies] == [b.at for b in W[1].bodies]
    print("the animals run as in prey.py, 600 steps:", same)
    land = Wild(78, 2, More())
    b = land.bodies[0]
    land.beasts, b.at, b.heading = [], (15, 15), 0
    o = b._obs().senses
    land.beasts = [prey.Beast((12, 12), 1., 9), prey.Beast((15, 19), 1., 9)]
    print("what an animal adds to his nose, left and right:", [round(float(v), 4) for v in (b._obs().senses - o)[:2 * KINDS].reshape(2, KINDS) @ land.beast_smell], "by hand:", [round(1 / np.hypot(2.5, 2.5) ** 2 + 1 / np.hypot(.5, 4.5) ** 2, 4), round(1 / np.hypot(2.5, 3.5) ** 2 + 1 / np.hypot(.5, 3.5) ** 2, 4)])


def many(x, age, need=None):
    """Caught and chases of one life at an age; need: only of those who also reached that age."""
    q = x["asked"].get(str(age))
    return (0, 0) if q is None or need is not None and str(need) not in x["asked"] else (sum(c for c, *_ in q), len(q))


def show(seeds):
    R = {a: {s: json.loads(file(a, s).read_text()) for s in seeds if file(a, s).exists()} for a in ARMS}
    S = [s for s in seeds if all(s in R[a] for a in ARMS)]
    n = len(S)
    pick = np.vstack([np.arange(n), np.random.default_rng(0).integers(n, size=(10_000, n))])

    def rate(f, arm, scale=100.):
        q = np.array([np.sum([f(x) for x in R[arm][s]["lives"]], 0) for s in S], float)[pick].sum(1)
        return scale * q[:, 0] / np.maximum(1e-9, q[:, 1])

    def say(d):
        lo, hi = np.percentile(d[1:], [.5, 99.5])
        return f"{d[0]:+.2f} [{lo:+.2f}, {hi:+.2f}]" + (" CLEAR" if lo * hi > 0 else "")
    print(f"{n} lands; the computer's limit of bodies reached in " + ", ".join(f"{a} {sum(R[a][s]['full'] > 0 for s in S)}" for a in ARMS) + "; alive at the end " + ", ".join(f"{a} {sum(R[a][s]['alive'] > 0 for s in S)}" for a in ARMS))
    print("\nTHE CHASE: caught, of 100 (and how many Bobs were asked)\n" + f"{'age':10s}" + "".join(f"{a:>16s}" for a in ARMS))
    for age in AGES:
        print(f"{age:<10d}" + "".join(f"{rate(lambda x: many(x, age), a)[0]:9.2f} ({sum(str(age) in x['asked'] for s in S for x in R[a][s]['lives']):4d})" for a in ARMS))
    for age in (500, 1_000, 2_000, 4_000):
        g = rate(lambda x: many(x, age), "law")
        print(f"law at {age}: against the same Bobs at birth {say(g - rate(lambda x: many(x, 0, age), 'law'))}" + "".join(f" | {a} {say(g - rate(lambda x: many(x, 0 if a == 'random' else age), a))}" for a in ARMS[1:] if a != "newborn"))
    print("\nIN HIS LIFE (all who lived in the land)\n" + f"{'':58s}" + "".join(f"{a:>10s}" for a in ARMS) + "   law minus never learns | minus random")
    old = 1_000 // BIN
    for name, f, k in (("animals caught in 1,000 steps, first 1,000 of his life", lambda x: (sum(t <= 1_000 for t in x["caught"]), sum(x["steps"][:old])), 1000), ("animals caught in 1,000 steps, later", lambda x: (sum(t > 1_000 for t in x["caught"]), sum(x["steps"][old:])), 1000),
                       ("of 100 steps with one within 4 cells, caught: first 1,000", lambda x: (sum(t <= 1_000 for t in x["caught"]), sum(x["near"][:old])), 100), ("the same, later", lambda x: (sum(t > 1_000 for t in x["caught"]), sum(x["near"][old:])), 100),
                       ("of 100 steps, one within 4 cells: first 1,000", lambda x: (sum(x["near"][:old]), sum(x["steps"][:old])), 100), ("the same, later", lambda x: (sum(x["near"][old:]), sum(x["steps"][old:])), 100),
                       ("good fruits in 1,000 steps", lambda x: (x["good"], x["lived"]), 1000), ("steps lived, first ones", lambda x: (x["lived"] * (x["parent"] < 0), x["parent"] < 0), 1), ("children a life", lambda x: (x["children"], 1), 1)):
        V = {a: rate(f, a, k) for a in ARMS}
        print(f"{name:58s}" + "".join(f"{V[a][0]:10.2f}" for a in ARMS) + f"   {say(V['law'] - V['newborn'])} | {say(V['law'] - V['random'])}")
    W = OUT / "walkers.json"
    if W.exists():
        w = json.loads(W.read_text())
        print("\nhunters written by us in the same chases, caught of 100: " + ", ".join(f"{k} {100 * np.mean([c for s in S for c, *_ in w[k][str(s)]]):.1f}" for k in w))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "walkers" and not prey.LIB.exists() or a[0] == "walkers" and prey.LIB.stat().st_mtime < (prey.HERE / "prey_arena.cpp").stat().st_mtime:
        prey.build()
    if a[0] == "check":
        check(a[1])
    elif a[0] == "run":
        jobs = [(w, s) for s in range(int(a[2]), int(a[3])) for w in (a[4].split(",") if len(a) > 4 else ARMS) if not file(w, s).exists()]
        t = time.time()
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(one, *j) for j in jobs]), 1):
                w, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: {r['alive']} alive at step {r['end']}, {r['seconds']:.0f} s; {i} of {len(jobs)}, about {(time.time() - t) / i * (len(jobs) - i) / 60:.0f} min to go", flush=True)
        print("BOB HUNTS DONE", flush=True)
    elif a[0] == "walkers":
        S, K = range(int(a[2]), int(a[3])), ("runner", "short", "nose_runner", "track_short")
        with ProcessPoolExecutor(int(a[1])) as ex:
            w = {k: {} for k in K}
            for s, k, out in ex.map(walker, [(s, k) for k in K for s in S]):
                w[k][s] = out
        long.save(OUT / "walkers.json", w)
        print("WALKERS DONE", flush=True)
    else:
        show(range(int(a[1]), int(a[2])))
