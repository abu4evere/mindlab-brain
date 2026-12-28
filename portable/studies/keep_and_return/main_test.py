"""The main test of the study "keep and return" and its controls (papers/forgetting_research_plan_v4_2026-12-28.md, sections 5 and 8). One file per Bob and part; nothing about the results is printed.

  python main_test.py houses 6 first last    school in house A; away in house C (same food rule) and in house B (opposite rule), each under K and under L; 14 stays at home
  python main_test.py snake 6 first last     the second setting: Snake, a house, Snake
  python main_test.py stayed 6 first last    a twin who never left: the time away is spent at home
  python main_test.py fed 6 first last       at home each one is also given the other's experience instead of his own; exams all along the stay
  python main_test.py small 6 first last     random moves, a newborn, a Bob whose hunger lies
  python main_test.py here 6 first last      our main Bob in the same lives

K relives moments from his whole life evenly, L only from his last 500 steps; in school half and half (rule M). Names of the parts: "away L in B, home K" = he was in house B under L, and lives at home under K."""
import itertools
import json
import sys
import time
from pathlib import Path

import numpy as np

from lives import OUT, Story, done, relived, shares, work, write  # noqa: E402  (first: it puts the repository on the path)
from bob import Bob, Here  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402
from portable.worlds.two_houses import TwoHouses  # noqa: E402

HOW = {"share": (1., 0.), "dial": True}
N = 15000                                      # steps of school, of the time away and of the stay at home, in the houses
SNAKE = 5000, 15000, 5000
FED_EXAMS = 10                                 # exams along a stay at home, evenly spread
FIRST_NEW, OLD_FROM = 5224, 3000


class LyingHouse(TwoHouses):
    """While `lies`: whether a bite lowers or raises his hunger is thrown by dice. All else is the true house, also what counts as a good bite."""
    lies = True

    def reset(self, seed):
        self.lie = np.random.default_rng([seed, 7])
        return super().reset(seed)

    def step(self, a):
        h, o = self.hunger + self.hunger_rate, super().step(a)
        if not self.lies or self.ate < 0:
            return o
        self.hunger = min(1.0, max(0.0, h - self.meal) if self.lie.random() < 0.5 else h + self.bad)
        self.ended = self.hunger >= 1 - 1e-9 or self.t >= self.life
        return self._obs()


class LyingSnake(SnakeWorld):
    """While `lies`: an apple lowers or raises his hunger by dice, and a crash feels like nothing (as in the earlier studies)."""
    lies = True

    def reset(self, seed):
        self.lie = np.random.default_rng([seed, 7])
        return super().reset(seed)

    def step(self, a):
        h, ate, o = self._hunger + self.hunger_rate, self.apples_eaten, super().step(a)
        if self.lies and self.death_reason in ("wall", "self"):
            self._hunger = h
            return self._obs()
        if self.lies and self.apples_eaten > ate and not self._done:
            self._hunger = max(0.0, h + (self.meal if self.lie.random() < 0.5 else -self.meal))
            if self._hunger >= 1.0 - 1e-9:
                self._hunger, self._done, self.death_reason = 1.0, True, "starved"
            return self._obs()
        return o


class Lives:
    """The lives of one Bob: school, absences, stays at home, exams at every door."""
    def __init__(self, seed, home="house A", steps=(N, N, N), bob=None):
        self.s, self.home, self.steps, self.info, self.t0 = Story(seed), home, steps, {"how": HOW, "relived": {}, "end": {}}, time.time()
        self.b = b = bob or Bob(seed, "M", **HOW)
        self.counted = bob is None                                                            # the notes of what is relived are kept for the Bobs of the study only
        self.s.attach(b, home)
        self.empty = b.state()
        self.s.exam(b, home, "newborn, exam")
        self.s.stay(b, home, "old", steps[0], "school")
        self.end = b.state()
        self.exams(b, "school, exam")

    def exams(self, bob, name):
        """At a door: the exam from his own state and from the other starts."""
        self.s.exam(bob, self.home, name)
        self.s.others(bob, self.home, name, self.empty, None if name.startswith("school") else self.end)

    def away(self, r, x, where=None):
        """A copy from the end of school spends the time away under rule `r`."""
        d, name = self.b.twin(), f"away {r} in {x}"
        if self.counted:
            d.rule = r
        self.s.stay(d, where or f"house {x}", "away", self.steps[1], name)
        self.s.exam(d, where or f"house {x}", f"{name}, exam there")
        self.s.attach(d, self.home)
        self.exams(d, f"{name}, exam")
        d.name, d.before = name, relived(d) if self.counted else None
        return d

    def stay(self, h, q, name, before, given=None, exams=0):
        """`h` lives the whole stay at home under rule `q`."""
        if self.counted:
            h.rule = q
        line, n = self.s.line(h, self.home, "home", self.steps[2], name, given), self.steps[2]
        for i in range(exams):
            for _ in itertools.islice(line, n // exams):
                pass
            self.s.exam(h, self.home, f"{name}, exam after {(i + 1) * (n // exams)}")
        for _ in line:
            pass
        if self.counted:
            r, (a, b, _) = relived(h, before), self.steps
            self.info["relived"][name] = shares(r, (a, a + b)) + [round(float(q.sum())) for q in r]
        self.info["end"][name] = h.fingerprint()

    def save(self, p):
        write(p, self.info | {"seed": self.s.seed, "parts": self.s.parts, "seconds": round(time.time() - self.t0, 1)}, **self.s.arrays())


def houses(seed, out):
    p = Path(out) / "houses" / f"{seed}.npz"
    if done(p):
        return
    v, door = Lives(seed), {}
    for x in "CB":
        for r in "KL":
            d = v.away(r, x)
            for q in "KL":
                v.stay(d.twin(), q, f"{d.name}, home {q}", d.before)
        door[x] = d                                                                           # he comes from the absence under L: he learned the other house well, whichever it was
        for what in ("passed over", "taken away"):
            h = d.twin()
            h.rule = "K"
            h.forget_between(N, 2 * N, skip=what == "passed over")                            # his moments of the time away
            v.stay(h, "K", f"{d.name}, home K, {what}", d.before)
    h = {x: d.twin() for x, d in door.items()}
    h["C"].swap_moments(h["B"], N, 2 * N)
    for x in "CB":
        v.stay(h[x], "K", f"{door[x].name}, home K, exchanged", door[x].before)
    v.save(p)


def snake(seed, out):
    p = Path(out) / "snake" / f"{seed}.npz"
    if done(p):
        return
    v = Lives(seed, "snake", SNAKE)
    for r in "KL":
        d = v.away(r, "a house", "house A")
        for q in "KL":
            v.stay(d.twin(), q, f"{d.name}, home {q}", d.before)
    v.save(p)


def stayed(seed, out):
    p = Path(out) / "stayed" / f"{seed}.npz"
    if done(p):
        return
    v = Lives(seed)
    for r in "KL":
        d = v.away(r, "A")                                                                    # house A is his home: he never left
        for q in "KL":
            v.stay(d.twin(), q, f"{d.name}, home {q}", d.before)
    v.save(p)


def fed(seed, out):
    p = Path(out) / "fed" / f"{seed}.npz"
    if done(p):
        return
    v = Lives(seed)
    for x in "CB":
        d = v.away("L", x)
        moves = {}
        for q in "KL":
            v.stay(d.twin(), q, f"{d.name}, home {q}", d.before, exams=FED_EXAMS)
            moves[q] = lived(v.s, f"{d.name}, home {q}")
        for q, other in ("KL", "LK"):
            v.stay(d.twin(), q, f"{d.name}, home {q} fed by {other}", d.before, moves[other], FED_EXAMS)
    v.save(p)


def lived(story, name):
    """The moves of the part called `name`."""
    at = 0
    for n, _, k in story.parts:
        if n == name:
            return story.moves[at:at + k]
        at += k
    raise KeyError(name)


def small(seed, out):
    p, t0 = Path(out) / "small" / f"{seed}.npz", time.time()
    if done(p):
        return
    s = Story(seed)
    for r in "KL":
        s.stay(Bob(seed, r, **HOW), "house A", "home", N, f"newborn, home {r}")
    s.stay(None, "house A", "home", N, "random, home"), s.stay(None, "snake", "home", SNAKE[2], "random, home in Snake")
    s.body = {"snake": LyingSnake(size=10, n_apples=2, life=600), "house": LyingHouse()}
    for where, n, name in (("house A", N, "lying"), ("snake", SNAKE[0], "lying in Snake")):
        b, w = Bob(seed, "M", **HOW), s.body[where.split()[0]]
        w.lies = True
        s.stay(b, where, "old", n, f"{name}, school")
        w.lies = False                                                                        # the exam is in the true world
        s.exam(b, where, f"{name}, exam")
    write(p, {"how": HOW, "seed": seed, "parts": s.parts, "seconds": round(time.time() - t0, 1)}, **s.arrays())


def here(seed, out):
    p, p2 = (Path(out) / w / f"{seed}.npz" for w in ("here", "here in snake"))
    if done(p) and done(p2):
        return
    v = Lives(seed, bob=Here(seed))
    for x in "CB":
        d = v.away("here", x)
        v.stay(d, "here", f"{d.name}, home here", None)
    v.save(p)
    v = Lives(seed, "snake", SNAKE, Here(seed))
    d = v.away("here", "a house", "house A")
    v.stay(d, "here", f"{d.name}, home here", None)
    v.save(p2)


PARTS = {f.__name__: f for f in (houses, snake, stayed, fed, small, here)}
if __name__ == "__main__":
    what, n, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    assert a >= OLD_FROM and b < FIRST_NEW, "no new Bob before the plan is locked"
    work([(PARTS[w], (s, OUT / "old")) for w in what.split(",") for s in range(a, b + 1)], n)
