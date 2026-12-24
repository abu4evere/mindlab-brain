"""The photo, part 1: the three decisions, by the frozen rules (design/portable_brain/study_photo_frozen.md). Written before any of the 48 old Bobs tried a way.

  python analyse_photo.py sound    plays every exam room again from its saved moves alone and compares
  python analyse_photo.py          the decisions, then what is only told"""
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import run_photo as Q
from run_photo import P, R
from analyse_houses import interval, show
from portable.worlds.two_houses import TwoHouses

FIFTH, SPREAD = 22, 20  # points of balance
MIXES, BLIND = (P.PIECES, P.HALVES), (P.ANY, P.OLDEST, P.PIECES, P.HALVES)


def shares(rows):
    """Good, bad and no first bite in A and in B, out of 100 rooms."""
    return np.array([[100 * np.mean(rows[rows[:, 5] == d][:, 9] == b) for b in (1, 0, -1)] for d in (0, 1)])


def gather(seeds, out=Q.OUT):
    """(way, amount) -> Bobs x house (A, B) x (good, bad, none). NONE has amount 0, OLD SELF too."""
    D = {}
    for s in seeds:
        r = Q.load(out, s)[0].copy()
        r[r[:, 0] == P.OLDSELF, 4] = 0
        for w, m in np.unique(r[:, [0, 4]], axis=0):
            D.setdefault((int(w), int(m)), []).append(shares(r[(r[:, 0] == w) & (r[:, 4] == m)]))
    assert {len(v) for v in D.values()} == {len(seeds)}
    return {k: np.array(v) for k, v in D.items()}


def balance(x):
    return x[..., 0] - x[..., 1]


def best(D, way):
    """The amount with the highest average balance of both houses; if equal, the smaller one."""
    v = [balance(D[way, m]).mean() for m in P.AMOUNTS]
    i = next(i for i, x in enumerate(v) if x >= max(v) - 1e-9)
    return P.AMOUNTS[i], v[i]


def brings_back(D, way, amount):
    """The two conditions of the door: at home 22 points of balance or more above NONE, and more good first bites (interval above 0)."""
    x, n = D[way, amount][:, 0], D[P.NONE, 0][:, 0]
    gain, good = interval(balance(x) - balance(n)), interval(x[:, 0] - n[:, 0])
    return bool(gain[0] >= FIFTH - 1e-9 and good[1] > 0), gain, good


def decide(D):
    a = {w: best(D, w)[0] for w in (*BLIND, P.PHOTO, P.TOLD)}
    even = P.HALVES if best(D, P.HALVES)[1] > best(D, P.PIECES)[1] + 1e-9 else P.PIECES
    a[P.SHUFFLED] = a[P.PHOTO]
    both = lambda w: balance(D[w, a[w]]).mean(1)  # noqa: E731
    lead = {w: both(P.PHOTO) - both(w) for w in (P.ANY, P.OLDEST, even, P.SHUFFLED)}
    sd = {w: float(x.std(ddof=1)) for w, x in lead.items()}
    return {"amounts": a, "even": even, "go": brings_back(D, P.PHOTO, a[P.PHOTO])[0], "told": brings_back(D, P.TOLD, a[P.TOLD])[0], "even works": brings_back(D, even, a[even])[0],
            "lead": lead, "sd": sd, "bobs": 48 if max(sd.values()) <= SPREAD + 1e-9 else 96}


def replay(job):
    """Every exam room again from its saved moves alone."""
    out, seed, amounts = job
    rows, moves, *_ = Q.load(out, seed)
    w, at, H = TwoHouses(), 0, R.homes(seed)
    for r in rows:
        d, t, k, n, first = map(int, r[5:])
        (w.look, w.good), w.twin = H[d], bool(t)
        o, bite = w.reset(R.room(seed, 3, k)), -1
        for a in moves[at:at + n]:
            if o.done or bite >= 0:
                return f"{seed}: a room goes on after its end"
            o = w.step(int(a))
            if w.ate >= 0:
                bite = int(w.ate == w.good)
        if bite != first or not (o.done or bite >= 0):
            return f"{seed}: another first bite"
        at += n
    plan = {(w, m): 160 if w == P.SHUFFLED else 40 for w in range(1, 9) for m in amounts} | {(P.NONE, 0): 40, (P.OLDSELF, 0): 40}
    r = rows.copy()
    r[r[:, 0] == P.OLDSELF, 4] = 0
    for (w, m), n in plan.items():
        for d in (0, 1):
            x = r[(r[:, 0] == w) & (r[:, 4] == m) & (r[:, 5] == d)]
            if len(x) != n or (np.unique(x[:, 6:8], axis=0, return_counts=True)[1] != n // 40).any():
                return f"{seed}: not every room was played as planned by {P.WAYS[w]}"
    return "" if at == len(moves) and len(r) == 2 * sum(plan.values()) else f"{seed}: something is left over"


def sound(seeds, out=Q.OUT, n=6):
    with ProcessPoolExecutor(n) as ex:
        bad = [x for x in ex.map(replay, [(out, s, P.AMOUNTS) for s in seeds]) if x]
    print(f"every exam room played again from its moves alone: {len(seeds)} Bobs, wrong: {bad or 'none'}")
    return not bad


def right_twice(seeds, out, a):
    """Rooms right in both houses, out of 100: blind ways by the same copy; PHOTO with that room's photo in each house; the same copy of PHOTO in its own and in the other house."""
    X = {w: [] for w in (P.NONE, *BLIND, P.PHOTO, P.WRONG)}
    for s in seeds:
        r = Q.load(out, s)[0]
        ok = {tuple(map(int, x[[0, 4, 1, 2, 3, 5, 6, 7]])): x[9] == 1 for x in r if x[0] in X}
        for w in X:
            m = 0 if w == P.NONE else a[P.PHOTO] if w == P.WRONG else a[w]
            if w == P.WRONG:
                v = [ok[P.PHOTO, m, d, t, k, d, t, k] and ok[P.WRONG, m, d, t, k, 1 - d, t, k] for d in (0, 1) for t in (0, 1) for k in range(R.ROOMS)]
            else:
                who = lambda d, t, k: (d, t, k) if w == P.PHOTO else (-1, -1, k)  # noqa: E731, B023
                v = [ok[(w, m, *who(0, t, k), 0, t, k)] and ok[(w, m, *who(1, t, k), 1, t, k)] for t in (0, 1) for k in range(R.ROOMS)]
            X[w].append(100 * np.mean(v))
    return X


def main(seeds=Q.SEEDS, out=Q.OUT, step1=R.OUT):
    seeds = list(seeds)
    D = gather(seeds, out)
    d = decide(D)
    a, home = d["amounts"], []
    for s in seeds:
        with np.load(R.path(step1, "today", "bob", s)) as f:
            l = f["lives"][f["lives"][:, 0] == 1]
        home.append(100 * ((l[:, 9] == 1).mean() - (l[:, 9] == 0).mean()))
    before = np.mean(home)
    print(f"THE PHOTO, part 1: {len(seeds)} old Bobs. Balance = good minus bad first bites, out of 100 rooms. Intervals: 95%, whole Bobs drawn.\n")
    print("1. WHICH AMOUNT? average balance of both houses after 1,000 / 4,000 / 16,000 moments")
    for w in (*BLIND, P.PHOTO, P.TOLD):
        print(f"   {P.WAYS[w]:12s}", " / ".join(f"{balance(D[w, m]).mean():6.1f}" for m in P.AMOUNTS), f"  -> {a[w]:,}")
    print(f"   the better form of EVEN: {P.WAYS[d['even']]}\n")
    print("2. DO WE GO ON?", "YES." if d["go"] else "NO.")
    for w in (P.PHOTO, P.TOLD, d["even"]):
        ok, gain, good = brings_back(D, w, a[w])
        print(f"   {P.WAYS[w]:12s} with {a[w]:6,}: at home above NONE: balance {show(gain)} (22 needed), good first bites {show(good)} (interval above 0 needed) -> {'yes' if ok else 'no'}")
    if not d["go"]:
        print("   Why:", "TOLD works, so his photo is too blurred." if d["told"] else "TOLD fails too: reliving does not bring home back in this Bob.", "EVEN passes: a study of its own." if d["even works"] else "")
    print("\n3. HOW MANY NEW BOBS?", d["bobs"])
    for w, x in d["lead"].items():
        print(f"   PHOTO minus {P.WAYS[w]:12s} average of both houses {show(interval(x))}, standard deviation {d['sd'][w]:.1f}")
    print("\n-- only told; part 1 proves nothing --")
    print(f"   balance at home before the trip {before:.1f}, now (NONE) {balance(D[P.NONE, 0])[:, 0].mean():.1f}")
    print(f"   {'':12s}  amount   at home: balance          good/bad/none    in B: balance             good/bad/none   Bobs better than NONE at home")
    none = balance(D[P.NONE, 0])
    for w in range(10):
        for m in ((0,) if w in (P.NONE, P.OLDSELF) else P.AMOUNTS):
            x, star = D[w, m], "*" if a.get(P.PHOTO if w == P.WRONG else w) == m else " "
            print(f"   {P.WAYS[w]:12s} {m:7,}{star}", "  ".join(f"{show(interval(balance(x)[:, h])):24s} {x[:, h, 0].mean():3.0f}/{x[:, h, 1].mean():3.0f}/{x[:, h, 2].mean():3.0f}  " for h in (0, 1)), f"{(balance(x)[:, 0] > none[:, 0]).sum():3d}")
    rnd = []
    for s in seeds:
        with np.load(R.path(step1, "random", "random", s)) as f:
            rnd.append([[100 * (f["lives"][f["lives"][:, 0] == p][:, 9] == b).mean() for b in (1, 0, -1)] for p in (1, 2)])
    rnd = np.array(rnd)
    print("   RANDOM moves        ", "  ".join(f"{show(interval(balance(rnd)[:, h])):24s} {rnd[:, h, 0].mean():3.0f}/{rnd[:, h, 1].mean():3.0f}/{rnd[:, h, 2].mean():3.0f}  " for h in (0, 1)))
    print("   (WRONG PHOTO: the room stands in the house named above, the photo was of the other house. * = the chosen amount)")
    x = balance(D[P.PHOTO, a[P.PHOTO]])[:, 0]
    print(f"   at home alone, PHOTO minus SHUFFLED {show(interval(x - balance(D[P.SHUFFLED, a[P.PHOTO]])[:, 0]))}, minus OLD SELF {show(interval(x - balance(D[P.OLDSELF, 0])[:, 0]))}, minus TOLD {show(interval(x - balance(D[P.TOLD, a[P.TOLD]])[:, 0]))}")
    print(f"   the same copy in the other house, against NONE there: photo of home, played in B {show(interval(balance(D[P.WRONG, a[P.PHOTO]])[:, 1] - none[:, 1]))}; photo of B, played at home {show(interval(balance(D[P.WRONG, a[P.PHOTO]])[:, 0] - none[:, 0]))}")
    print("   rooms right in both houses:", ", ".join(f"{'the same copy of PHOTO' if w == P.WRONG else P.WAYS[w]} {np.mean(v):.1f}%" for w, v in right_twice(seeds, out, a).items()), "(chance alone 25%)")
    I = [Q.load(out, s) for s in seeds]
    print("   picked runs from home:", ", ".join(f"{P.WAYS[w]}{' ' + 'AB'[h] if h >= 0 else ''} {np.mean([np.mean(i[3][(i[2][:, 0] == w) & (i[2][:, 1] == h)] < i[4]['first']) for i in I]):.2f}" for w, h in [(w, -1) for w in BLIND] + [(P.PHOTO, 0), (P.PHOTO, 1), (P.TOLD, 0), (P.TOLD, 1)]))
    return d


if __name__ == "__main__":
    if sys.argv[1:] == ["sound"]:
        sys.exit(0 if sound(list(Q.SEEDS)) else 1)
    main()
