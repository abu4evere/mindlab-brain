"""Practice Bobs who LIVE by a longer memory, and by half the reach. (design/portable_brain/whole_memory_v1.md) PRACTICE BOBS ONLY, never counted. Bob himself is not changed.
Four copies of each number:
  now      the copy as he is: one step, his lines from his last 5,000 moments in this body
  long     one step, from all his moments in this body (at most 20,000)
  half     reach .5, from all his moments
  halfcut  reach .5, no further back than to where he did not do what he now thinks best, from all his moments
Scenes: food (late_food.py) that works at once or 4 steps late, 16,000 steps, asked every 4,000; the Snake life of worlds.py (40 lives of school, an exam, Button World, the exam again).
  python whole_memory.py check | run workers | choose | run workers others L | said L"""
import json
import sys
import time

import late_food as F
import many as M
import numpy as np
from knows import score

T, O, A, V = F.T, F.T.O, F.T.O.W.A, F.T.O.V
OUT, KEEP, ALL, STEPS, EACH = T.K.HERE.parents[1] / "output" / "whole_memory", 24_000, 20_000, 16_000, 4_000
ARMS = {"now": (0.0, False, 5_000), "long": (0.0, False, ALL), "half": (.5, False, ALL), "halfcut": (.5, True, ALL)}
FOOD, SNAKE = (range(66_000_148, 66_000_172), range(66_000_172, 66_000_220)), (range(65_000_896, 65_000_920), range(65_000_920, 65_001_016))
born_as_he_is, T8, lives = T.born, {24: 2.069, 48: 2.012, 96: 1.985}, []


class Now(O.Exact):
    lay = M.whole(5_000)


class Long(T.Reach):
    lay = M.whole(ALL)


def born(arm, seed):
    b, cut, room = ARMS[arm]
    ag = born_as_he_is(None, seed)
    assert type(ag.adds) is O.Exact
    ag.adds.__class__ = Now if arm == "now" else Long
    ag.adds.b, ag.adds.cut = b, cut
    lives.append(ag)
    return ag


def life(what, arm, i):
    A.ROOM, lives[:] = KEEP, []                                             # so many moments are kept from outside; how many he uses, his arm says
    was = F.born, V.born
    F.born = V.born = born
    try:
        r = V.one(arm, i, 0) if what == "snake" else F.live(arm, what, "own", i, STEPS, EACH)
    finally:
        (F.born, V.born), A.ROOM = was, M.OWN
    return dict(r, kept=int(lives[0].adds.n))


def place(what, arm, i):
    return OUT / what / arm / f"{i}.json"


def job(j):
    r, p = life(*j), place(*j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def number(what, r):
    """food: of 100 tries, the good one first minus the bad one first, mean of the exams at 12,000 and 16,000. Snake: apples a life; hunger in Button World, turned round."""
    if what == "snake":
        return V.apples(r["exam"]), -float(np.mean(r["buttons"])), V.apples(r["exam again"])
    return np.mean([score(e[1]) for e in r["exams"] if e[0] >= 12_000]), 100 * float(np.mean([t[3] for t in r["life"][2:]])), r["kept"]


def table(part, arms):
    out = {}
    for what, S in (("0", FOOD), ("4", FOOD), ("snake", SNAKE)):
        ids = [i for i in S[part] if all(place(what, w, i).exists() for w in arms)]
        out[what] = {w: np.array([number(what, json.loads(place(what, w, i).read_text())) for i in ids]) for w in arms}
    return out


def tell(x):
    for what, name in (("0", "food at once"), ("4", "food 4 steps late")):
        print(f"{name}, {len(next(iter(x[what].values())))} Bobs, good first minus bad first of 100 (mean hunger from step 2,000): " + "; ".join(f"{w} {v[:, 0].mean():+.0f} ({v[:, 1].mean():.1f})" for w, v in x[what].items()))
    print(f"Snake, {len(next(iter(x['snake'].values())))} Bobs, apples a life (hunger in Button World; Snake again): " + "; ".join(f"{w} {v[:, 0].mean():.1f} ({-v[:, 1].mean():.1f}; {v[:, 2].mean():.1f})" for w, v in x["snake"].items()))


def choose():
    x = table(0, ARMS)
    tell(x)
    mean = lambda what, w: x[what][w][:, 0].mean()
    may = [w for w in ARMS if w != "now" and mean("0", w) >= mean("0", "now") - 5 and mean("snake", w) >= mean("snake", "now") - 1]
    print("may be chosen:", may, "| chosen:", max(may, key=lambda w: mean("4", w)) if may else None)


def said(L):
    arms = ["now", L] + ["long"] * (L != "long")
    x = table(1, arms)
    tell(x)

    def line(name, d, least):
        h = T8.get(len(d), 2.07) * d.std(ddof=1) / len(d) ** .5
        print(f"  {name}: {d.mean():+.1f} [{d.mean() - h:+.1f}, {d.mean() + h:+.1f}]" + ("" if least is None else f"  above {least}: {'YES' if d.mean() - h > least else 'no'}"))
    print("THE LINES,", L, "minus now")
    line("W1 food at once", x["0"][L][:, 0] - x["0"]["now"][:, 0], -10)
    line("W2 food 4 steps late", x["4"][L][:, 0] - x["4"]["now"][:, 0], 0)
    line("W3 Snake, apples", x["snake"][L][:, 0] - x["snake"]["now"][:, 0], -1.9)
    line("W4 Button World, less hunger", x["snake"][L][:, 1] - x["snake"]["now"][:, 1], -3.1)
    if L != "long":
        print("told:", L, "minus long: is it the reach, or only the memory?")
        line("food at once", x["0"][L][:, 0] - x["0"]["long"][:, 0], None)
        line("food 4 steps late", x["4"][L][:, 0] - x["4"]["long"][:, 0], None)
        line("Snake", x["snake"][L][:, 0] - x["snake"]["long"][:, 0], None)
    print("told: hunger while living, now minus", L)
    line("food at once", x["0"]["now"][:, 1] - x["0"][L][:, 1], None)
    line("food 4 steps late", x["4"]["now"][:, 1] - x["4"][L][:, 1], None)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        x, t = F.live("copy", "4", "own", 31_000_002, 6_000, 2_000), time.time()
        A.ROOM, F.born = KEEP, born
        for w in ARMS:
            y = F.live(w, "4", "own", 31_000_002, 6_000, 2_000)
            print(w, "food: the very life of the copy:", x["life"] == y["life"], [q[1] for q in x["exams"]] == [q[1] for q in y["exams"]], f"{y['seconds']:.0f} s, kept {lives[-1].adds.n}")
        A.ROOM, F.born, was = M.OWN, F.born, V.born
        V.born = lambda arm, seed: born_as_he_is(None, seed)
        x, V.born = V.one("copy", 31_000_003, 0), was
        for w in ARMS:
            y = life("snake", w, 31_000_003)
            print(w, "Snake: the very life of the copy:", all(x[q] == y[q] for q in ("school", "exam", "buttons", "exam again")), f"{y['seconds']:.0f} s; exam {V.apples(y['exam']):.1f}, buttons {np.mean(y['buttons']):.1f}, kept {y['kept']}")
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        part, arms = (1, ["now", a[3]] + ["long"] * (a[3] != "long")) if len(a) > 3 else (0, list(ARMS))
        jobs = [(what, w, i) for what, S in (("snake", SNAKE), ("4", FOOD), ("0", FOOD)) for i in S[part] for w in arms if not place(what, w, i).exists()]
        t = time.time()
        print(len(jobs), "lives to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=6) as ex:
            for n, q in enumerate(as_completed([ex.submit(job, j) for j in jobs]), 1):
                j, sec = q.result()
                if n % 12 == 0:
                    print(f"{time.strftime('%H:%M:%S')} {n} of {len(jobs)}, the last one {j} {sec:.0f} s, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
        print("MEMORY DONE", flush=True)
    elif a[0] == "choose":
        choose()
    else:
        said(a[1])
