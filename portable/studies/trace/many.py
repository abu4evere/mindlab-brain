"""Is the trade between the short and the reaching lesson a law, or only too few moments? (design/portable_brain/more_moments_v1.md)
The old copy (practice Bobs, those of late_food.py), nothing changed in him: he draws his own lines from his last 5,000 moments, as always. He only lives longer, and from outside all his moments are kept.
At 8,000, 16,000 and 24,000 steps four lessons are drawn from his last 2,500, 5,000, 10,000, 20,000 moments, all seen with his present eyes, and each is asked in the exam of late_food.py. Nothing stays with him.
"quarter": only every fourth stretch of 500 of the last 20,000: as few as 5,000, but as old as the 20,000 (is it the number, or the age?).
  python many.py check | run workers | show"""
import json
import sys
import time

import late_food as F
import numpy as np
from knows import lines, score

O, A = F.T.O, F.T.O.W.A
OUT, STEPS, EACH, OWN = F.T.K.HERE.parents[1] / "output" / "many", 24_000, 8_000, 5_000
LESSONS = {"0": (0.0, False, 1e-3), ".5": (.5, False, 1e-3), "cut": (.9, True, 1e-3), ".9": (.9, False, 1e-3)}
MANY = (2_500, 5_000, 10_000, 20_000)
KEEP = 24_000
HIS_LAY = O.Exact.lay


def whole(m):
    """His way of laying the lines, over his last m moments."""
    def lay(self):
        was, A.ROOM = A.ROOM, m
        try:
            HIS_LAY(self)
        finally:
            A.ROOM = was
    return lay


REACH = F.T.Reach.solve


def quarter(self, X, a, g, nxt, live, at):
    q = ((at - at[0]) // 500) % 4 == 3
    return REACH(self, X[q], a[q], g[q], nxt[q], live[q], at[q])


class His(O.Exact):
    """The same Bob; only that more of his moments are kept than he uses."""
    lay = whole(OWN)


def drawn(ag, land, _):
    p, out = ag.adds, {}
    mine = {q: p.__dict__.get(q) for q in F.LINES}
    for m, less in [(m, False) for m in MANY] + [(MANY[-1], True)]:
        if m > p.n:
            continue
        for name, v in LESSONS.items():
            O.Exact.lay, F.T.Reach.solve = whole(m), quarter if less else REACH
            try:
                new = lines(p, *v)
            finally:
                O.Exact.lay, F.T.Reach.solve = HIS_LAY, REACH
            p.__dict__.update(new)
            out[f"{name} from {'a quarter of ' if less else ''}{m}"] = F.asked(ag, land)
            p.__dict__.update(mine)
    return out


def live(after, i, steps=STEPS, each=EACH):
    born, other = F.born, F.other_lesson

    def him(who, seed):
        ag = born(who, seed)
        assert type(ag.adds) is O.Exact
        ag.adds.__class__ = His
        return ag
    A.ROOM, F.born, F.other_lesson = KEEP, him, drawn
    try:
        return F.live("copy", after, "own", i, steps, each)
    finally:
        A.ROOM, F.born, F.other_lesson = OWN, born, other


def place(after, i):
    return OUT / after / f"{i}.json"


def job(j):
    r, p = live(*j), place(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def read(after, ids):
    """{lesson: a number for each Bob}, at each time"""
    R = [json.loads(place(after, i).read_text()) for i in ids if place(after, i).exists()]
    return {e[0]: {n: np.array([score(next(x for x in r["exams"] if x[0] == e[0])[2][n]) for r in R]) for n in e[2]} for e in R[0]["exams"] if len(e) > 2} if R else {}


def say(v):
    h = 2.02 * v.std(ddof=1) / len(v) ** .5
    return f"{v.mean():+.0f} [{v.mean() - h:+.0f}, {v.mean() + h:+.0f}]"


FIRST, OTHERS, BIG = F.BOBS, range(66_000_100, 66_000_148), MANY[-1]


def show():
    for ids in (FIRST, OTHERS):
        for after in ("0", "4"):
            for t, D in read(after, ids).items():
                print(f"food works {after} steps after the bite, {len(D['0 from 5000'])} Bobs, after {t:,} steps: the good one first minus the bad one first, of 100")
                for name in LESSONS:
                    print(f"    {name:4s}" + "".join(f"  from {n[len(name) + 6:]}: {v.mean():+4.0f}" for n, v in D.items() if n.startswith(name + " ")))
    A, B = read("0", FIRST).get(STEPS), read("4", FIRST).get(STEPS)
    if not A:
        return
    L = max((".5", "cut", ".9"), key=lambda n: A[f"{n} from {BIG}"].mean() + B[f"{n} from {BIG}"].mean())
    print("chosen on the first 24:", L)
    for word, ids in (("the first 24 (chosen on them)", FIRST), ("THE 48 OTHERS", OTHERS)):
        A, B = read("0", ids).get(STEPS), read("4", ids).get(STEPS)
        if A and B:
            d = {w: D[f"{L} from {BIG}"] - D[f"0 from {BIG}"] for w, D in (("at once", A), ("4 late", B))}
            print(word, "| from 20,000 moments,", L, "minus the old lesson:", {w: say(v) for w, v in d.items()}, "| minus the old lesson from 5,000:", {w: say(D[f"{L} from {BIG}"] - D["0 from 5000"]) for w, D in (("at once", A), ("4 late", B))})
            print("   more moments, 20,000 minus 5,000:", {n: (say(A[f"{n} from {BIG}"] - A[f"{n} from 5000"]), say(B[f"{n} from {BIG}"] - B[f"{n} from 5000"])) for n in LESSONS})
            print("   the number and not the age, 20,000 minus a quarter of them:", {n: (say(A[f"{n} from {BIG}"] - A[f"{n} from a quarter of {BIG}"]), say(B[f"{n} from {BIG}"] - B[f"{n} from a quarter of {BIG}"])) for n in LESSONS})


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        x = F.live("copy", "4", "own", 31_000_002, 12_000, 4_000, "window")
        y = live("4", 31_000_002, 12_000, 4_000)
        print("the same life as without all this:", x["life"] == y["life"] and x["came"] == y["came"], f"{x['seconds']:.0f} s and {y['seconds']:.0f} s")
        for e in y["exams"]:
            if len(e) > 2:
                print(e[0], "his own lesson from his own 5,000 gives his own answers:", e[2].get("0 from 5000") == e[1], {n: round(score(q)) for n, q in e[2].items()})
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        ids = [*FIRST, *OTHERS]
        jobs, t = [(w, i) for i in ids for w in ("0", "4") if not place(w, i).exists()], time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=4) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 6 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("MANY DONE", flush=True)
    else:
        show()
