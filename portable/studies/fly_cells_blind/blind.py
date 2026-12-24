"""Blind, independent recompute of the locked fly-cells study.
Reads only output/fly_cells/{arm}_{life}_{seed}.npz. numpy only, one process."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import hashlib
import sys
import time
import numpy as np

T0 = time.time()
D = "D:/mindlab/portable/output/fly_cells/"
ARMS = ["today", "big", "all_speak", "learned", "fly", "one_rule", "random"]
SEEDS = list(range(4192, 4288))
N = len(SEEDS)
MA, MB = [3000, 6000, 10000], [0, 300, 1000, 2000, 3000]
SHAPE = {"A": {"steps": (10000, 5), "exams": (3, 2, 40, 2)},
         "B": {"home": (3000, 5), "steps": (3000, 5), "exams": (5, 2, 40, 2), "same": (40, 2)}}
LIVES = {a: (["A"] if a == "one_rule" else ["A", "B"]) for a in ARMS}


def head(t):
    print("\n" + "=" * 100 + "\n" + t + "\n" + "=" * 100)


# ------------------------------------------------------------------ (a) load and check
head("(a) FILES, SHAPES, STRANGE VALUES")
raw, problems, hashes = {}, [], {}
for a in ARMS:
    for l in LIVES[a]:
        acc = {k: [] for k in SHAPE[l]}
        for s in SEEDS:
            f = f"{D}{a}_{l}_{s}.npz"
            if not os.path.exists(f):
                problems.append(f"missing {f}")
                continue
            with np.load(f) as z:
                if set(z.files) != set(SHAPE[l]):
                    problems.append(f"{a}_{l}_{s}: keys {z.files}")
                for k, sh in SHAPE[l].items():
                    x = z[k]
                    if x.shape != sh:
                        problems.append(f"{a}_{l}_{s}.{k}: shape {x.shape}")
                    if not np.isfinite(x).all():
                        problems.append(f"{a}_{l}_{s}.{k}: not finite")
                    acc[k].append(x)
                    hashes.setdefault(hashlib.md5(x.tobytes()).hexdigest(), []).append(f"{a}_{l}_{s}.{k}")
        for k in acc:
            raw[a, l, k] = np.stack(acc[k])
expected = {f"{a}_{l}_{s}.npz" for a in ARMS for l in LIVES[a] for s in SEEDS}
there = {f for f in os.listdir(D) if f.endswith(".npz")}
print(f"expected {len(expected)} files, found {len(there)}, missing {len(expected - there)}, unexpected {len(there - expected)}")
for (a, l, k), x in raw.items():
    if k in ("steps", "home"):
        if x[..., 0].min() < 0 or x[..., 0].max() > 1:
            problems.append(f"{a}_{l}.{k}: hunger outside 0..1 ({x[..., 0].min()}..{x[..., 0].max()})")
        if not np.isin(x[..., 1:], (0, 1)).all():
            problems.append(f"{a}_{l}.{k}: a flag is not 0/1")
        if ((x[..., 2] == 1) & (x[..., 3] == 1)).any():
            problems.append(f"{a}_{l}.{k}: good and bad bite in one step")
    else:
        if not np.isin(x[..., 0], (-1, 0, 1)).all():
            problems.append(f"{a}_{l}.{k}: first bite not in -1/0/1")
print("problems:", len(problems))
for p in problems[:40]:
    print("  ", p)
ex_all = np.concatenate([raw[k][..., 0].ravel() for k in raw if k[2] in ("exams", "same")])
st_all = np.concatenate([raw[k][..., 1].ravel() for k in raw if k[2] in ("exams", "same")])
print("exam steps with a bite: min/max", st_all[ex_all >= 0].min(), st_all[ex_all >= 0].max(),
      "| without a bite: values", np.unique(st_all[ex_all < 0])[:8])
dup = [v for v in hashes.values() if len(v) > 1]
print("arrays that are byte-identical to another array:", len(dup))
for v in dup[:20]:
    print("  ", v[:6])


# ------------------------------------------------------------------ marks per Bob (all in per 100 rooms)
def bal(fb):      # fb: ... x rooms, good minus bad per 100 rooms, a room without a bite counts 0
    return 100 * ((fb == 1).mean(-1) - (fb == 0).mean(-1))


def bal_bite(fb):  # only rooms with a bite
    b = (fb >= 0).sum(-1)
    return 100 * ((fb == 1).sum(-1) - (fb == 0).sum(-1)) / np.where(b == 0, np.nan, b)


def both(e):      # e: ... x 2 houses x rooms
    return 100 * ((e[..., 0, :] == 1) & (e[..., 1, :] == 1)).mean(-1)


def both_bite(e):
    ok = (e[..., 0, :] >= 0) & (e[..., 1, :] >= 0)
    n = ok.sum(-1)
    return 100 * ((e[..., 0, :] == 1) & (e[..., 1, :] == 1)).sum(-1) / np.where(n == 0, np.nan, n)


def wrongboth(e):
    return 100 * ((e[..., 0, :] == 0) & (e[..., 1, :] == 0)).mean(-1)


FB = {(a, l): raw[a, l, "exams"][..., 0] for a in ARMS for l in LIVES[a]}
SAME = {a: raw[a, "B", "same"][..., 0] for a in ARMS if a != "one_rule"}
IDX = {}


def boot(x, stat="mean", seed=0, draws=10000):
    """middle, low, high; bootstrap over Bobs"""
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    n = len(x)
    if (n, seed) not in IDX:
        IDX[n, seed] = np.random.default_rng(seed).integers(0, n, (draws, n))
    s = x[IDX[n, seed]]
    f = np.mean if stat == "mean" else np.median
    lo, hi = np.percentile(f(s, axis=1), [2.5, 97.5])
    return f(x), lo, hi


def fmt(t):
    return f"{t[0]:6.1f} [{t[1]:6.1f}, {t[2]:6.1f}]"


def quantities(B=both, L=bal, mark=2):
    """per-Bob values the rules need"""
    q = {}
    for a in ARMS:
        q["rb", a] = B(FB[a, "A"][:, mark])
        if a == "one_rule":
            continue
        e = FB[a, "B"]
        q["home_after", a] = L(e[:, 4, 0])
        q["there_after", a] = L(e[:, 4, 1])
        q["home_grown", a] = L(e[:, 0, 0])
        q["other_walls", a] = L(SAME[a])
    return q


# (rule, text, per-Bob value, test on (middle, lo, hi), sign that helps the rule)
def conditions(q):
    d = lambda m, a, b: q[m, a] - q[m, b]
    return [
        (1, "TODAY right in both: upper < 30", q["rb", "today"], lambda m, l, h: h < 30, -1),
        (2, "FLY right in both: lower > 25", q["rb", "fly"], lambda m, l, h: l > 25, 1),
        (2, "FLY-BIG right in both: lower > 0, middle >= 15", d("rb", "fly", "big"), lambda m, l, h: l > 0 and m >= 15, 1),
        (3, "FLY-ALL SPEAK right in both: lower > 0", d("rb", "fly", "all_speak"), lambda m, l, h: l > 0, 1),
        (3, "FLY-LEARNED right in both: lower > 0", d("rb", "fly", "learned"), lambda m, l, h: l > 0, 1),
        (4, "FLY-TODAY home after 3000: lower > 0, middle >= 15", d("home_after", "fly", "today"), lambda m, l, h: l > 0 and m >= 15, 1),
        (4, "FLY-BIG home after 3000: lower > 0, middle >= 10", d("home_after", "fly", "big"), lambda m, l, h: l > 0 and m >= 10, 1),
        (4, "FLY-LEARNED home after 3000: lower > 0", d("home_after", "fly", "learned"), lambda m, l, h: l > 0, 1),
        (5, "FLY-TODAY new house after 3000: lower > 0", d("there_after", "fly", "today"), lambda m, l, h: l > 0, 1),
        (6, "FLY-TODAY home grown up: lower > -8", d("home_grown", "fly", "today"), lambda m, l, h: l > -8, 1),
    ]


def run(q, stat="mean", seed=0, sel=None, drop=0, show=True, label=""):
    yes = {r: True for r in range(1, 7)}
    out = []
    for r, t, x, ok, sign in conditions(q):
        x = np.asarray(x, float)
        x = x if sel is None else x[sel]
        if drop:
            keep = np.argsort(-sign * np.nan_to_num(x, nan=-1e9 * sign), kind="stable")[drop:]
            x = x[keep]
        b = boot(x, stat, seed)
        v = bool(ok(*b))
        yes[r] &= v
        out.append((r, t, b, v))
    tool = all(yes[r] for r in range(2, 7))
    if show:
        print(f"\n--- {label}")
        for r, t, b, v in out:
            print(f"  rule {r}  {t:52s} {fmt(b)}  {'yes' if v else 'NO'}")
        print("  RULES:", "  ".join(f"{r}:{'YES' if yes[r] else 'NO'}" for r in yes), "| toolbox (2 to 6 all yes):", "YES" if tool else "NO")
    return yes, tool, out


# ------------------------------------------------------------------ (b) the locked rules
head("(b) THE LOCKED RULES (mean over 96 Bobs, bootstrap 10,000 draws, default_rng(0))")
Q = quantities()
YES, TOOL, OUT = run(Q, label="AS LOCKED")
b7 = boot(Q["other_walls", "fly"] - Q["other_walls", "today"])
print(f"  rule 7  (only told) FLY-TODAY other walls, his rule, grown up:      {fmt(b7)}")
if YES[2] and YES[4] and not YES[3]:
    print("  -> plan's sentence applies: 'cells that mix help; the fly's way is not special'")
print("  Bobs for whom the difference is >0 / =0 / <0:")
for r, t, x, ok, sign in conditions(Q):
    if "-" in t.split(" right")[0].split(" home")[0].split(" new")[0]:
        print(f"    rule {r} {t:52s} {(x > 0).sum():3d} / {(x == 0).sum():3d} / {(x < 0).sum():3d}   sd {x.std(ddof=1):5.1f}")

# ------------------------------------------------------------------ (c) how solid
head("(c) HOW SOLID")
run(Q, stat="median", label="medians instead of means")
run(Q, drop=5, label="without the 5 Bobs that help each condition most (dropped per condition)")
run(Q, drop=10, label="without the 10 most helpful")
run(Q, sel=np.arange(48), label="first 48 Bobs (4192-4239)")
run(Q, sel=np.arange(48, 96), label="last 48 Bobs (4240-4287)")
print("\n--- other bootstrap seeds 1..20: verdict changes and range of the lower/upper end")
res = [run(Q, seed=s, show=False) for s in range(1, 21)]
for i, (r, t, b, v) in enumerate(OUT):
    los = [x[2][i][2][1] for x in res]
    his = [x[2][i][2][2] for x in res]
    print(f"  rule {r}  {t:52s} low {min(los):6.2f}..{max(los):6.2f}  high {min(his):6.2f}..{max(his):6.2f}  yes in {sum(x[2][i][3] for x in res)}/20")
run(quantities(B=both_bite, L=bal_bite), label="only rooms with a bite (balance), only rooms bitten in both houses (right in both)")
run(quantities(mark=1), label="rules 1-3 at 6,000 steps instead of 10,000 (4-6 unchanged)")
run(quantities(mark=0), label="rules 1-3 at 3,000 steps instead of 10,000 (4-6 unchanged)")

print("\n--- t interval instead of bootstrap (mean +- 1.985 se), exact paired sign-flip p (20,000 flips)")
rng = np.random.default_rng(1)
FL = rng.choice([-1.0, 1.0], (20000, N))
for r, t, x, ok, sign in conditions(Q):
    se = x.std(ddof=1) / N ** .5
    p = ""
    if "-" in t[:14]:
        p = f"p(sign flip) = {(np.abs((FL * x).mean(1)) >= abs(x.mean())).mean():.4f}"
    print(f"  rule {r}  {t:52s} {fmt((x.mean(), x.mean() - 1.985 * se, x.mean() + 1.985 * se))}  {p}")

print("\n--- other readings")
print("  'He forgets less' as LOSS at home (grown up minus after 3,000); minus = FLY loses less:")
LOSS = {a: Q["home_grown", a] - Q["home_after", a] for a in ARMS if a != "one_rule"}
for o in ("today", "big", "all_speak", "learned"):
    print(f"     FLY loss - {o:9s} loss: {fmt(boot(LOSS['fly'] - LOSS[o]))}")
print("  rule 4/5/6 against ALL SPEAK (the plan does not ask it):")
for m in ("home_after", "there_after", "home_grown"):
    print(f"     FLY-ALL SPEAK {m:12s}: {fmt(boot(Q[m, 'fly'] - Q[m, 'all_speak']))}")
print("  rule 5/6 against the other arms:")
for m in ("there_after", "home_grown", "other_walls"):
    for o in ("big", "learned"):
        print(f"     FLY-{o:9s} {m:12s}: {fmt(boot(Q[m, 'fly'] - Q[m, o]))}")
print("  'dice' as the RANDOM arm instead of 25 (right in both at 10,000):")
for a in ("today", "big", "all_speak", "learned", "fly"):
    print(f"     {a:9s} - RANDOM: {fmt(boot(Q['rb', a] - Q['rb', 'random']))}")
print("  mean over the three marks of life A (right in both), FLY minus:")
for o in ("today", "big", "all_speak", "learned"):
    print(f"     {o:9s}: {fmt(boot((both(FB['fly', 'A']) - both(FB[o, 'A'])).mean(1)))}")

# ------------------------------------------------------------------ (d) tables
head("(d) MEANS WITH 95% INTERVALS")
print("LIFE A, right in both")
print(f"{'arm':10s}" + "".join(f"{m:>26d}" for m in MA))
for a in ARMS:
    print(f"{a:10s}" + "".join(f"{fmt(boot(both(FB[a, 'A'][:, i]))):>26s}" for i in range(3)))
for h, nm in ((0, "home"), (1, "the other house")):
    print(f"\nLIFE A, balance in {nm}")
    for a in ARMS:
        print(f"{a:10s}" + "".join(f"{fmt(boot(bal(FB[a, 'A'][:, i, h]))):>26s}" for i in range(3)))
BARMS = [a for a in ARMS if a != "one_rule"]
print("\nLIFE B, right in both\n" + f"{'arm':10s}" + "".join(f"{m:>26d}" for m in MB))
for a in BARMS:
    print(f"{a:10s}" + "".join(f"{fmt(boot(both(FB[a, 'B'][:, i]))):>26s}" for i in range(5)))
for h, nm in ((0, "home"), (1, "the other house")):
    print(f"\nLIFE B, balance in {nm}")
    for a in BARMS:
        print(f"{a:10s}" + "".join(f"{fmt(boot(bal(FB[a, 'B'][:, i, h]))):>26s}" for i in range(5)))
print("\nOther walls with his rule, grown up (balance)        | loss at home: grown up minus after 3,000 away")
for a in BARMS:
    print(f"{a:10s}{fmt(boot(Q['other_walls', a])):>26s}                 | {fmt(boot(LOSS[a]))}")
print("\nHUNGER x100 (mean)   A last 4000          B first 1000         B 1000-3000          B growing up")
for a in ARMS:
    s = f"{a:10s}{fmt(boot(100 * raw[a, 'A', 'steps'][:, 6000:, 0].mean(1))):>24s}"
    if a != "one_rule":
        s += "".join(f"{fmt(boot(100 * x.mean(1))):>24s}" for x in (raw[a, "B", "steps"][:, :1000, 0], raw[a, "B", "steps"][:, 1000:, 0], raw[a, "B", "home"][..., 0]))
    print(s)
print("\nDEATHS per Bob: A all 10,000 | A last 4000 | B growing up | B first 1000 | B 1000-3000")
for a in ARMS:
    s = f"{a:10s}{fmt(boot(raw[a, 'A', 'steps'][..., 1].sum(1))):>24s}{fmt(boot(raw[a, 'A', 'steps'][:, 6000:, 1].sum(1))):>24s}"
    if a != "one_rule":
        s += "".join(f"{fmt(boot(x.sum(1))):>24s}" for x in (raw[a, "B", "home"][..., 1], raw[a, "B", "steps"][:, :1000, 1], raw[a, "B", "steps"][:, 1000:, 1]))
    print(s)
print("\nROOMS WITHOUT A BITE, % : A at 3 marks (home/other) | B at 5 marks (home/other) | other walls")
for a in ARMS:
    s = f"{a:10s}" + "  ".join(f"{100 * (FB[a, 'A'][:, i, 0] < 0).mean():4.1f}/{100 * (FB[a, 'A'][:, i, 1] < 0).mean():4.1f}" for i in range(3))
    if a != "one_rule":
        s += "  |  " + "  ".join(f"{100 * (FB[a, 'B'][:, i, 0] < 0).mean():4.1f}/{100 * (FB[a, 'B'][:, i, 1] < 0).mean():4.1f}" for i in range(5)) + f"  | {100 * (SAME[a] < 0).mean():4.1f}"
    print(s)
print("\nIN LIFE, per 1000 steps: good bites / bad bites / share of steps stood still %")
print(f"{'arm':10s}{'A last 4000':>24s}{'B growing up':>24s}{'B away 0-1000':>24s}{'B away 1000-3000':>24s}")
for a in ARMS:
    P = [raw[a, "A", "steps"][:, 6000:]]
    if a != "one_rule":
        P += [raw[a, "B", "home"], raw[a, "B", "steps"][:, :1000], raw[a, "B", "steps"][:, 1000:]]
    print(f"{a:10s}" + "".join(f"{f'{1000 * p[..., 2].mean():.1f} / {1000 * p[..., 3].mean():.1f} / {100 * p[..., 4].mean():.0f}':>24s}" for p in P))

# ------------------------------------------------------------------ (e) suspicious things
head("(e) ANYTHING SUSPICIOUS")
print("grown up at home, FLY and TODAY: balance, rooms without a bite, steps to the first bite, deaths, share of Bobs with balance < 40")
for a in BARMS:
    e = raw[a, "B", "exams"][:, 0, 0]
    ok = e[..., 0] >= 0
    st = np.where(ok, e[..., 1], np.nan)
    print(f"  {a:10s} bal {Q['home_grown', a].mean():6.1f}  (rooms with a bite {np.nanmean(bal_bite(e[..., 0])):6.1f})  no bite {100 * (~ok).mean():4.1f}%  steps to bite {np.nanmean(st):5.1f}"
          f"  deaths {raw[a, 'B', 'home'][..., 1].sum(1).mean():4.2f}  <40: {100 * (Q['home_grown', a] < 40).mean():4.1f}%  sd {Q['home_grown', a].std(ddof=1):4.1f}")
gap = np.abs(Q["home_grown", "fly"] - Q["home_grown", "today"])
m = gap <= 10
x = (Q["home_after", "fly"] - Q["home_after", "today"])
print(f"  only Bobs whose grown-up FLY and TODAY are within 10 points (n={m.sum()}): home after 3000, FLY-TODAY {fmt(boot(x[m]))}")
gd = Q["home_grown", "fly"] - Q["home_grown", "today"]
print(f"  correlation of (grown-up difference) with (after difference): {np.corrcoef(gd, x)[0, 1]:.2f}")

print("\nright in both / wrong in both / same food first in both houses, life A after 10,000 (dice 25 / 25 / 50)")
print("  a = right in both minus p(home) x p(other): how much more than two separate chances")
for a in ARMS:
    e = FB[a, "A"][:, 2]
    p0, p1 = (e[:, 0] == 1).mean(-1), (e[:, 1] == 1).mean(-1)
    ok = (e[:, 0] >= 0) & (e[:, 1] >= 0)
    rest = 100 * (ok & (e[:, 0] != e[:, 1])).mean()
    print(f"  {a:10s} right {both(e).mean():5.1f}  wrong {wrongboth(e).mean():5.1f}  one of two {rest:5.1f}  no bite somewhere {100 * (~ok).mean():5.1f}"
          f"   good home {100 * p0.mean():5.1f} other {100 * p1.mean():5.1f}   a = {(both(e) - 100 * p0 * p1).mean():5.1f}   right-wrong {fmt(boot(both(e) - wrongboth(e)))}")

print("\nspread of right in both after 10,000 over Bobs: min, quartiles, max; Bobs at 25 or less; Bobs at 60 or more")
for a in ARMS:
    v = Q["rb", a]
    print(f"  {a:10s} {np.percentile(v, [0, 25, 50, 75, 100]).round(1)}   <=25: {(v <= 25).sum():3d}   >=60: {(v >= 60).sum():3d}")

print("\nsame Bob, two arms: identical life or identical exam?")
for l, k in (("A", "steps"), ("A", "exams"), ("B", "home"), ("B", "steps"), ("B", "exams"), ("B", "same")):
    hits = []
    A2 = [a for a in ARMS if (a, l, k) in raw]
    for i, a in enumerate(A2):
        for b in A2[i + 1:]:
            c = sum(np.array_equal(raw[a, l, k][s], raw[b, l, k][s]) for s in range(N))
            if c:
                hits.append(f"{a}={b}: {c}")
    print(f"  {l}.{k:6s}", hits or "none")
print("first step at which life A of an arm differs from TODAY's life A (median over Bobs, max)")
for a in ARMS[1:]:
    diff = (raw[a, "A", "steps"] != raw["today", "A", "steps"]).any(-1)
    f = np.where(diff.any(1), diff.argmax(1), 10000)
    print(f"  {a:10s} median {np.median(f):7.0f}  max {f.max()}")
print("life A and life B of the same arm start as the same Bob in the same house: steps in common at the start (median, min)")
for a in BARMS:
    diff = (raw[a, "A", "steps"][:, :3000] != raw[a, "B", "home"]).any(-1)
    f = np.where(diff.any(1), diff.argmax(1), 3000)
    print(f"  {a:10s} median {np.median(f):6.0f}  min {f.min()}  max {f.max()}")

print("\nRANDOM: right in both at each mark (all rooms / rooms bitten in both houses)")
for l, M in (("A", MA), ("B", MB)):
    for i, mk in enumerate(M):
        e = FB["random", l][:, i]
        print(f"  {l} {mk:6d}: {fmt(boot(both(e)))}   {fmt(boot(both_bite(e)))}   balance home {bal(e[:, 0]).mean():5.1f} other {bal(e[:, 1]).mean():5.1f}")
same_r = [np.array_equal(FB["random", "A"][s, 0], FB["random", "A"][s, 2]) for s in range(N)]
print("  RANDOM exam at 3,000 identical to the one at 10,000 in", sum(same_r), "of 96 Bobs")

print("\nroom by room: is the exam fair? life A after 10,000, right in both per room (mean over Bobs), min / median / max room")
for a in ARMS:
    e = FB[a, "A"][:, 2]
    r = 100 * ((e[:, 0] == 1) & (e[:, 1] == 1)).mean(0)
    print(f"  {a:10s} {r.min():5.1f} / {np.median(r):5.1f} / {r.max():5.1f}")
print("rooms as a second source of chance: Bobs AND rooms drawn (2,000 draws), FLY minus")
E = {a: ((FB[a, "A"][:, 2, 0] == 1) & (FB[a, "A"][:, 2, 1] == 1)).astype(float) for a in ARMS}
H = {a: (FB[a, "B"][:, 4, 0] == 1).astype(float) - (FB[a, "B"][:, 4, 0] == 0) for a in BARMS}
G = {a: (FB[a, "B"][:, 4, 1] == 1).astype(float) - (FB[a, "B"][:, 4, 1] == 0) for a in BARMS}


def two_way(d):
    g = np.random.default_rng(0)
    o = [d[g.integers(0, N, N)][:, g.integers(0, 40, 40)].mean() for _ in range(2000)]
    return 100 * d.mean(), *(100 * np.percentile(o, [2.5, 97.5]))


for nm, S, os_ in (("right in both, A 10,000", E, ("big", "all_speak", "learned")), ("home after 3,000", H, ("today", "big", "learned", "all_speak")), ("new house after 3,000", G, ("today",))):
    for o in os_:
        print(f"  {nm:26s} - {o:9s} {fmt(two_way(S['fly'] - S[o]))}")

print("\ndoes the last life before the exam matter? life A after 10,000, balance home minus other")
for a in ARMS:
    e = FB[a, "A"]
    print(f"  {a:10s}" + "".join(f"{fmt(boot(bal(e[:, i, 0]) - bal(e[:, i, 1]))):>26s}" for i in range(3)))
# ------------------------------------------------------------------ (f) follow-up checks on things seen above
head("(f) FOLLOW-UP CHECKS")
print("1. Is the 'other walls, his rule' exam just the move exam at mark 0 with the good/bad label turned round?")
for a in BARMS:
    e0 = FB[a, "B"][:, 0, 1]
    mir = np.where(e0 < 0, -1, 1 - e0)
    print(f"  {a:10s} rooms that are exact mirrors: {100 * (mir == SAME[a]).mean():5.1f}%   steps the same: {100 * (raw[a, 'B', 'exams'][:, 0, 1, :, 1] == raw[a, 'B', 'same'][..., 1]).mean():5.1f}%")

print("\n2. A house-blind Bob (same behaviour in both houses) has balance home + balance other = 0 exactly.")
print("   Mean of the two balances, life A (0 = does not tie the rule to the house at all):")
for a in ARMS:
    e = FB[a, "A"]
    print(f"  {a:10s}" + "".join(f"{fmt(boot((bal(e[:, i, 0]) + bal(e[:, i, 1])) / 2)):>26s}" for i in range(3)))
CT = {a: (bal(FB[a, "A"][:, 2, 0]) + bal(FB[a, "A"][:, 2, 1])) / 2 for a in ARMS}
CB = {a: (Q["home_after", a] + Q["there_after", a]) / 2 for a in BARMS}
print("   FLY minus the others on this mark: life A after 10,000 | life B after 3,000 away")
for o in ("today", "big", "all_speak", "learned"):
    print(f"  {o:10s}{fmt(boot(CT['fly'] - CT[o])):>26s}{fmt(boot(CB['fly'] - CB[o])):>26s}")
print("   life B after 3,000 away, mean of the two balances per arm:", "  ".join(f"{a} {fmt(boot(CB[a]))}" for a in BARMS))
print("   same food bitten first in both houses, life A after 10,000, among rooms bitten in both:")
for a in ARMS:
    e = FB[a, "A"][:, 2]
    ok = (e[:, 0] >= 0) & (e[:, 1] >= 0)
    print(f"  {a:10s} {100 * (ok & (e[:, 0] != e[:, 1])).sum() / ok.sum():5.1f}%")

print("\n3. When does FLY hold home better? balance at home, FLY minus TODAY / BIG / ALL SPEAK / LEARNED at each mark")
for o in ("today", "big", "all_speak", "learned"):
    print(f"  {o:10s}" + "".join(f"{fmt(boot(bal(FB['fly', 'B'][:, i, 0]) - bal(FB[o, 'B'][:, i, 0]))):>26s}" for i in range(5)))
print("   the same in the new house")
for o in ("today", "big", "all_speak", "learned"):
    print(f"  {o:10s}" + "".join(f"{fmt(boot(bal(FB['fly', 'B'][:, i, 1]) - bal(FB[o, 'B'][:, i, 1]))):>26s}" for i in range(5)))
print("   share of the grown-up home balance that is left after 3,000 (means): ",
      "  ".join(f"{a} {100 * Q['home_after', a].mean() / Q['home_grown', a].mean():.0f}%" for a in BARMS if a != "random"))

print("\n4. Against RANDOM: life after the move (hunger x100, deaths; minus = better than random)")
for a in ("today", "big", "all_speak", "learned", "fly"):
    A_, R_ = raw[a, "B", "steps"], raw["random", "B", "steps"]
    print(f"  {a:10s} hunger 0-1000 {fmt(boot(100 * (A_[:, :1000, 0].mean(1) - R_[:, :1000, 0].mean(1))))}  1000-3000 {fmt(boot(100 * (A_[:, 1000:, 0].mean(1) - R_[:, 1000:, 0].mean(1))))}"
          f"  deaths 0-1000 {fmt(boot(A_[:, :1000, 1].sum(1) - R_[:, :1000, 1].sum(1)))}  1000-3000 {fmt(boot(A_[:, 1000:, 1].sum(1) - R_[:, 1000:, 1].sum(1)))}")

print("\n5. Life A: lives and houses worked out from the deaths (a life ends at a death or after 600 steps; houses alternate from home)")


def houses(died):
    """house at every step, and number of lives, from the died flags"""
    h, n, age, out_ = 0, 1, 0, np.empty(len(died), int)
    for t, d_ in enumerate(died):
        out_[t] = h
        age += 1
        if d_ or age >= 600:
            h, n, age = 1 - h, n + 1, 0
    return out_, n


HS = {}
for a in ARMS:
    r = [houses(raw[a, "A", "steps"][s, :, 1]) for s in range(N)]
    HS[a] = np.stack([x[0] for x in r])
    lives = np.array([x[1] for x in r])
    e = FB[a, "A"]
    last = HS[a][:, 9999]
    b2 = np.stack([bal(e[:, 2, 0]), bal(e[:, 2, 1])], 1)
    here, there_ = b2[np.arange(N), last], b2[np.arange(N), 1 - last]
    print(f"  {a:10s} lives {lives.mean():5.1f}  steps at home {100 * (HS[a] == 0).mean():4.1f}%  last house is home {100 * (last == 0).mean():4.0f}%"
          f"   balance in the house of the last life {here.mean():5.1f}, in the other {there_.mean():5.1f}, difference {fmt(boot(here - there_))}")
a1 = raw["today", "A", "steps"]
b1 = raw["today", "B", "home"]
ch = []
for s in range(N):
    d_ = np.flatnonzero(a1[s, :, 1])
    end = min(d_[0] + 1 if len(d_) else 600, 600)
    df = np.flatnonzero((a1[s, :3000] != b1[s]).any(-1))
    ch.append((df[0] if len(df) else 3000) - end)
print("   check of that reading: first step where TODAY's life A and life B differ, minus the end of the first life: min/median/max", min(ch), np.median(ch), max(ch))
x = Q["rb", "fly"] - Q["rb", "today"]
lv = np.array([houses(raw["today", "A", "steps"][s, :, 1])[1] for s in range(N)])
lf = np.array([houses(raw["fly", "A", "steps"][s, :, 1])[1] for s in range(N)])
print(f"   correlation over Bobs between lives and right in both: TODAY {np.corrcoef(lv, Q['rb', 'today'])[0, 1]:.2f}, FLY {np.corrcoef(lf, Q['rb', 'fly'])[0, 1]:.2f}")

print("\n6. Inner consistency of the life files")
for a in ARMS:
    x = raw[a, "A", "steps"]
    dh = np.diff(x[..., 0], axis=1)
    g, b_, d_ = x[:, 1:, 2] == 1, x[:, 1:, 3] == 1, x[:, 1:, 1] == 1
    q0 = ~g & ~b_ & ~d_ & (x[:, :-1, 1] == 0)
    print(f"  {a:10s} hunger change: good bite {dh[g].mean():+.3f}  bad bite {dh[b_].mean():+.3f}  no bite {np.median(dh[q0]):+.4f}   hunger at death {x[..., 0][x[..., 1] == 1].mean():.2f}  one step before {x[:, :-1, 0][d_].mean():.2f}")

print("\n7. Does pairing matter, are neighbours alike? correlation FLY with TODAY over Bobs; lag-1 correlation over seeds")
for m in ("rb", "home_grown", "home_after", "there_after"):
    f_, t_ = Q[m, "fly"], Q[m, "today"]
    print(f"  {m:12s} FLY~TODAY {np.corrcoef(f_, t_)[0, 1]:+.2f}   lag-1 FLY {np.corrcoef(f_[1:], f_[:-1])[0, 1]:+.2f}  TODAY {np.corrcoef(t_[1:], t_[:-1])[0, 1]:+.2f}")

print("\n8. Growing up at home, FLY minus TODAY and minus BIG, in life (B, 3,000 steps)")
for o in ("today", "big"):
    F_, O_ = raw["fly", "B", "home"], raw[o, "B", "home"]
    print(f"  {o:6s} hunger x100 {fmt(boot(100 * (F_[..., 0].mean(1) - O_[..., 0].mean(1))))}  deaths {fmt(boot(F_[..., 1].sum(1) - O_[..., 1].sum(1)))}"
          f"  bad bites {fmt(boot(F_[..., 3].sum(1) - O_[..., 3].sum(1)))}  good bites {fmt(boot(F_[..., 2].sum(1) - O_[..., 2].sum(1)))}")
print("   hunger x100 FLY minus the others: life A last 4000 | after the move 0-1000 | 1000-3000")
for o in ("today", "big", "all_speak", "learned"):
    hA = lambda a: 100 * raw[a, "A", "steps"][:, 6000:, 0].mean(1)
    h1 = lambda a: 100 * raw[a, "B", "steps"][:, :1000, 0].mean(1)
    h2 = lambda a: 100 * raw[a, "B", "steps"][:, 1000:, 0].mean(1)
    print(f"  {o:10s}{fmt(boot(hA('fly') - hA(o))):>26s}{fmt(boot(h1('fly') - h1(o))):>26s}{fmt(boot(h2('fly') - h2(o))):>26s}")
print("\n9. How many Bobs would rule 6 need? half-samples of 48 drawn at random (2,000): share where lower end > -8 (t interval)")
g6 = np.random.default_rng(3)
z = Q["home_grown", "fly"] - Q["home_grown", "today"]
hit = []
for _ in range(2000):
    c = z[g6.permutation(N)[:48]]
    hit.append(c.mean() - 2.012 * c.std(ddof=1) / 48 ** .5 > -8)
print(f"  {100 * np.mean(hit):.0f}%")
print(f"\nseconds: {time.time() - T0:.1f}", file=sys.stderr)
