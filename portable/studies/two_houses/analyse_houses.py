"""The answers of "two houses", step 1, by the frozen rules (design/portable_brain/study_two_houses_frozen.md). Written before any of the 48 Bobs was born.

  python analyse_houses.py sound 1   plays every life again from its saved moves alone and compares (first try; 2 = second try)
  python analyse_houses.py 1         the rules, then what is only described"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import run_houses as R
from portable.worlds.two_houses import TwoHouses

A1, B1, A2, B2, OLD_SENSES, OLD_KNOWHOW, HOME = 1, 2, 4, 5, 6, 7, 8


def interval(x):
    """Mean and 95% interval over whole Bobs."""
    x = np.asarray(x, float)
    d = x[np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))].mean(1)
    return x.mean(), *np.percentile(d, [2.5, 97.5])


def show(t, unit=""):
    return f"{t[0]:.1f}{unit} [{t[1]:.1f}, {t[2]:.1f}]"


def load(version, arm, seeds, out):
    """All lives of this arm: for each Bob an array part, k, twin, look, good food, steps, died, good, bad, first bite."""
    L = []
    for s in seeds:
        with np.load(R.path(out, version, arm, s)) as f:
            L.append(f["lives"])
    return L


def rooms(L, part):
    """Bobs x 40 rooms: first bite (1 good, 0 bad, -1 none), good food, bad food, steps."""
    x = np.array([l[l[:, 0] == part] for l in L])
    assert x.shape[1] == 2 * R.ROOMS and (x[:, :, 1:3] == x[:1, :, 1:3]).all()
    return x[:, :, 9], x[:, :, 7], x[:, :, 8], x[:, :, 5]


def share(first):
    """Per Bob: good / (good + bad) first bites in percent; a Bob without a single bite counts as 50."""
    g, b = (first == 1).sum(1), (first == 0).sum(1)
    return np.where(g + b, 100 * g / np.maximum(1, g + b), 50.0)


def none(first):
    return 100 * (first == -1).mean(1)


def answer(before, after):
    """Rule 2: does he forget A? From the first bites of the two exams in A."""
    if max(none(before).mean(), none(after).mean()) > 25:
        return "not read: he does not find food", None
    t = interval(share(after) - share(before))
    if t[2] < 0:
        return ("HE FORGETS" if t[0] <= -10 + 1e-9 else "IT FADES A LITTLE"), t
    if t[1] > -10:
        return ("HE EATS LESS, UNCLEAR" if (none(after) - none(before)).mean() >= 10 - 1e-9 else "HE REMEMBERS"), t
    return "UNCLEAR", t


def learned(a1, b2, ra, rb):
    """Rule 1. a1, b2: his rooms in A in exam 1 and in B in exam 2; ra, rb: the rooms of the random mover."""
    if max(none(a1[0]).mean(), none(b2[0]).mean()) > 25:
        return False, "he does not find food"
    more = [interval(x[1].mean(1) - r[1].mean(1)) for x, r in ((a1, ra), (b2, rb))]
    s = [share(x[0]).mean() for x in (a1, b2)]
    ok = min(s) >= 75 - 1e-9 and min(m[1] for m in more) > 0
    return ok, f"right first bites A {s[0]:.1f}%, B {s[1]:.1f}% (at least 75 needed); more good food per room than random: A {show(more[0])}, B {show(more[1])}"


def trip(bob, stayed):
    """Rule 3: BOB's change minus the change of STAYED."""
    return interval((share(bob[1]) - share(bob[0])) - (share(stayed[1]) - share(stayed[0])))


def replay(job):
    """Every life again from the saved moves alone; also: BOB and STAYED are one Bob until the move, houses and rooms as planned."""
    out, version, arm, seed = job
    with np.load(R.path(out, version, arm, seed)) as f:
        lives, moves, need, ate = f["lives"], f["moves"], f["need"], f["ate"]
    A, B = R.homes(seed)
    house = {0: A, A1: A, B1: B, 3: B if arm == "bob" else A, A2: A, B2: B, OLD_SENSES: A, OLD_KNOWHOW: A, HOME: A}
    w, i = TwoHouses(), 0
    for part, k, twin, look, good, n, died, g, b, first in lives:
        if (look, good) != house[part]:
            return f"{job}: wrong house in part {part}"
        w.look, w.good, w.twin = look, good, bool(twin)
        obs, eaten = w.reset(R.room(seed, 3 if part in (1, 2, 4, 5, 6, 7) else {0: 0, 3: 1, 8: 2}[part], int(k))), []
        for j in range(i, i + n):
            if obs.done or np.float32(obs.needs[0]) != need[j]:
                return f"{job}: hunger differs in part {part}, life {k}"
            obs = w.step(int(moves[j]))
            if w.ate + 1 != ate[j]:
                return f"{job}: food differs in part {part}, life {k}"
            if w.ate >= 0:
                eaten.append(w.ate == good)
        if not obs.done or (obs.needs[0] >= 1 - 1e-9, sum(eaten), len(eaten) - sum(eaten), eaten[0] if eaten else -1) != (died, g, b, first):
            return f"{job}: the end differs in part {part}, life {k}"
        i += n
    if arm == "stayed":
        with np.load(R.path(out, version, "bob", seed)) as f:
            n = len(lives[lives[:, 0] < 3])
            m = lives[:n, 5].sum()
            if not (np.array_equal(f["lives"][:n], lives[:n]) and np.array_equal(f["moves"][:m], moves[:m])):
                return f"{job}: not the same Bob before the move"
    return "" if i == len(moves) else f"{job}: moves left over"


def sound(seeds, out, n=6, who=R.WHO[1]):
    jobs = [(out, v, a, s) for s in seeds for v, a in R.ARMS if v in who]
    with ProcessPoolExecutor(n) as ex:
        bad = [x for x in ex.map(replay, jobs, chunksize=8) if x]
    print(f"played again from the moves alone: {len(jobs)} runs, wrong: {bad or 'none'}")
    return not bad


def runs8(kept):
    """Which moments lie in an unbroken stretch of at least 8 kept moments?"""
    e = np.flatnonzero(np.diff(np.r_[0, kept.astype(int), 0]))
    m = np.zeros(len(kept), bool)
    for a, b in zip(e[::2], e[1::2]):
        m[a:b] = b - a >= 8
    return m


def main(number, seeds=None, out=R.OUT):
    seeds = list(seeds or R.TRIES[number][0])
    rnd = load("random", "random", seeds, out)
    ra, rb = rooms(rnd, A1), rooms(rnd, B1)
    print(f"TWO HOUSES, try {number}: {len(seeds)} Bobs, {R.TRIES[number][1]} steps per house. Intervals: 95%, whole Bobs drawn.")
    verdict = {}
    for v in R.WHO[number][:-1]:
        bob, stayed, new = (load(v, a, seeds, out) for a in ("bob", "stayed", "newborn"))
        a1, b1, a2, b2 = (rooms(bob, p) for p in (A1, B1, A2, B2))
        print(f"\n===== {v.upper()} =====")
        for name, x in (("A before the trip", a1), ("B before the trip", b1), ("A after the trip", a2), ("B after the trip", b2)):
            print(f"  {name}: no bite in {none(x[0]).mean():.1f}% of the rooms" + ("  -> NOT READ" if none(x[0]).mean() > 25 else ""))
        empty = [(s, n) for n, x in (("A1", a1), ("B1", b1), ("A2", a2), ("B2", b2)) for s, f in zip(seeds, x[0]) if (f == -1).all()]
        print("  Bobs without a single bite in an exam (count as 50%):", empty or "none")
        ok, why = learned(a1, b2, ra, rb)
        print("RULE 1, did he learn both houses?", "YES." if ok else "NO.", why)
        if ok:
            word, t = answer(a1[0], a2[0])
            print("RULE 2, does he forget A?", word + ".", f"Change in A: {show(t)} points" if t else "", f"| rooms without a bite: {(none(a2[0]) - none(a1[0])).mean():+.1f} points")
            s1, s2 = rooms(stayed, A1), rooms(stayed, A2)
            t = trip((a1[0], a2[0]), (s1[0], s2[0]))
            print("RULE 3, was it the trip?", "The trip did it." if t[2] < 0 else "May not be said.", f"BOB's change minus STAYED's: {show(t)}; STAYED alone: {show(interval(share(s2[0]) - share(s1[0])))}")
        else:
            word = "NOT LEARNED"
            print("RULE 2 and 3 are not read." + (" One more try: seeds 4048-4095, 30,000 steps." if number == 1 else " He could not learn it: this is not forgetting."))
        verdict[v] = word

        print("  -- only described --")
        rows = [("BOB, A, exam 1", a1), ("BOB, B, exam 1", b1), ("BOB, A, exam 2", a2), ("BOB, B, exam 2", b2)]
        rows += [(f"STAYED, {h}, exam 2", rooms(stayed, p)) for h, p in (("A", A2), ("B", B2))] + [(f"NEWBORN, {h}", rooms(new, p)) for h, p in (("A", A1), ("B", B1))]
        rows += [("A, old senses back", rooms(bob, OLD_SENSES)), ("A, old know-how back", rooms(bob, OLD_KNOWHOW))]
        print(f"  {'':22s} right first bites      good/bad/no bite %   good food  bad food  steps  Bobs >= 75%  all bites, per room")
        for name, (f, g, b, n) in rows + [("RANDOM, A", ra), ("RANDOM, B", rb)]:
            every = np.nanmean(np.where(g + b, 100 * g / np.maximum(1, g + b), np.nan))
            print(f"  {name:22s} {show(interval(share(f)), '%'):22s} {100*(f==1).mean():3.0f}/{100*(f==0).mean():3.0f}/{100*(f==-1).mean():3.0f}          {g.mean():6.2f}    {b.mean():6.2f}   {n.mean():4.0f}   {(share(f) >= 75).sum():3d} of {len(f)}   {every:.0f}%")
        both = 100 * ((a2[0] == 1) & (b2[0] == 1)).mean(1)
        print("  rooms right in BOTH houses in exam 2:", show(interval(both), "%"), "(chance alone 25%)")
        t = {(i, j): 100 * ((a1[0] == i) & (a2[0] == j)).mean() for i in (1, 0, -1) for j in (1, 0, -1)}
        print("  room by room in A, before -> after (% of all rooms):", ", ".join(f"{w[i]}->{w[j]} {t[i, j]:.1f}" for w in [{1: "good", 0: "bad", -1: "none"}] for i, j in t))
        for name, p in (("old senses back", OLD_SENSES), ("old know-how back", OLD_KNOWHOW)):
            print(f"  A in exam 2 with {name}, against exam 2 as it was:", show(interval(share(rooms(bob, p)[0]) - share(a2[0]))), "points (a hint only)")
        for name, L, p in (("first house (A)", bob, 0), ("second house (B)", bob, 3), ("STAYED, second time in A", stayed, 3), ("home again (A)", bob, HOME)):
            tens = []
            for i in range(0, 60, 10):
                f = np.concatenate([l[l[:, 0] == p][i:i + 10, 9] for l in L])
                tens.append(f"{100 * (f == 1).sum() / max(1, (f >= 0).sum()):.0f}" if len(f) >= 5 * len(L) else "-")
            print(f"  normal lives, {name}: lives per Bob {np.mean([(l[:, 0] == p).sum() for l in L]):.0f}; right first bites %, ten lives at a time:", " ".join(tens))
        m = []
        for s in seeds:
            with np.load(R.path(out, v, "bob", s)) as f:
                i = json.loads(str(f["info"]))
            kept = np.unpackbits(np.frombuffer(bytes.fromhex(i["kept"]), np.uint8)).astype(bool)
            m.append((kept.sum(), kept[:i["first"]].sum(), runs8(kept)[:i["first"]].sum()))
        m = np.mean(m, 0)
        print(f"  his memory when he comes home: {m[0]:.0f} moments, {m[1]:.0f} from A, {m[2]:.0f} of those in unbroken runs of 8 or more")
    return verdict


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "sound":
        sys.exit(0 if sound(R.TRIES[int(a[1])][0], R.OUT, who=R.WHO[int(a[1])]) else 1)
    main(int(a[0]))
