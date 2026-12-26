"""For the draft `design/portable_brain/half_draft_v1.md`: what the 240 old Bobs of look 1 (portable/studies/split_size) say about HALF by the six rules of the big test,
and how often a real test with N new Bobs would end how, if those 240 were typical.   python pretend.py      (old Bobs only; written after look 1 was read)"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "forgetting_cure"))
import analyse_cure as A  # noqa: E402

OUT = HERE.parents[1] / "output"
WHERE = {"half": "split_size", "surprise": "split_size", "new": "forgetting_cure", "today": "forgetting_cure", "random": "forgetting_cure"}
SEEDS = range(3000, 3240)


def one(job):
    a, s = job
    return A.summary(OUT / WHERE[a] / f"{a}_{s}.npz")


def lives(job):
    """Apples a life in school lives 31 to 40."""
    a, s = job
    with np.load(OUT / WHERE[a] / f"{a}_{s}.npz") as f:
        L = f["lives"]
    return L[(L[:, 0] == 0) & (L[:, 1] >= 30), 4].mean() if a != "random" else 0.0


if __name__ == "__main__":
    jobs = [(a, s) for a in WHERE for s in SEEDS]
    with ProcessPoolExecutor(6) as ex:
        S, late = list(ex.map(one, jobs, chunksize=20)), list(ex.map(lives, jobs, chunksize=20))
    k = len(SEEDS)
    S = {a: S[i * k:(i + 1) * k] for i, a in enumerate(WHERE)}
    late = {a: np.array(late[i * k:(i + 1) * k]) for i, a in enumerate(WHERE)}
    t = A.Table(S)
    print(f"{k} OLD BOBS, the six rules of the big test, each minus TODAY")
    for a in ("half", "surprise", "new"):
        for name, v, ok, f in A.rules(t, a):
            print(f"  {a:9s}{name:62s} {A.show(v, f):28s} {'passed' if ok else 'NOT PASSED'}")
    print("HALF minus NEW")
    for what, when, f in (("apples", "school", "+.2f"), ("apples", "after", "+.2f"), ("kept", "after", "+.1f"), ("apples", "home", "+.2f"), ("wall", "after", "+.1f"), ("bite", "after", "+.1f"), ("world", "after", "+.1f")):
        print(f"  {what:7s}{when:8s}{A.show(A.ci(t('half', what, when) - t('new', what, when)), f)}")
    for a in S:
        print(f"  {a:9s} Button World survived {A.show(A.ci(t(a, 'world')), '.1f')}   walls {A.show(A.ci(t(a, 'wall')), '.1f')}   bites {A.show(A.ci(t(a, 'bite')), '.1f')}   kept {A.show(A.ci(t(a, 'kept')), '.1f')}")

    q = lambda a, when: np.array([s[when]["apples"] / s[when]["lives"] for s in S[a]])  # noqa: E731
    d = {"late school": late["half"] - late["new"], "after": q("half", "after") - q("new", "after"), "home": q("half", "home") - q("today", "home"), "after over today": q("half", "after") - q("today", "after"),
         "school exam over today": q("half", "school") - q("today", "school")}
    print("one Bob's difference, mean and spread:", {n: (round(x.mean(), 2), round(x.std(ddof=1), 2)) for n, x in d.items()})
    g = np.random.default_rng(1)
    print("PRETEND TESTS (2,000 each): HALF minus NEW after the trip, lower end above -0.5, if the truth were ...")
    for n in (480, 720, 960, 1200, 1440, 1920):
        row = []
        for truth in (0.1, 0.0, -0.1, -0.2, -0.25, -0.3, -0.4, -0.5):
            x = d["after"] - d["after"].mean() + truth
            m = x[g.integers(0, k, (2000, n))]
            row.append(f"{truth:+.2f}: {100 * ((m.mean(1) - 1.96 * m.std(1, ddof=1) / n ** .5) > -0.5).mean():3.0f}%")
        print(f"  {n:5d} Bobs   " + "   ".join(row) + f"   half width {1.96 * d['after'].std(ddof=1) / n ** .5:.2f}")
    print("... the other two rules at 960 Bobs, if the 240 are typical:", {n: f"{100 * ((lambda m: m.mean(1) - 1.96 * m.std(1, ddof=1) / 960 ** .5 > 0)(d[n][g.integers(0, k, (2000, 960))])).mean():.0f}%" for n in ("late school", "home")})
