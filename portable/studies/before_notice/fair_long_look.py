"""Look 28c (25 Dec 2026): how much of home does he still KNOW after 20,000 steps away? Look 28 measured again with the fair exam.
  python fair_long_look.py run [workers]
  python fair_long_look.py show
Look 28 said: exam at home 80 before, 50 after 20,000 steps away (the newest Bob), 1 (today's Bob). Look 29b showed that the two exams were not the same: before, his head was full of home; later it is emptied, or (today's Bob) still full of the other house, and he may begin with the wrong rule.
Here the same lives of the same 48 old Bobs (4240-4287), step by step the same (checked against the files of look 28), and at every mark one more exam: he begins each room with the home rule and with the head he had at the door. Only the wires are his own of that day. So this exam says what he knows, and look 28's says what he does with it when he suddenly stands in a room at home.
Nothing in him is changed, and nothing is given to him in his life; the head of the door is lent to the copy who takes the exam.
What is read: "lost knowledge" = door - fair exam. "How he begins" = fair exam - look 28's exam. Both within the same Bob, 95% intervals. No rule for pass or fail.
GUESSES (12:53, written before the first life; then one Bob, 4240, was tried until 2,000 steps: 90 and 35), after 2,000 / 6,000 / 12,000 / 20,000 steps away. Newest Bob, fair exam: 73 / 71 / 69 / 66. Today's Bob, fair exam: 35 / 18 / 10 / 5. The newest Bob's knowledge still sinks from 6,000 to 20,000, clear (55%). Today's Bob's knowledge after 20,000 steps is not clearly above 0 (60%)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import before as N
import long_look as Q
from left_look import exam

K, H = N.K, N.H
OUT, SEEDS, WAYS = N.HERE.parents[1] / "output" / "fair_long", Q.SEEDS, ("alone, clear", "today")


def file(way, seed):
    return OUT / f"{way.replace(', ', '_')}_{seed}.json"


def life(j):
    way, seed = j
    p = file(way, seed)
    if p.exists():
        return
    L, ex, old = Q.Q.born(way, seed), {}, json.loads(Q.file(way, seed).read_text())["exams"]
    L.go((K.HOME,), 0, 2_000), L.go((K.HOME,), 0, 1_000)
    r0, day = int(L.now()[0]), L.day()
    ex["door"] = exam(L)
    assert exam(L, r0, day) == ex["door"] == old["home, before"], (way, seed, "door")
    n = 0
    for t in Q.MARKS:
        L.go((K.MOVED,), 1, t - n)
        n = t
        assert exam(L) == old[f"home, {t:,} away"], (way, seed, t)              # the same life as in look 28
        ex[f"{t:,}"] = exam(L, r0, day)
    p.with_suffix(".part").write_text(json.dumps({"fair": ex, "door rule": r0}))
    p.with_suffix(".part").replace(p)


def show():
    ok = lambda x: H.show(H.interval(np.asarray(x, float)))
    b = lambda r: (lambda q: 100 * ((q == 1).mean() - (q == 0).mean()))(np.array(r)[:, 0])
    for w in WAYS:
        D, O = [json.loads(file(w, s).read_text())["fair"] for s in SEEDS], [json.loads(Q.file(w, s).read_text())["exams"] for s in SEEDS]
        door = np.array([b(d["door"]) for d in D])
        print(f"\n{w}: 48 old Bobs, exam at home at the door {ok(door)}\n{'steps away':12s}{'look 28s exam':22s}{'FAIR: what he knows':22s}{'lost knowledge':22s}{'how he begins':22s}")
        X = {}
        for t in Q.MARKS:
            f, o = np.array([b(d[f"{t:,}"]) for d in D]), np.array([b(q[f"home, {t:,} away"]) for q in O])
            X[t] = f
            print(f"{t:<12,}{ok(o):22s}{ok(f):22s}{ok(door - f):22s}{ok(f - o):22s}")
        print("fair exam, 20,000 minus 6,000 away:", ok(X[20_000] - X[6_000]), "| share of the door still known after 20,000:", round(100 * X[20_000].mean() / door.mean()), "%")


if __name__ == "__main__":
    if sys.argv[1] == "show":
        show()
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        t, jobs = time.time(), [(w, s) for s in SEEDS for w in WAYS if not file(w, s).exists()]
        print(time.strftime("%H:%M:%S"), len(jobs), "lives", flush=True)
        with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 6, max_tasks_per_child=1) as ex:
            for i, _ in enumerate(ex.map(life, jobs), 1):
                if i % 12 == 0:
                    print(time.strftime("%H:%M:%S"), i, "of", len(jobs), flush=True)
        print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)
