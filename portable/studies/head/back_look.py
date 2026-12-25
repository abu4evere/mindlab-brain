"""Look 25 (25 Dec 2026, morning): does he come home as good as he left? 48 OTHER old Bobs (4144-4191; used in the test of 24 Dec "the same food behind other walls", never in looks 21 to 24). Not a test, no rule for pass or fail.
  python back_look.py run [workers]
  python back_look.py show

All looks so far asked an exam: he is put into a room at home and we wait for his first bite. Look 24's best Bob has 49 there after 6,000 steps away, 74 before. Two small looks on 24 setting Bobs (4048-4071) say that this number is too hard on him:
  studies/rest/head_look.py   with the same brain, but with the 24 inner numbers he had on his last day at home, he has 71 (own inner numbers 63, before 76); today's Bob 25 (2). So a part of what is lost in the exam is not lost: his head is still in the other house.
  studies/rest/where_look.py  letting an old rule rest while he does not use it does not clearly help him (+0 [-11, 11] after 6,000 steps away). Not taken.
So this look asks his LIFE: how hungry is he, and how many of his bites are bad, when he is home again; against his own last 1,000 steps at home before he moved, and against a twin who never left.
All live 3,000 steps at home, 6,000 in the other house (other walls, other rule), 1,000 at home again. The twins who stayed live at home all the time.
today                    today's Bob with the fly's cells
today, stayed            his twin
alone                    look 24's best: a second rule, a glance, a fair bar, senses that settle. Nobody tells him anything
alone, stayed            his twin
alone, clear             the same, and his 24 inner numbers begin at zero when another rule takes over
alone, place head        the same, but he gets the middle of the heads he had in the place he sees (every place he knows keeps, beside its look, the head that goes with it: the creator's photo idea in its smallest form)
                         (A first form, "the last head he had while this rule was trusted", failed on the setting Bobs: in 21 of 24 it had been overwritten in the first steps in the new house; why_old.py)
told                     (mark) we tell him which rule holds, senses settle
random                   (mark) random moves
In the exams at home "home head" = the same exam with the inner numbers of his last step before he moved.
WHAT I CALL "AS GOOD AS HE LEFT" (written before the first life): his hunger in the first 1,000 steps home again minus his twin's in the same steps, with the whole 95% interval below +4. (The setting run: his hunger there 14.9, before he moved 16.0; no twin was looked at.)
GUESSES (25 Dec, 08:01, before the first life)
  Hunger home again, first 1,000: today 27, alone 17, told 15, random 42; the twins who stayed: today 13, alone 14. Alone minus his twin +3; "as good as he left" just not reached (60%).
  Bad bites, % of all bites in the first 200 steps home again: today 45, alone 20, twins 12.
  Exam at home after 6,000 away: today 4, alone 52, alone clear 57, alone place head 58, told 62; the home head adds 8 for alone (90% that it adds something), 20 for today.
  Clear and place head: no clear difference from each other, and no clear difference in his life (80%)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import head as E

K, H = E.K, E.H
OUT = E.HERE.parents[1] / "output" / "back"
WAYS = ("today", "today, stayed", "alone", "alone, stayed", "alone, clear", "alone, place head", "told", "random")
SEEDS, MARK = range(4144, 4192), ", home head"
STAGES = ("home, last 1,000 before", "away, first 1,000", "away, 1,000 to 3,000", "away, 3,000 to 6,000", "home again, first 200", "home again, 1,000")
AGAINST = (("against his twin who stayed", {"today": "today, stayed", "alone": "alone, stayed", "alone, clear": "alone, stayed", "alone, place head": "alone, stayed"}),
           ("against today", {"alone": "today", "alone, clear": "today", "alone, place head": "today", "told": "today", "alone, stayed": "today, stayed"}),
           ("against alone", {"alone, clear": "alone", "alone, place head": "alone", "told": "alone"}))


def file(way, seed):
    return OUT / f"{way.replace(', ', '_').replace(' ', '_')}_{seed}.json"


def born(way, seed):
    if way == "random":
        L = K.M.X.Life(seed, "random")
        look, good = L.houses[0]
        L.houses = (*L.houses, (look, 1 - good))
        return L
    if way.startswith("today"):
        return E.bob(seed, "today", glance=0)
    alone = int(way.startswith("alone"))
    return E.bob(seed, "separate" if alone else "told", head=E.CLEAR if "clear" in way else E.PLACE if "place" in way else E.OWN, fair=alone, settle=1, glance=alone)


def life(way, seed):
    p = file(way, seed)
    if p.exists():
        return
    L, ex, lived, old = born(way, seed), {}, {}, {}
    house, what = (K.HOME, 0) if "stayed" in way else (K.MOVED, 1)

    def exam(name, h):
        if way == "random":
            return
        ex[name] = L.test_in(h).tolist()
        if old and h == K.HOME:
            real, day = L.day, L.day()
            L.day = lambda: (day[0] | old, day[1])
            ex[name + MARK] = L.test_in(h).tolist()
            L.day = real

    def keep(name, a):                                                        # hunger, deaths, good bites, bad bites
        lived[name] = [100 * a[:, 0].mean(), a[:, 1].sum(), a[:, 2].sum(), a[:, 3].sum()]
    L.go((K.HOME,), 0, 2_000)
    keep(STAGES[0], L.go((K.HOME,), 0, 1_000))
    exam("home, before", K.HOME)
    if way in ("today", "alone", "told"):
        old.update({q: v for q, v in L.day()[0].items() if q in ("h", "h_slow")})
    n = 0
    for name, t in zip(STAGES[1:4], (1_000, 3_000, 6_000)):
        keep(name, L.go((house,), what, t - n))
        n = t
        exam(f"home, {t:,} away", K.HOME)
        if "stayed" not in way:
            exam(f"other house, {t:,}", K.MOVED)
    b = L.go((K.HOME,), 0, 1_000)
    keep(STAGES[4], b[:200]), keep(STAGES[5], b)
    exam("home, 1,000 steps after he came back", K.HOME)
    bites = b[(b[:, 2] + b[:, 3]) > 0][:10, 2].tolist()                         # his first ten bites home again: 1 good, 0 bad
    o = {"exams": ex, "lived": lived, "first bites": bites} | ({"notes": L.notes().tolist(), "times": E.times(L)} if way != "random" else {})
    p.with_suffix(".part").write_text(json.dumps(o))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, s) for s in SEEDS for w in WAYS if not file(w, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def show():
    ok = lambda x: H.show(H.interval(x))
    D = {w: [json.loads(file(w, s).read_text()) for s in SEEDS] for w in WAYS}
    X = {}
    for w in WAYS:
        for n in D[w][0]["exams"]:
            b = np.array([d["exams"][n] for d in D[w]])[..., 0]
            X[w, "exam: " + n] = 100 * ((b == 1).mean(1) - (b == 0).mean(1))
        for n in STAGES:
            a = np.array([d["lived"][n] for d in D[w]], float)
            X[w, "hunger: " + n], X[w, "deaths: " + n], X[w, "bites: " + n] = a[:, 0], a[:, 1], a[:, 2] + a[:, 3]
            X[w, "bad bites, %: " + n] = 100 * a[:, 3] / np.maximum(1, a[:, 2] + a[:, 3])
        X[w, "bad among his first ten bites home again, %"] = np.array([100 * (1 - np.mean(d["first bites"])) if d["first bites"] else 50.0 for d in D[w]])
        for n in STAGES[4:]:
            X[w, "hunger, minus his own before: " + n] = X[w, "hunger: " + n] - X[w, "hunger: " + STAGES[0]]
    names = [n for w, n in X if w == "alone"]
    for title, minus in (("", {}), *AGAINST):
        cols = [w for w in WAYS if not minus or w in minus]
        print(f"\n{'48 other old Bobs ' + title:62s}" + "".join(f"{w:22s}" for w in cols))
        for n in names:
            print(f"{n:62s}" + "".join(f"{ok(X[w, n] - (X[minus[w], n] if minus else 0)) if (w, n) in X and (not minus or (minus[w], n) in X) else '-':22s}" for w in cols))
    print(f"\n{'home head minus own head, exams at home':62s}" + "".join(f"{w:22s}" for w in ("today", "alone", "told")))
    for n in names:
        if MARK in n:
            print(f"{n:62s}" + "".join(f"{ok(X[w, n] - X[w, n.replace(MARK, '')]):22s}" for w in ("today", "alone", "told")))
    print("lives without a bite in the first 1,000 steps home again:", {w: sum(not d["first bites"] for d in D[w]) for w in WAYS})
    print("times his head was changed, middle:", {w: float(np.median([d["times"] for d in D[w]])) for w in WAYS[:-1]})


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
