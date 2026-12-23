"""Blind recompute of the study "Bob without eyes" (SmellSnake).

Written blind, 22 Dec 2026: from the words of the frozen plan (design/portable_brain/study_smell_snake_frozen.md) and
the 128 raw files only. The study's own analysis script, its runner, its outputs and any findings were not opened.
World files read for field meanings only: portable/worlds/smell_snake.py and portable/worlds/snake.py.

Run:  python recompute_smell_blind.py > recompute_smell_blind_out.txt      (one process, numpy only)
"""

import json
import math
import os
from collections import Counter

import numpy as np

RAW = r"D:\mindlab\portable\output\smell_snake"
ARMS = ("smell", "sham", "nosmell", "nojoint")
LABEL = {"smell": "SMELL", "sham": "SMELL-SHAM", "nosmell": "NO-SMELL", "nojoint": "NO-JOINT"}
SEEDS = list(range(700, 732))
N_LIVES = 120
CAUSES = ("wall", "self", "starved", "survived", "full")
WHERE = ("edge", "open")
SMELL = ("rose", "fell", "same")
ACT = ("turn", "straight")
LATE = slice(40, 120)      # lives 41..120
ALL = slice(0, 120)
BINS = (("3-5", 3, 5), ("6-9", 6, 9), ("10+", 10, 10 ** 9))
N_BOOT = 10_000


# ---------------------------------------------------------------- statistics
def boot(x):
    """Mean and 95% percentile bootstrap interval over seeds; a fresh default_rng(0) each time; NaN seeds left out."""
    x = np.asarray(x, float)
    x = x[~np.isnan(x)]
    n = len(x)
    if n == 0:
        return math.nan, math.nan, math.nan, 0
    idx = np.random.default_rng(0).integers(0, n, size=(N_BOOT, n))
    lo, hi = np.percentile(x[idx].mean(axis=1), [2.5, 97.5])
    return x.mean(), lo, hi, n


def signflip_exact(d):
    """Exact two-sided sign-flip p over all 2^n sign patterns (two halves, sorted and matched)."""
    d = np.asarray(d, float)
    obs = abs(d.sum())
    tol = 1e-9 * max(1.0, np.abs(d).sum())

    def sums(v):
        s = np.zeros(1)
        for a in v:
            s = np.concatenate([s + a, s - a])
        return s

    h = len(d) // 2
    a, b = sums(d[:h]), np.sort(sums(d[h:]))
    upper = len(b) - np.searchsorted(b, obs - tol - a, side="left")
    lower = np.searchsorted(b, -obs + tol - a, side="right")
    if obs <= tol:
        return 1.0
    return float((upper.sum() + lower.sum()) / 2.0 ** len(d))


def signflip_mc(d, n_draws=200_000):
    d = np.asarray(d, float)
    rng = np.random.default_rng(0)
    obs = abs(d.sum())
    hit = 0
    for _ in range(20):
        s = rng.integers(0, 2, size=(n_draws // 20, len(d))) * 2 - 1
        hit += int((np.abs(s @ d) >= obs - 1e-9 * np.abs(d).sum()).sum())
    return (hit + 1) / (n_draws + 1)


def fmt(t, k=4):
    m, lo, hi, n = t
    return f"{m:+.{k}f}  [{lo:+.{k}f}, {hi:+.{k}f}]  n={n}"


def lev(t, k=3):
    m, lo, hi, n = t
    return f"{m:.{k}f} [{lo:.{k}f}, {hi:.{k}f}] n={n}"


def reading(t, above, below):
    _, lo, hi, _ = t
    if lo > 0:
        return "CI ABOVE 0 -> " + above
    if hi < 0:
        return "CI BELOW 0 -> " + below
    return "CI SPANS 0 -> INCONCLUSIVE"


def head(s):
    print("\n" + "=" * 110 + "\n" + s + "\n" + "=" * 110)


# ---------------------------------------------------------------- load
head("0. DATA CHECKS")
raw, missing = {}, []
for arm in ARMS:
    for s in SEEDS:
        p = os.path.join(RAW, f"{arm}_{s}.json")
        if not os.path.exists(p):
            missing.append(p)
            continue
        with open(p, encoding="utf-8") as f:
            raw[arm, s] = json.load(f)
print(f"files read: {len(raw)} of {len(ARMS) * len(SEEDS)}; missing: {missing}")

shape = (len(ARMS), len(SEEDS), N_LIVES)
steps, apples, length, edge = (np.full(shape, np.nan) for _ in range(4))
death = np.empty(shape, dtype=object)
turns = np.zeros(shape + (2, 3, 2))
bad = Counter()
example = {}


def flag(name, cond, where):
    bad[name] += int(cond)
    if cond and name not in example:
        example[name] = where


for (arm, s), d in raw.items():
    i, j = ARMS.index(arm), SEEDS.index(s)
    flag("arm field differs from file name", d["arm"] != arm, (arm, s))
    flag("seed field differs from file name", d["seed"] != s, (arm, s))
    flag("not 120 lives", len(d["lives"]) != N_LIVES, (arm, s))
    flag("life numbers not 1..120 in order", [v["life"] for v in d["lives"]] != list(range(1, N_LIVES + 1)), (arm, s))
    for k, v in enumerate(d["lives"]):
        w = (arm, s, k + 1)
        st, ap, ln, ed = v["steps"], v["apples"], v["length_end"], v["edge_steps"]
        steps[i, j, k], apples[i, j, k], length[i, j, k], edge[i, j, k] = st, ap, ln, ed
        death[i, j, k] = v["death"]
        flag("non-integer or non-finite number", not all(isinstance(z, int) for z in (st, ap, ln, ed)), w)
        flag("steps outside 1..600", not 1 <= st <= 600, w)
        flag("unknown cause of death", v["death"] not in CAUSES, w)
        flag("'survived' without 600 steps", v["death"] == "survived" and st != 600, w)
        flag("length_end is not 3 + apples", ln != 3 + ap, w)
        flag("edge_steps above steps or below 0", not 0 <= ed <= st, w)
        flag("wall death with 0 edge steps", v["death"] == "wall" and ed == 0, w)
        flag("self-collision at length below 5 (impossible)", v["death"] == "self" and ln < 5, w)
        flag("starved before step 140 (impossible)", v["death"] == "starved" and st < 140, w)
        flag("starved with 0 apples but not at step 140", v["death"] == "starved" and ap == 0 and st != 140, w)
        flag("lived longer than its food allows (140 + 70 per apple)", st > 140 + 70 * ap, w)
        t = v["turns"]
        flag("turn keys not the expected 12", set(t) != {f"{a}_{b}_{c}" for a in WHERE for b in SMELL for c in ACT}, w)
        for a in range(2):
            for b in range(3):
                for c in range(2):
                    z = t.get(f"{WHERE[a]}_{SMELL[b]}_{ACT[c]}", 0)
                    flag("negative or non-integer turn count", not isinstance(z, int) or z < 0, w)
                    turns[i, j, k, a, b, c] = z
        tot = turns[i, j, k].sum()
        flag("turn counts above steps - 1", tot > st - 1, w)
        flag("edge turn counts above edge_steps", turns[i, j, k, 0].sum() > ed, w)
        if arm in ("smell", "nojoint"):
            left = st - 1 - tot      # steps left out beyond the first
            flag("smell/nojoint: left-out steps not equal to apples (or apples - 1, eaten on last step)",
                 left not in (ap, ap - 1), w)
        if arm == "nosmell":
            flag("nosmell: smell ever rose or fell", turns[i, j, k, :, :2].sum() > 0, w)
            flag("nosmell: turn counts not equal to steps - 1", tot != st - 1, w)
        if st == 600:
            bad["(info) lives of exactly 600 steps"] += 1
            bad[f"(info) lives of exactly 600 steps ending '{v['death']}'"] += 1

for name in bad:
    print(f"  {name}: {bad[name]}" + (f"   first: {example[name]}" if name in example else ""))
print("NaNs: steps", int(np.isnan(steps).sum()), "apples", int(np.isnan(apples).sum()),
      "length", int(np.isnan(length).sum()), "edge", int(np.isnan(edge).sum()))
print("lives in all:", int(steps.size), "  total steps:", int(steps.sum()), "  steps min/max:", int(steps.min()),
      int(steps.max()))
print("causes over all files:", dict(Counter(death.ravel())))
same = [(ARMS[a], ARMS[b], s) for a in range(4) for b in range(a + 1, 4) for j, s in enumerate(SEEDS)
        if np.array_equal(steps[a, j], steps[b, j]) and np.array_equal(apples[a, j], apples[b, j])]
print("same seed, two arms with identical steps and apples in all 120 lives:", same)
dup = [(ARMS[a], SEEDS[j], SEEDS[m]) for a in range(4) for j in range(32) for m in range(j + 1, 32)
       if np.array_equal(steps[a, j], steps[a, m])]
print("same arm, two seeds with identical steps in all 120 lives:", dup)
sec = {LABEL[a]: [raw[a, s]["seconds"] for s in SEEDS] for a in ARMS}
print("seconds per run (min / median / max):",
      {k: (min(v), float(np.median(v)), max(v)) for k, v in sec.items()})

A = {a: i for i, a in enumerate(ARMS)}


def is_cause(c):
    return (death == c).astype(float)


# ---------------------------------------------------------------- per-seed measures
def per_life(x, w):                      # mean over a seed's lives -> (arm, seed)
    return x[:, :, w].mean(axis=2)


def rate_pooled(num, den, w, k=1000.0):  # a seed's total over a seed's total
    with np.errstate(invalid="ignore", divide="ignore"):
        return k * num[:, :, w].sum(axis=2) / den[:, :, w].sum(axis=2)


def primary(title, d, above, below, unit):
    print(f"\n{title}")
    full = boot(d)
    print(f"  mean difference {fmt(full)}   ({unit})")
    print(f"  READING: {reading(full, above, below)}")
    print(f"  seeds up {int((d > 0).sum())}, down {int((d < 0).sum())}, tied {int((d == 0).sum())};"
          f"  median {np.median(d):+.4f};  sd {d.std(ddof=1):.4f}")
    print(f"  sign-flip p (two-sided): exact over 2^32 = {signflip_exact(d):.6g};  200,000 draws = {signflip_mc(d):.6g}")
    o = np.argsort(d, kind="stable")
    for name, keep in (("3 highest dropped", o[:-3]), ("3 lowest dropped", o[3:]),
                       ("3 highest and 3 lowest dropped", o[3:-3])):
        t = boot(d[np.sort(keep)])
        print(f"  {name:32s} {fmt(t)}   {reading(t, above, below)}")
    print("  per seed:", " ".join(f"{s}:{v:+.3f}" for s, v in zip(SEEDS, d)))
    return full


head("1. PRIMARY 1 - uses smell: apples per life, lives 41-120, SMELL - SMELL-SHAM, paired by seed")
apl = per_life(apples, LATE)
for a in ARMS:
    print(f"  {LABEL[a]:11s} apples per life {lev(boot(apl[A[a]]), 4)}")
primary("SMELL - SMELL-SHAM", apl[A["smell"]] - apl[A["sham"]], "Bob learned to use smell", "worse", "apples per life")

head("2. PRIMARY 2 - uses the joint sense: self-collision deaths per 1,000 living steps, lives 41-120, SMELL - NO-JOINT")
selfd = is_cause("self")
print("Reading used: per seed, all self-collision deaths of lives 41-120 / all steps of lives 41-120 x 1,000 (pooled).")
sc = rate_pooled(selfd, steps, LATE)
for a in ARMS:
    print(f"  {LABEL[a]:11s} self-collisions per 1,000 steps {lev(boot(sc[A[a]]), 4)}   "
          f"(deaths {int(selfd[A[a]][:, LATE].sum())}, steps {int(steps[A[a]][:, LATE].sum())})")
J = ("the joint sense HURTS (worse)", "the joint sense helps")
primary("SMELL - NO-JOINT (pooled over a seed's lives: main reading)", sc[A["smell"]] - sc[A["nojoint"]], *J,
        "deaths per 1,000 steps")
alt = per_life(1000.0 * selfd / steps, LATE)
print(f"\n  Other reading, each life's own rate averaged over lives: SMELL {alt[A['smell']].mean():.4f}, "
      f"NO-JOINT {alt[A['nojoint']].mean():.4f}")
primary("SMELL - NO-JOINT (averaged over lives: other reading)", alt[A["smell"]] - alt[A["nojoint"]], *J,
        "deaths per 1,000 steps")
fatal = is_cause("wall") + is_cause("self") + is_cause("starved")
t = rate_pooled(selfd, steps - fatal, LATE)
t = boot(t[A["smell"]] - t[A["nojoint"]])
print(f"\n  Other reading of 'living steps' (the step he dies on left out), pooled: {fmt(t)}   {reading(t, *J)}")

# ---------------------------------------------------------------- secondaries
head("3. SECONDARY - the worm's way: per seed P(turn | smell fell) - P(turn | smell rose), lives 41-120")
print("Reading used: counts pooled over a seed's lives 41-120. 'overall' = next to the edge + away from it.")


def worm(arm, sel):
    c = turns[A[arm]][:, LATE][:, :, sel].sum(axis=2)          # seed, life, smell, act
    p = c.sum(axis=1)                                          # pooled over lives
    with np.errstate(invalid="ignore", divide="ignore"):
        pr = p[:, :, 0] / p.sum(axis=2)
        q = c[:, :, :, 0] / c.sum(axis=3)
        dl = q[:, :, 1] - q[:, :, 0]
    ok = ~np.isnan(dl)
    n_ok = ok.sum(axis=1)
    per = np.where(n_ok > 0, np.where(ok, dl, 0).sum(axis=1) / np.maximum(n_ok, 1), np.nan)
    return pr[:, 1], pr[:, 0], pr[:, 2], pr[:, 1] - pr[:, 0], per, p


W = {}
for arm in ("smell", "sham"):
    for nm, sel in (("overall", [0, 1]), ("next to the edge", [0]), ("away from the edge", [1])):
        fell, rose, stay, diff, per, p = worm(arm, sel)
        W[arm, nm] = diff
        t = boot(diff)
        print(f"\n  {LABEL[arm]}, {nm}: steps fell {int(p[:, 1].sum())}, rose {int(p[:, 0].sum())}, "
              f"stayed {int(p[:, 2].sum())}")
        print(f"    P(turn|fell) {np.nanmean(fell):.4f}   P(turn|rose) {np.nanmean(rose):.4f}   "
              f"P(turn|stayed) {np.nanmean(stay):.4f} (n={int((~np.isnan(stay)).sum())})")
        print(f"    fell - rose {fmt(t)}   {'above 0' if t[1] > 0 else 'below 0' if t[2] < 0 else 'spans 0'}"
              f"   seeds up {int((diff > 0).sum())}, down {int((diff < 0).sum())}")
        print(f"    other reading, each life's difference averaged over lives: {fmt(boot(per))}")
print("\n  NOT IN THE PLAN: worm's way, SMELL minus SMELL-SHAM, paired by seed")
for nm in ("overall", "next to the edge", "away from the edge"):
    print(f"    {nm:20s} {fmt(boot(W['smell', nm] - W['sham', nm]))}")

head("4. SECONDARY - apples per life, lives 41-120, against NO-SMELL")
for a in ("smell", "sham"):
    d = apl[A[a]] - apl[A["nosmell"]]
    t = boot(d)
    print(f"  {LABEL[a]:11s} - NO-SMELL  {fmt(t)}   {'above 0' if t[1] > 0 else 'below 0' if t[2] < 0 else 'spans 0'}"
          f"   seeds up {int((d > 0).sum())}, down {int((d < 0).sum())}, tied {int((d == 0).sum())}"
          f"   sign-flip p {signflip_exact(d):.4g}")

for wname, w in (("lives 41-120", LATE), ("all lives 1-120", ALL)):
    head(f"5. SECONDARY - each arm, {wname} (the plan names no window for these, so both are given)")
    nl = steps[0, 0, w].size
    print("Deaths by cause: share of lives (mean of seeds, 95% interval over seeds) and count")
    for a in ARMS:
        for c in CAUSES:
            m = is_cause(c)[A[a]][:, w]
            if c == "full" and m.sum() == 0:
                continue
            print(f"  {LABEL[a]:11s} {c:9s} {lev(boot(m.mean(axis=1)), 4)}   count {int(m.sum())} of {32 * nl}")
    print("Steps per life; survival = share of lives reaching 600 steps; share of steps next to the edge "
          "(pooled over a seed's lives; other reading: each life's share averaged)")
    es, el = rate_pooled(edge, steps, w, 1.0), per_life(edge / steps, w)
    sp, sv = per_life(steps, w), per_life((steps == 600).astype(float), w)
    for a in ARMS:
        i = A[a]
        print(f"  {LABEL[a]:11s} steps {lev(boot(sp[i]), 2)}   survival {lev(boot(sv[i]), 5)}   "
              f"edge {lev(boot(es[i]), 4)}   (edge by life {lev(boot(el[i]), 4)})")
    print("Self-collisions per 1,000 steps by body length. The files hold only the length at the END of each life, so a "
          "life's steps all go to its final length.")
    for a in ARMS:
        i = A[a]
        for nm, lo, hi in BINS:
            inb = ((length[i][:, w] >= lo) & (length[i][:, w] <= hi)).astype(float)
            n_d, n_s = (inb * selfd[i][:, w]).sum(axis=1), (inb * steps[i][:, w]).sum(axis=1)
            r = np.where(n_s > 0, 1000.0 * n_d / np.maximum(n_s, 1), np.nan)
            allp = 1000.0 * n_d.sum() / n_s.sum() if n_s.sum() else math.nan
            print(f"  {LABEL[a]:11s} length {nm:4s} seed mean {lev(boot(r), 4)}   all seeds pooled {allp:.4f}   "
                  f"(deaths {int(n_d.sum())}, steps {int(n_s.sum())}, lives {int(inb.sum())})")
        r = rate_pooled(selfd, steps, w)[i]
        print(f"  {LABEL[a]:11s} all lengths  {lev(boot(r), 4)}")

head("6. SECONDARY - learning curves: apples per life in blocks of 20 lives")
print("  arm          " + "".join(f"{f'{b * 20 + 1}-{b * 20 + 20}':>26s}" for b in range(6)))
for a in ARMS:
    row = [boot(apples[A[a]][:, b * 20:b * 20 + 20].mean(axis=1)) for b in range(6)]
    print(f"  {LABEL[a]:11s}  " + "".join(f"{f'{m:.3f} [{lo:.3f}, {hi:.3f}]':>26s}" for m, lo, hi, _ in row))
print("  last block minus first block, per seed (not named in the plan, for reading the curve):")
for a in ARMS:
    d = apples[A[a]][:, 100:].mean(axis=1) - apples[A[a]][:, :20].mean(axis=1)
    print(f"  {LABEL[a]:11s}  {fmt(boot(d))}")
print("  steps per life in the same blocks:")
for a in ARMS:
    print(f"  {LABEL[a]:11s}  " + "".join(f"{steps[A[a]][:, b * 20:b * 20 + 20].mean():>26.2f}" for b in range(6)))

head("7. NOT IN THE PLAN - NO-JOINT - SMELL on apples per life, lives 41-120")
d = apl[A["nojoint"]] - apl[A["smell"]]
t = boot(d)
print(f"  NO-JOINT - SMELL  {fmt(t)}   {'above 0' if t[1] > 0 else 'below 0' if t[2] < 0 else 'spans 0'}"
      f"   seeds up {int((d > 0).sum())}, down {int((d < 0).sum())}, tied {int((d == 0).sum())}"
      f"   sign-flip p {signflip_exact(d):.4g}")
