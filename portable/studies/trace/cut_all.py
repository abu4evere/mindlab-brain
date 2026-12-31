"""Has the cut copy lost anything, and does he still learn late food? The lesson reaches back (back.py, b = .9), but no further than to where he did not do what he now thinks best. (design/portable_brain/cut_copy_v1.md)
PRACTICE BOBS AND PRACTICE LANDS ONLY, new ones, never counted. Bob himself is not changed. Beside him the copy as he was, everywhere. The scenes, the lines and both counts of cold water, calling, Snake, Button World and coming are those of run.py, word for word; only the name of the new copy and the Bobs are others.
  python cut_all.py check | run workers [A C B late land] | show | second"""
import inspect
import json
import sys
import time

import reach as T

born = T.born
T.born = lambda b, seed, cut=False: born(.9, seed, True) if b == "cut9" else born(b, seed, cut)
T.NAMES["cut9"] = "cut9"
import run as R  # noqa: E402
import late_food as F  # noqa: E402
import whole_life as W  # noqa: E402
import numpy as np  # noqa: E402

R.NEW, WHO = "cut9", ("copy", "cut9")
R.WATER, R.V.BOBS, R.SNAKE, R.COME = range(65_000_500, 65_000_524), range(65_000_600, 65_000_648), range(65_000_700, 65_000_796), range(65_000_800, 65_000_896)
OUT = T.K.HERE.parents[1] / "output" / "cut_all"
R.OUT = R.V.OUT = R.H.OUT = OUT
F.BOBS, F.OUT = range(66_000_100, 66_000_148), OUT / "late"
SECOND = inspect.getsource(R.second).replace('"reach9"', '"cut9"').replace("reach9/", "cut9/")
exec(SECOND, R.__dict__)                                                    # the second count of run.py, for the other name

# the land with its winters and children (whole_life.py): the cut copy beside the copy as he was; children are of their parent's kind
W.KINDS["cut9"], W.FORM[700.0], old = 700.0, "both alone again held", W.born


def of_kind(kind, seed, sham):
    ag = old(kind, seed, sham)
    if kind == 700.0:
        ag.adds.__class__, ag.adds.b, ag.adds.cut = T.Reach, .9, True
    return ag


W.born = of_kind
LANDS, KIND = range(1124, 1136), {"copy": "plain", "cut9": "cut9"}           # `plain` is the name of the copy as he was in whole_life.py
land = lambda who, s: OUT / "land" / who / f"{s}.json"
T8 = {12: 2.201, 24: 2.069, 48: 2.012, 96: 1.985}


def place(j):
    return R.place(*j) if j[0] not in ("late", "land") else F.file(j[1], j[2], "own", j[3]) if j[0] == "late" else land(j[1], j[3])


def job(j):                                                                  # here, so that every worker sets the names above first
    what, who, kind, i = j
    r, p = R.life(*j) if what not in ("late", "land") else F.live(who, kind, "own", i) if what == "late" else W.life(KIND[who], "alike", i, 67_000_000 + 10_000 * i), place(j)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return j, r["seconds"]


def jobs(parts):
    first, last = R.jobs(tuple(q for q in parts if len(q) == 1))
    first += [("late", w, a, i) for i in F.BOBS for a in ("0", "4") for w in WHO] * ("late" in parts) + [("land", w, "", s) for s in LANDS for w in WHO] * ("land" in parts)
    return [j for j in first if not place(j).exists()], last


def show():
    R.show()
    for part, S, read, tell in (("late", F.BOBS, late, late_lines), ("land", LANDS, children, land_lines)):
        N = [i for i in S if all(place(q).exists() for q in need(part, i))]
        if len(N) > 2:
            tell(N, read)


need = lambda part, i: [("late", w, a, i) for w in WHO for a in ("0", "4")] if part == "late" else [("land", w, "", i) for w in WHO]


def span(v):
    h = T8.get(len(v), 2.2) * v.std(ddof=1) / len(v) ** .5
    return v.mean(), v.mean() - h, v.mean() + h


def line(name, v, least):
    m, lo, hi = span(v)
    print(f"  {name:88s} {m:+.0f} [{lo:+.0f}, {hi:+.0f}]  {'YES' if lo > least else 'no'}")


def late(who, after, i):
    r = json.loads(F.file(who, after, "own", i).read_text())
    return 100 / 12 * np.mean([[g - b for g, b in e[1]] for e in r["exams"] if e[0] in (6_000, 8_000)])


def late_lines(N, read):
    x = {(w, a): np.array([read(w, a, i) for i in N]) for w in WHO for a in ("0", "4")}
    print(f"D. FOOD, {len(N)} practice Bobs; of 100 tries bites the good one first minus the bad one first: " + "; ".join(f"{w} {'at once' if a == '0' else '4 steps after'} {v.mean():+.0f}" for (w, a), v in x.items()))
    line("D1 at once: cut minus the copy as he was; kept if above -10", x["cut9", "0"] - x["copy", "0"], -10)
    line("D2 four steps after: cut more than the copy as he was", x["cut9", "4"] - x["copy", "4"], 0)


def children(who, s):
    v = [q for q in json.loads(land(who, s).read_text())["lives"] if q["asked"]]
    return 100 * np.mean([q["children"] for q in v]), np.mean([q["lived"] for q in v]), np.mean([q["meals"] for q in v])


def land_lines(N, read):
    x = {w: np.array([read(w, s) for s in N]) for w in WHO}
    print(f"E. A WHOLE LIFE, {len(N)} practice lands; children of 100, steps lived, meals in 2,000 steps: " + "; ".join(f"{w} " + ", ".join(f"{q:.0f}" for q in v.mean(0)) for w, v in x.items()))
    line("E  children: cut minus the copy as he was; kept if above -86", x["cut9"][:, 0] - x["copy"][:, 0], -86)


def second():
    """Cold water, calling, Snake, Button World, coming: run.py's. Food and land: from the raw files, the Bobs (lands) drawn again 20,000 times; nothing of show()."""
    import random
    R.second()
    d = random.Random(7)

    def tell(name, a, b, least):
        ids = sorted(set(a) & set(b))
        v = [a[i] - b[i] for i in ids]
        m = sorted(sum(d.choices(v, k=len(v))) / len(v) for _ in range(20_000))
        print(f"  {name}: {sum(v) / len(v):+.1f} [{m[499]:+.1f}, {m[19_499]:+.1f}] of {len(v)} {'YES' if m[499] > least else 'no'}")

    def food(who, after):
        out = {}
        for p in (OUT / "late" / who / f"own_{after}").glob("*.json"):
            e = [q[1] for q in json.loads(p.read_text())["exams"] if q[0] >= 6000]
            out[int(p.stem)] = 100 * sum(g - b for t in e for g, b in t) / (len(e) * 36)
        return out

    def born_(who):
        out = {}
        for p in (OUT / "land" / who).glob("*.json"):
            v = [q["children"] for q in json.loads(p.read_text())["lives"] if q["parent"] < 0]
            out[int(p.stem)] = 100 * sum(v) / len(v)
        return out
    tell("D1", food("cut9", 0), food("copy", 0), -10), tell("D2", food("cut9", 4), food("copy", 4), 0), tell("E", born_("cut9"), born_("copy"), -86)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        x = {w: R.V.live(w, "call", "now", 31_000_002, 900, 300, True) for w in ("copy", "reach9", "cut9")}
        ag = T.born("cut9", 31_000_002)
        print("three other lives:", len({str(v["life"]) for v in x.values()}) == 3, "| cut, b:", ag.adds.cut, ag.adds.b, "| still named reach9 in the second count:", "reach9" in SECOND, flush=True)
        y = {w: W.born(k, 31_000_002, "own").adds for w, k in (("plain", 300.0), ("cut9", 700.0))}
        print("in the land:", {w: (v.__class__.__name__, getattr(v, "b", None), getattr(v, "cut", None), v.need) for w, v in y.items()}, flush=True)
        first, last = jobs(("A", "C", "B", "late", "land"))
        c = {}
        for j in first + last:
            c[j[0], j[1]] = c.get((j[0], j[1]), 0) + 1
        print(len(first), len(last), "lives;", c, len({place(j) for j in first + last}), "files")
    elif a[0] == "run":
        from concurrent.futures import ProcessPoolExecutor, as_completed
        first, last = jobs(a[2:] or ("land", "late", "C", "A", "B"))
        n, t, total = 0, time.time(), len(first) + len(last)
        print(total, "lives to go", flush=True)
        for part in (first, last):
            for lands in (True, False):                                      # a land changes parts that others use: a new process for each one
                with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1 if lands else 8) as ex:
                    for q in as_completed([ex.submit(job, j) for j in part if (j[0] == "land") == lands]):
                        (j, sec), n = q.result(), n + 1
                        if n % 12 == 0 or lands:
                            print(f"{time.strftime('%H:%M:%S')} {n} of {total}, the last one {j} {sec:.0f} s", flush=True)
        print("CUT DONE", flush=True)
    else:
        {"show": show, "second": second}[a[0]]()
