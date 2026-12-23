"""Is it the own know-how, or only a bigger brain? (Council, round 2: BIG with refreshed memories was never tried.) On the same 96 spare Bobs as try_again.py (1900-1995), from birth.
  b_fresh   everything shared, 73 inner cells, so as many numbers as NEW has for two bodies; relives evenly and refreshes (EVEN + FRESH)
  e_fresh   everything shared, 32 inner cells, relives evenly and refreshes; described only
The other arms (today, even, own, o_fresh = NEW) are read from try_again.json; nothing is run again and nothing in the brain is new: these are the switches of try_own.py and try_relive.py together.
THE RULE, committed before any of these Bobs is born. BIG + FRESH does "as well as NEW" if both hold:
  (a) he passes what NEW had to pass: at least half of his own school apples kept, and at least half of what TODAY eats after school;
  (b) his apples after Button World are on average at least 90% of NEW's.
Then draft v4 proposes BIG + FRESH, because one shared brain is simpler, closer to one brain for every body, and does not grow with every new body; NEW becomes the arm to compare with.
Otherwise NEW stays the candidate and BIG + FRESH the control. "NEW is better than a bigger shared brain" may be said here only if NEW minus BIG + FRESH, apples after Button World, has its whole 95% interval above 0.
python try_big_fresh.py check ; python try_big_fresh.py run 6 96 ; python try_big_fresh.py show"""
import try_relive as r  # first: it sets the threads
import json  # noqa: E402
import sys  # noqa: E402
from concurrent.futures import ProcessPoolExecutor, as_completed  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

import try_again as ta  # noqa: E402

o, OUT, OLD = r.o, Path("D:/mindlab/portable/output/try_big_fresh.json"), Path("D:/mindlab/portable/output/try_again.json")
ARMS = {"e_fresh": ("even", 1), "b_fresh": ("big", 1), "big": ("big", 0)}  # `big` only for the check
ORDER = ("today", "even", "own", "e_fresh", "b_fresh", "o_fresh")


def switch(fresh):
    """The copy of the engine that can refresh; the switch survives o.one, which sets up the copy once more."""
    r.pilot(0, fresh)
    o.DIR = r.DIR
    real = o.pilot
    if not getattr(real, "wrapped", False):
        def again(kind):
            real(kind)
            o.engine.lib().pb_relive(0, again.fresh)
        again.wrapped, o.pilot = True, again
    o.pilot.fresh = fresh


def one(job):
    arm, seed = job
    kind, fresh = ARMS[arm]
    switch(fresh)
    _, _, out = o.one((kind, seed))
    return arm, seed, out


def check():
    """1 the arms run through this file are the arms of before; 2 BIG + FRESH in C++ is BIG + FRESH in the slow Python brain."""
    old = {"big": json.load(open("D:/mindlab/portable/output/try_own.json"))["big"], "e_fresh": json.load(open("D:/mindlab/portable/output/try_relive.json"))["e_fresh"]}
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex:
        for a, _, x in ex.map(one, [(a, 1401) for a in old]):
            y = old[a]["1401"]
            print(a, "the same as before:", x["twin"] == y["twin"] and x["away"] == y["away"], "numbers", x["numbers"])

    def life(cls, fresh, steps=(150, 260, 90)):
        switch(fresh)
        o.pilot("big")
        ag, rows, worlds = cls(o.Config(), np.random.default_rng(3)), [], [o.SnakeWorld(life=60), o.ButtonWorld()]
        ag.run, ag.fresh = 0, fresh
        for k, n in enumerate(steps):
            wd = worlds[k % 2]
            ag.attach(wd)
            obs, j = o.check_obs(wd.reset(o.board(3, 0, k)), wd), 0
            for _ in range(n):
                a = ag.act(obs)
                nxt = o.check_obs(wd.step(a), wd)
                ag.learn(obs, a, nxt)
                rows.append((a, ag.region or 0, ag.last_err_m, ag.last_lp_sig, *ag.z, *ag.h_slow))
                obs = nxt
                if obs.done:
                    j += 1
                    obs = o.check_obs(wd.reset(o.board(3, 1 + k, j)), wd)
        return ag, np.array(rows)

    o.new_parts, base = (lambda ag: ag.mine[0]), None  # the slow brain with parts per body, but every body gets the very same ones: shared
    for fresh in (0, 1):
        (f, x), (s, y) = life(o.FastAgent, fresh), life(r.Slow, fresh)
        d = max(np.abs(p.params[k] - q.params[k]).max() for p, q in ((f.model, s.model), (f.value, s.value), (f.encoder.gru, s.encoder.gru), *((f._bundles[i].head, s._bundles[i].head) for i in f._bundles)) for k in p.params)
        base = x if base is None else base
        print(f"big, fresh {fresh}: same choices {np.array_equal(x[:, :2], y[:, :2])}, largest difference in codes {np.nanmax(np.abs(x - y)):.1e}, in weights {d:.1e}, inner cells {f.model.params['lin_o.W'].shape}"
              f" | different from no refreshing: {not np.array_equal(x, base, equal_nan=True)}")


def show(new):
    R = {a: x for a, x in (json.load(open(OLD)) | new).items() if x}
    names = [a for a in ORDER if a in R]
    S = sorted(set.intersection(*(set(R[a]) for a in names)))
    if not S:
        return print("no Bob has finished every version yet")
    D = np.random.default_rng(0).integers(0, len(S), (10_000, len(S)))
    X = {a: [np.array([R[a][s][e] for s in S], float) for e in ("twin", "away")] for a in names}
    L = {a: np.array([R[a][s]["life"] for s in S], float) for a in names}
    risk, bite = (lambda x: 1000 * x[..., 1].sum(-1) / x[..., 0].sum(-1)), (lambda x: 1000 * x[..., 3].sum(-1) / x[..., 2].sum(-1))
    ap, sv = (lambda x: x[..., 4].mean(-1) / (o.EXAM - 2)), (lambda x: 100 * x[..., 1].sum(-1) / x[..., 0].sum(-1))
    ci = lambda v, k=1: "[%+.*f, %+.*f]" % sum(((k, q) for q in np.nanpercentile(v, [2.5, 97.5])), ())  # noqa: E731
    kept = lambda x, d=slice(None): 100 * ap(x[1][d]) / ap(x[0][d])  # noqa: E731
    print(f"{len(S)} Bobs; 95% intervals")
    for a in names:
        p, q = X[a]
        print(f"  {a:8s} wall {risk(p):5.1f} -> {risk(q):5.1f}, body {bite(p):5.1f} -> {bite(q):5.1f}, apples {ap(p):4.2f} -> {ap(q):4.2f} = {kept(X[a]):.1f}% kept {ci(kept(X[a], D), 0)}, "
              f"{100 * ap(q) / ap(X['today'][0]):.1f}% of today's school apples, Button World {sv(L[a]):.1f}%")
    for a, z in (("b_fresh", "today"), ("e_fresh", "today"), ("b_fresh", "e_fresh"), ("o_fresh", "e_fresh"), ("o_fresh", "b_fresh"), ("own", "b_fresh")):
        if a in X and z in X:
            (p, q), (P, Q) = X[a], X[z]
            print(f"  {a} minus {z}: after school apples {ap(p) - ap(P):+.2f} {ci(ap(p[D]) - ap(P[D]), 2)} | after Button World apples {ap(q) - ap(Q):+.2f} {ci(ap(q[D]) - ap(Q[D]), 2)}, wall {risk(q) - risk(Q):+.1f} {ci(risk(q[D]) - risk(Q[D]))}, "
                  f"body {bite(q) - bite(Q):+.1f} {ci(bite(q[D]) - bite(Q[D]))} | kept {kept(X[a]) - kept(X[z]):+.1f} {ci(kept(X[a], D) - kept(X[z], D))} | Button World {sv(L[a]) - sv(L[z]):+.1f} {ci(sv(L[a][D]) - sv(L[z][D]))}")
    if len(S) == len(ta.SEEDS) and "b_fresh" in X:
        a1, a2, b1 = kept(X["b_fresh"]), 100 * ap(X["b_fresh"][1]) / ap(X["today"][0]), 100 * ap(X["b_fresh"][1]) / ap(X["o_fresh"][1])
        lo = np.percentile(ap(X["o_fresh"][1][D]) - ap(X["b_fresh"][1][D]), 2.5)
        print(f"RULE: keeps {a1:.1f}% (50 needed), {a2:.1f}% of today's school apples (50 needed), {b1:.1f}% of NEW's apples after Button World (90 needed):",
              "BIG + FRESH does as well: draft v4 proposes the shared brain" if min(a1, a2) >= 50 and b1 >= 90 else "NEW stays the candidate", "|", "NEW is better than a bigger shared brain" if lo > 0 else "whether NEW is better is not settled here")


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    else:
        R = json.load(open(OUT)) if OUT.exists() else {"b_fresh": {}, "e_fresh": {}}
        if sys.argv[1] == "run":
            o.OUT = OUT
            with ProcessPoolExecutor(int(sys.argv[2]), max_tasks_per_child=1) as ex:
                for f in as_completed([ex.submit(one, (a, s)) for s in list(ta.SEEDS)[:int(sys.argv[3])] for a in R if str(s) not in R[a]]):
                    a, s, x = f.result()
                    R[a][str(s)] = x
                    o.save(R)
        show(R)
