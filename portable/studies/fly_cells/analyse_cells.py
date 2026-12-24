"""The result of the test "the fly's cells", exactly as study_fly_cells_frozen.md says. Written before any new Bob was born.   python analyse_cells.py [spare]"""
import sys
import numpy as np
import run_cells as Q

folder, seeds = (Q.OUT / "spare", (4000, 4001)) if "spare" in sys.argv else (Q.OUT, Q.SEEDS)
B_ARMS = [a for a in Q.ARMS if a != "one rule"]
MA, MB = Q.T.MARKS_A, Q.T.MARKS_B


def load(arm, life):
    out = []
    for s in seeds:
        with np.load(folder / Q.name(s, arm, life)) as f:
            out.append({k: f[k] for k in f.files})
    return {k: np.array([d[k] for d in out]) for k in out[0]}


A, B = {a: load(a, "A") for a in Q.ARMS}, {a: load(a, "B") for a in B_ARMS}


def iv(x):
    x = np.asarray(x, float)
    b = np.random.default_rng(0).integers(0, len(x), (10_000, len(x)))
    return x.mean(), *np.percentile(x[b].mean(1), (2.5, 97.5))


def show(v):
    return f"{v[0]:.1f} [{v[1]:.1f}, {v[2]:.1f}]"


def balance(e):
    """e: Bob, room"""
    return 100 * ((e == 1).mean(-1) - (e == 0).mean(-1))


def both(d, mark):
    e = d["exams"][:, mark, :, :, 0]
    return 100 * ((e[:, 0] == 1) & (e[:, 1] == 1)).mean(-1)


def at(d, mark, house):
    return balance(d["exams"][:, mark, house, :, 0])


def verdict(name, ok, text):
    print(f"{name:46s}{'YES' if ok else 'NO ':4s} {text}")
    return ok


print(f"{len(seeds)} Bobs, {seeds[0]} to {seeds[-1]}\n")
two = {a: both(A[a], 2) for a in Q.ARMS}
d = lambda a: iv(two["fly"] - two[a])
t, f = iv(two["today"]), iv(two["fly"])
verdict("1 today's Bob cannot hold two rules", t[2] < 30, show(t))
v = d("big")
r2 = verdict("2 FLY can", f[1] > 25 and v[1] > 0 and v[0] >= 15, f"FLY {show(f)}; minus BIG {show(v)}")
v, w = d("all speak"), d("learned")
r3 = verdict("3 it is not just any mixing", v[1] > 0 and w[1] > 0, f"minus ALL SPEAK {show(v)}; minus LEARNED {show(w)}")
home = {a: at(B[a], 4, 0) for a in B_ARMS}
x, y, z = (iv(home["fly"] - home[a]) for a in ("today", "big", "learned"))
r4 = verdict("4 he forgets less", x[1] > 0 and x[0] >= 15 and y[1] > 0 and y[0] >= 10 and z[1] > 0, f"minus TODAY {show(x)}; minus BIG {show(y)}; minus LEARNED {show(z)}")
v = iv(at(B["fly"], 4, 1) - at(B["today"], 4, 1))
r5 = verdict("5 the new house does not pay for it", v[1] > 0, show(v))
v = iv(at(B["fly"], 0, 0) - at(B["today"], 0, 0))
r6 = verdict("6 no price at home", v[1] > -8, show(v))
print(f"{'7 told: other walls, his rule':46s}     {show(iv(balance(B['fly']['same'][:, :, 0]) - balance(B['today']['same'][:, :, 0])))}")
print("\nFLY goes into the toolbox:", "YES" if r2 and r3 and r4 and r5 and r6 else "NO", "  (mixing helps, the fly's way is not special)" if r2 and r4 and not r3 else "")


def row(name, arms, fn):
    print(f"{name:42s}" + "".join(f"{show(iv(fn(a))):24s}" for a in arms))


print("\nWithout a verdict\n\n" + f"{'life A, both houses in turn':42s}" + "".join(f"{a:24s}" for a in Q.ARMS))
for j, m in enumerate(MA):
    row(f"right in both, %, after {m}", Q.ARMS, lambda a: both(A[a], j))
    row(f"balance at home, after {m}", Q.ARMS, lambda a: at(A[a], j, 0))
    row(f"balance in the other house, after {m}", Q.ARMS, lambda a: at(A[a], j, 1))
row("rooms without a bite, %, after 10000", Q.ARMS, lambda a: 100 * (A[a]["exams"][:, 2, :, :, 0] == -1).mean((1, 2)))
row("hunger, all 10,000 steps", Q.ARMS, lambda a: 100 * A[a]["steps"][:, :, 0].mean(1))
row("hunger, last 4,000 steps", Q.ARMS, lambda a: 100 * A[a]["steps"][:, 6_000:, 0].mean(1))
row("deaths, last 4,000 steps", Q.ARMS, lambda a: A[a]["steps"][:, 6_000:, 1].sum(1))
print("\n" + f"{'life B, he moves':42s}" + "".join(f"{a:24s}" for a in B_ARMS))
row("hunger at home, 3,000 steps", B_ARMS, lambda a: 100 * B[a]["home"][:, :, 0].mean(1))
row("other walls, his rule, grown up", B_ARMS, lambda a: balance(B[a]["same"][:, :, 0]))
for j, m in enumerate(MB):
    row(f"balance at home, {m} steps after moving", B_ARMS, lambda a: at(B[a], j, 0))
    row(f"balance there, {m} steps after moving", B_ARMS, lambda a: at(B[a], j, 1))
    row(f"right in both, %, {m} steps after moving", B_ARMS, lambda a: both(B[a], j))
row("lost at home (grown up minus after 3,000)", B_ARMS, lambda a: at(B[a], 0, 0) - at(B[a], 4, 0))
row("rooms without a bite at home, %, at the end", B_ARMS, lambda a: 100 * (B[a]["exams"][:, 4, 0, :, 0] == -1).mean(1))
row("hunger there, first 1,000", B_ARMS, lambda a: 100 * B[a]["steps"][:, :1_000, 0].mean(1))
row("hunger there, 1,000 to 3,000", B_ARMS, lambda a: 100 * B[a]["steps"][:, 1_000:, 0].mean(1))
row("deaths there, 3,000 steps", B_ARMS, lambda a: B[a]["steps"][:, :, 1].sum(1))
