"""A trial on 24 setting Bobs (4048-4071), before look 25; not a result. What happens to the exam and to his life when his head is cleared, or when an old head comes back, as another rule takes over?   python door_look.py try [workers]   (try_out.txt)
"alone" = look 24's best Bob. The ways: head.py, build_core.py. "home head" = the same exam with the inner numbers of his last step before he moved.
(The bigger run this file could also do, "run", was never started: back_look.py took its place.)"""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import head as E

K, H = E.K, E.H
OUT = E.HERE.parents[1] / "output" / "head"
WAYS, SEEDS, ROADS = ("today", "alone", "alone, clear", "alone, old head", "told", "told, old head", "random"), range(4144, 4192), ("moves", "turned")
AWAY, TURN = (1_000, 3_000, 6_000), ((300, 1_000, 3_000), (100, 300, 1_000))
STEPS = (("minus today", {w: "today" for w in WAYS[1:-1]}),
         ("against the same with his own head", {"alone, clear": "alone", "alone, old head": "alone", "alone, place head": "alone", "told, old head": "told"}),
         ("against others", {"alone, old head": "alone, clear", "alone": "told", "told, old head": "alone, old head"}))
MARK = ", home head"                                                       # the same exam, but he enters with the inner numbers of his last step before the change (only for Bobs without the switch)


def file(way, road, seed):
    return OUT / f"{way.replace(', ', '_')}_{road}_{seed}.json"


def born(way, seed):
    if way == "random":
        L = K.M.X.Life(seed, "random")
        look, good = L.houses[0]
        L.houses = (*L.houses, (look, 1 - good))
        return L
    if way == "today":
        return E.bob(seed, "today", glance=0)
    alone = int(way.startswith("alone"))
    return E.bob(seed, "separate" if alone else "told", head=E.CLEAR if "clear" in way else E.OLD if "old head" in way else E.PLACE if "place head" in way else E.OWN, fair=alone, settle=1, glance=alone)


def life(way, road, seed):
    p = file(way, road, seed)
    if p.exists():
        return
    L, ex, lived = born(way, seed), {}, {}
    marked, old = way in ("today", "alone", "told"), {}

    def exam(name, house):
        if way == "random":
            return
        ex[name] = L.test_in(house).tolist()
        if marked and old and house == K.HOME:
            real, day = L.day, L.day()
            L.day = lambda: (day[0] | old, day[1])
            ex[name + MARK] = L.test_in(house).tolist()
            L.day = real

    def keep(name, a):
        lived[name] = [100 * a[:, 0].mean(), a[:, 1].sum()]
    L.go((K.HOME,), 0, 2_000)
    keep("home, last 1,000 before the change", L.go((K.HOME,), 0, 1_000))
    exam("home, before the change", K.HOME)
    if marked:
        old.update({q: v for q, v in L.day()[0].items() if q in ("h", "h_slow")})
    if road == "turned":
        x, b, n = [], [], 0
        for t in TURN[0]:
            x.append(L.go((K.TURNED,), 1, t - n))
            n = t
            exam(f"turned rule, after {t:,}", K.TURNED)
        n = 0
        for t in TURN[1]:
            b.append(L.go((K.HOME,), 0, t - n))
            n = t
            exam(f"turned back, after {t:,}", K.HOME)
        x, b = np.concatenate(x), np.concatenate(b)
        keep("turned, first 1,000", x[:1_000]), keep("turned, 3,000", x), keep("turned back, first 200", b[:200]), keep("turned back, 1,000", b)
    else:
        x = []
        for n in range(1_000, 7_000, 1_000):
            x.append(L.go((K.MOVED,), 1, 1_000))
            if n in AWAY:
                exam(f"home, {n:,} away", K.HOME), exam(f"there, {n:,}", K.MOVED)
        keep("there, first 1,000", x[0]), keep("there, 1,000 to 3,000", np.concatenate(x[1:3])), keep("there, 3,000 to 6,000", np.concatenate(x[3:]))
        b = L.go((K.HOME,), 0, 1_000)
        exam("home, 1,000 steps after he came back", K.HOME)
        keep("home again, first 200", b[:200]), keep("home again, 1,000", b)
    o = {"exams": ex, "lived": lived} | ({"notes": L.notes().tolist(), "now": L.now().tolist(), "times": E.times(L)} if way != "random" else {})
    p.with_suffix(".part").write_text(json.dumps(o))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, r, s) for s in SEEDS for r in ROADS for w in WAYS if not file(w, r, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def show(seeds=SEEDS, roads=ROADS, ways=WAYS):
    ok = lambda x: H.show(H.interval(x))
    bobs = [w for w in ways if w != "random"]
    for r in roads:
        D = {w: [json.loads(file(w, r, s).read_text()) for s in seeds] for w in ways}
        exams, lived = [n for n in D[bobs[0]][0]["exams"] if MARK not in n], list(D[bobs[0]][0]["lived"])
        bites = lambda w, n: np.array([d["exams"][n] for d in D[w]])                                              # Bob, room: 1 good 0 bad -1 none, steps, rule
        X = {(w, n): 100 * ((bites(w, n)[..., 0] == 1).mean(1) - (bites(w, n)[..., 0] == 0).mean(1)) for w in bobs for n in D[w][0]["exams"]}
        for i, q in ((0, "hunger, "), (1, "deaths, ")):
            X |= {(w, q + n): np.array([d["lived"][n][i] for d in D[w]], float) for w in ways for n in lived}
        marks = [m + MARK for m in exams if (bobs[0], m + MARK) in X]
        rows = [*exams, *marks, *(q + n for q in ("hunger, ", "deaths, ") for n in lived)]
        for title, minus in (("", {}), *STEPS):
            minus = {w: v for w, v in minus.items() if w in ways and v in ways}
            cols = [w for w in ways if not title or w in minus]
            if not cols:
                continue
            print(f"\n{r.upper() + f': {len(seeds)} old Bobs ' + title:60s}" + "".join(f"{w + (' - ' + minus[w] if title and title != STEPS[0][0] else ''):34s}" for w in cols))
            for n in rows:
                print(f"{n:60s}" + "".join(f"{ok(X[w, n] - (X[minus[w], n] if minus else 0)) if (w, n) in X and (not minus or (minus[w], n) in X) else '-':34s}" for w in cols))
        print(f"\n{'home head minus own head':60s}" + "".join(f"{w:34s}" for w in bobs if (w, marks[0]) in X))
        for n in marks:
            print(f"{n:60s}" + "".join(f"{ok(X[w, n] - X[w, n.replace(MARK, '')]):34s}" for w in bobs if (w, n) in X))
        print("which rule spoke at the first bite, % the one he was born with")
        for n in exams:
            print(f"{n:60s}" + "".join(f"{f'{100 * (bites(w, n)[..., 2] == 0).mean():.0f}%':34s}" for w in bobs))
        print("times his head was changed, middle:", {w: float(np.median([d["times"] for d in D[w]])) for w in bobs})


def trial(workers):
    """The setting run: 24 of the Bobs of look 23, only MOVES, only Bobs on their own."""
    global OUT
    OUT, ways, seeds = OUT.parent / "head_try", ("alone", "alone, clear", "alone, old head", "alone, place head"), range(4048, 4072)
    OUT.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(workers, initializer=set_out, initargs=(OUT,)) as ex:
        list(ex.map(life, *zip(*((w, "moves", s) for s in seeds for w in ways))))
    show(seeds, ("moves",), ways)


def set_out(p):
    global OUT
    OUT = p


if __name__ == "__main__":
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 6
    {"run": lambda: run(n), "try": lambda: trial(n), "show": show}[sys.argv[1]]()
