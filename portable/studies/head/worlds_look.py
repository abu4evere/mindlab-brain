"""Look 26 (25 Dec 2026, morning): does the Bob who keeps his home by himself break anywhere else? Not a test, no rule for pass or fail.
  python worlds_look.py run [workers]
  python worlds_look.py show
Everything he got in looks 22 to 25 (a second rule, places known at a glance, a fair bar, senses that settle, a head that is cleared) was set in ONE little world with two houses. The creator (Dec 2026): the brain should live in any world with any body. So the same settings, nothing changed for the new worlds:
  SNAKE    40 lives of Snake (board 10 x 10, two apples, up to 600 steps, as in the big forgetting test), then an exam: 22 boards, learning off
  BUTTONS  Button World, whole lives until 15,000 steps, as in the same test
  TURNED   the two-houses world, the rule at home turned for 3,000 steps, then turned back, 1,000 steps (as in looks 22 to 24): only for the cleared head, which look 25 had tried on MOVES only
SNAKE and BUTTONS: 24 practice Bobs (1908-1931). TURNED: 48 other old Bobs (4192-4239; in none of looks 21 to 25).
One world each, no trips between them: in this engine the places he knows belong to one body, a trip to another body would mix them up. That is a limit of the engine, not a result.
today          today's Bob with the fly's cells
alone          the Bob of look 24
alone, clear   the best Bob of look 25
random         random moves (SNAKE and BUTTONS)
GUESSES (25 Dec, 08:36, before the first life of these Bobs; one practice Bob, 1900, was tried first to see that it runs. Seen of him: only steps and rules. In Snake he made no second rule and lived exactly as long as today's Bob, in Button World he made one.
  My first thought had been "in Snake he makes a second rule much too early, his senses stop learning, a third fewer apples".)
  SNAKE: no clear difference from today's Bob in the exam (60%); fewer than half of the Bobs make a second rule there (65%).
  BUTTONS: most make a second rule (75%); lives survived 0 to 10 points lower than today's Bob, not clear (55%).
  TURNED: cleared head no clear difference (75%)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
import numpy as np
import head as E

K, H, M = E.K, E.H, E.K.M
OUT = E.HERE.parents[1] / "output" / "worlds"
WAYS, BOBS, TURN = ("today", "alone", "alone, clear"), range(1908, 1932), range(4192, 4240)
SCHOOL, EXAM, LONG = 40, 22, 15_000


def born(way, seed):
    """Sets the switches of the engine (they hold for the whole process) and gives a Bob of the two houses."""
    alone = int(way.startswith("alone"))
    return E.bob(seed, "separate" if alone else "today", head=E.CLEAR if "clear" in way else E.OWN, fair=alone, settle=alone, glance=alone)


def world(what, way, seed):
    """Snake or Button World from birth. One row per life: exam or not, steps, starved, apples; and when he made his rules."""
    from portable.body import check_obs
    from portable.worlds.buttons import ButtonWorld
    from portable.worlds.snake import SnakeWorld
    w = SnakeWorld(size=10, n_apples=2, life=600) if what == "snake" else ButtonWorld()
    dice, ag, rows, n = np.random.default_rng([seed, 99]), None, [], 0
    if way != "random":
        born(way, seed)
        ag = M.Bob("today", seed)
        ag.attach(w)

    def live(k, exam):
        o, t = check_obs(w.reset(seed * 1_000 + 500 * exam + k), w), 0
        while not o.done:
            a = ag.act(o) if ag else int(dice.integers(w.n_actions))
            x = check_obs(w.step(a), w)
            if ag and not exam:
                ag.learn(o, a, x)
            o, t = x, t + 1
        rows.append((int(exam), t, int(float(np.max(o.needs)) >= 1 - 1e-9), w.apples_eaten if what == "snake" else 0))
        return t
    k = 0
    while (k < SCHOOL) if what == "snake" else (n < LONG):
        n, k = n + live(k, False), k + 1
    if what == "snake":
        if ag:
            ag.learning = False
        for k in range(EXAM):
            live(k, True)
    o = {"rows": rows}
    if way.startswith("alone"):
        L = K.lib()
        a = np.zeros((int(L.pb_notes(ag._c, None)), 4), np.int64)
        L.pb_notes(ag._c, a.ctypes.data) if len(a) else None
        b = np.zeros(5, np.int64)
        L.pb_now(ag._c, b.ctypes.data)
        o |= {"notes": a.tolist(), "now": b.tolist()}
    return o


def turned(way, seed):
    L, ex, lived = born(way, seed), {}, {}
    L.go((K.HOME,), 0, 3_000)
    x, b, n = [], [], 0
    for t in (300, 1_000, 3_000):
        x.append(L.go((K.TURNED,), 1, t - n))
        n = t
        ex[f"turned rule, after {t:,}"] = L.test_in(K.TURNED).tolist()
    n = 0
    for t in (100, 300, 1_000):
        b.append(L.go((K.HOME,), 0, t - n))
        n = t
        ex[f"turned back, after {t:,}"] = L.test_in(K.HOME).tolist()
    x, b = np.concatenate(x), np.concatenate(b)
    for name, a in (("turned, first 1,000", x[:1_000]), ("turned, 3,000", x), ("turned back, first 200", b[:200]), ("turned back, 1,000", b)):
        lived[name] = [100 * a[:, 0].mean(), a[:, 1].sum()]
    return {"exams": ex, "lived": lived}


def file(what, way, seed):
    return OUT / f"{what}_{way.replace(', ', '_')}_{seed}.json"


def one(j):
    what, way, seed = j
    p = file(*j)
    p.with_suffix(".part").write_text(json.dumps(turned(way, seed) if what == "turned" else world(what, way, seed)))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = [(q, w, s) for s in BOBS for q in ("snake", "buttons") for w in (*WAYS, "random")] + [("turned", w, s) for s in TURN for w in WAYS]
    jobs, t = [j for j in jobs if not file(*j).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(one, j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def table(title, X, ways, base="today"):
    ok = lambda x: H.show(H.interval(x))
    print(f"\n{title:44s}" + "".join(f"{w:24s}" for w in ways) + "".join(f"{w + ' - ' + base:28s}" for w in ways if w not in (base, "random")) + "alone, clear - alone")
    for n in X:
        print(f"{n:44s}" + "".join(f"{ok(X[n][w]) if w in X[n] else '-':24s}" for w in ways) + "".join(f"{ok(X[n][w] - X[n][base]) if base in X[n] and w in X[n] else '-':28s}" for w in ways if w not in (base, "random")) + (ok(X[n]["alone, clear"] - X[n]["alone"]) if "alone, clear" in X[n] else "-"))


def show():
    read = lambda q, w, S: [json.loads(file(q, w, s).read_text()) for s in S]
    for q in ("snake", "buttons"):
        D = {w: read(q, w, BOBS) for w in (*WAYS, "random")}
        R = {w: [np.array(d["rows"], float) for d in D[w]] for w in D}
        if q == "snake":
            f = {"apples a life, first 10 lives": lambda r: r[r[:, 0] == 0][:10, 3].mean(), "apples a life, last 10 of school": lambda r: r[r[:, 0] == 0][-10:, 3].mean(), "steps a life, last 10 of school": lambda r: r[r[:, 0] == 0][-10:, 1].mean(), "apples a life, exam": lambda r: r[r[:, 0] == 1][:, 3].mean(), "steps a life, exam": lambda r: r[r[:, 0] == 1][:, 1].mean()}
        else:
            half = lambda r: r[np.cumsum(r[:, 1]) > LONG / 2]
            f = {"lives survived, %": lambda r: 100 * (r[:, 2] == 0).mean(), "lives survived, second half, %": lambda r: 100 * (half(r)[:, 2] == 0).mean(), "steps a life": lambda r: r[:, 1].mean()}
        table(f"{q.upper()}: 24 practice Bobs", {n: {w: np.array([g(r) for r in R[w]]) for w in R} for n, g in f.items()}, (*WAYS, "random"))
        for w in WAYS[1:]:
            first = [min([a[0] for a in d["notes"] if a[1] == 3] or [-1]) for d in D[w]]
            print(f"   {w:14s} rules at the end {sorted(d['now'][2] for d in D[w])}; places {sorted(d['now'][3] for d in D[w])}; his senses settled at step (-1 never) {sorted(first)}")
    D = {w: read("turned", w, TURN) for w in WAYS}
    b = lambda d, n: np.array(d["exams"][n])[:, 0]
    X = {n: {w: np.array([100 * ((b(d, n) == 1).mean() - (b(d, n) == 0).mean()) for d in D[w]]) for w in WAYS} for n in D["today"][0]["exams"]}
    for i, q in ((0, "hunger, "), (1, "deaths, ")):
        X |= {q + n: {w: np.array([d["lived"][n][i] for d in D[w]], float) for w in WAYS} for n in D["today"][0]["lived"]}
    table("TURNED: 48 other old Bobs", X, WAYS)


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
