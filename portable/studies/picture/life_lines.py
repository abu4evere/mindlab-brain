"""One Bob for three worlds, and what his hunger cannot teach him: the counted test of design/portable_brain/life_lines_v2.md. Bob himself is not changed.
  python life_lines.py try workers bobs lands     practice Bobs and check lands only (the known practice lives must come back)
  python life_lines.py run workers [A B C]        the counted lives; refuses as long as LOCKED is False (the creator's yes, then a commit that sets it)
  python life_lines.py show [practice]            the lines, whole intervals 99.5 of 100"""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")               # before numpy: one thread for each life
import numpy as np  # noqa: E402

import own_eyes as O
import whole_life as L
from concurrent.futures import ProcessPoolExecutor, as_completed

LOCKED = False                                                              # True only after the creator's yes
NAMES = {"own": "own", "copy": "both alone again held", "hunger": "both alone again need held", "false": "both alone again need held wrong", "slow": "both alone again slow .1", "mixed": "both alone again held mixed",
         "newborn": "newborn", "random": "random"}
WHOLE = {"own": "own", "copy": "plain", "hunger": "copy", "false": "wrong", "slow": "slow", "mixed": "mixed", "late": "late"}          # the same forms, by their names in whole_life.py
PARTS = {"A": ("own", "copy", "hunger", "slow", "mixed", "newborn", "random"), "B": ("own", "copy", "hunger"), "C": ("own", "copy", "hunger", "false", "slow", "mixed", "late")}
NEW, PRACTICE = dict(A=range(30_000_000, 30_000_120), B=range(1200, 1224), C=range(1200, 1224)), dict(A=range(990_000, 990_024), B=range(77, 82), C=range(77, 82))
OUT = O.OUT.parent / "life_lines2"
file = lambda part, arm, i: OUT / part / arm / f"{i}.json"
get = lambda part, arm, i: json.loads(file(part, arm, i).read_text())


def job(part, arm, i):
    O.TIGHT[:] = [0, 0]
    if part == "A":
        r = O.worlds(NAMES[arm], i) if arm != "newborn" else O.V.one("newborn", i, 0)
    elif part == "B":
        r = O.land(NAMES[arm], i)
    else:
        r = L.life(WHOLE[arm], "alike", i, 40_000_000 + 10_000 * i if i >= 1200 else 9_200_000 + 10_000 * i)
    r["tight"], p = [int(x) for x in O.TIGHT], file(part, arm, i)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.with_suffix(".part").write_text(json.dumps(r))
    p.with_suffix(".part").replace(p)
    return part, arm, i, r["seconds"]


def run(jobs, workers):
    t, jobs = time.time(), [j for j in jobs if not file(*j).exists()]
    with ProcessPoolExecutor(workers, max_tasks_per_child=1) as ex:         # a new process for each life: the lands of B and C change the same parts
        for n, q in enumerate(as_completed([ex.submit(job, *j) for j in jobs]), 1):
            part, w, i, sec = q.result()
            print(f"{time.strftime('%H:%M:%S')} {part} {w} {i}: {sec:.0f} s; {n} of {len(jobs)}, about {(time.time() - t) / n * (len(jobs) - n) / 60:.0f} min to go", flush=True)
    print("LIFE LINES DONE", flush=True)


first = lambda r: [x for x in r["lives"] if x["asked"]]
hunger = lambda r: np.sum([x["by_hunger"] for x in first(r)], 0)            # steps full, a little hungry, hungry; good bites in each; fat put on


def leaves(r):
    """Of 100 times that a ripe good fruit lay one step away while he was full: how often his lines take it had he felt .6, minus had he felt 0."""
    q = r["same"].get("0")
    return 100 * (q[4] - q[2]) / q[0] if q and q[0] else 0.0


WHAT = {"1. Snake, apples": ("A", lambda r: O.V.apples(r["exam"]), 1), "2. Snake again, apples": ("A", lambda r: O.V.apples(r["exam again"]), 1), "3. Button World, hunger": ("A", lambda r: float(np.mean(r["buttons"])), -1),
        "4. a whole life, children of 100": ("C", lambda r: 100 * float(np.mean([x["children"] for x in first(r)])), 1),
        "8b. good bites in 100 full steps": ("C", lambda r: float(100 * hunger(r)[3] / max(1, hunger(r)[0])), 1), "8c. takes it at .6 minus at 0": ("C", leaves, 1),
        "told: fruit exam": ("B", lambda r: float(np.nanmean([np.nan if x is None else x for x in r["late"]])), 1), "told: steps lived": ("C", lambda r: float(np.mean([x["lived"] for x in first(r)])), 1),
        "told: fat put on in 1,000 steps": ("C", lambda r: float(1000 * hunger(r)[6] / hunger(r)[:3].sum()), 1)}
AGAINST = (("copy", "own"), ("hunger", "own"), ("copy", "mixed"), ("copy", "slow"), ("copy", "hunger"), ("hunger", "false"), ("copy", "late"), ("copy", "random"), ("hunger", "random"), ("slow", "own"), ("copy", "newborn"))


def show(where):
    said = {}
    for n, (name, (part, f, sign)) in enumerate(WHAT.items()):
        R = {a: {i: f(get(part, a, i)) for i in where[part] if file(part, a, i).exists()} for a in PARTS[part]}
        R = {a: v for a, v in R.items() if v}
        i = [q for q in where[part] if R and all(q in v for v in R.values())]
        if not i:
            continue
        V = {a: np.array([v[q] for q in i]) for a, v in R.items()}
        pick = np.random.default_rng(2026 + n).integers(len(i), size=(20_000, len(i)))
        within = lambda d: np.quantile(d[pick].mean(1), [.0025, .9975])
        print(f"{name} ({len(i)} {'Bobs' if part == 'A' else 'lands'}): " + ", ".join(f"{a} {v.mean():.2f}" for a, v in V.items()))
        if name[:2] == "8c":
            lo, hi = within(V["hunger"])
            said["8c"] = bool(lo > 0)
            print(f"     hunger, against zero {V['hunger'].mean():+8.2f} [{lo:+.2f}, {hi:+.2f}]")
            continue
        for a, b in AGAINST:
            if a in V and b in V:
                d = V[a] - V[b]
                lo, hi = within(d)
                said[name.split(".")[0], a, b] = s = sign * (int(lo > 0) - int(hi < 0))
                print(f"     {a:6s} - {b:8s}{d.mean():+8.2f} [{lo:+.2f}, {hi:+.2f}]  " + {0: "cannot tell", 1: "BETTER", -1: "WORSE"}[s])
    four = lambda a, b: [said.get((n, a, b), 0) for n in "1234"]
    word = lambda x: ", ".join({1: "better", 0: "cannot tell", -1: "worse"}[q] for q in x)
    for a in ("copy", "hunger"):
        print(f"{a}: lines 1 to 4 against Bob himself: {word(four(a, 'own'))} | 5. one Bob for three worlds: {four(a, 'own') == [1] * 4} | against dice in Button World: {word([said.get(('3', a, 'random'), 0)])}")
    print(f"6. it is what he felt: {four('copy', 'mixed') == [1] * 4} | 7. solved at once against small steps: {word(four('copy', 'slow'))}")
    a, b, c = said.get(("4", "hunger", "false")) == -1, said.get(("8b", "hunger", "false")) == -1, said.get("8c", False)
    print(f"8. his true hunger costs him children, and he leaves the fruit when full: {a and b and c} (fewer children {a}, fewer bites when full {b}, the same moment asked {c})")
    for part in "ABC":
        t = {a: np.sum([get(part, a, q)["tight"] for q in where[part] if file(part, a, q).exists()], 0) for a in PARTS[part] if a in ("copy", "hunger", "false", "mixed") and file(part, a, where[part][0]).exists()}
        print(f"lines held tighter, {part}: " + ", ".join(f"{a} {100 * v[1] / max(1, v[0]):.1f} of 100" for a, v in t.items()))
    for a in PARTS["C"]:
        q = [get("C", a, s) for s in where["C"] if file("C", a, s).exists()]
        if q:
            h = sum(hunger(r) for r in q)
            print(f"a whole life, {a:6s}: of his time full {100 * h[0] / h[:3].sum():.0f}, of his good bites {100 * h[3] / h[3:6].sum():.0f} of 100 when full; meals in 2,000 steps {np.mean([x['meals'] for r in q for x in first(r)]):.1f}; alive at the end, all kinds {np.mean([r['alive'] for r in q]):.1f}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "try":
        run([("A", w, i) for i in PRACTICE["A"][:int(a[2])] for w in PARTS["A"]] + [(q, w, s) for q in "BC" for s in PRACTICE[q][:int(a[3])] for w in PARTS[q]], int(a[1]))
    elif a[0] == "run":
        if not LOCKED:
            sys.exit("not locked: no new Bob lives before the creator's yes")
        run([(q, w, i) for q in (a[2:] or "CBA") for i in NEW[q] for w in PARTS[q]], int(a[1]))
    else:
        show(PRACTICE if "practice" in a else NEW)
