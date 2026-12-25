"""Look 28d (25 Dec 2026): a control for look 28c. Is what he "knows" in 28c his own wires, or did the lent head tell him?
  python empty_head_look.py run [workers]
  python empty_head_look.py show
In 28c the copy who takes the exam begins with the head Bob had at the door, full of home. A head could carry a little of the answer. An EMPTY head (all 24 numbers and the slow ones 0) carries nothing. So the same exam again, at the same marks, in the same lives of the same 48 old Bobs (4240-4287), but he begins every room with the home rule and an empty head; the door is measured with an empty head too.
What is read: if with an empty head he is still clearly above 0 after 20,000 steps, then what is left of home is in his wires. No rule for pass or fail.
GUESSES (13:18, before the first life): newest Bob: door 74; 68 / 63 / 61 / 55 after 2,000 / 6,000 / 12,000 / 20,000. Today's Bob: door 74; 40 / 28 / 18 / 8, the last one not clearly above 0 (55%)."""
import json
import sys
import numpy as np
import fair_long_look as F
from left_look import exam

Q, K, OUT = F.Q, F.K, F.N.HERE.parents[1] / "output" / "empty_head"


def life(j):
    way, seed = j
    p = F.file(way, seed)
    if p.exists():
        return
    L, ex, old = Q.Q.born(way, seed), {}, json.loads(Q.file(way, seed).read_text())["exams"]
    L.go((K.HOME,), 0, 2_000), L.go((K.HOME,), 0, 1_000)
    r0, day = int(L.now()[0]), L.day()
    empty = ({q: np.zeros_like(v) if q in ("h", "h_slow") else v for q, v in day[0].items()}, day[1])
    assert exam(L) == old["home, before"], (way, seed, "door")
    ex["door"] = exam(L, r0, empty)
    n = 0
    for t in Q.MARKS:
        L.go((K.MOVED,), 1, t - n)
        n = t
        ex[f"{t:,}"] = exam(L, r0, empty)
    assert exam(L) == old[f"home, {n:,} away"], (way, seed, "the end")        # the same life as in look 28
    p.with_suffix(".part").write_text(json.dumps({"fair": ex, "door rule": r0}))
    p.with_suffix(".part").replace(p)


F.OUT, F.life, WITH_HOME_HEAD = OUT, life, F.OUT                              # the same tables, other files


def main():
    if sys.argv[1] == "show":
        print("HE BEGINS WITH THE HOME RULE AND AN EMPTY HEAD ('FAIR' below = this exam)")
        F.show()
        b = lambda r: (lambda q: 100 * ((q == 1).mean() - (q == 0).mean()))(np.array(r)[:, 0])
        for w in F.WAYS:
            x = {t: [b(json.loads((WITH_HOME_HEAD / f"{w.replace(', ', '_')}_{s}.json").read_text())["fair"][t]) - b(json.loads(F.file(w, s).read_text())["fair"][t]) for s in F.SEEDS] for t in ("door", "2,000", "6,000", "12,000", "20,000")}
            print(f"{w}: the head of the door is worth", {t: F.H.show(F.H.interval(np.array(v))) for t, v in x.items()})
        return
    import time
    from concurrent.futures import ProcessPoolExecutor
    OUT.mkdir(parents=True, exist_ok=True)
    t, jobs = time.time(), [(w, s) for s in F.SEEDS for w in F.WAYS if not F.file(w, s).exists()]
    print(time.strftime("%H:%M:%S"), len(jobs), "lives", flush=True)
    with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
        for i, _ in enumerate(ex.map(life, jobs), 1):
            if i % 12 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), flush=True)
    print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)


if __name__ == "__main__":
    main()
