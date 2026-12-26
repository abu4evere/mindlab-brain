"""Before the lock: the runner and the analysis of the real test, tried on OLD Bobs whose results are known (no new Bob, nothing new is learned about anybody).
  python check_test.py small      12 old Bobs, 1 worker: a true record is called sound, eight broken ones are not; the void rule and all seven rules can say yes and no
  python check_test.py old 6      all 192 old Bobs of look 31: the analysis finds the numbers that look 31 found with other code; then how often each rule would pass with 720 new Bobs if these were typical"""
import json
import shutil
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

import analyse_half as A
import run_half as H

K, R, C0 = H.K, H.R, H.CAND
T = K.OUT / "check" / "test"
DAY = dict(lives=1, apples=0, steps=0, walls=0, wall_ch=1000, bites=0, bite_ch=1000, survived=1)


def old(seeds):
    """The old lives under the names of the test; random moves are made here."""
    T.mkdir(parents=True, exist_ok=True)
    for s in seeds:
        for a in (C0, "new", "today"):
            if not R.path(T, a, s).exists():
                shutil.copy(R.path(K.OUT / "trips", a, s), R.path(T, a, s))
        H.random_life(s, T, H.ROUNDS)


def broken(seed):
    """Eight ways to spoil a record. Each must be found."""
    bad = T / "bad"
    bad.mkdir(exist_ok=True)
    good = dict(np.load(R.path(T, C0, seed)))
    out = []

    def tryit(name, arm=C0, **change):
        x = {k: np.array(v) for k, v in good.items()} | change
        p = bad / "x.npz"
        np.savez_compressed(p, **x)
        out.append((name, isinstance(A.count((str(p), arm, seed, H.ROUNDS)), str)))
    m = good["moves"].copy(); m[5] = (m[5] + 1) % 3
    tryit("one move changed in school", moves=m)
    m = good["moves"].copy(); m[-3] = (m[-3] + 1) % 3
    tryit("one move changed in the last life", moves=m)
    n = good["need"].copy(); n[1000] += 1e-3
    tryit("one hunger changed", need=n)
    L = good["lives"].copy(); L[50, 4] += 1
    tryit("one apple more", lives=L)
    L = good["lives"].copy(); L[0, 3] = 1 if L[0, 3] != 1 else 2
    tryit("another end", lives=L)
    k = good["lives"][-1, 2]
    tryit("the last life is missing", lives=good["lives"][:-1], moves=good["moves"][:-k], need=good["need"][:-k])
    tryit("another Bob's name", arm="new")
    tryit("one move too many", moves=np.r_[good["moves"], 0].astype(np.uint8), need=np.r_[good["need"], 0].astype(np.float32))
    return out


def made(n=40, **better):
    """Made-up Bobs who are all alike but for a little noise; `better` changes the candidate."""
    g, S = np.random.default_rng(5), {}
    for a in (C0, "new", "today", "random"):
        S[a] = []
        for _ in range(n):
            keys = ["school", "exam0"] + [f"{q}{r}" for r in range(1, 5) for q in ("world", "exam", "home")] if a != "random" else ["exam0", "home"]
            C = {k: dict(DAY, lives=10, steps=1000 + int(g.integers(0, 20)), apples=30 + int(g.integers(0, 3)), walls=40 + int(g.integers(0, 3)), bites=70 + int(g.integers(0, 3)), survived=9) for k in keys}
            if a == C0:
                for k in C:
                    for q, v in better.items():
                        C[k][q] += v
            S[a].append(C)
    return S


def newborn_or_liar(a):
    H.run(*a, T)


def small():
    seeds = range(3000, 3012)
    old(seeds)
    S, bad = A.gather(T, H.ARMS, seeds, H.ROUNDS, 1)
    print("12 old Bobs, a true record is sound:", not bad)
    for name, found in broken(3000):
        print(f"  spoiled ({name}): found {found}")
    try:
        A.gather(T, H.ARMS, range(3000, 3200), H.ROUNDS, 1)
        print("  a missing Bob: NOT FOUND")
    except AssertionError as e:
        print("  a missing Bob:", e)
    up = dict(steps=200, apples=10, walls=-10, bites=-10)
    for name, ch in {"better in everything": up, "the same as the others": {}, "steps no better": up | {"steps": 0}, "apples no better": up | {"apples": 0}, "more walls": up | {"walls": 5}, "many more bites": up | {"bites": 30}, "dies in Button World": up | {"survived": -1}}.items():
        V = A.verdict(A.rules(A.Table(made(**ch)), C0, 4))
        print(f"  made-up Bobs, {name}: rules not passed {[k[0] for k, v in V.items() if not v] or 'none'}")
    # the void rule: a made-up newborn or liar who eats like a trained Bob
    P = T / "trialcheck"
    for name, nb, li in (("both like random moves", 0, 0), ("the liar eats well", 0, 4), ("the newborn eats well", 4, 0)):
        (P / "trial").mkdir(parents=True, exist_ok=True)
        g = np.random.default_rng(1)
        for s in range(3000, 3012):
            for w, m in (("newborn", nb), ("liar", li)):
                (P / "trial" / f"{C0}_{w}_{s}.json").write_text(json.dumps([int(x) for x in m + (g.random(22) < .3)]))
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            ok = A.controls(C0, P, list(range(3000, 3012)), S, list(seeds))
        print(f"  the void rule, {name}: {'clean' if ok else 'void'}")


def all_old(n):
    seeds = range(3000, 3192)
    old(seeds)
    S, bad = A.gather(T, H.ARMS, seeds, H.ROUNDS, n)
    print("192 old Bobs, sound:", not bad, bad[:3])
    with ProcessPoolExecutor(n) as ex:
        list(ex.map(newborn_or_liar, [(w, s) for s in range(3000, 3024) for w in ("newborn", "liar")]))
    if C0 == "here":                                         # with one body HERE and HALF are one Bob, so these must be HALF's saved ones
        print("newborns and lying hunger are the saved ones of HALF:", all(H.trial_path(T, w, s).read_text() == (K.W.OUT / "trial" / f"half_{w}_{s}.json").read_text() for s in range(3000, 3024) for w in ("newborn", "liar")))
    A.controls(C0, T, list(range(3000, 3024)), S, list(seeds))
    A.main(S, C0, H.ROUNDS)
    exam, home, world = A.parts(H.ROUNDS)
    g, k, hits, total, runs = np.random.default_rng(11), len(seeds), {}, 0, 400
    X = {a: {q: np.array([[sum(c[p][q] for p in ps) for ps in (["school"], exam, home, world)] for c in S[a]], float) for q in DAY} for a in (C0, "new", "today")}
    for _ in range(runs):                                   # a pretend test: 720 Bobs drawn from the 192, judged by the same seven rules
        i = g.integers(0, k, 720)

        class Quick(A.Table):
            def __init__(self):
                self.n, self.W = 720, g.multinomial(720, np.full(720, 1 / 720), size=1000).astype(float)

            def total(self, arm, ps, key):
                ps = [ps] if isinstance(ps, str) else list(ps)
                x = X[arm][key][i, [["school"], exam, home, world].index(ps)]
                return np.r_[x.sum(), self.W @ x]
        V = A.verdict(A.rules(Quick(), C0, H.ROUNDS))
        for r, v in V.items():
            hits[r] = hits.get(r, 0) + v
        total += all(V.values())
    print(f"\n{runs} PRETEND TESTS with 720 Bobs, if the 192 old ones were typical (old results usually shrink with new Bobs): passed in %")
    for r, h in hits.items():
        print(f"  {r:66s} {100 * h / runs:.0f}")
    print(f"  {'all seven':66s} {100 * total / runs:.0f}")


if __name__ == "__main__":
    small() if sys.argv[1] == "small" else all_old(int(sys.argv[2]))
