"""The photo, part 1 (design/portable_brain/study_photo_frozen.md): one old Bob lives again and tries every way with every amount.

  python run_photo.py run 6      the 48 old Bobs (seeds 4000-4047) with 6 workers; Bobs that are done are skipped
  python run_photo.py again 6    4 Bobs drawn by lot do it all again; everything must be the same

He lives as in step 1 (house A, then house B). On the day he comes home every trial starts from him as he is that day: a way picks old days, his know-how relives them, a
second Bob gets the result and plays the exam rooms (learning off, each room up to the first bite), and his know-how is put back. At the end he himself lives his 10 lives at
home; every move of his life and his last weights must be those of step 1, otherwise the run stops with an error. Nothing about the results is printed."""
import copy
import hashlib
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

import photo as P  # first: it sets the threads and the engine
from photo import R
from portable.worlds.two_houses import TwoHouses

OUT = P.HERE.parents[1] / "output" / "photo"
SEEDS, STEPS = range(4000, 4048), 15_000


def path(out, seed):
    return Path(out) / f"part1_{seed}.npz"


def done(p):
    try:
        with np.load(p) as f:
            return len(f["moves"]) == f["rooms"][:, 8].sum() and json.loads(str(f["info"]))["same as step 1"] is True
    except Exception:
        return False


class Home:
    """A Bob on the day he comes home, and the second Bob who plays the exam rooms for him."""

    def __init__(self, seed, steps):
        self.seed, self.houses, self.world, self.test = seed, R.homes(seed), TwoHouses(), TwoHouses()
        ag = self.ag = P.brain.Bob("today", seed)
        P.lib()
        assert ag.attach(self.world) == 0
        self.moves, self.lives, self.old, self.n = [], [], [], 0
        for part, house in ((0, self.houses[0]), (3, self.houses[1])):
            n = k = 0
            while n < steps:
                n, k = n + self.live(part, k, house), k + 1
            self.first = getattr(self, "first", n)
        self.end = self.n
        self.old.append({q: {n: a.copy() for n, a in ag.parts(0)[q].items()} for q in R.KNOWHOW})  # the last piece: as he is now
        self.day = {q: copy.deepcopy(getattr(ag, q)) for q in R.STATE}, copy.deepcopy(ag.rng.bit_generator.state)
        self.asis, self.runs = P.keep(ag), P.runs(ag.memory()[2], self.first)
        self.eye = P.Eye(seed)
        self.cells = self.eye(P.looks(ag, self.runs))
        c = self.c = P.brain.Bob("today", seed)
        assert c.attach(self.test) == 0
        c.learning = False
        self.give(c, ag.parts(0), R.SENSES + R.KNOWHOW)
        self.plan, self.rooms, self.played, self.picks = P.others(seed), [], [], {}

    @staticmethod
    def give(c, w, parts):
        for q in parts:
            for n, a in c.parts(0)[q].items():
                a[...] = w[q][n]

    def live(self, part, k, house):
        """One normal life of the Bob himself, as in step 1. Every 1,000 steps a copy of his know-how is put away (OLD SELF)."""
        ag, w = self.ag, self.world
        (w.look, w.good), w.twin, n = house, False, 0
        o = w.reset(R.room(self.seed, {0: 0, 3: 1, 8: 2}[part], k))
        while not o.done:
            a = ag.act(o)
            x = w.step(a)
            ag.learn(o, a, x)
            self.moves.append(a)
            o, n, self.n = x, n + 1, self.n + 1
            if part != 8 and self.n % P.PIECE == 0:
                self.old.append({q: {i: v.copy() for i, v in ag.parts(0)[q].items()} for q in R.KNOWHOW})
        self.lives.append((part, k, n))
        return n

    def see(self, d, t, k):
        """The first view of an exam room: house d (0 = A, 1 = B), twin or not, number k."""
        w = self.test
        (w.look, w.good), w.twin = self.houses[d], bool(t)
        o = w.reset(R.room(self.seed, 3, k))
        return np.r_[o.senses, o.needs], o

    def play(self, way, who, amount, d, t, k):
        """The second Bob plays one room up to his first bite, from the inner state and the dice of the day."""
        c, w, n, bite = self.c, self.test, 0, -1
        for q, v in self.day[0].items():
            setattr(c, q, copy.deepcopy(v))
        c.rng.bit_generator.state = copy.deepcopy(self.day[1])
        o = self.see(d, t, k)[1]
        while not o.done and bite < 0:
            a = c.act(o)
            o = w.step(a)
            self.played.append(a)
            n += 1
            if w.ate >= 0:
                bite = int(w.ate == w.good)
        self.rooms.append((way, *who, amount, d, t, k, n, bite))  # who: house, twin and number of the copy; -1 = nothing of the kind

    def trial(self, way, who, p, dice, rooms):
        """A fresh copy of him relives the runs p and plays its rooms after every amount; then his know-how is as it was."""
        self.picks[way, who] = p
        q, at = P.days(p, dice), 0
        for m in P.AMOUNTS:
            P.relive(self.ag, q[at:m])
            at = m
            self.give(self.c, self.ag.parts(0), R.KNOWHOW)
            for name, room in rooms:
                self.play(name, who, m, *room)
        P.back(self.ag, self.asis)

    def job(self, way, who):
        """who: (house, twin, number) of the copy; blind copies have no twin, and only TOLD of them has a house."""
        d, t, k = who
        dice = np.random.default_rng([self.seed, 7, way, (d + 1) * 1000 + (t + 1) * 100 + k])
        if way == P.PHOTO:
            like = self.cells @ self.eye(self.see(d, t, k)[0])[0]
            p = P.pick(way, self.runs, dice, self.first, self.end, like=like)
            rooms = [(P.PHOTO, (d, t, k)), (P.WRONG, (1 - d, t, k))] + [(P.SHUFFLED, r) for r in self.plan[d, t, k]]
        else:
            p = P.pick(way, self.runs, dice, self.first, self.end, home=d == 0)
            rooms = [(way, (e, tw, k)) for e in ((0, 1) if d < 0 else (d,)) for tw in (0, 1)]
        self.trial(way, who, p, dice, rooms)
        if way == P.PHOTO:  # OLD SELF: the know-how from the end of the piece in which most of the picked runs begin
            n = np.bincount(p // P.PIECE)
            piece = int(np.flatnonzero(n == n.max())[-1])
            self.give(self.c, self.old[min(piece, len(self.old) - 1)], R.KNOWHOW)
            self.play(P.OLDSELF, who, piece, *who)

    def jobs(self):
        number = range(R.ROOMS)
        return [(w, (-1, -1, k)) for w in (P.ANY, P.OLDEST, P.PIECES, P.HALVES) for k in number] + [(P.TOLD, (d, -1, k)) for d in (0, 1) for k in number] \
            + [(P.PHOTO, (d, t, k)) for d in (0, 1) for t in (0, 1) for k in number]

    def none(self):
        self.give(self.c, self.ag.parts(0), R.KNOWHOW)
        for d in (0, 1):
            for k in range(R.ROOMS):
                for t in (0, 1):
                    self.play(P.NONE, (-1, -1, k), 0, d, t, k)

    def as_step1(self, saved):
        """NONE bites as in step 1, room by room; then he lives at home, and his whole life and his last weights must be those of step 1."""
        with np.load(saved) as f:
            lives, moves, info = f["lives"], f["moves"], json.loads(str(f["info"]))
        mine = [(*r[5:8], r[9]) for r in self.rooms if r[0] == P.NONE]
        theirs = [(d, int(l[2]), int(l[1]), int(l[9])) for d, part in ((0, 4), (1, 5)) for l in lives[lives[:, 0] == part]]
        if mine != theirs:
            raise RuntimeError(f"Bob {self.seed}: NONE does not bite as in step 1")
        for k in range(R.HOME):
            self.live(8, k, self.houses[0])
        real = np.isin(lives[:, 0], (0, 3, 8))
        h = hashlib.sha256()
        for q in self.ag.parts(0).values():
            for x in q.values():
                h.update(np.ascontiguousarray(x).tobytes())
        if not np.array_equal(moves[np.repeat(real, lives[:, 5])], self.moves) or h.hexdigest() != info["weights"] or [tuple(l) for l in lives[real][:, [0, 1, 5]]] != self.lives:
            raise RuntimeError(f"Bob {self.seed}: he is not the Bob of step 1")


def run(seed, out=OUT, steps=STEPS, step1=R.OUT, turn=False):
    p, t0 = path(out, seed), time.time()
    if done(p):
        return
    H = Home(seed, steps)
    H.none()
    for way, who in (H.jobs()[::-1] if turn else H.jobs()):
        H.job(way, who)
    H.as_step1(R.path(step1, "today", "bob", seed))
    keys = sorted(H.picks)
    many = max(len(H.picks[k]) for k in keys)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    with open(tmp, "wb") as f:  # first whole on the disk, then the name
        np.savez_compressed(f, rooms=np.array(H.rooms, np.int32), moves=np.array(H.played, np.uint8), who=np.array([(w, *q) for w, q in keys], np.int16),
                            picks=np.array([np.r_[H.picks[k], np.full(many - len(H.picks[k]), -1)] for k in keys], np.int32),
                            info=json.dumps({"seed": seed, "steps": steps, "first": H.first, "end": H.end, "runs": len(H.runs), "runs from home": int((H.runs < H.first).sum()), "same as step 1": True, "seconds": round(time.time() - t0, 1)}))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def work(seeds, n, out=OUT, **k):
    t0, todo = time.time(), [s for s in seeds if not done(path(out, s))]
    print(time.strftime("%H:%M:%S"), len(seeds) - len(todo), "Bobs were done before,", len(todo), "to do", flush=True)
    with ProcessPoolExecutor(n, max_tasks_per_child=8) as ex:
        for i, f in enumerate(as_completed([ex.submit(run, s, out, **k) for s in todo]), 1):
            f.result()
            m = (time.time() - t0) / 60
            if i % 6 == 0 or i == len(todo):
                print(time.strftime("%H:%M:%S"), i, "of", len(todo), f"in {m:.0f} min, about {m / i * (len(todo) - i):.0f} min to go", flush=True)
    print("ALLDONE", flush=True)


def load(out, seed):
    """Rows: way; house, twin, number of the copy; amount; house, twin, number of the room; steps; first bite (1 good, 0 bad, -1 none)."""
    with np.load(path(out, seed)) as f:
        return f["rooms"], f["moves"], f["who"], f["picks"], json.loads(str(f["info"]))


def same(a, b, seed, order=True):
    x, y = load(a, seed), load(b, seed)
    if not order:  # the ways were tried in another order: compare room by room
        def sort(z):
            at = np.r_[0, np.cumsum(z[0][:, 8])]
            return sorted((*map(int, r), z[1][at[i]:at[i + 1]].tobytes()) for i, r in enumerate(z[0]))
        return sort(x) == sort(y) and np.array_equal(x[2], y[2]) and np.array_equal(x[3], y[3])
    return all(np.array_equal(i, j) for i, j in zip(x[:4], y[:4]))


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2])
    if what == "run":
        work(SEEDS, n)
    elif what == "again":
        lot, twice = sorted(int(s) for s in np.random.default_rng(3).choice(np.array(SEEDS), 4, replace=False)), OUT.with_name("photo_again")
        assert all(done(path(OUT, s)) for s in lot), "first the whole run"
        work(lot, n, twice)
        print(f"once more: Bobs {lot}, different: {[s for s in lot if not same(OUT, twice, s)] or 'none'}")
