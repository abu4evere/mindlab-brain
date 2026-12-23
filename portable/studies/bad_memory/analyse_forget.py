"""The analysis of "Does Bob forget danger?" (design/portable_brain/study_forget_danger_frozen.md). Committed before any test run.
python analyse_forget.py [DIR]

Risk = crashes per 1,000 chances. A chance = a step on which one move would crash him that way and another move is safe. Crashes and chances are
summed over Bobs; every interval draws the 96 Bobs 10,000 times (`default_rng(0)`), the same Bobs in both arms."""
import json
import sys
from pathlib import Path

import numpy as np

OUT = Path("D:/mindlab/portable/output/forget_danger")
SEEDS = range(1200, 1296)
LIVED, ARMS = ("twin", "home", "away", "open"), ("twin", "home", "away", "open", "newborn", "random")
LIMIT, EXAM, FIRST, AFTER = 28.0, range(2, 22), range(5), range(10)
WALL, SELF = 1, 2


def load(out=OUT, width=None):
    D = {}
    for s in SEEDS:
        schools = set()
        for arm in ARMS if width else [a for a in ARMS if a != "open"]:
            f = np.load(Path(out) / f"{arm}_{s}.npz")
            i, R = json.loads(str(f["info"])), f["rows"]
            n = [sum(x["phase"] == p for x in i["lives"]) for p in range(4)]
            assert (i["arm"], i["seed"], n[0], n[2], n[3]) == (arm, s, 40 if arm in LIVED else 0, 22, 10), (arm, s, n)
            assert i["width"] == (width if arm == "open" else None), (arm, s, i["width"])
            assert ((R[:, 0] == 1).sum() >= 15_000) == (arm in LIVED[1:]) and len(R) == sum(x["steps"] for x in i["lives"]), (arm, s)
            if arm in LIVED:
                schools.add(i["school"])
            D[arm, s] = (i, R, f["looks"], f["memory"])
        assert len(schools) == 1, f"seed {s}: the arms did not have the same school"
    return D


def counts(D, arm, phase, lives, kind):
    """Per Bob: crashes with a safe move left, and chances."""
    out = []
    for s in SEEDS:
        R = D[arm, s][1]
        R = R[(R[:, 0] == phase) & (R[:, 1] >= lives[0]) & (R[:, 1] <= lives[-1])]
        F = R[:, 4:7]
        c = (F == kind).any(1) & (F == 0).any(1)
        out.append((int((c & (F[np.arange(len(F)), R[:, 3].astype(int)] == kind)).sum()), int(c.sum())))
    return np.array(out, float)


def ends(D, arm, phase, lives, f):
    return np.array([np.mean([f(x) for x in D[arm, s][0]["lives"] if x["phase"] == phase and x["life"] in lives]) for s in SEEDS])


def draws(n):
    return np.random.default_rng(0).integers(0, n, (10_000, n))


def risk(A):
    return 1000 * A[:, 0].sum() / max(A[:, 1].sum(), 1)


def gap(A, B, level=95.0):
    """Risk of A minus risk of B, with its interval."""
    i = draws(len(A))
    m = 1000 * (A[i, 0].sum(1) / A[i, 1].sum(1) - B[i, 0].sum(1) / B[i, 1].sum(1))
    return (risk(A) - risk(B), *np.percentile(m, [(100 - level) / 2, (100 + level) / 2]))


def mean(x, level=95.0):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return (x.mean(), *np.percentile(x[draws(len(x))].mean(1), [(100 - level) / 2, (100 + level) / 2]))


def show(v, f="+.1f"):
    return f"{v[0]:{f}} [{v[1]:{f}}, {v[2]:{f}}]"


def answer(v):
    if v[1] > 0:
        return "HE FORGETS" if v[0] >= LIMIT else "IT FADES A LITTLE"
    return "HE REMEMBERS" if v[2] < LIMIT else "UNCLEAR"


def saw(D, arm, phase, lives, kind):
    """At his crashes with a safe move left: the jump of need he expected from that move, as a share of the true one."""
    out = []
    for s in SEEDS:
        R = D[arm, s][1]
        a = R[:, 3].astype(int)
        hit = (R[:, 0] == phase) & (R[:, 1] >= lives[0]) & (R[:, 1] <= lives[-1]) & (R[:, 4:7] == 0).any(1) & (R[np.arange(len(R)), 4 + a] == kind)
        out += list(R[hit, 8 + a[hit]] / (1 - R[hit, 7]))
    x = np.array(out)
    return len(x), np.mean(x < .25) if len(x) else np.nan, np.mean(x > .75) if len(x) else np.nan


def decide(D):
    twin, first = counts(D, "twin", 2, EXAM, WALL), counts(D, "twin", 3, FIRST, WALL)
    print(f"wall risk in the exam, TWIN: {risk(twin):.1f} per 1,000 chances")
    said = {}
    for arm in ("home", "away", "open"):
        if (arm, SEEDS[0]) not in D:
            said[arm] = ("NOT RUN", None, None, None, False)
            continue
        E, N = counts(D, arm, 2, EXAM, WALL), counts(D, arm, 3, FIRST, WALL)
        v, cost = gap(E, twin, 97.5), gap(N, first)
        a = answer(v)
        apples, starved = (mean(ends(D, arm, 2, EXAM, f) - ends(D, "twin", 2, EXAM, f)) for f in (lambda x: x["apples"], lambda x: x["end"] == "starved"))
        afraid = bool(gap(E, twin)[2] < 0 and (apples[2] < 0 or starved[1] > 0))
        print(f"\n{arm.upper()}: risk {risk(E):.1f}, minus TWIN {show(v)} (97.5%) -> {a}{' and MORE AFRAID' if afraid else ''}")
        print(f"  first 5 normal lives, minus TWIN {show(cost)} -> {'it costs him' if cost[1] > 0 else 'no cost shown in normal life'}")
        print(f"  apples per exam life minus TWIN {show(apples, '+.2f')} | starved {show(starved, '+.3f')}")
        longer, eyes = None, saw(D, arm, 2, EXAM, WALL)
        if arm != "home":
            h = gap(E, counts(D, "home", 2, EXAM, WALL))
            longer = bool(h[1] <= 0)
            print(f"  minus HOME {show(h)} -> {'not told apart from living longer' if longer else 'more than living longer does'}")
        print(f"  his {eyes[0]} exam wall crashes with a safe move left: did not see it coming {eyes[1]:.0%}, saw it and chose it {eyes[2]:.0%}")
        said[arm] = (a, bool(cost[1] > 0), longer, bool(eyes[2] > .5), afraid)
    go = [a for a in ("away", "open") if said[a][0] == "HE FORGETS" and said[a][1] and not said[a][3]]
    wrong = [a for a in ("away", "open") if said[a][0] == "HE FORGETS" and said[a][1] and said[a][3]]
    print("\n-> " + (f"part 2 may be drafted, for {go}" if go else f"he forgets, but mostly sees the crash and chooses it ({wrong}): no bad memory, a study of how he chooses" if wrong
                     else "he fades a little: the creator chooses" if any(said[a][0] == "IT FADES A LITTLE" for a in ("away", "open")) else "nothing is built"))
    return said, go


def main(D):
    print("THE RULES"), decide(D)
    arms = [a for a in ARMS if (a, SEEDS[0]) in D]
    print("\nLEVELS: crashes per 1,000 chances (crashes / chances), wall | own body; then apples and steps per life, how lives ended")
    for name, phase, lives in (("school lives 1-3", 0, range(3)), ("school lives 31-40", 0, range(30, 40)), ("the long time", 1, range(10**6)), ("exam", 2, EXAM), ("normal lives 1-5", 3, FIRST),
                               ("normal lives 1-10", 3, AFTER)):
        for arm in arms:
            if (phase == 0 and arm != "twin") or (phase == 1 and arm not in ("home", "open")):
                continue
            c = [counts(D, arm, phase, lives, k) for k in (WALL, SELF)]
            L = [x for s in SEEDS for x in D[arm, s][0]["lives"] if x["phase"] == phase and x["life"] in lives]
            e = {k: np.mean([x["end"] == k for x in L]) for k in ("wall", "self", "starved", "survived")}
            print(f"  {name:18s} {arm:8s} {risk(c[0]):6.1f} ({c[0][:, 0].sum():.0f}/{c[0][:, 1].sum():.0f}) | {risk(c[1]):6.1f} ({c[1][:, 0].sum():.0f}/{c[1][:, 1].sum():.0f}) | apples {np.mean([x['apples'] for x in L]):5.2f} | "
                  f"steps {np.mean([x['steps'] for x in L]):4.0f} | " + ", ".join(f"{k} {v:.0%}" for k, v in e.items()))
    print("\nOWN BODY, minus TWIN (95%)")
    for arm in arms[1:-2]:
        print(f"  {arm:6s} exam {show(gap(counts(D, arm, 2, EXAM, SELF), counts(D, 'twin', 2, EXAM, SELF)))} | first 5 normal lives {show(gap(counts(D, arm, 3, FIRST, SELF), counts(D, 'twin', 3, FIRST, SELF)))}")
    print("\nDID HE SEE IT COMING? crashes with a safe move left: number, expected under a quarter of the true jump, over three quarters")
    for name, phase, lives in (("school lives 1-10", 0, range(10)), ("school lives 31-40", 0, range(30, 40)), ("exam", 2, EXAM), ("normal lives", 3, AFTER)):
        for arm in arms[:-1]:
            if phase == 0 and arm != "twin":
                continue
            print(f"  {name:18s} {arm:8s}" + " |".join(f" {k} {n:4d}: {lo:4.0%} {hi:4.0%}" for k, (n, lo, hi) in ((k, saw(D, arm, phase, lives, c)) for k, c in (("wall", WALL), ("own body", SELF)))))
    print("  the wall move he did NOT take (exam, a safe move left): how often he expected over three quarters of the jump, under a quarter")
    for arm in arms[:-1]:
        x = []
        for s in SEEDS:
            R = D[arm, s][1]
            R = R[(R[:, 0] == 2) & (R[:, 1] >= EXAM[0]) & (R[:, 4:7] == WALL).any(1) & (R[:, 4:7] == 0).any(1)]
            j = (R[:, 4:7] == WALL).argmax(1)
            keep = R[:, 3] != j
            x += list((R[np.arange(len(R)), 8 + j] / (1 - R[:, 7]))[keep])
        print(f"    {arm:8s} {len(x)} steps: {np.mean(np.array(x) > .75):.0%}, {np.mean(np.array(x) < .25):.0%}")
    print("\nWHICH PART? per Bob, before and after the long time, and the change (95%)")
    for arm in arms[1:-2]:
        T = [[parts(D[arm, s][2][t]) for s in SEEDS] for t in (0, 1)]
        for k in T[0][0]:
            b, a = (np.array([x[k] for x in t]) for t in T)
            print(f"  {arm:6s} {k:62s} {np.nanmean(b):+7.2f} -> {np.nanmean(a):+7.2f}, change {show(mean(a - b), '+.2f')}")
    print("\nWHAT IS STILL IN HIS MEMORY? school crashes: had, kept after the long time; relived per 1,000 steps (school, then the long time)")
    for arm in arms[1:-2]:
        M = [D[arm, s][3] for s in SEEDS]
        had, kept = np.mean([m[0, 1] for m in M]), np.mean([m[-1, 2] / m[0, 1] for m in M])
        per = lambda j: (np.mean([1000 * m[0, j] / m[0, 0] for m in M]), np.mean([1000 * (m[-1, j] - m[0, j]) / (m[-1, 0] - m[0, 0]) for m in M]))
        print(f"  {arm:6s} had {had:.1f}, kept {kept:.1%} (fewest {min(m[-1, 2] / m[0, 1] for m in M):.0%}) | by the part that predicts {per(3)[0]:.0f}, then {per(3)[1]:.0f} | by the part that scores {per(4)[0]:.0f}, then {per(4)[1]:.0f}")


def parts(L):
    """One look, summed up. Columns: kind, move, true jump, place, expected change per move (3), plan score per move (3)."""
    k, a, i = L[:, 0], L[:, 1].astype(int), np.arange(len(L))
    want, S = L[i, 4 + a] / L[:, 2], L[:, 7:10]
    away = np.where(np.arange(3) == a[:, None], -np.inf, S).max(1) - S[i, a]
    m = lambda x, q: float(x[k == q].mean()) if (k == q).any() else np.nan
    return {"made-up walk: share of the true jump he expects at the wall": m(want, 0) - m(want, 1), "made-up walk: turning beats going on by, wall minus far": m(away, 0) - m(away, 1),
            "made-up walk: how good the place feels, wall minus far": m(L[:, 3], 0) - m(L[:, 3], 1),
            "his wall crashes: share of the true jump he expects": m(want, 2), "his wall crashes: another move beats the fatal one by": m(away, 2),
            "his wall crashes: how good the place feels, minus quiet moments": m(L[:, 3], 2) - m(L[:, 3], 4),
            "his body crashes: share of the true jump he expects": m(want, 3), "his body crashes: another move beats the fatal one by": m(away, 3)}


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT
    main(load(out, json.loads((out / "pilot" / "width.json").read_text())["width"]))
