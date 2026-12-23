"""Second version of OWN, written after seeing the first 3 of 48 Bobs of try_own.py: OWN remembered, but survived less often in Button World (60% against 88%).
In try_own.py a new body starts with an empty predictor and an empty scorer. The draft did not say how they should start; that was my choice. Here:
  copy   as own, but the new body starts with a copy of the predictor and the scorer he has already (the step counts of the learning rule start anew).
         On the first step in the new body he is exactly the EVEN Bob; from then on the two sets grow apart.
RULE, set before any copy Bob was run: a version goes on to the real test only if he keeps at least half of his school apples (as before).
If both do, the one that survives Button World more often goes on.
python try_own2.py check ; python try_own2.py run 6 ; python try_own2.py show"""
import try_own as o  # first: it sets the threads
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

o_new, FIRST = o.new_parts, o.OUT
OUT2 = Path("D:/mindlab/portable/output/try_own2.json")


def copied(ag):
    """There are two bodies here, so what he has already are the parts of body 0."""
    new = o_new(ag)
    for mine, old in zip(new, ag.mine[0]):
        for k, p in mine.params.items():
            p[...] = old.params[k]
    return new


def one(job):
    o.new_parts = copied
    _, s, out = o.one(("own", job))
    return s, out


def show(res):
    first, birth, own = json.load(open("D:/mindlab/portable/output/which_part.json")), json.load(open(o.b.OUT)), json.load(open(FIRST))
    src = {"today": {s: dict(twin=x["twin"], away=x["away"], life=x["away_life"]) for s, x in first.items()}, "even": birth["even"] | own["even"], "big": own["big"], "own": own["own"], "copy": res}
    S = sorted(set.intersection(*(set(x) for x in src.values())))
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X = {a: [np.array([x[s][e] for s in S], float) for e in ("twin", "away")] for a, x in src.items()}
    L = {a: np.array([x[s]["life"] for s in S], float) for a, x in src.items()}
    risk, ap, sv = (lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1)), (lambda x: x[..., 4].mean(-1) / (o.EXAM - 2)), (lambda x: 100 * x[..., 1].sum(-1) / x[..., 0].sum(-1))
    ci = lambda v, k=1: "[%+.*f, %+.*f]" % sum(((k, q) for q in np.nanpercentile(v, [2.5, 97.5])), ())  # noqa: E731
    print(f"{len(S)} Bobs; 95% intervals")
    for a, (p, q) in X.items():
        print(f"  {a:5s} wall {risk(p):5.1f} -> {risk(q):5.1f}, body {1000 * p[:, 3].sum() / p[:, 2].sum():5.1f} -> {1000 * q[:, 3].sum() / q[:, 2].sum():5.1f}, apples {ap(p):4.2f} -> {ap(q):4.2f} = {100 * ap(q) / ap(p):.0f}% kept {ci(100 * ap(q[D]) / ap(p[D]), 0)}, Button World {sv(L[a]):.1f}% ({int(L[a][:, 0].sum())} lives)")
    p, q = X["copy"]
    for r in ("today", "even", "big", "own"):
        P, Q = X[r]
        print(f"  copy minus {r}: after Button World wall {risk(q) - risk(Q):+.1f} {ci(risk(q[D]) - risk(Q[D]))}, apples {ap(q) - ap(Q):+.2f} {ci(ap(q[D]) - ap(Q[D]), 2)}; Button World {sv(L['copy']) - sv(L[r]):+.1f} {ci(sv(L['copy'][D]) - sv(L[r][D]))}")
    print(f"  copy, his own loss: wall {risk(q) - risk(p):+.1f} {ci(risk(q[D]) - risk(p[D]))}, apples {ap(q) - ap(p):+.2f} {ci(ap(q[D]) - ap(p[D]), 2)}")
    print("  copy after school = even after school, every Bob:", all(src["copy"][s]["twin"] == src["even"][s]["twin"] for s in S))
    k = {a: ap(X[a][1]) / ap(X[a][0]) for a in ("own", "copy")}
    good = [a for a in k if k[a] >= .5]
    print("RULE:", ", ".join(f"{a} keeps {100 * v:.1f}%" for a, v in k.items()), "| at least 50% needed | goes on:", max(good, key=lambda a: sv(L[a])) if good else "none", "" if len(S) == 48 else "(NOT ALL BOBS YET)")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        o.new_parts = copied
        o.check()
    else:
        res = json.load(open(OUT2)) if OUT2.exists() else {}
        if sys.argv[1] == "run":
            o.OUT = OUT2
            with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
                for f in as_completed([ex.submit(one, s) for s in o.w.SEEDS if str(s) not in res]):
                    s, r = f.result()
                    res[str(s)] = r
                    o.save(res)
        show(res)
