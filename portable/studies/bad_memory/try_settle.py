"""Fifth look, asked for by all three advisers: EVEN from birth, and the shared senses part (GRU) changes less. Spare Bobs (1400 up), a pilot, not a test.
  evenH      EVEN, and the GRU is held still from the end of school (not a real cure: somebody has to say that school is over; it shows the most one can hope for)
  evenSlow   EVEN, and the GRU learns more slowly the older he is: full speed for his first 1,000 steps, then speed x 1,000 / age. No world is named.
Only the GRU: the input layer of each body keeps learning at full speed.
python try_settle.py 7 32 ; python try_settle.py 0 32 only prints"""
import os

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402

import numpy as np  # noqa: E402

import try_cures as t  # noqa: E402
import try_from_birth as b  # noqa: E402
import which_part as w  # noqa: E402
from run_forget import EXAM  # noqa: E402

OUT = "D:/mindlab/portable/output/try_settle.json"


class Settle(t.Even):
    """pb_act is where the GRU learns (every 16 steps). An Adam step is proportional to the learning speed, so moving only a share k of the way is
    the same as learning k times as fast."""
    def __init__(self, L):
        super().__init__(L)
        self.gru, self.age, self.mode = None, 0, None

    def pb_act(self, c, body, train, *rest):
        if not train or self.gru is None:
            return self.L.pb_act(c, body, train, *rest)
        self.age += 1
        k = (0.0 if self.age > self.school else 1.0) if self.mode == "evenH" else min(1.0, 1000 / self.age)
        old = {n: a.copy() for n, a in self.gru.items()} if k < 1 else None
        loss = self.L.pb_act(c, body, train, *rest)
        if old is not None and loss >= 0:
            for n, a in self.gru.items():
                a[...] = old[n] + k * (a - old[n])
        return loss


def one(job):
    arm, seed = job
    made, real, attach = [], t.Even, b.FastAgent.attach

    def even(L):
        s = Settle(L)
        s.mode, s.school = arm, 10**9
        made.append(s)
        return s

    def att(self, body):
        s = made[0]
        s.gru = self.encoder.gru.params
        if body.n_actions != 3 and s.school == 10**9:
            s.school = s.age  # evenH: school ends when he first meets the other body
        return attach(self, body)

    t.Even, b.FastAgent.attach = even, att
    try:
        _, _, out = b.one(("even", seed))
    finally:
        t.Even, b.FastAgent.attach = real, attach
    return arm, seed, out | {"age": made[0].age}


if __name__ == "__main__":
    res = json.load(open(OUT)) if os.path.exists(OUT) else {"evenH": {}, "evenSlow": {}}
    todo = [(a, s) for s in list(w.SEEDS)[:int(sys.argv[2])] for a in res if str(s) not in res[a]]
    if int(sys.argv[1]):
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            for f in as_completed([ex.submit(one, x) for x in todo]):
                a, s, o = f.result()
                res[a][str(s)] = o
                json.dump(res, open(OUT, "w"))
    first, birth = json.load(open("D:/mindlab/portable/output/which_part.json")), json.load(open(b.OUT))
    S = sorted(set(res["evenH"]) & set(res["evenSlow"]) & set(birth["even"]))
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X, L = {}, {}
    for a in ("today", "even", "evenSlow", "evenH"):
        src = {s: (first[s] if a == "today" else (birth["even"] if a == "even" else res[a])[s]) for s in S}
        X[a] = [np.array([src[s][e] for s in S], float) for e in ("twin", "away")]
        L[a] = np.array([src[s]["away_life" if a == "today" else "life"] for s in S], float)
    risk, ap = lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1), lambda x: x[..., 4].mean(-1) / (EXAM - 2)  # noqa: E731
    ci = lambda v: "[%+.1f, %+.1f]" % tuple(np.percentile(v, [2.5, 97.5]))  # noqa: E731
    ci2 = lambda v: "[%+.2f, %+.2f]" % tuple(np.percentile(v, [2.5, 97.5]))  # noqa: E731
    sv = lambda x: 100 * x[..., 1].sum(-1) / x[..., 0].sum(-1)  # noqa: E731
    print(f"{len(S)} Bobs")
    for a, (p, q) in X.items():
        print(f"  {a:8s} after school: wall {risk(p):5.1f}, body {1000 * p[:, 3].sum() / p[:, 2].sum():5.1f}, apples {ap(p):4.2f} | after Button World: wall {risk(q):5.1f}, body {1000 * q[:, 3].sum() / q[:, 2].sum():5.1f}, "
              f"apples {ap(q):4.2f} = {100 * ap(q) / ap(p):3.0f}% kept [{np.percentile(100 * ap(q[D]) / ap(p[D]), 2.5):.0f}, {np.percentile(100 * ap(q[D]) / ap(p[D]), 97.5):.0f}] | Button World survived {sv(L[a]):.1f}%")
        for r in ("today", "even"):
            if a not in ("today", r):
                P, Q = X[r]
                print(f"           minus {r}: after Button World wall {risk(q) - risk(Q):+.1f} {ci(risk(q[D]) - risk(Q[D]))}, apples {ap(q) - ap(Q):+.2f} {ci2(ap(q[D]) - ap(Q[D]))}; after school apples {ap(p) - ap(P):+.2f} {ci2(ap(p[D]) - ap(P[D]))}; "
                      f"Button World {sv(L[a]) - sv(L[r]):+.1f} {ci(sv(L[a][D]) - sv(L[r][D]))}")
