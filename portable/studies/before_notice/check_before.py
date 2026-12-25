"""Before look 29, on old Bobs only (4240, 4246 whose rule at the door is not his first, 4270 who never notices).   python check_before.py
1 with this engine and the watcher the first Bob lives the same life as in look 28: the exams before he moved and after 2,000 steps away are the same, room by room.   2 reading a rule and writing it back changes nothing; writing the door's rule gives the door's wires; other rules stay.
3 the exams with lent parts leave him as he was.   4 a Bob who never notices is the same in all three ways."""
import json
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
import before_look as Q

N, K = Q.N, Q.K
OLD = Q.OUT.parent / "long"


def one(j):
    way, seed, folder = j
    Q.OUT = Path(folder)
    Q.life(way, seed)
    return json.loads(Q.file(way, seed).read_text())


def doors(seed):
    L = N.bob(seed)
    L.go((K.HOME,), 0, 3_000)
    L.go((K.MOVED,), 1, 1_000)
    n = int(L.now()[2])
    a = [N.read(L, r) for r in range(n)]
    p = L.ag.parts(0)
    first = np.concatenate([p["predictor"][k].ravel() for k in sorted(p["predictor"])])
    assert n > 1 and np.isin(first, a[0]).all()                               # rule 0 is what Python calls his predictor
    N.write(L, 0, a[1])
    b = [N.read(L, r) for r in range(n)]
    N.write(L, 0, a[0])
    c = [N.read(L, r) for r in range(n)]
    return np.array_equal(b[0], a[1]) and all(np.array_equal(b[r], a[r]) for r in range(1, n)) and all(np.array_equal(c[r], a[r]) for r in range(n))


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as t, ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:
        jobs = [(w, s, t) for s in (4240, 4246, 4270) for w in Q.WAYS[:3]]
        R, D = dict(zip([j[:2] for j in jobs], ex.map(one, jobs))), list(ex.map(doors, (4240, 4246)))
    for s in (4240, 4246, 4270):
        old, new = json.loads((OLD / f"alone_clear_{s}.json").read_text())["exams"], R["as he is", s]
        print(s, "as in look 28:", old["home, before"] == new["exams"]["before"], old["home, 2,000 away"] == new["exams"]["2,000 away"], "| noticed", new["noticed"], "rule at the door", new["door rule"],
              "| put back changes him:", [R[w, s]["exams"]["2,000 away"] != new["exams"]["2,000 away"] for w in Q.WAYS[1:3]], "| the same until he noticed:", all(R[w, s]["noticed"] == new["noticed"] and R[w, s]["exams"].get("noticed") == new["exams"].get("noticed") for w in Q.WAYS[1:3]))
    print("reading and writing a rule:", D)
