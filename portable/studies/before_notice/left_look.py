"""Look 29b (25 Dec 2026, written after look 29 was read): what is it that he loses at once?
  python left_look.py run [workers]
  python left_look.py show
Look 29: putting his home rule back does not help. But one thing in it does not fit: also with the rule, the senses AND the head of the door he does not reach his exam of the door (28 Bobs in whom the home rule speaks in all rooms: 69, before 76).
Reason found in the code: when he sees home in the exam, the home rule takes over and at that moment his head is emptied (our look 25). So he begins every room with an empty head, and the lent head is thrown away. His exam BEFORE he moved was taken with a head full of home. The two were never the same exam.
So here the missing marks, on the 48 old Bobs of look 28 (4240-4287), same life, nothing in him changed. Only his exams differ:
  at the door                    his own exam; and the same with an EMPTY head
  when he noticed, 2,000 away    as he is;   all wires of the door;   his own wires, but he begins with the home rule and the state of the door (head, last move);   the same with all wires of the door (this must give the exam of the door again, or we have missed a part of him)
What is read, all differences within the same Bob, 95% intervals:
  the empty head     = door - door with an empty head
  the wires          = door - (his own wires, begun with home rule and state of the door)
GUESSES: door 80, with an empty head 73. All given back = the door, room by room, in 40 of 48 or more. The wires cost 3 when he notices (not clear) and 8 after 2,000 steps (clear)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import before as N

K, H, R = N.K, N.H, N.K.R
OUT, SEEDS, AWAY = N.HERE.parents[1] / "output" / "left", range(4240, 4288), 2_000


def exam(L, start=None, day=None):
    """His exam at home; `start` = the rule he begins every room with, `day` = the state he begins it with. He himself is not touched."""
    if start is None:
        old = L.day
        L.day = old if day is None else lambda: (day[0], old()[1])
        out = L.test_in(K.HOME).tolist()
        L.day = old
        return out
    lib, real, his = L.L, L.L.pb_day, L.day

    class Door:
        def __getattr__(self, q):
            return getattr(lib, q)

        def pb_day(self, a, c):
            real(a, c)
            lib.pb_tell(c, start)
            real(c, c)                                                        # so that the exam copy takes this rule for the one it already had, and keeps its head
    L.L, L.day = Door(), lambda: day
    out = L.test_in(K.HOME).tolist()
    L.L, L.day = lib, his
    return out


def life(seed):
    p = OUT / f"{seed}.json"
    if p.exists():
        return
    L, ex, noticed = N.bob(seed), {}, [-1]
    L.go((K.HOME,), 0, 2_000), L.go((K.HOME,), 0, 1_000)                      # in two parts, as in looks 28 and 29
    r0, day = int(L.now()[0]), L.day()
    rule, senses = N.read(L, r0), N.read_senses(L)
    empty = ({q: np.zeros_like(v) if q in ("h", "h_slow") else v for q, v in day[0].items()}, day[1])
    ex["door"], ex["door, empty head"], ex["door, begun with the door"] = exam(L), exam(L, day=empty), exam(L, r0, day)

    def marks(when):
        mine, seen = N.read(L, r0), N.read_senses(L)
        ex[when], ex[f"{when}, own wires, begun at the door"] = exam(L), exam(L, r0, day)
        N.write(L, r0, rule), N.write_senses(L, senses)
        ex[f"{when}, wires of the door"], ex[f"{when}, all of the door"] = exam(L), exam(L, r0, day)
        N.write(L, r0, mine), N.write_senses(L, seen)
    learn, n = L.ag.learn, [0]

    def watch(*a):
        learn(*a)
        n[0] += 1
        if noticed[0] < 0 and int(L.now()[0]) != r0:
            noticed[0] = n[0]
            marks("noticed")
    L.ag.learn = watch
    L.go((K.MOVED,), 1, AWAY)
    L.ag.learn = learn
    marks("2,000 away")
    p.with_suffix(".part").write_text(json.dumps({"exams": ex, "noticed": noticed[0], "door rule": r0}))
    p.with_suffix(".part").replace(p)


def show():
    ok = lambda x: H.show(H.interval(np.asarray(x, float)))
    D = [json.loads((OUT / f"{s}.json").read_text()) for s in SEEDS]
    D = [d for d in D if d["noticed"] > 0]
    x = lambda n: np.array([(lambda b: 100 * ((b == 1).mean() - (b == 0).mean()))(np.array(d["exams"][n])[:, 0]) for d in D])
    old = [json.loads((OUT.parent / "long" / f"alone_clear_{s}.json").read_text())["exams"] for s in SEEDS]
    new = [json.loads((OUT / f"{s}.json").read_text())["exams"] for s in SEEDS]
    print("as in look 28, door and 2,000 away:", all(a["home, before"] == b["door"] and a["home, 2,000 away"] == b["2,000 away"] for a, b in zip(old, new)), "| beginning with the door changes nothing at the door:", all(b["door"] == b["door, begun with the door"] for b in new))
    print(len(D), "old Bobs who noticed\n   door                           ", ok(x("door")), "\n   door, empty head               ", ok(x("door, empty head")), "  THE EMPTY HEAD costs", ok(x("door") - x("door, empty head")))
    for w in ("noticed", "2,000 away"):
        print(f"   {w}: as he is {ok(x(w))}, lost {ok(x('door') - x(w))}")
        for q in ("wires of the door", "own wires, begun at the door", "all of the door"):
            print(f"      {q:32s}{ok(x(f'{w}, {q}'))}")
        print("      THE WIRES cost", ok(x("door") - x(f"{w}, own wires, begun at the door")), "| all given back is the door, room by room, in", sum(d["exams"][f"{w}, all of the door"] == d["exams"]["door"] for d in D), "of", len(D))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        t = time.time()
        with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as pool:
            list(pool.map(life, SEEDS))
        print("ALL DONE", round((time.time() - t) / 60, 1), "min", flush=True)
    else:
        show()
