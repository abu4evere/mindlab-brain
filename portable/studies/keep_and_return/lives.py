"""The lives of the study "keep and return" (papers/forgetting_research_plan_v3_2026-12-28.md, section 4). One file per Bob; nothing about the results is printed.

school E --+-- away E --+-- home E, home S, frozen          school S: only exams, up to the end of school
           +-- away S --+-- home E, home S, frozen

A stay is an exact number of steps, in whole lives on boards that are the same in every branch; the last life is cut where the stay ends. Saved: every move, and per step what
happened to the body (`ev`): Snake 1 apple, -1 death; a house 1 good bite, -1 bad bite. From the moves alone the worlds give all of it again, without any brain."""
import copy
import itertools
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import numpy as np  # noqa: E402

from bob import RULES, Bob  # noqa: E402  (also puts the repository on the path)
from portable.body import check_obs  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "keep_and_return"
#            old task, other task, steps of school, away, home
SETTINGS = {"snake-house-snake": ("snake", "house A", 5000, 15000, 5000), "house-snake-house": ("house A", "snake", 15000, 5000, 15000), "house-house-house": ("house A", "house B", 15000, 15000, 15000),
            "house-like-house": ("house A", "house C", 15000, 15000, 15000)}
POINTS = (.05, .1, .2, .4, .7, 1.)  # the six exams during school, as parts of school
EXAM, SETTLE = 3000, 200
BOARDS = {"old": 1, "away": 2, "home": 3, "exam": 4, "settle": 5}  # every kind of stay has its own boards
ENDS = ("cut", "survived", "starved", "wall", "self", "full")


def write(p, info, **arrays):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(f".{os.getpid()}.tmp")
    with open(tmp, "wb") as f:  # first whole on the disk, then the name
        np.savez_compressed(f, info=json.dumps(info), **arrays)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def done(p):
    try:
        with np.load(p) as f:
            return len(f["moves"]) == sum(q[2] for q in json.loads(str(f["info"]))["parts"])
    except Exception:
        return False


def homes(seed):
    """House A, house B and house C of this Bob, each (wall look, good food); the four kinds take turns (as in the study of the two houses). B has the other look and the other food rule; C has the other look and the same food rule."""
    a = seed % 2, seed // 2 % 2
    return {"house A": a, "house B": (1 - a[0], 1 - a[1]), "house C": (1 - a[0], a[1])}


class Story:
    """The worlds of one Bob and the record of everything that is lived in them."""
    def __init__(self, seed):
        self.seed, self.house = seed, homes(seed)
        self.body = {"snake": SnakeWorld(size=10, n_apples=2, life=600), "house": TwoHouses()}  # he knows a body by its object; both houses are one body
        self.parts, self.lives, self.moves, self.ev = [], [], [], []

    def attach(self, bob, where):
        bob.attach(self.body[where.split()[0]])

    def stay(self, *a, **k):
        for _ in self.line(*a, **k):
            pass

    def line(self, bob, where, kind, steps, name=None, given=None):
        """`steps` steps in `where` on the boards of `kind`, one at a time (between two steps he can be copied for an exam); bob None: random moves. Recorded only with a name.
        `given`: the moves of another one on these boards. The world follows them; he senses, feels and learns all of it as if he had done it, and his own wishes are not asked."""
        w = copy.copy(self.body[where.split()[0]])
        if where != "snake":
            w.look, w.good = self.house[where]
        if bob:
            self.attach(bob, where)
        dice = None if bob else np.random.default_rng([self.seed, 99, BOARDS[kind]])
        moves, ev, lives, o, k, n = [], [], [], None, 0, 0
        for t in range(steps):
            if o is None:
                o = check_obs(w.reset((self.seed * 10 + BOARDS[kind]) * 100_000 + k), w)
            a, fed = bob.act(o) if bob else int(dice.integers(3)), w.apples_eaten if where == "snake" else 0
            if given is not None:
                a = bob.prev_action = int(given[t])
            x = check_obs(w.step(a), w)
            if bob and bob.learning:
                bob.learn(o, a, x)
            if where == "snake":
                ev.append(-1 if x.done and w.death_reason in ENDS[2:5] else w.apples_eaten - fed)
            else:
                ev.append(0 if w.ate < 0 else 1 if w.ate == w.good else -1)
            moves.append(a)
            o, n = x, n + 1
            if x.done or t == steps - 1:
                lives.append((k, n, ENDS.index("cut" if not x.done else w.death_reason if where == "snake" else "starved" if x.needs[0] >= 1 - 1e-9 else "survived")))
                o, k, n = None, k + 1, 0
            yield
        if name:
            self.lives += [(len(self.parts), *q) for q in lives]
            self.parts.append((name, where, steps)), self.moves.extend(moves), self.ev.extend(ev)

    def exam(self, bob, where, name, start=None, settle=False):
        """A copy lives EXAM steps on the exam boards without learning and without curiosity, always with the same dice. The Bob himself is not touched."""
        c = bob.twin(memory=False)
        self.attach(c, where)
        c.learning = c.curious = False
        c.put(start or c.state(), np.random.default_rng([self.seed, 7]).bit_generator.state)
        if settle:
            self.stay(c, where, "settle", SETTLE)
            c.rng.bit_generator.state = np.random.default_rng([self.seed, 7]).bit_generator.state
        self.stay(c, where, "exam", EXAM, name)

    def others(self, bob, where, name, empty, school=None):
        """The other starts of the exam: an empty state, the state of the end of school, and the state after SETTLE steps at home without learning."""
        self.exam(bob, where, f"{name}, empty state", empty)
        if school:
            self.exam(bob, where, f"{name}, state of the end of school", school)
        self.exam(bob, where, f"{name}, settled state", settle=True)

    def arrays(self):
        return {"lives": np.array(self.lives, np.int32), "moves": np.array(self.moves, np.uint8), "ev": np.array(self.ev, np.int8)}


def relived(bob, before=None):
    """How often each moment was relived until now, less `before`: by the predictor, by the scorer, and the predictor's summed weights."""
    now = [bob.notes()[0].astype(float), bob.memory()[1].astype(float), bob.notes()[1]]
    if before:
        for a, b in zip(now, before):
            a[:len(b)] -= b
    return now


def shares(rel, cuts):
    """The part of the relived moments that comes from school, from the time away, and from home."""
    return [[round(float(x[a:b].sum() / x.sum()), 5) for a, b in zip((0, *cuts), (*cuts, len(x)))] for x in rel]


def tree(setting, seed, how, out=OUT, pair="ES", first="E"):
    """The whole tree of one Bob. `how`: the settings of the rules (`bob.Bob`); `pair`: the two rules compared; `first`: the rule of the school all of them come from (the other schools are only for exams)."""
    p, t0 = Path(out) / setting / f"{seed}.npz", time.time()
    if done(p):
        return
    old, other, school, away, home = SETTINGS[setting]
    s, info, counts = Story(seed), {"setting": setting, "how": how, "pair": pair, "first": first, "relived": {}, "end": {}}, {}
    for r in [q for q in reversed(pair) if q != first] + [first]:                             # `first` last: he is the one who goes on
        b = Bob(seed, r, **how)
        s.attach(b, old)
        if r == first:
            empty = b.state()
            s.exam(b, old, "newborn, exam")
        line, at = s.line(b, old, "old", school, f"school {r}"), 0
        for q in POINTS:
            for _ in itertools.islice(line, round(q * school) - at):
                pass
            at = round(q * school)
            if q < 1:
                s.exam(b, old, f"school {r}, exam after {at}")
        assert next(line, "over") == "over"
        s.exam(b, old, f"school {r}, exam after {at}")
    s.others(b, old, f"school {first}, exam after {at}", empty)
    end, before = b.state(), relived(b)
    for r in pair:
        d = b.twin()
        d.rule = r
        s.stay(d, other, "away", away, f"away {r}")
        rel = relived(d, before)
        info["relived"][f"away {r}"], counts[f"away_{r}"] = shares(rel, (school,)), np.round(rel[0]).astype(np.uint16)
        s.exam(d, other, f"door {r}, exam in the other task")
        s.attach(d, old)
        s.exam(d, old, f"door {r}, exam")
        s.others(d, old, f"door {r}, exam", empty, end)
        at_door = relived(d)
        for q in (*pair, "frozen"):
            h = d.twin()
            if q == "frozen":
                h.learning = False
            else:
                h.rule = q
            s.stay(h, old, "home", home, f"away {r}, home {q}")
            if q != "frozen":
                info["relived"][f"away {r}, home {q}"] = shares(relived(h, at_door), (school, school + away))
            info["end"][r + q] = h.fingerprint()
    write(p, info | {"seed": seed, "parts": s.parts, "seconds": round(time.time() - t0, 1)}, **s.arrays(), **counts)


def memories(setting, seed, how, out, saved):
    """The look "memories": school (rule M) and absence of the look "ends" again, move for move as saved there; at the door copies lose some memories and live the whole stay at home under rule K."""
    p, t0 = Path(out) / setting / f"{seed}.npz", time.time()
    if done(p):
        return
    old, other, school, away, home = SETTINGS[setting]
    s, info, b = Story(seed), {"setting": setting, "how": how, "relived": {}, "end": {}}, Bob(seed, "M", **how)
    s.stay(b, old, "old", school, "school M")
    for r, losses in (("L", ("away", "school", "both")), ("K", ("away",))):
        d = b.twin()
        d.rule = r
        s.stay(d, other, "away", away, f"away {r}")
        s.attach(d, old)
        at_door = relived(d)
        for q in losses:
            h, name = d.twin(), f"away {r}, home K without {q}"
            h.rule = "K"
            h.forget_between(school, school + away) if q == "away" else h.forget_before(school if q == "school" else school + away)
            s.stay(h, old, "home", home, name)
            info["relived"][name], info["end"][name] = shares(relived(h, at_door), (school, school + away)), h.fingerprint()
    with np.load(Path(saved) / setting / f"{seed}.npz") as f:                                 # the first three parts must be the lives of "ends"
        at, was = 0, {}
        for n, _, k in json.loads(str(f["info"]))["parts"]:
            was[n], at = f["moves"][at:at + k], at + k
    at, moves = 0, np.array(s.moves, np.uint8)
    for n, _, k in s.parts:
        assert n not in was or np.array_equal(was[n], moves[at:at + k]), (seed, n, "is not the saved life")
        at += k
    write(p, info | {"seed": seed, "parts": s.parts, "seconds": round(time.time() - t0, 1)}, **s.arrays())


def cause(seed, how, out, saved):
    """The look "cause": school (rule M) and absence (rule L) in house B and in house C again, move for move as in "ends". At home rule K, and the memories of the time away are passed over, or exchanged with the copy who was in the other of the two houses."""
    p, t0 = Path(out) / "both houses" / f"{seed}.npz", time.time()
    if done(p):
        return
    s, info, b, n = Story(seed), {"setting": "both houses", "how": how, "relived": {}, "end": {}}, Bob(seed, "M", **how), 15000
    s.stay(b, "house A", "old", n, "school M")
    door = {}
    for x in "BC":
        d = door[x] = b.twin()
        d.rule = "L"
        s.stay(d, f"house {x}", "away", n, f"away L in {x}")
        s.attach(d, "house A")
    at_door = {x: relived(d) for x, d in door.items()}
    for what in ("passed over", "exchanged"):
        h = {x: d.twin() for x, d in door.items()}
        for x in "BC":
            h[x].rule = "K"
            if what == "passed over":
                h[x].forget_between(n, 2 * n, skip=True)
        if what == "exchanged":
            h["B"].swap_moments(h["C"], n, 2 * n)
        for x in "BC":
            name = f"away L in {x}, home K, {what}"
            s.stay(h[x], "house A", "home", n, name)
            r = relived(h[x], at_door[x])
            info["relived"][name], info["end"][name] = shares(r, (n, 2 * n)) + [round(float(q.sum())) for q in r], h[x].fingerprint()
    at, moves = 0, np.array(s.moves, np.uint8)
    mine = {}
    for name, _, k in s.parts:
        mine[name], at = moves[at:at + k], at + k
    for x, g in (("B", "house-house-house"), ("C", "house-like-house")):                      # school and absence must be the lives of "ends"
        with np.load(Path(saved) / g / f"{seed}.npz") as f:
            at = 0
            for name, _, k in json.loads(str(f["info"]))["parts"]:
                q = {"school M": "school M", "away L": f"away L in {x}"}.get(name)
                assert q is None or np.array_equal(f["moves"][at:at + k], mine[q]), (seed, x, name, "is not the saved life")
                at += k
    write(p, info | {"seed": seed, "parts": s.parts, "seconds": round(time.time() - t0, 1)}, **s.arrays())


def whole(setting, seed, name, rule, how, out):
    """One rule from the first to the last step: school, away, home; two exams (for the tuning, whose score does not use them). rule "stayed": E, and all of it in the old task, then all of it in the other; "random": random moves."""
    p, t0 = Path(out) / setting / name / f"{seed}.npz", time.time()
    if done(p):
        return
    old, other, school, away, home = SETTINGS[setting]
    s, info = Story(seed), {"setting": setting, "name": name, "rule": rule, "how": how}
    if rule in RULES:
        b = Bob(seed, rule, **how)
        s.stay(b, old, "old", school, "school")
        s.exam(b, old, "end of school, exam")
        s.stay(b, other, "away", away, "away")
        s.attach(b, old)
        s.exam(b, old, "door, exam")
        s.stay(b, old, "home", home, "home")
        info["end"], info["relived"] = b.fingerprint(), shares(relived(b), (school, school + away))
    else:
        for w, n in ((old, school + away + home), (other, away)):
            s.stay(Bob(seed, "E", **how) if rule == "stayed" else None, w, "old", n, w)
    write(p, info | {"seed": seed, "parts": s.parts, "seconds": round(time.time() - t0, 1)}, **s.arrays())


def work(jobs, n):
    """jobs: (function, arguments). What is done is skipped by the functions themselves."""
    t0 = time.time()
    with ProcessPoolExecutor(n) as ex:
        for i, f in enumerate(as_completed([ex.submit(f, *a) for f, a in jobs]), 1):
            f.result()
            if i % 48 == 0 or i == len(jobs):
                m = (time.time() - t0) / 60
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {m:.1f} min, about {m / i * (len(jobs) - i):.0f} min to go", flush=True)
    print("ALLDONE", flush=True)


def tries():
    """The 9 tries of each rule (section 8 of the plan). What belongs to a rule: which part of the relived moments comes from his whole life (`share`) and, for S, alpha and beta.
    E has one number, so nine values of it. S has three: three values each, laid out so that every pair of values meets once (a Latin square). The speed of learning and all else are the same."""
    t = {f"E{i}": ("E", {"share": (round(i / 10, 1),) * 2}) for i in range(1, 10)}
    for i, a in enumerate((.4, .7, 1.)):
        for j, b in enumerate((.4, .7, 1.)):
            t[f"S{3 * i + j + 1}"] = "S", {"alpha": a, "beta": b, "share": ((.25, .5, .75)[(i + j) % 3],) * 2}
    return t


if __name__ == "__main__":
    # OLD Bobs only (seeds 3000-5223, they lived in earlier studies):
    # python lives.py try 6 first last [settings]     whole trees with the published starting values of the surprise rule
    # python lives.py dial 6 first last [settings]
    # python lives.py ends 6 first last [settings]
    # python lives.py memories 6 first last [settings]   after "ends", the same Bobs
    # python lives.py cause 6 first last                 after "ends", the same Bobs
    # python lives.py tune 6 first last               the 9 tries of each rule, one rule for a whole life of the main setting; beside them a Bob who never left, and random moves
    what, n, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    assert a >= 3000 and b <= 5223, "no new Bob before the plan is locked"
    if what == "try":
        work([(tree, (g, s, {}, OUT / "try")) for g in (sys.argv[5:] or list(SETTINGS)[:3]) for s in range(a, b + 1)], n)
    elif what == "dial":                               # how much of his whole life he relives, from nothing (only the last 500 moments) to all; predictor and scorer alike
        work([(whole, (g, s, f"D{q}", "K", {"share": (q, q), "dial": True}, OUT / "dial")) for g in (sys.argv[5:] or ("house-house-house", "snake-house-snake")) for s in range(a, b + 1) for q in (0., .1, .25, .5, .75, 1.)], n)
    elif what == "ends":                               # whole trees with the two ends of the dial: K relives his whole life evenly, L only his last 500 moments; both come from a school with half and half
        work([(tree, (g, s, {"share": (1., 0.), "dial": True}, OUT / "ends", "KL", "M")) for g in (sys.argv[5:] or ("house-like-house", "house-house-house", "snake-house-snake")) for s in range(a, b + 1)], n)
    elif what == "memories":                           # the same Bobs as in "ends": at the door they lose the memories of the time away, of school, or both
        work([(memories, (g, s, {"share": (1., 0.), "dial": True}, OUT / "memories", OUT / "ends")) for s in range(a, b + 1) for g in (sys.argv[5:] or ("house-house-house", "house-like-house"))], n)
    elif what == "cause":                              # the same Bobs: is it what the memories of the other house say, or the room they take?
        work([(cause, (s, {"share": (1., 0.), "dial": True}, OUT / "cause", OUT / "ends")) for s in range(a, b + 1)], n)
    elif what == "tune":
        more = {"stayed": ("stayed", {}), "random": ("random", {})}
        work([(whole, ("snake-house-snake", s, k, r, how, OUT / "tune")) for s in range(a, b + 1) for k, (r, how) in (tries() | more).items()], n)
