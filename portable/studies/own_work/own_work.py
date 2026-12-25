"""Is it Bob's own work? (25 Dec 2026.) The creator: "double check all brain works so far make sure we have not give anything make sure its pure brain Bob's own work not ours make sure results are not scripted".
Reading the code can miss something, so here Bob is put on trial. Only Bobs whose numbers were used before. Not a study; a check, and what counts as "something is given" is written here before the first run.
  python own_work.py blind [workers] [part of parts, as 0/2]     1
  python own_work.py trial [workers]     2
  python own_work.py show
1 BLIND, bit for bit. Lives of looks 22 to 28b, drawn by lot, are lived again with two changes: (a) his brain gets a body of which only three numbers can be read (how many senses, needs, moves); asking it for anything else stops the run, so he cannot
  look up a food, a wall, a place or a house; (b) every door through which WE can reach into his brain (tell him the rule, stop his senses, lessons, guests, old days) is walled up; using one stops the run. The saved file must come out again, every number the same.
  GIVEN if one file differs or one run stops. (Bobs who are "told" on purpose keep that one door: they are the mark, not a result.)
2 TRIAL, 24 old Bobs (4240-4263), the newest Bob ("alone, clear", looks 25 to 28) and today's Bob, 3,000 steps at home, then the exam at home (100 = always the good food first, 0 = chance).
  newborn          the exam on the day of his birth. GIVEN if he is above 0 (whole 95% interval).
  lying hunger     the same life, but how a bite feels is thrown by dice, whatever he ate. Everything we built is there, only his own experience is worth nothing. GIVEN if he is above 0 (whole interval).
  mixed wires      his 32 senses come in an order thrown by dice, and his 3 moves are dealt anew, once for his whole life. If some code knew which wire is food or which move is ahead, he would be lost. GIVEN if he is clearly worse than with straight wires (whole interval of the difference below 0).
  random moves     the exam taken by dice: the exam itself must not hand out points. WRONG EXAM if its interval does not hold 0.
  Also: does he do as well when food X is the good one as when food Y is? (both kinds of Bobs are in the files of look 28); and does the word "this life is over" tell him more than his hunger does?
3 MORE BOBS (added 25 Dec, 11:50, after 2 was read). Two numbers of trial 2 pass the rule and still are not clean: lying hunger 8.9 [-0.4, 19.4] and newborn -7.7 [-13.4, -2.3], below chance. With 24 Bobs that can be luck or a leak. So the same once more with other old Bobs:
  lying hunger with 96 (4144-4239), newborn with all 264 old Bobs who were not in trial 2 (4000-4239, 4264-4287). The rule: only the other Bobs count. GIVEN if one of the two is above 0 with its whole interval. No third time.
  python own_work.py more [workers]
GUESSES (before the first run): 1 all the same. 2 newborn 0, lying hunger 0 (interval about +-8), mixed wires as good as straight ones (about 80), random 0."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "output" / "own_work"
SEEDS, KINDS = range(4240, 4264), ("straight", "lying hunger", "mixed wires")
DOORS = ("pb_tell", "pb_lesson", "pb_guest", "pb_since", "pb_half", "pb_still", "pb_own")
#        folder, look, how its life is called; every way but the random one
LOOKS = {"keep_rule": ("keep_rule", "keep_look", "way road"), "glance": ("glance", "glance_look", "way road"), "settle": ("settle", "settle_look", "way road"), "back": ("head", "back_look", "way"),
         "worlds": ("head", "worlds_look", "what"), "long": ("head", "long_look", "way"), "rest": ("head", "long_rest_look", "way")}


class Sizes:
    """All his brain may know of a body."""
    __slots__ = ("n_senses", "n_needs", "n_actions")

    def __init__(self, body):
        self.n_senses, self.n_needs, self.n_actions = int(body.n_senses), int(body.n_needs), int(body.n_actions)

    def __getattr__(self, name):
        raise RuntimeError(f"his brain asked the body for {name!r}")


def blind(j):
    """One life of a look once more, with a brain that cannot look up anything. Returns whether the file is the same."""
    look, args = j
    import importlib
    import tempfile
    folder, name, _ = LOOKS[look]
    sys.path.insert(0, str(HERE.parent / folder))
    Q = importlib.import_module(name)
    base = Q.Q if look == "rest" else Q                                      # long_rest_look borrows life, file and folder of long_look
    K = base.K
    seen, real, told = [], K.M.Bob.attach, any(str(a).startswith("told") for a in args)

    def attach(self, body):
        s = Sizes(body)
        seen.append(s)
        return real(self, s)
    K.M.Bob.attach = K.M.B.Bob.attach = attach
    old = base.OUT
    with tempfile.TemporaryDirectory() as t:
        base.OUT = Path(t)
        make = base.born if hasattr(base, "born") else None
        L = K.lib()

        def wall_up():
            for d in DOORS:
                if d == "pb_tell" and told or d == "pb_still" and args[0] == "told, still":
                    continue

                def door(*a, d=d):
                    if d == "pb_still" and a == (0,):                        # "do not stop his senses": said once at every birth
                        return
                    raise RuntimeError(f"we reached into his brain: {d}{a[1:]}")
                door.restype = door.argtypes = None
                setattr(L, d, door)
        wall_up()
        (base.one if look == "worlds" else base.life)(*([args] if look == "worlds" else args))
        new, = Path(t).glob("*.json")
        same = json.loads(new.read_text()) == json.loads((old / new.name).read_text())
    assert seen, "his brain never met the walled body"
    r = [look, list(args), same, len(seen)]
    (OUT / "blind").mkdir(parents=True, exist_ok=True)
    (OUT / "blind" / f"{look}_{new.name}").write_text(json.dumps(r))          # each life is written down at once
    return r


def lot():
    g, jobs = np.random.default_rng(25122026), []
    draw = lambda s, n=2: [int(x) for x in g.choice(np.array(s), n, replace=False)]
    for way in ("today", "revise", "separate", "told"):
        jobs += [("keep_rule", (way, r, s)) for r in ("moves", "turned") for s in draw(range(4000, 4048), 1)]
    for way in ("revise", "separate", "revise g", "separate g"):
        jobs += [("glance", (way, r, s)) for r in ("moves", "turned") for s in draw(range(4048, 4096), 1)]
    for way in ("glance", "fair", "fair, settle", "told, settle"):
        jobs += [("settle", (way, r, s)) for r in ("moves", "strange", "turned") for s in draw(range(4096, 4144), 1)]
    for way in ("today", "today, stayed", "alone", "alone, clear", "alone, place head"):
        jobs += [("back", (way, s)) for s in draw(range(4144, 4192))]
    for way in ("today", "alone", "alone, clear"):
        jobs += [("worlds", (q, way, s)) for q in ("snake", "buttons") for s in draw(range(1908, 1932), 1)] + [("worlds", ("turned", way, s)) for s in draw(range(4192, 4240), 1)]
    for way in ("today", "alone, clear", "alone, clear, stayed"):
        jobs += [("long", (way, s)) for s in draw(range(4240, 4288))]
    return jobs + [("rest", ("alone, clear, rest", s)) for s in draw(range(4240, 4288))]


def trial(j):
    way, kind, seed = j
    sys.path.insert(0, str(HERE.parent / "head"))
    import back_look as Q
    E, K = Q.E, Q.K
    Little = E.S.Little

    class World(Little):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            g = np.random.default_rng([seed, 2512])
            self.order, self.deal = (g.permutation(32), g.permutation(3)) if kind == "mixed wires" else (np.arange(32), np.arange(3))

        def reset(self, s):
            self.lie = np.random.default_rng([s, 7])
            return super().reset(s)

        def step(self, a):
            was = self.hunger
            o = super().step(int(self.deal[a]))
            if kind == "lying hunger" and self.ate >= 0:                      # the bite feels like good or like bad food by dice
                h = was + self.hunger_rate
                self.hunger = min(1.0, max(0.0, h - self.meal) if self.lie.random() < 0.5 else h + self.bad)
                self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
                o = self._obs()
            return o

        def _obs(self):
            o = super()._obs()
            return o._replace(senses=o.senses[self.order])
    E.S.Little = World
    L = Q.born(way, seed)
    assert type(L.world) is World and type(L.test) is World
    bal = lambda: (lambda x: 100 * float((x == 1).mean() - (x == 0).mean()))(L.test_in(K.HOME)[:, 0])
    r = {"way": way, "kind": kind, "seed": seed, "newborn": bal()}
    ends, step = [], L.world.step

    def watch(a):
        o = step(a)
        ends.append((bool(o.done and o.needs.max() >= 1 - 1e-9), bool(o.needs.max() >= 1 - 1e-9)))
        return o
    L.world.step = watch
    x = L.go((K.HOME,), 0, 3_000)
    r |= {"grown": bal(), "hunger, last 1,000": 100 * float(x[-1_000:, 0].mean()), "bites": [int(x[:, 2].sum()), int(x[:, 3].sum())], "end says more than hunger": sum(a != b for a, b in ends)}
    if way == "today" and kind == "straight":                                 # the exam taken by dice, the same rooms
        w, g, out = Little(), np.random.default_rng([seed, 99]), []
        R = Q.H.R
        for k in range(R.ROOMS):
            for t in (False, True):
                (w.look, w.good), w.twin = L.houses[K.HOME], t
                o, f = w.reset(R.room(seed, 3, k)), -1
                while not o.done and f < 0:
                    o = w.step(int(g.integers(3)))
                    f = int(w.ate == w.good) if w.ate >= 0 else -1
                out.append(f)
        r["random"] = 100 * float(np.mean(np.array(out) == 1) - np.mean(np.array(out) == 0))
    return r


def newborn(seed):
    sys.path.insert(0, str(HERE.parent / "head"))
    import back_look as Q
    L = Q.born("alone, clear", seed)
    x = L.test_in(Q.K.HOME)[:, 0]
    return {"seed": seed, "newborn": 100 * float((x == 1).mean() - (x == 0).mean()), "good": int(L.houses[0][1])}


def show():
    sys.path.insert(0, str(HERE.parent / "head"))
    import long_look as Q
    ok = lambda x: Q.H.show(Q.H.interval(np.array(x, float)))
    if (OUT / "blind").exists():
        b = [json.loads(p.read_text()) for p in sorted((OUT / "blind").glob("*.json"))]
        assert sorted([x[0], x[1]] for x in b) == sorted([k, list(a)] for k, a in lot()), "not every life of the lot is there"
        print(f"1 BLIND: {len(b)} lives lived again, different: {[x[:2] for x in b if not x[2]] or 'none'}")
        for k in LOOKS:
            print(f"   {k:10s} {sum(x[0] == k for x in b)} lives, the same: {sum(x[0] == k and x[2] for x in b)}")
    if (OUT / "trial.json").exists():
        d = json.loads((OUT / "trial.json").read_text())
        get = lambda w, k, n: np.array([x[n] for x in d if x["way"] == w and x["kind"] == k], float)
        print(f"\n2 TRIAL: exam at home, {len(get('today', 'straight', 'grown'))} old Bobs")
        for w in ("alone, clear", "today"):
            print(f"   {w:14s} newborn {ok(get(w, 'straight', 'newborn')):22s}" + "".join(f"{k} {ok(get(w, k, 'grown')):22s}" for k in KINDS) + f"mixed - straight {ok(get(w, 'mixed wires', 'grown') - get(w, 'straight', 'grown'))}")
            print(f"   {'':14s} hunger, last 1,000: " + "".join(f"{k} {ok(get(w, k, 'hunger, last 1,000')):22s}" for k in KINDS))
        print("   random moves  ", ok([x["random"] for x in d if "random" in x]))
        print("   steps where 'this life is over' told him more than his hunger:", sum(x["end says more than hunger"] for x in d))
    if (OUT / "more.json").exists():
        a, b = json.loads((OUT / "more.json").read_text())
        print(f"\n3 MORE BOBS: lying hunger {ok([x['grown'] for x in a])} ({len(a)} other Bobs), newborn {ok([x['newborn'] for x in b])} ({len(b)} other Bobs; food X good {ok([x['newborn'] for x in b if x['good'] == 0])}, food Y good {ok([x['newborn'] for x in b if x['good'] == 1])})")
    bal = lambda d, n: (lambda b: 100 * ((b == 1).mean() - (b == 0).mean()))(np.array(d["exams"][n])[:, 0])
    print("\n4 Is one food liked from birth? Look 28's 48 Bobs, exam at home before they moved, and after 20,000 steps away")
    for w in ("alone, clear", "today"):
        for n in ("home, before", "home, 20,000 away"):
            v = {g: [bal(json.loads(Q.file(w, s).read_text()), n) for s in Q.SEEDS if Q.H.R.homes(s)[0][1] == g] for g in (0, 1)}
            print(f"   {w:14s}{n:20s} food X is good {ok(v[0]):20s} food Y is good {ok(v[1]):20s} ({len(v[0])} and {len(v[1])} Bobs)")


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
    part, parts = map(int, sys.argv[3].split("/")) if len(sys.argv) > 3 else (0, 1)
    OUT.mkdir(parents=True, exist_ok=True)
    if what == "show":
        show()
    elif what == "more":
        t = time.time()
        with ProcessPoolExecutor(n, max_tasks_per_child=8) as ex:
            b = list(ex.map(newborn, [s for s in range(4000, 4288) if s not in SEEDS]))
        with ProcessPoolExecutor(n, max_tasks_per_child=1) as ex:
            a = list(ex.map(trial, [("alone, clear", "lying hunger", s) for s in range(4144, 4240)]))
        (OUT / "more.json").write_text(json.dumps([a, b]))
        print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)
    else:
        t, jobs = time.time(), lot()[part::parts] if what == "blind" else [(w, k, s) for s in SEEDS for w in ("alone, clear", "today") for k in KINDS]
        print(time.strftime("%H:%M:%S"), len(jobs), "lives", flush=True)
        with ProcessPoolExecutor(n, max_tasks_per_child=1) as ex:             # a fresh process for every life: the switches of the engine hold for a whole process
            res = []
            for r in ex.map(blind if what == "blind" else trial, jobs):
                res.append(r)
                if len(res) % 12 == 0:
                    print(time.strftime("%H:%M:%S"), len(res), "of", len(jobs), flush=True)
        if what == "trial":
            (OUT / "trial.json").write_text(json.dumps(res))
        print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)
