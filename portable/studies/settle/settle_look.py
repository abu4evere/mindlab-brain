"""Look 24 (25 Dec 2026, morning): what is still lost of home after look 23. (settle.py, build_core.py). The fly's cells, 48 OTHER old Bobs (4096-4143; used in the test of 24 Dec "the same food behind other walls", never in looks 21 to 23). Not a test, no rule for pass or fail.
  python settle_look.py run [workers]
  python settle_look.py show

He never revises a rule (SEPARATE) and knows a place at first glance, as in look 23. Two leaks were left: some Bobs do not take the old rule out at home, and his senses part goes on changing while he is away, so that the old rule gets pictures it never learned.
today
glance          SEPARATE + glance, as in look 23
fair            the same, but he judges fairer whether an old rule holds in a place: by the last 20 bites there (before: 5), and if he does not know how the rule in use does there, right in 3 of 5 is enough (before: 4 of 5).
                Why: his first bites after moving still count as "at home", so a good old rule soon had a bad record there
fair, settle    the same, and his senses settle: they learn until he makes his first own second rule, then they stay as they are. Nobody tells him when
told            (mark) we tell him which rule holds
told, settle    (mark) told, and the senses stop on the day of the change (= "told, still" of look 23)
random          (mark) random moves, only hunger and deaths
Three roads, from a Bob who grew up at home (3,000 steps):
  MOVES     other walls, the other rule, the same foods, 6,000 steps; then 1,000 at home again. (As in looks 22 and 23)
  STRANGE   other walls and two foods he has NEVER seen, 6,000 steps; then 1,000 at home again. The question here is the price: can he still learn something new to his eyes when his senses have settled?
            (His rays have six numbers in this road from birth, two of them are silent until he moves.)
  TURNED    his own walls, the rule at home is turned for 3,000 steps; then it is turned back, 1,000 steps (as in looks 22 and 23; is nothing broken?)
In every exam room he now begins with the records of that day (in looks 22 and 23 trust lost in one exam room stayed lost in the next ones of that exam; that touched the copy only).
SETTINGS: tune_look.py, on the Bobs of look 23 (4048-4095), who are not used here. Home after 6,000 steps away: as in look 23 27, bar 3 of 5 29, bar and last 20 45, and with the first bites moved to the new place 42. Taken: bar and last 20.
GUESSES (25 Dec, 06:06, before the first exam)
  MOVES, home after 6,000 away: today 3, glance 25, fair 42, fair + settle 54, told 51, told + settle 64. Fair above glance 90%; settle adds to fair 80%; fair + settle below told + settle 75%. New house after 6,000: all alike, settle not worse (75%).
  STRANGE, home after 6,000 away: today 25, glance 40, fair 48, fair + settle 58. The strange house after 1,000 and 3,000: with settled senses about 10 lower than without (a price: 65%), after 6,000 about 5 lower.
  TURNED: fair like glance, less than 8 apart (75%). Settle: no clear difference (60%).
  Hunger in the first 1,000 steps home again (MOVES): today 26, fair + settle 17, told + settle 15."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import settle as S

K, H = S.K, S.H
OUT = S.HERE.parents[1] / "output" / "settle"
WAYS, SEEDS, ROADS = ("today", "glance", "fair", "fair, settle", "told", "told, settle", "random"), range(4096, 4144), ("moves", "strange", "turned")
AWAY = ("home, before the change", "home, 1,000 away", "there, 1,000", "home, 3,000 away", "there, 3,000", "home, 6,000 away", "there, 6,000", "home, 1,000 steps after he came back")
EXAMS = {"moves": AWAY, "strange": AWAY, "turned": ("turned rule, after 300", "turned rule, after 1,000", "turned rule, after 3,000", "turned back, after 100", "turned back, after 300", "turned back, after 1,000")}
AWAY = ("there, first 1,000", "there, 1,000 to 3,000", "there, 3,000 to 6,000", "home again, first 200", "home again, 1,000")
LIVED = {"moves": AWAY, "strange": AWAY, "turned": ("turned, first 1,000", "turned, 3,000", "turned back, first 200", "turned back, 1,000")}


def file(way, road, seed):
    return OUT / f"{way.replace(', ', '_')}_{road}_{seed}.json"


def life(way, road, seed):
    p = file(way, road, seed)
    if p.exists():
        return
    if way == "random":
        L = K.M.X.Life(seed, "random")
        look, good = L.houses[0]
        L.houses = (*L.houses, (look, 1 - good))
    else:
        L = S.bob(seed, {"today": "today", "told": "told", "told, settle": "told"}.get(way, "separate"), int(way.startswith("fair")), int(way.endswith("settle")), int(way in ("glance", "fair", "fair, settle")), road == "strange")
    ex, lived, x = {}, {}, []
    exam = (lambda name, h: ex.__setitem__(name, L.test_in(h).tolist())) if way != "random" else (lambda name, h: None)
    keep = lambda name, x: lived.__setitem__(name, [100 * x[:, 0].mean(), x[:, 1].sum()])
    L.go((K.HOME,), 0, 3_000)
    if road == "turned":
        b = []
        for n, k in ((300, "300"), (700, "1,000"), (2_000, "3,000")):
            x.append(L.go((K.TURNED,), 1, n))
            exam(f"turned rule, after {k}", K.TURNED)
        for n, k in ((100, "100"), (200, "300"), (700, "1,000")):
            b.append(L.go((K.HOME,), 0, n))
            exam(f"turned back, after {k}", K.HOME)
        x, b = np.concatenate(x), np.concatenate(b)
        keep("turned, first 1,000", x[:1_000]), keep("turned, 3,000", x), keep("turned back, first 200", b[:200]), keep("turned back, 1,000", b)
        return save(p, way, ex, lived, L)
    exam("home, before the change", K.HOME)
    for n in range(6):
        x.append(L.go((K.MOVED,), 1, 1_000))
        if n in (0, 2, 5):
            exam(f"home, {n + 1},000 away", K.HOME), exam(f"there, {n + 1},000", K.MOVED)
    keep("there, first 1,000", x[0]), keep("there, 1,000 to 3,000", np.concatenate(x[1:3])), keep("there, 3,000 to 6,000", np.concatenate(x[3:]))
    b = L.go((K.HOME,), 0, 1_000)
    exam("home, 1,000 steps after he came back", K.HOME)
    keep("home again, first 200", b[:200]), keep("home again, 1,000", b)
    save(p, way, ex, lived, L)


def save(p, way, ex, lived, L):
    o = {"exams": ex, "lived": lived} | ({"notes": L.notes().tolist(), "now": L.now().tolist()} if way != "random" else {})
    p.with_suffix(".part").write_text(json.dumps(o))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, r, s) for s in SEEDS for r in ROADS for w in WAYS if not (w == "random" and r == "strange") and not file(w, r, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def show():
    ok = lambda x: H.show(H.interval(x))
    for r in ROADS:
        who = [w for w in WAYS if not (w == "random" and r == "strange")]
        bobs = [w for w in who if w != "random"]
        D = {w: [json.loads(file(w, r, s).read_text()) for s in SEEDS] for w in who}
        bites = lambda w, n: np.array([d["exams"][n] for d in D[w]])                                              # Bob, room: 1 good 0 bad -1 none, steps, rule
        E = {(w, n): 100 * ((bites(w, n)[..., 0] == 1).mean(1) - (bites(w, n)[..., 0] == 0).mean(1)) for w in bobs for n in EXAMS[r]}
        for i, q in ((0, "hunger, "), (1, "deaths, ")):
            E |= {(w, q + n): np.array([d["lived"][n][i] for d in D[w]], float) for w in who for n in LIVED[r]}
        rows = [*EXAMS[r], *(q + n for q in ("hunger, ", "deaths, ") for n in LIVED[r])]
        for title, minus in (("", {}), (", minus today", {w: "today" for w in bobs[1:]}), (", step by step", {"fair": "glance", "fair, settle": "fair", "told, settle": "told"}), (", minus told, settle", {"fair, settle": "told, settle"})):
            cols = [w for w in who if not minus or w in minus]
            print(f"\n{r.upper() + ': 48 other old Bobs' + title:46s}" + "".join(f"{w:22s}" for w in cols))
            for n in rows:
                print(f"{n:46s}" + "".join(f"{ok(E[w, n] - (E[minus[w], n] if minus else 0)) if (w, n) in E else '-':22s}" for w in cols))
        print("\nAt the first bite of the exam: which rule spoke, % rule 0 (the one he was born with) | steps to the bite, middle")
        for n in EXAMS[r]:
            print(f"{n:46s}" + "".join(f"{f'{100 * (bites(w, n)[..., 2] == 0).mean():.0f}% | {np.median(bites(w, n)[..., 1]):.0f}':22s}" for w in bobs))
        print("rules at the end, places; second rule already while he grew up (Bobs); first own new rule after the change (steps: middle; Bobs who never)")
        for w in ("glance", "fair", "fair, settle"):
            N = [np.array(d["notes"], int).reshape(-1, 4) for d in D[w]]
            first = [min([x[0] - 3_000 for x in M if 3_000 <= x[0] < (6_000 if r == "turned" else 9_000) and x[1] == 3] or [9_999]) for M in N]
            print(f"   {w:14s}{np.mean([d['now'][2] for d in D[w]]):.1f}, {np.mean([d['now'][3] for d in D[w]]):.1f}; {sum(((M[:, 0] < 3_000) & (M[:, 1] == 3)).any() for M in N)}; {np.median(first):.0f}; {sum(f > 9_000 for f in first)}")


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
