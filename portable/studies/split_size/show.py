"""Counts the two looks of design/portable_brain/split_size_looks_v1.md from the raw files.   python show.py 1 | 2 | trial      (committed before any result was read)"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT, OLD = HERE.parents[1] / "output" / "split_size", HERE.parents[1] / "output" / "forgetting_cure"
NEWARMS = ("surprise", "half", "x4", "x8", "x16", "split x8")


def load(arm, seeds):
    """Apples and steps: Bob, part (school, exam 1, Button World, exam 2, home), life."""
    A = np.full((len(seeds), 5, 40), np.nan)
    for i, s in enumerate(seeds):
        with np.load((OUT if arm in NEWARMS else OLD) / f"{arm}_{s}.npz") as f:
            assert len(f["moves"]) == f["lives"][:, 2].sum()
            for part, k, n, end, apples in f["lives"].tolist():
                if part != 2:
                    A[i, part, k] = apples
    assert np.isfinite(A[:, 0]).all() or arm == "random"
    return A


class Look:
    def __init__(self, arms, seeds):
        self.n, self.D = len(seeds), np.random.default_rng(0).integers(0, len(seeds), (10_000, len(seeds)))
        A = {a: load(a, seeds) for a in arms}
        self.school = {a: A[a][:, 0, 30:].mean(1) for a in arms if a != "random"}
        self.ex1, self.ex2 = ({a: A[a][:, p, 2:22].mean(1) for a in arms} for p in (1, 3))
        self.home = {a: A[a][:, 4, :10] for a in arms}

    def ci(self, x):
        b = x[self.D].mean(1)
        return x.mean(), np.quantile(b, .025), np.quantile(b, .975)

    def s(self, x, sign=False):
        return ("{:+.2f} [{:+.2f}, {:+.2f}]" if sign else "{:.2f} [{:.2f}, {:.2f}]").format(*self.ci(x))

    def kept(self, a):
        b = self.ex2[a][self.D].mean(1) / self.ex1[a][self.D].mean(1)
        return f"{100 * self.ex2[a].mean() / self.ex1[a].mean():.0f}% [{100 * np.quantile(b, .025):.0f}, {100 * np.quantile(b, .975):.0f}]"

    def table(self, names):
        print(f"{'':18s}{'school 31-40':22s}{'exam after school':22s}{'after the trip':22s}{'share kept':16s}{'home, ten lives':22s}{'home 1-3':9s}{'home 8-10'}")
        for a, name in names.items():
            print(f"{name:18s}{self.s(self.school[a]) if a != 'random' else '':22s}{self.s(self.ex1[a]):22s}{self.s(self.ex2[a]):22s}{self.kept(a):16s}{self.s(self.home[a].mean(1)):22s}{self.home[a][:, :3].mean():<9.2f}{self.home[a][:, 7:].mean():.2f}")


def one():
    n = {"today": "TODAY", "new": "EVEN (NEW)", "half": "HALF", "surprise": "SURPRISE", "random": "random moves"}
    L = Look(n, range(3000, 3240))
    print(f"LOOK 1, {L.n} old Bobs, apples a life")
    L.table(n)
    for a in ("half", "surprise"):
        print(f"{n[a]} minus EVEN: school {L.s(L.school[a] - L.school['new'], 1)} | after the trip {L.s(L.ex2[a] - L.ex2['new'], 1)} | home {L.s((L.home[a] - L.home['new']).mean(1), 1)}")
        print(f"{n[a]} minus TODAY: school {L.s(L.school[a] - L.school['today'], 1)} | after the trip {L.s(L.ex2[a] - L.ex2['today'], 1)} | home {L.s((L.home[a] - L.home['today']).mean(1), 1)}, lives 1-3 {L.s((L.home[a] - L.home['today'])[:, :3].mean(1), 1)}, lives 8-10 {L.s((L.home[a] - L.home['today'])[:, 7:].mean(1), 1)}")
        r = L.ci(L.school[a] - L.school["new"])[1] > 0, L.ci(L.ex2[a] - L.ex2["new"])[1] > -0.5, (L.home[a] - L.home["today"]).mean() >= 0
        print(f"   1 learns faster than EVEN: {r[0]}   2 not clearly worse after the trip: {r[1]}   3 at home not below TODAY: {r[2]}   -> worth a real test: {all(r)}")
    print(f"HALF minus SURPRISE: school {L.s(L.school['half'] - L.school['surprise'], 1)} | after the trip {L.s(L.ex2['half'] - L.ex2['surprise'], 1)} | home {L.s((L.home['half'] - L.home['surprise']).mean(1), 1)}")
    print(f"EVEN minus TODAY in these Bobs: school {L.s(L.school['new'] - L.school['today'], 1)} | after the trip {L.s(L.ex2['new'] - L.ex2['today'], 1)} | home {L.s((L.home['new'] - L.home['today']).mean(1), 1)}")


def two():
    n = {"small": "x1", "big": "x2", "x4": "x4", "x8": "x8", "x16": "x16", "new": "split x2", "split x8": "split x8", "today": "TODAY", "random": "random moves"}
    L = Look(n, range(3000, 3096))
    print(f"LOOK 2, {L.n} old Bobs, apples a life")
    L.table(n)
    x = np.arange(5) - 2.0
    for name, q in (("after the trip", L.ex2), ("exam after school", L.ex1), ("school 31-40", L.school), ("home", {a: L.home[a].mean(1) for a in n})):
        y = np.stack([q[a] for a in ("small", "big", "x4", "x8", "x16")], 1)
        print(f"slope, apples per doubling, {name}: {L.s(y @ x / (x @ x), 1)}")
    d = L.ex2["x16"] - L.ex2["new"]
    lo, hi = L.ci(d)[1:]
    print(f"x16 minus split x2, after the trip: {L.s(d, 1)} -> {'room alone is enough' if lo > 0 else 'keeping apart does more than room' if hi < 0 else 'open'}")
    for a, b in (("split x8", "x8"), ("split x8", "new"), ("x16", "small"), ("x8", "small"), ("x4", "small"), ("big", "small"), ("new", "small")):
        print(f"{n[a]} minus {n[b]}: after the trip {L.s(L.ex2[a] - L.ex2[b], 1)} | school {L.s(L.school[a] - L.school[b], 1)} | exam after school {L.s(L.ex1[a] - L.ex1[b], 1)} | home {L.s((L.home[a] - L.home[b]).mean(1), 1)}")


def trial():
    S = range(3000, 3024)
    D = np.random.default_rng(0).integers(0, 24, (10_000, 24))
    s = lambda x, sign="": f"{x.mean():{sign}.2f} [{np.quantile(x[D].mean(1), .025):{sign}.2f}, {np.quantile(x[D].mean(1), .975):{sign}.2f}]"
    r = load("random", S)[:, 1, 2:22].mean(1)
    print(f"24 old Bobs, 20 boards with learning off, apples a life. random moves {s(r)}")
    for a in NEWARMS:
        q = {w: np.array([np.mean(json.loads((OUT / "trial" / f"{a}_{w}_{b}.json").read_text())[2:]) for b in S]) for w in ("newborn", "liar")}
        g = [np.quantile((q["liar"] - x)[D].mean(1), .025) > 0 for x in (q["newborn"], r)]
        print(f"   {a:9s} as he is {s(load(a, S)[:, 1, 2:22].mean(1))}   newborn {s(q['newborn'])}   lying hunger {s(q['liar'])}   lying - newborn {s(q['liar'] - q['newborn'], '+')}   lying - random {s(q['liar'] - r, '+')}   {'GIVEN?' if all(g) else 'clean'}")


if __name__ == "__main__":
    {"1": one, "2": two, "trial": trial}[sys.argv[1]]()
