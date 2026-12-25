"""Look 28 (25 Dec 2026, morning): a very long time away. Not a test, no rule for pass or fail.
  python long_look.py run [workers]
  python long_look.py show
In look 25 the new Bob's knowledge of home stayed about the same from 1,000 to 6,000 steps away (60, 62, 59), today's Bob sank all the time (26, 14, 8). Does it really stop, or does it only sink slowly? Here 20,000 steps away, more than three times as long and four times what his memory of moments can hold (5,000).
48 other old Bobs (4240-4287; used in the fly's-cells test, never in looks 21 to 27). 3,000 steps at home, 20,000 in the other house (other walls, other rule), 1,000 at home again.
today                 today's Bob with the fly's cells
alone, clear          look 25's best: a second rule, a glance, a fair bar, senses that settle, a head that is emptied when another rule takes over. Nobody tells him anything
alone, clear, stayed  his twin, who never left
random                random moves
GUESSES (25 Dec, 09:10, before the first life)
  Exam at home after 2,000 / 6,000 / 12,000 / 20,000 away: today 20 / 6 / 0 / 0; alone, clear 60 / 58 / 56 / 55; his twin 80 at the end.
  From 6,000 to 20,000 the new Bob loses less than 10 points (75%), and the interval of that loss holds 0 (55%).
  Hunger, first 1,000 steps home again: today 30, alone clear 16, twin 11, random 42."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import back_look as Q

K, H = Q.K, Q.H
OUT, SEEDS = Q.E.HERE.parents[1] / "output" / "long", range(4240, 4288)
WAYS, MARKS = ("today", "alone, clear", "alone, clear, stayed", "random"), (2_000, 6_000, 12_000, 20_000)


def file(way, seed):
    return OUT / f"{way.replace(', ', '_')}_{seed}.json"


def life(way, seed):
    p = file(way, seed)
    if p.exists():
        return
    L, ex, lived = Q.born(way, seed), {}, {}
    house, what = (K.HOME, 0) if "stayed" in way else (K.MOVED, 1)

    def exam(name, h):
        if way != "random":
            ex[name] = L.test_in(h).tolist()

    def keep(name, a):
        lived[name] = [100 * a[:, 0].mean(), a[:, 1].sum(), a[:, 2].sum(), a[:, 3].sum()]
    L.go((K.HOME,), 0, 2_000)
    keep("home, last 1,000 before", L.go((K.HOME,), 0, 1_000))
    exam("home, before", K.HOME)
    n = 0
    for t in MARKS:
        a = L.go((house,), what, t - n)
        n = t
        exam(f"home, {t:,} away", K.HOME)
        if "stayed" not in way:
            exam(f"other house, {t:,}", K.MOVED)
    keep("away, last 1,000", a[-1_000:])
    b = L.go((K.HOME,), 0, 1_000)
    keep("home again, first 200", b[:200]), keep("home again, 1,000", b)
    exam("home, 1,000 steps after he came back", K.HOME)
    p.with_suffix(".part").write_text(json.dumps({"exams": ex, "lived": lived} | ({"notes": L.notes().tolist()} if way != "random" else {})))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, s) for s in SEEDS for w in WAYS if not file(w, s).exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 12 == 0:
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
        for n in D[w][0]["lived"]:
            a = np.array([d["lived"][n] for d in D[w]], float)
            X[w, "hunger: " + n], X[w, "deaths: " + n], X[w, "bad bites, %: " + n] = a[:, 0], a[:, 1], 100 * a[:, 3] / np.maximum(1, a[:, 2] + a[:, 3])
    pair = (("alone, clear", "today"), ("alone, clear", "alone, clear, stayed"))
    print(f"{'48 other old Bobs':52s}" + "".join(f"{w:24s}" for w in WAYS) + "".join(f"{a} - {b}   " for a, b in pair))
    for n in [n for w, n in X if w == "today"]:
        print(f"{n:52s}" + "".join(f"{ok(X[w, n]) if (w, n) in X else '-':24s}" for w in WAYS) + "".join(f"{ok(X[a, n] - X[b, n]) if (b, n) in X else '-':26s}" for a, b in pair))
    for w in WAYS[:3]:
        e = lambda t: X[w, f"exam: home, {t:,} away"]
        print(f"{w:24s} exam at home, 20,000 away minus 6,000 away: {ok(e(20_000) - e(6_000))}   minus 2,000 away: {ok(e(20_000) - e(2_000))}")
        print(f"{'':24s} hunger home again (1,000) minus his own before: {ok(X[w, 'hunger: home again, 1,000'] - X[w, 'hunger: home, last 1,000 before'])}")
    print("new rules made after moving, Bob by Bob:", sorted(sum(q[0] >= 3_000 and q[1] == 3 for q in d["notes"]) for d in D["alone, clear"]))


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
