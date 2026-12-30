"""One Bob for three worlds: the counted test of design/portable_brain/life_lines_v1.md. Bob himself is not changed.
  python life_lines.py try                       practice Bobs and check lands only (known numbers of own_eyes.py must come back)
  python life_lines.py run workers [A|B]         the counted lives; refuses as long as LOCKED is False (the creator's yes, then a commit that sets it)
  python life_lines.py show [practice]           the lines, whole intervals 99 of 100"""
import json
import sys
import time

import numpy as np

import own_eyes as O
from concurrent.futures import ProcessPoolExecutor, as_completed

LOCKED = False                                                              # True only after the creator's yes
NAMES = {"own": "own", "copy": "both alone again need held", "steps": "both alone again need slow .1", "mixed": "both alone again need held mixed", "plain": "both alone again held", "newborn": "newborn", "random": "random"}
A, B = range(10_000_000, 10_000_120), range(1200, 1224)
IN_A, IN_B, OUT = tuple(NAMES), ("own", "copy", "steps", "mixed", "plain"), O.OUT.parent / "life_lines"
file = lambda arm, i: OUT / arm / f"{i}.json"


def job(arm, i):
    O.TIGHT[:] = [0, 0]
    r = O.land(NAMES[arm], i) if i < 10_000 else O.worlds(NAMES[arm], i) if arm != "newborn" else O.V.one("newborn", i, 0)
    r["tight"], p = [int(x) for x in O.TIGHT], file(arm, i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return arm, i, r["seconds"]


def run(jobs, workers):
    t, jobs = time.time(), [j for j in jobs if not file(*j).exists()]
    with ProcessPoolExecutor(workers, max_tasks_per_child=8) as ex:
        for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
            w, i, sec = q.result()
            print(f"{time.strftime('%H:%M:%S')} {w} {i}: {sec:.0f} s; {n} of {len(jobs)}, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
    print("LIFE LINES DONE", flush=True)


late = lambda r: float(np.nanmean([np.nan if x is None else x for x in r["late"]]))
WHAT = {"1. Snake, apples": (A, lambda r: O.V.apples(r["exam"]), 1), "2. Snake again, apples": (A, lambda r: O.V.apples(r["exam again"]), 1),
        "3. Button World, hunger": (A, lambda r: float(np.mean(r["buttons"])), -1), "4. the land, late score": (B, late, 1)}
AGAINST = (("copy", "own"), ("copy", "mixed"), ("copy", "steps"), ("steps", "own"), ("mixed", "own"), ("plain", "own"), ("copy", "plain"), ("copy", "random"), ("copy", "newborn"))


def show(bobs, lands):
    said = {}
    for n, (name, (_, f, sign)) in enumerate(WHAT.items()):
        who = bobs if n < 3 else lands
        R = {a: {i: f(json.loads(file(a, i).read_text())) for i in who if file(a, i).exists()} for a in (IN_A if n < 3 else IN_B)}
        i = [q for q in who if all(q in R[a] for a in R if R[a])]
        V = {a: np.array([R[a][q] for q in i]) for a in R if R[a]}
        pick = np.random.default_rng(2026 + n).integers(len(i), size=(20_000, len(i)))
        print(f"{name} ({len(i)} {'Bobs' if n < 3 else 'lands'}): " + ", ".join(f"{a} {v.mean():.2f}" for a, v in V.items()))
        for a, b in AGAINST:
            if a in V and b in V:
                d = V[a] - V[b]
                lo, hi = np.quantile(d[pick].mean(1), [.005, .995])
                said[n + 1, a, b] = int(lo > 0) - int(hi < 0)
                word = "cannot tell" if not said[n + 1, a, b] else "BETTER" if said[n + 1, a, b] == sign else "WORSE"
                said[n + 1, a, b] *= sign
                print(f"     {a:6s} - {b:8s}{d.mean():+8.2f} [{lo:+.2f}, {hi:+.2f}]  {word}")
    yes = lambda a, b: [bool(said.get((n, a, b)) == 1) for n in (1, 2, 3, 4)]
    print("lines 1 to 4, better than Bob himself:", yes("copy", "own"), "| 5. one Bob for three worlds, better than Bob himself in each:", all(yes("copy", "own")), "| 6. it is what he felt:", all(yes("copy", "mixed")))
    print("7. solved at once better than small steps in:", yes("copy", "steps"), "| small steps better than solved at once in:", [said.get((n, "copy", "steps")) == -1 for n in (1, 2, 3, 4)])
    for a in ("copy", "mixed", "plain"):
        t = np.array([json.loads(file(a, q).read_text())["tight"] for q in (*bobs, *lands) if file(a, q).exists()])
        if len(t):
            print(f"lines held tighter, {a}: {100 * t[:, 1].sum() / t[:, 0].sum():.1f} of 100 times")
    for a in IN_B:
        L = [json.loads(file(a, s).read_text()) for s in lands if file(a, s).exists()]
        if L:
            print(f"the land, {a}: alive at the end {sum(x[1] >= 2_016 for r in L for x in r['lived'])} of {sum(len(r['lived']) for r in L)}, good fruits {np.mean([x[0] for r in L for x in r['eaten']]):.1f}, bad {np.mean([x[1] for r in L for x in r['eaten']]):.1f}, children {sum(r['children'] for r in L)}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "try":
        run([(w, i) for i in range(990_000, 990_000 + int(a[2])) for w in IN_A] + [(w, s) for s in range(77, 77 + int(a[3])) for w in IN_B], int(a[1]))
    elif a[0] == "run":
        if not LOCKED:
            sys.exit("not locked: no new Bob lives before the creator's yes")
        run(([(w, i) for i in A for w in IN_A] if "B" not in a[2:] else []) + ([(w, s) for s in B for w in IN_B] if "A" not in a[2:] else []), int(a[1]))
    else:
        show(*((range(990_000, 990_024), range(77, 82)) if "practice" in a else (A, B)))
