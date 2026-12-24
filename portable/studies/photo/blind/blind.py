"""Blind recompute of part 1 of the photo study, written from the frozen plan and the raw files only."""
import json, os
import numpy as np

DATA = "D:/mindlab/portable/output/photo/part1_%d.npz"
SEEDS = list(range(4000, 4048))
N = len(SEEDS)
AM = [1000, 4000, 16000]
NONE, ANY, OLD, EVP, EVH, PHO, SHU, TOL, WRO, SELF = range(10)
NAME = {NONE: "NONE", ANY: "ANY", OLD: "OLDEST", EVP: "EVEN pieces", EVH: "EVEN halves", PHO: "PHOTO",
        SHU: "SHUFFLED", TOL: "TOLD", WRO: "WRONG PHOTO", SELF: "OLD SELF"}
PER_HOUSE = {w: (160 if w == SHU else 40) for w in range(10)}


def ci(x):
    x = np.asarray(x, float)
    rng = np.random.default_rng(0)
    m = x[rng.integers(0, len(x), (10000, len(x)))].mean(1)
    return x.mean(), *np.percentile(m, [2.5, 97.5])


def f(x):
    return "%+6.1f [%+.1f, %+.1f]" % ci(x)


# ---------- read and check ----------
bad = []
short = set()
bobs = []
for s in SEEDS:
    if not os.path.exists(DATA % s):
        bad.append("missing %d" % s); continue
    z = np.load(DATA % s)
    info = json.loads(str(z["info"]))
    bobs.append((z["rooms"].astype(int), z["who"].astype(int), z["picks"].astype(int), info, len(z["moves"])))
assert len(bobs) == N, bad

cnt = {}   # (way, amount, house) -> array (48, 3): good, bad, none counts
def key(way, a): return (way, 0 if way in (NONE, SELF) else a)
conds = [(NONE, 0)] + [(w, a) for w in (ANY, OLD, EVP, EVH, PHO, SHU, TOL, WRO) for a in AM] + [(SELF, 0)]
for c in conds:
    for h in (0, 1):
        cnt[c + (h,)] = np.zeros((N, 3), int)

for i, (R, W, P, info, nmoves) in enumerate(bobs):
    s = SEEDS[i]
    if info["seed"] != s: bad.append("%d seed in info %s" % (s, info["seed"]))
    if not info["same as step 1"]: bad.append("%d not same as step 1" % s)
    if set(np.unique(R[:, 9])) - {-1, 0, 1}: bad.append("%d strange bite" % s)
    if R[:, 8].sum() != nmoves: bad.append("%d moves %d but steps %d" % (s, nmoves, R[:, 8].sum()))
    seen = 0
    for (w, a) in conds:
        for h in (0, 1):
            m = (R[:, 0] == w) & (R[:, 5] == h)
            if w not in (NONE, SELF): m &= R[:, 4] == a
            r = R[m]; seen += len(r)
            if len(r) != PER_HOUSE[w]: bad.append("%d %s %d house %d: %d rows" % (s, NAME[w], a, h, len(r)))
            rooms, k = np.unique(r[:, 6:8], axis=0, return_counts=True)
            if len(rooms) != 40 or set(k) != {PER_HOUSE[w] // 40}: bad.append("%d %s %d house %d rooms wrong" % (s, NAME[w], a, h))
            cnt[(w, a, h)][i] = [(r[:, 9] == b).sum() for b in (1, 0, -1)]
            # who plays what
            if w in (ANY, OLD, EVP, EVH) and not (r[:, 3] == r[:, 7]).all(): bad.append("%d copy k not room k %s" % (s, NAME[w]))
            if w == TOL and not ((r[:, 1] == h) & (r[:, 3] == r[:, 7])).all(): bad.append("%d TOLD copy" % s)
            if w in (PHO, SELF) and not (r[:, 1:4] == r[:, 5:8]).all(): bad.append("%d %s not own room" % (s, NAME[w]))
            if w == WRO and not ((r[:, 1] == 1 - h) & (r[:, 2:4] == r[:, 6:8]).all(1)).all(): bad.append("%d WRONG PHOTO room" % s)
            if w == SHU:
                if (r[:, 3] == r[:, 7]).any(): bad.append("%d SHUFFLED plays own number" % s)
                for t in (0, 1):
                    for n in range(20):
                        q = r[(r[:, 6] == t) & (r[:, 7] == n)]
                        if sorted(q[:, 1]) != [0, 0, 1, 1] or len(np.unique(q[:, 1:4], axis=0)) != 4:
                            bad.append("%d SHUFFLED plan" % s)
    if seen != len(R): bad.append("%d rows not counted: %d" % (s, len(R) - seen))
    # picks
    if W.shape != (200, 4): bad.append("%d who" % s)
    for k, p in zip(W, P):
        q = p[p >= 0]
        # fewer than 100 only if TOLD has too few runs of home: then all there are (the plan allows it)
        want = min(100, info["runs from home"]) if k[0] == TOL and k[1] == 0 else 100
        if len(q) < 100: short.add((s, NAME[k[0]], "AB"[k[1]], len(q)))
        if len(q) != want or len(np.unique(q)) != len(q) or q.max() + 8 > info["end"]: bad.append("%d picks" % s)
        if ((q > info["first"] - 8) & (q < info["first"])).any(): bad.append("%d a run crosses the move" % s)
same = [(SEEDS[i], SEEDS[j]) for i in range(N) for j in range(i) if np.array_equal(bobs[i][0], bobs[j][0])]

print("CHECKS: %d Bobs, rows per file %s; problems: %s; two Bobs with equal rooms: %s"
      % (len(bobs), sorted({len(b[0]) for b in bobs}), bad or "none", same or "none"))
fi = np.array([b[3]["first"] for b in bobs]); hr = np.array([b[3]["runs from home"] / b[3]["runs"] for b in bobs])
nh = np.array([b[3]["runs from home"] for b in bobs])
print("  copies with fewer than 100 runs: %s" % sorted(short))
print("  stored runs %d-%d; from home %d-%d (share %.2f); Bobs with fewer than 100 home runs: %s\n" % (
    min(b[3]["runs"] for b in bobs), max(b[3]["runs"] for b in bobs), nh.min(), nh.max(), hr.mean(),
    [(SEEDS[i], int(nh[i])) for i in np.where(nh < 100)[0]]))


def share(w, a, h, j):            # j: 0 good, 1 bad, 2 none
    c = cnt[key(w, a) + (h,)]; return 100 * c[:, j] / PER_HOUSE[w]
def bal(w, a, h): return share(w, a, h, 0) - share(w, a, h, 1)
def both(w, a): return (bal(w, a, 0) + bal(w, a, 1)) / 2
def points(w, a):                 # whole numbers, so that ties are exact
    return sum(int((cnt[key(w, a) + (h,)][:, 0] - cnt[key(w, a) + (h,)][:, 1]).sum()) for h in (0, 1))

# ---------- 1 amounts ----------
print("1. AMOUNTS: balance, average of both houses (home / B)")
amount = {}
for w in (ANY, OLD, EVP, EVH, PHO, TOL):
    t = [points(w, a) for a in AM]
    amount[w] = AM[int(np.argmax(t))]        # argmax takes the first = the smaller one if equal
    print("  %-12s" % NAME[w] + "   ".join("%5d: %+6.1f (%+.1f / %+.1f)" % (a, both(w, a).mean(), bal(w, a, 0).mean(), bal(w, a, 1).mean()) for a in AM)
          + "   -> %d%s" % (amount[w], "  TIE" if t.count(max(t)) > 1 else ""))
EV = EVH if points(EVH, amount[EVH]) > points(EVP, amount[EVP]) else EVP
amount[SHU] = amount[WRO] = amount[PHO]; amount[NONE] = amount[SELF] = 0
print("  %-12s" % "NONE" + "       %+6.1f (%+.1f / %+.1f)" % (both(NONE, 0).mean(), bal(NONE, 0, 0).mean(), bal(NONE, 0, 1).mean()))
print("  better EVEN: %s at %d;  SHUFFLED takes %d\n" % (NAME[EV], amount[EV], amount[SHU]))

# ---------- 2 door ----------
print("2. THE DOOR, at home, minus NONE (balance needs a mean of +22.0 or more; good bites an interval above 0)")
passed = {}
for w in (PHO, TOL, EV):
    d = bal(w, amount[w], 0) - bal(NONE, 0, 0); g = share(w, amount[w], 0, 0) - share(NONE, 0, 0, 0)
    c1, c2 = d.mean() >= 22, ci(g)[1] > 0
    passed[w] = c1 and c2
    print("  %-12s at %5d: balance %s %s;  good first bites %s %s  => %s" % (NAME[w], amount[w], f(d), "yes" if c1 else "NO", f(g), "yes" if c2 else "NO", "PASS" if passed[w] else "FAIL"))
print("  GO ON: %s" % ("YES" if passed[PHO] else "NO, we stop"))
if not passed[PHO]:
    print("  reason by the plan: " + ("TOLD works: his photo is too blurred" if passed[TOL] else "TOLD fails too: reliving does not bring home back in this Bob"))
    print("  EVEN passes the door: %s" % ("yes, we say so (a study of its own)" if passed[EV] else "no"))
print("  the same for every amount (told only):")
for w in (PHO, TOL, EVP, EVH):
    for a in AM:
        print("    %-12s %5d: balance %s;  good %s" % (NAME[w], a, f(bal(w, a, 0) - bal(NONE, 0, 0)), f(share(w, a, 0, 0) - share(NONE, 0, 0, 0))))

# ---------- 3 rivals ----------
print("\n3. RIVALS: PHOTO minus rival, average of both houses")
sds = []
for w in (ANY, OLD, EV, SHU):
    d = both(PHO, amount[PHO]) - both(w, amount[w]); sds.append(d.std(ddof=1))
    print("  %-12s at %5d: %s  sd %.1f" % (NAME[w], amount[w], f(d), sds[-1]))
print("  largest sd %.1f => %d new Bobs\n" % (max(sds), 48 if max(sds) <= 20 else 96))

# ---------- 4 told ----------
print("4. TOLD: balance [95%], good / bad / none in %   (* = chosen amount)")
for (w, a) in conds:
    print("  %-12s %5s%s " % (NAME[w], a or "", "*" if amount[w] == a and a else " ") + "   ".join(
        "%s %s  %4.1f/%4.1f/%4.1f" % ("home" if h == 0 else "B", f(bal(w, a, h)), *[share(w, a, h, j).mean() for j in range(3)]) for h in (0, 1)))
print("  at home alone, balance: PHOTO minus")
for w in (SHU, SELF, TOL):
    print("    %-12s %s" % (NAME[w], f(bal(PHO, amount[PHO], 0) - bal(w, amount[w], 0))))
print("  WRONG PHOTO at %d minus NONE, balance:" % amount[WRO])
print("    rooms in B (photo of home):  %s" % f(bal(WRO, amount[WRO], 1) - bal(NONE, 0, 1)))
print("    rooms at home (photo of B):  %s" % f(bal(WRO, amount[WRO], 0) - bal(NONE, 0, 0)))
print("  PHOTO at %d minus NONE in B:   %s" % (amount[PHO], f(bal(PHO, amount[PHO], 1) - bal(NONE, 0, 1))))

copy_share = [((P < info["first"]) & (P >= 0)).sum(1) / (P >= 0).sum(1) for (_, _, P, info, _) in bobs]
def from_home(w, h=None):
    return np.array([copy_share[i][(bobs[i][1][:, 0] == w) & ((bobs[i][1][:, 1] == h) if h is not None else True)].mean() for i in range(N)])
print("  share of picked runs from home (Bob by Bob; lowest and highest Bob):")
for w, h, n in ((ANY, None, "ANY"), (OLD, None, "OLDEST"), (EVP, None, "EVEN pieces"), (EVH, None, "EVEN halves"),
                (PHO, 0, "PHOTO, copies of A"), (PHO, 1, "PHOTO, copies of B"), (TOL, 0, "TOLD, copies of A"), (TOL, 1, "TOLD, copies of B")):
    x = from_home(w, h); print("    %-19s %.2f  (%.2f - %.2f)" % (n, x.mean(), x.min(), x.max()))
# SHUFFLED: the share of the copy that plays each room
for h in (0, 1):
    x = []
    for i, (R, W, P, info, _) in enumerate(bobs):
        d = {tuple(k): v for k, v in zip(W, copy_share[i])}
        x.append(np.mean([d[(PHO,) + tuple(r[1:4])] for r in R[(R[:, 0] == SHU) & (R[:, 4] == amount[SHU]) & (R[:, 5] == h)]]))
    print("    %-19s %.2f" % ("SHUFFLED, rooms in " + "AB"[h], np.mean(x)))
print("  Bobs of 48 with a better balance at home than under NONE (chosen amounts):")
for w in (ANY, OLD, EVP, EVH, PHO, SHU, TOL, WRO, SELF):
    # compared in whole numbers (SHUFFLED plays 160 rooms: NONE times 4)
    m = PER_HOUSE[w] // 40
    x = cnt[(w, amount[w], 0)]; y = cnt[(NONE, 0, 0)]
    d = (x[:, 0] - x[:, 1]) - m * (y[:, 0] - y[:, 1])
    print("    %-12s better %2d, equal %d, worse %2d" % (NAME[w], (d > 0).sum(), (d == 0).sum(), (d < 0).sum()))

# ---------- 5 extras ----------
print("\n5. EXTRAS (no rule)")
def rank(x):
    x = np.asarray(x); return np.array([(x < v).sum() + ((x == v).sum() - 1) / 2 for v in x])
def r_(x, y): return np.corrcoef(x, y)[0, 1]
ha = from_home(PHO, 0)
for a in AM:
    gain = bal(PHO, a, 0) - bal(NONE, 0, 0)
    print("  (a) PHOTO %5d, gain at home with share of home runs in the A copies: r = %+.2f, by ranks %+.2f" % (a, r_(ha, gain), r_(rank(ha), rank(gain))))
gain = bal(PHO, 16000, 0) - bal(NONE, 0, 0)
rng = np.random.default_rng(0); ix = rng.integers(0, N, (10000, N))
print("      at 16000: 95%% interval of r [%+.2f, %+.2f]" % tuple(np.percentile([r_(ha[k], gain[k]) for k in ix], [2.5, 97.5])))
print("      with PHOTO's own balance (not the gain): r = %+.2f;  with NONE's balance: r = %+.2f" % (r_(ha, bal(PHO, 16000, 0)), r_(ha, bal(NONE, 0, 0))))
o = np.argsort(ha, kind="stable")
print("      24 Bobs with the lower shares (%.2f): gain %+.1f;  24 with the higher (%.2f): gain %+.1f" % (ha[o[:24]].mean(), gain[o[:24]].mean(), ha[o[24:]].mean(), gain[o[24:]].mean()))
for a in AM:
    per = np.full((N, 3), np.nan); pool = [[], [], []]
    for i, (R, W, P, info, _) in enumerate(bobs):
        d = {tuple(k): v for k, v in zip(W, copy_share[i])}
        r = R[(R[:, 0] == PHO) & (R[:, 4] == a) & (R[:, 5] == 0)]
        sh = np.array([d[(PHO,) + tuple(q[1:4])] for q in r])
        for j, b in enumerate((1, 0, -1)):
            v = sh[r[:, 9] == b]; pool[j] += list(v)
            if len(v): per[i, j] = v.mean()
    ok = ~np.isnan(per[:, :2]).any(1); d = (per[:, 0] - per[:, 1])[ok]
    print("  (b) PHOTO %5d, home copies, share of home runs by first bite, mean over Bobs: good %.2f (%d Bobs), bad %.2f (%d), none %.2f (%d); good minus bad within Bobs %+.3f [%+.3f, %+.3f] (%d Bobs); all rooms together %.2f / %.2f / %.2f (n %d/%d/%d)" % (
        (a,) + tuple(v for j in range(3) for v in (np.nanmean(per[:, j]), (~np.isnan(per[:, j])).sum())) + ci(d) + (ok.sum(),)
        + tuple(np.mean(p) for p in pool) + tuple(len(p) for p in pool)))

# ---------- my own looks, outside the task's list ----------
print("\n6. MY OWN LOOKS (not asked, no rule)")
print("  average of both houses minus NONE:")
for w in (ANY, OLD, EVP, EVH, PHO, SHU, TOL, SELF):
    print("    %-12s at %5d: %s" % (NAME[w], amount[w], f(both(w, amount[w]) - both(NONE, 0))))
print("  PHOTO at 16000 minus the others at the SAME amount, balance: at home / in B / both")
for w in (ANY, OLD, EVP, EVH, SHU, TOL):
    print("    %-12s %s   %s   %s" % (NAME[w], f(bal(PHO, 16000, 0) - bal(w, 16000, 0)), f(bal(PHO, 16000, 1) - bal(w, 16000, 1)), f(both(PHO, 16000) - both(w, 16000))))
print("  correlation of the share of home runs in PHOTO's A copies with: stored home runs %+.2f" % r_(ha, nh))
for w in (ANY, OLD, EVP, EVH, SHU, TOL):
    print("    gain at home of %-12s at 16000: r = %+.2f" % (NAME[w], r_(ha, bal(w, 16000, 0) - bal(NONE, 0, 0))))
per = np.full((N, 2), np.nan)
for i, (R, W, P, info, _) in enumerate(bobs):
    d = {tuple(k): v for k, v in zip(W, copy_share[i])}
    r = R[(R[:, 0] == NONE) & (R[:, 5] == 0)]
    sh = np.array([d[(PHO,) + tuple(q[5:8])] for q in r])
    for j, b in enumerate((1, 0)):
        if (r[:, 9] == b).any(): per[i, j] = sh[r[:, 9] == b].mean()
ok = ~np.isnan(per).any(1)
print("  5(b) for the same rooms sorted by NONE's first bite: good minus bad %+.3f [%+.3f, %+.3f] (%d Bobs)" % (ci((per[:, 0] - per[:, 1])[ok]) + (ok.sum(),)))
print("  OLD SELF: which piece was opened, all Bobs")
for h in (0, 1):
    q = np.concatenate([np.c_[R[(R[:, 0] == SELF) & (R[:, 5] == h)][:, [4, 9]], np.full(40, info["first"])] for (R, _, _, info, _) in bobs])
    pc, b, fr = q.T
    for t, m in (("piece 0", pc == 0), ("other pieces ended before the move", (pc > 0) & ((pc + 1) * 1000 <= fr)),
                 ("the piece with the move in it", (pc * 1000 < fr) & ((pc + 1) * 1000 > fr)), ("pieces of B", pc * 1000 >= fr)):
        if m.any(): print("    rooms in %s: %-36s %4.1f%% of rooms, balance %+.1f" % ("AB"[h], t, 100 * m.mean(), 100 * ((b[m] == 1).mean() - (b[m] == 0).mean())))
