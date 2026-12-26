"""Is "two houses" built right? The checks of the frozen plan, before any of the 48 Bobs is born: throwaway Bobs 1180-1183 only, and not one word about how well they do.
python check_build.py [15000]   the number: steps per house (default 5,000, about a minute and a half)"""
import contextlib
import io
import json
import shutil
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import run_houses as R  # first: it sets the threads
import analyse_houses as A
from brain import Bob
from portable.agent import Agent
from portable.config import before_here as Config
from portable.worlds.two_houses import TwoHouses

sys.path.insert(0, str(R.OUT.parents[2] / "design" / "portable_brain"))
from tiny_cradle_sums import House, player  # noqa: E402

BOBS, STEPS = (1180, 1181, 1182, 1183), int(sys.argv[1]) if len(sys.argv) > 1 else 5_000
ok = []


def say(n, what, good):
    ok.append(bool(good))
    print(f"{n}. {what}: {'yes' if good else 'NO  <-----'}", flush=True)


def world_checks():
    same = cross = turned = True
    n = 0
    for kind in ("random", "any", "wrong", "knows"):
        for look in (0, 1):
            for k in range(40):
                p, w, x, t = House(look), TwoHouses(look, look), TwoHouses(1 - look, look), TwoHouses(look, 1 - look)
                t.twin = True
                g, end = np.random.default_rng([k, 9]), False
                v, o, q, u = p.reset(k), w.reset(k), x.reset(k), t.reset(k)
                while True:
                    s = o.senses.reshape(8, 4)
                    same &= np.array_equal(np.r_[o.senses, o.needs], np.r_[v[:32], min(1, v[32])]) and o.done == end
                    cross &= np.array_equal(q.senses.reshape(8, 4), s[:, [1, 0, 2, 3]]) and q.needs[0] == o.needs[0] and q.done == o.done
                    turned &= np.array_equal(u.senses.reshape(8, 4), s[:, [0, 1, 3, 2]]) and u.needs[0] == o.needs[0] and u.done == o.done
                    n += 1
                    if end or o.done:
                        break
                    a = player(kind, p, g)
                    (v, end), o, q, u = p.step(a), w.step(a), x.step(a), t.step(a)
                same &= end == o.done
    say(1, f"the world is the world of the paper sums, step by step (4 rule players, 80 rooms each, {n} steps)", same)
    say(2, "the same seed is the same room in every house; the twin room has only the foods exchanged", cross and turned)


def by_hand(version, seed, out):
    """Written apart from the runner: Bob himself takes the exams with learning off (after that he is thrown away)."""
    with np.load(R.path(out, version, "bob", seed)) as f:
        lives, moves = f["lives"], f["moves"]
    ends = np.r_[0, np.cumsum(lives[:, 5])]
    want = {p: np.concatenate([moves[ends[i]:ends[i + 1]] for i in np.flatnonzero(lives[:, 0] == p)]) for p in range(9)}

    def grow(upto):
        ag, w = Bob(version, seed), TwoHouses()
        ag.attach(w)
        kept = None
        for p in (0, 3)[:upto]:
            for _, k, _, look, good, *_ in lives[lives[:, 0] == p]:
                w.look, w.good = look, good
                o = w.reset(R.room(seed, p // 3, int(k)))
                while not o.done:
                    a = ag.act(o)
                    o2 = w.step(a)
                    ag.learn(o, a, o2)
                    o = o2
            if p == 0:
                kept = {q: {n: x.copy() for n, x in d.items()} for q, d in ag.parts(0).items()}
        return ag, kept

    good, had = True, 0
    for upto, part, old in ((1, 1, ()), (1, 2, ()), (2, 4, ()), (2, 5, ()), (2, 6, ("senses", "in-and-out part")), (2, 7, ("predictor", "need head", "scorer"))):
        if upto != had:
            (ag, kept), had = grow(upto), upto
            now = {q: {n: x.copy() for n, x in d.items()} for q, d in ag.parts(0).items()}
            start = {n: getattr(ag, n) for n in ("h", "h_slow", "prev_action", "prev_needs", "z", "region")}, ag.rng.bit_generator.state
        for q, d in ag.parts(0).items():
            for n, x in d.items():
                x[...] = (kept if q in old else now)[q][n]
        ag.learning, w, got = False, ag._body_refs[0], []
        day, dice = start
        for _, k, twin, look, food, *_ in lives[lives[:, 0] == part]:
            for n, x in day.items():
                setattr(ag, n, x)
            ag.rng.bit_generator.state = dice
            w.look, w.good, w.twin = look, food, bool(twin)
            o = w.reset(R.room(seed, 3, int(k)))
            while not o.done:
                got.append(ag.act(o))
                o = w.step(got[-1])
        good &= np.array_equal(got, want[part])
    return good


def slow_brain(seed, n):
    """Today's Bob in slow Python and in the C++ engine: the same moves?"""
    out = []
    for ag in (Agent(Config(), np.random.default_rng(seed)), Bob("today", seed)):
        w, m, k = TwoHouses(*R.homes(seed)[0]), [], 0
        ag.attach(w)
        while len(m) < n:
            o, k = w.reset(R.room(seed, 0, k)), k + 1
            while not o.done:
                m.append(ag.act(o))
                o2 = w.step(m[-1])
                ag.learn(o, m[-1], o2)
                o = o2
        out.append(m)
    return out[0] == out[1]


def made_up():
    g = np.random.default_rng(1)

    def bobs(p, miss, spread=0.0, n=48):
        q = np.clip(p + spread * g.standard_normal((n, 1)), 0, 1)
        f = (g.random((n, 40)) < q).astype(int)
        f[g.random((n, 40)) < miss] = -1
        return f

    high = np.tile(np.r_[np.ones(36, int), np.zeros(4, int)], (48, 1))
    less = high.copy()
    less[:, 34:36] = 0  # exactly 5 points less for everybody
    gpt1, gpt2 = np.tile(np.r_[np.ones(32, int), np.zeros(8, int)], (48, 1)), np.tile(np.r_[np.ones(24, int), np.zeros(6, int), -np.ones(10, int)], (48, 1))
    ten = high.copy()
    ten[:, 32:36] = 0  # exactly 10 points less
    cases = [("forgets", bobs(.92, .02), bobs(.70, .02), "HE FORGETS"), ("exactly 10 points", high, ten, "HE FORGETS"), ("fades", high, less, "IT FADES A LITTLE"), ("remembers", bobs(.92, .02), bobs(.92, .02), "HE REMEMBERS"),
             ("the council's example: chooses as well, eats in fewer rooms", gpt1, gpt2, "HE EATS LESS, UNCLEAR"), ("does not find food", bobs(.9, .02), bobs(.9, .5), "not read: he does not find food"),
             ("some better, some worse", bobs(.80, .02), np.r_[bobs(1, .02, n=29), bobs(.40, .02, n=19)], "UNCLEAR")]
    good = True
    for name, a, b, want in cases:
        got = A.answer(a, b)[0]
        good &= got == want
        if got != want:
            print("   ", name, "->", got, "instead of", want)
    food = lambda m: m + g.random((48, 40))  # noqa: E731
    yes, no = (bobs(.9, .02), food(5)), (bobs(.6, .02), food(5))
    r = (bobs(.5, .02), food(1))
    good &= A.learned(yes, yes, r, r)[0] and not A.learned(yes, no, r, r)[0] and not A.learned(no, yes, r, r)[0] and not A.learned((yes[0], food(1) * 0), yes, r, r)[0] and not A.learned((bobs(.9, .4), food(5)), yes, r, r)[0]
    fall = (bobs(.9, 0), bobs(.65, 0))
    stay = (bobs(.9, 0), bobs(.9, 0))
    good &= A.trip(fall, stay)[2] < 0 and not A.trip(fall, (bobs(.9, 0), bobs(.65, 0)))[2] < 0
    good &= A.share(np.full((1, 40), -1))[0] == 50 and A.share(gpt1)[0] == A.share(gpt2)[0] == 80
    k = np.array([1] * 7 + [0] + [1] * 8 + [0, 1], bool)
    good &= A.runs8(k).sum() == 8 and A.runs8(k)[8:16].all()
    say(8, "the analysis gives the right answer on made-up Bobs (forgets, fades, remembers, eats less, finds no food, unclear, never learned, not the trip)", good)


def main():
    t0, out = time.time(), tempfile.mkdtemp()
    world_checks()
    made_up()
    jobs = [(v, a, s) for s in BOBS for v, a in R.ARMS]
    with contextlib.redirect_stdout(io.StringIO()):
        t = time.time()
        R.work(jobs, 6, STEPS, out)
        t = time.time() - t
    sec = {}
    for v, a, s in jobs:
        with np.load(R.path(out, v, a, s)) as f:
            sec.setdefault((v, a), []).append(json.loads(str(f["info"]))["seconds"])
    print("   seconds per run with 6 workers:", {f"{v} {a}": round(float(np.mean(x)), 1) for (v, a), x in sec.items()}, f"| {len(jobs)} runs in {t:.0f} s, so 48 Bobs of this length take about {t * 12 / 60:.0f} minutes")
    other, again, small = (tempfile.mkdtemp() for _ in range(3))
    with ProcessPoolExecutor(6) as ex:
        slow = ex.submit(slow_brain, 1180, 1500)
        hand = [ex.submit(by_hand, v, s, out) for v, s in (("today", 1180), ("new", 1181))]
        for f in (ex.submit(R.run, "new", "bob", 1182, STEPS, other, 0), ex.submit(R.run, "small", "bob", 1183, STEPS, small), ex.submit(R.run, "today", "bob", 1181, STEPS, again)):
            f.result()
        say(3, "the copy takes every exam exactly as Bob himself would, also with old parts put back (written apart)", all(f.result() for f in hand))
        say(9, "today's Bob makes the same moves in slow Python and in the C++ engine here (1,500 steps)", slow.result())
    with np.load(R.path(out, "new", "bob", 1182)) as x, np.load(R.path(other, "new", "bob", 1182)) as y:
        i = np.repeat(np.isin(x["lives"][:, 0], (0, 3, 8)), x["lives"][:, 5])
        say("3b", "with or without exams, the Bob who lives on is the same (every move, last weights)", np.array_equal(x["moves"][i], y["moves"]) and json.loads(str(x["info"]))["weights"] == json.loads(str(y["info"]))["weights"])
    with np.load(R.path(out, "new", "bob", 1183)) as x, np.load(R.path(small, "small", "bob", 1183)) as y, np.load(R.path(out, "today", "bob", 1183)) as z:
        say(4, "NEW and SMALL are the same Bob here (and TODAY is another one)", np.array_equal(x["moves"], y["moves"]) and json.loads(str(x["info"]))["weights"] == json.loads(str(y["info"]))["weights"] and not np.array_equal(x["moves"], z["moves"]))
    say(5, "the same run twice is the same (every move, last weights)", R.same(R.path(out, "today", "bob", 1181), R.path(again, "today", "bob", 1181)))
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        fine = A.sound(BOBS, out)
    say(6, "BOB and STAYED are one Bob until the move; every life played again from its moves alone is the same", fine)
    with contextlib.redirect_stdout(buf):
        A.main(1, BOBS, out)
    say(7, "the analysis runs through on throwaway files (its words are thrown away)", "RULE 1" in buf.getvalue())
    for d in (out, other, again, small):
        shutil.rmtree(d)
    print("ALL FINE" if all(ok) else "SOMETHING IS WRONG", f"({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
