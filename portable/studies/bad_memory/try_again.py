"""Does it hold on Bobs nobody has looked at? Seven versions were tried on the same 48 spare Bobs (EVEN+SLOW, EVEN+HELD, OWN, BIG, COPY, and two repairs of reliving),
so the best of them looks better than it is. Here TODAY, EVEN, OWN and OWN with the repaired reliving (O_FRESH) on 96 new spare Bobs (1900-1995), from birth.
Nothing in the brain is changed since try_relive.py. Written and committed before any of these Bobs is born.
THE RULE: a version goes on to the draft of the real test only if it keeps at least half of its school apples here (all 96, mean after Button World / mean after school)
AND eats after Button World at least half of what TODAY eats after school. (The second half was added at 04:08 on 23 Dec, still before any of these Bobs was born: the last two repairs
showed that a version can `keep` more only because its school was worse. It makes the rule stricter, never looser.)
If both OWN and O_FRESH do, the simpler one (OWN) goes on, unless O_FRESH minus OWN in apples after Button World has its whole 95% interval above 0. If neither does, no cure is proposed.
python try_again.py run 6 96 ; python try_again.py show"""
import try_relive as r  # first: it sets the threads
import ctypes as C  # noqa: E402
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

o, OUT, SEEDS = r.o, Path("D:/mindlab/portable/output/try_again.json"), range(1900, 1996)
ARMS = ("today", "even", "own", "o_fresh")


def one(job):
    arm, seed = job
    r.pilot(0, int(arm == "o_fresh"))
    o.DIR = r.DIR
    real = o.pilot
    o.pilot = lambda kind: (real(kind), o.engine.lib().pb_relive(0, int(arm == "o_fresh")))[0]  # the switch survives o.one, which sets up the copy once more
    if arm == "today":
        o.b.t.Even = lambda L: L  # no even draws: today's Bob
    _, _, out = o.one(("own" if arm == "o_fresh" else "even" if arm == "today" else arm, seed))
    return arm, seed, out


def show(R):
    S = sorted(set.intersection(*(set(R[a]) for a in ARMS)))
    if not S:
        return print("no Bob has finished every version yet")
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X = {a: [np.array([R[a][s][e] for s in S], float) for e in ("twin", "away")] for a in ARMS}
    L = {a: np.array([R[a][s]["life"] for s in S], float) for a in ARMS}
    risk, ap, sv = (lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1)), (lambda x: x[..., 4].mean(-1) / (o.EXAM - 2)), (lambda x: 100 * x[..., 1].sum(-1) / x[..., 0].sum(-1))
    ci = lambda v, k=1: "[%+.*f, %+.*f]" % sum(((k, q) for q in np.nanpercentile(v, [2.5, 97.5])), ())  # noqa: E731
    print(f"{len(S)} new Bobs; 95% intervals")
    for a, (p, q) in X.items():
        print(f"  {a:8s} wall {risk(p):5.1f} -> {risk(q):5.1f}, body {1000 * p[:, 3].sum() / p[:, 2].sum():5.1f} -> {1000 * q[:, 3].sum() / q[:, 2].sum():5.1f}, apples {ap(p):4.2f} -> {ap(q):4.2f} = {100 * ap(q) / ap(p):.1f}% kept {ci(100 * ap(q[D]) / ap(p[D]), 0)}, Button World {sv(L[a]):.1f}%")
        for z in ARMS[:ARMS.index(a)]:
            P, Q = X[z]
            print(f"           minus {z:6s}: after school apples {ap(p) - ap(P):+.2f} {ci(ap(p[D]) - ap(P[D]), 2)}, wall {risk(p) - risk(P):+.1f} {ci(risk(p[D]) - risk(P[D]))} | after Button World apples {ap(q) - ap(Q):+.2f} {ci(ap(q[D]) - ap(Q[D]), 2)}, wall {risk(q) - risk(Q):+.1f} {ci(risk(q[D]) - risk(Q[D]))}"
                  f" | Button World {sv(L[a]) - sv(L[z]):+.1f} {ci(sv(L[a][D]) - sv(L[z][D]))}")
    if len(S) == len(SEEDS):
        k = {a: min(ap(X[a][1]) / ap(X[a][0]), ap(X[a][1]) / ap(X["today"][0])) for a in ARMS}  # both halves of the rule
        print("apples after Button World as a share of today's school apples:", {a: f"{100 * ap(X[a][1]) / ap(X['today'][0]):.1f}%" for a in ARMS})
        lo = np.percentile(ap(X["o_fresh"][1][D]) - ap(X["own"][1][D]), 2.5)
        go = "o_fresh" if k["o_fresh"] >= .5 and (k["own"] < .5 or lo > 0) else "own" if k["own"] >= .5 else None
        print("RULE:", f"{go} goes on to the draft of the real test" if go else "neither keeps half; no cure is proposed")


if __name__ == "__main__":
    if sys.argv[1] == "same":  # the arms here are the arms of before: one old Bob each
        old = {"today": json.load(open("D:/mindlab/portable/output/which_part.json")), "own": json.load(open("D:/mindlab/portable/output/try_own.json"))["own"], "o_fresh": json.load(open("D:/mindlab/portable/output/try_relive.json"))["o_fresh"]}
        with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex:
            for a, _, x in ex.map(one, [(a, 1401) for a in old]):
                y = old[a]["1401"]
                print(a, "the same as before:", x["twin"] == y["twin"] and x["away"] == y["away"])
        sys.exit()
    R = json.load(open(OUT)) if OUT.exists() else {a: {} for a in ARMS}
    if sys.argv[1] == "run":
        o.OUT = OUT
        with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(one, (a, s)) for s in SEEDS[:int(sys.argv[3])] for a in ARMS if str(s) not in R[a]]):
                a, s, x = f.result()
                R[a][str(s)] = x
                o.save(R)
    show(R)
