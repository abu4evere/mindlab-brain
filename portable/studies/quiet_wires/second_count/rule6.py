"""Independent second count of rule 6 (three secret worlds). Written from scratch from the raw files only."""
import os
os.environ["OMP_NUM_THREADS"] = os.environ["OPENBLAS_NUM_THREADS"] = "1"
import json, hashlib, sys
from datetime import datetime
from pathlib import Path
import numpy as np
from scipy import stats

RAW = Path("D:/mindlab/portable/output/worm_secret")
OUT = Path(__file__).with_name("rule6_out.txt")
WORLDS = [("7_3_3_normal_8500", 5152), ("5_3_4_short_4000", 5176), ("11_1_1_far_11500", 5200)]
EXAMS = ["before", "after", "other place"]
rng = np.random.default_rng(90317)
lines = []
def say(*a):
    s = " ".join(str(x) for x in a); lines.append(s); print(s)

def boot(x, n=10_000):
    x = np.asarray(x, float)
    m = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return np.percentile(m, [2.5, 97.5])
def tint(x):
    x = np.asarray(x, float)
    h = stats.t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean() - h, x.mean() + h
def score(first):                       # first: array of 40 first bites
    return 100 * ((first == 1).sum() - (first == 0).sum()) / len(first)
def ci(x):
    b, t = boot(x), tint(x)
    return f"mean {np.mean(x):6.2f}  boot [{b[0]:6.2f}, {b[1]:6.2f}]  t [{t[0]:6.2f}, {t[1]:6.2f}]"

# ---------- 1. integrity
say("=== 1. INTEGRITY")
D, problems, times, hashes = {}, [], [], {}
for w, n0 in WORLDS:
    wt = []
    expected = {f"soft_big_long/{p}_{n}.json" for p in ("worm", "stay") for n in range(n0, n0 + 24)} | \
               {f"random/worm_{n}.json" for n in range(n0, n0 + 24)}
    found = {f"{f.parent.name}/{f.name}" for f in (RAW / w).rglob("*") if f.is_file()}
    if found != expected:
        problems.append((w, "missing", sorted(expected - found), "extra", sorted(found - expected)))
    for rel in sorted(expected & found):
        f = RAW / w / rel
        raw = f.read_bytes()
        try: d = json.loads(raw)
        except Exception as e: problems.append((w, rel, repr(e))); continue
        kind, name = rel.split("/"); part, num = name[:-5].split("_")
        D[w, kind, part, int(num)] = d
        t = f.stat().st_mtime; times.append((t, w, rel)); wt.append(t)
        hashes.setdefault(hashlib.md5(json.dumps(d, sort_keys=True).encode()).hexdigest(), []).append((w, rel))
        if set(d) != {"home", "exams"}: problems.append((w, rel, "keys", list(d)))
        if len(d["home"]) != 2 or not all(np.isfinite(d["home"])): problems.append((w, rel, "home", d["home"]))
        if kind == "random":
            if d["exams"]: problems.append((w, rel, "random has exams"))
            continue
        if set(d["exams"]) != set(EXAMS): problems.append((w, rel, "exam names", list(d["exams"])))
        for e, r in d["exams"].items():
            if len(r) != 40: problems.append((w, rel, e, "rooms", len(r)))
            if any(len(q) != 2 for q in r): problems.append((w, rel, e, "room shape"))
            if any(q[0] not in (1, 0, -1) for q in r): problems.append((w, rel, e, "values"))
            if any((q[0] == -1) != (q[1] == 140) for q in r): problems.append((w, rel, e, "no-bite and 140 steps do not match", [q for q in r if (q[0]==-1)!=(q[1]==140)]))
    say(f"{w}: files read {len(wt)}, first {datetime.fromtimestamp(min(wt)):%Y-%m-%d %H:%M:%S}, last {datetime.fromtimestamp(max(wt)):%Y-%m-%d %H:%M:%S}")
say("files read in all:", len(D), "of 216")
say("first file:", datetime.fromtimestamp(min(times)[0]), *min(times)[1:], "| last:", datetime.fromtimestamp(max(times)[0]), *max(times)[1:])
say("problems:", problems if problems else "none")
say("files with identical content:", [v for v in hashes.values() if len(v) > 1] or "none")
twin_diff = [(w, n) for w, n0 in WORLDS for n in range(n0, n0 + 24)
             if D[w, "soft_big_long", "worm", n]["exams"]["before"] != D[w, "soft_big_long", "stay", n]["exams"]["before"]]
home_diff = [(w, n) for w, n0 in WORLDS for n in range(n0, n0 + 24)
             if D[w, "soft_big_long", "worm", n]["home"] != D[w, "soft_big_long", "stay", n]["home"]]
say("agents whose 'before' differs from the twin's:", twin_diff or "none", "| whose home differs:", home_diff or "none")
for e in EXAMS:
    for part in ("worm", "stay"):
        seen = {}
        for w, n0 in WORLDS:
            for n in range(n0, n0 + 24): seen.setdefault(json.dumps(D[w, "soft_big_long", part, n]["exams"][e]), []).append(n)
        dup = [v for v in seen.values() if len(v) > 1]
        if dup: say(f"same '{e}' list in several agents ({part}):", dup)
say("max steps seen:", max(q[1] for k, d in D.items() for r in d["exams"].values() for q in r),
    "min:", min(q[1] for k, d in D.items() for r in d["exams"].values() for q in r))

def bites(w, part, e, n0): return np.array([[q[0] for q in D[w, "soft_big_long", part, n]["exams"][e]] for n in range(n0, n0 + 24)])
def steps(w, part, e, n0): return np.array([[q[1] for q in D[w, "soft_big_long", part, n]["exams"][e]] for n in range(n0, n0 + 24)])

# ---------- 2. the rule
say("\n=== 2. THE RULE (score, 24 agents, 95% intervals)")
allok = []
for w, n0 in WORLDS:
    for e in ("before", "after"):
        s = np.array([score(r) for r in bites(w, "worm", e, n0)])
        b, t = boot(s), tint(s)
        ok = b[0] > 0 and t[0] > 0; allok.append(ok)
        say(f"{w:18s} {e:7s} mean {s.mean():6.2f}  boot [{b[0]:6.2f}, {b[1]:6.2f}]  t [{t[0]:6.2f}, {t[1]:6.2f}]  sd {s.std(ddof=1):5.2f}  min {s.min():6.1f}  max {s.max():6.1f}  {'HOLDS' if ok else 'FAILS'}")
say("RULE 6:", "PASS" if all(allok) else "FAIL", f"({sum(allok)} of 6 hold)")

# ---------- 3. information
say("\n=== 3. FOR INFORMATION")
for w, n0 in WORLDS:
    say(f"--- {w}")
    S = {(p, e): np.array([score(r) for r in bites(w, p, e, n0)]) for p in ("worm", "stay") for e in EXAMS}
    say("agent 'other place':", ci(S["worm", "other place"]))
    say("twin  'after'      :", ci(S["stay", "after"]))
    say("twin  'other place':", ci(S["stay", "other place"]))
    say("agent after - before     :", ci(S["worm", "after"] - S["worm", "before"]))
    say("agent after - twin after :", ci(S["worm", "after"] - S["stay", "after"]))
    say("agent other - twin other :", ci(S["worm", "other place"] - S["stay", "other place"]))
    gb = {(p, e): (bites(w, p, e, n0) == 1).sum(1) for p in ("worm", "stay") for e in EXAMS}
    k = lambda p, e: int((gb[p, e] >= 30).sum())
    say(f"30+ good of 40: before {k('worm','before')}, after {k('worm','after')}, BOTH before and after {int(((gb['worm','before']>=30)&(gb['worm','after']>=30)).sum())} of 24;"
        f" before+after+other {int(((gb['worm','before']>=30)&(gb['worm','after']>=30)&(gb['worm','other place']>=30)).sum())}; twin before+after {int(((gb['stay','before']>=30)&(gb['stay','after']>=30)).sum())}")
    for e in ("before", "after"):
        s = S["worm", e]
        say(f"score 0 or less, {e}: {int((s <= 0).sum())} of 24", [(n0 + i, round(float(s[i]), 1)) for i in np.where(s <= 0)[0]])
    for p in ("worm", "stay"):
        for e in EXAMS:
            B = bites(w, p, e, n0); T = steps(w, p, e, n0); bit = B >= 0
            say(f"{p} {e:11s}: good {100*(B==1).mean():5.1f}%  bad {100*(B==0).mean():5.1f}%  no bite {100*(B==-1).mean():5.1f}%  good among bites {100*(B==1).sum()/bit.sum():5.1f}%  median steps to bite {np.median(T[bit]):.0f}  agents with 20+ rooms without a bite {int(((B==-1).sum(1)>=20).sum())}")
    H = np.array([D[w, "soft_big_long", "worm", n]["home"] for n in range(n0, n0 + 24)])
    R = np.array([D[w, "random", "worm", n]["home"] for n in range(n0, n0 + 24)])
    say(f"home good bites/1000: agent {H[:,0].mean():.2f} (min {H[:,0].min()}, max {H[:,0].max()}), random {R[:,0].mean():.2f}; agent - random:", ci(H[:, 0] - R[:, 0]), f"; agent beats same-number random in {int((H[:,0]>R[:,0]).sum())} of 24")
    say(f"home bad  bites/1000: agent {H[:,1].mean():.2f}, random {R[:,1].mean():.2f}; good minus bad: agent {(H[:,0]-H[:,1]).mean():.2f}, random {(R[:,0]-R[:,1]).mean():.2f};"
        f" share good: agent {100*H[:,0].sum()/H.sum():.1f}%, random {100*R[:,0].sum()/R.sum():.1f}%; agents with good-bad above random's: {int(((H[:,0]-H[:,1])>(R[:,0]-R[:,1])).sum())} of 24")

# ---------- 4. looking for trouble
say("\n=== 4. LOOKING FOR TROUBLE")
for w, n0 in WORLDS:
    say(f"--- {w}")
    for e in EXAMS:
        B, T = bites(w, "worm", e, n0), steps(w, "worm", e, n0)
        v = (B == 1).astype(int) - (B == 0)
        room, twin = 100 * v[:, 0::2].mean(1), 100 * v[:, 1::2].mean(1)
        a, b = B[:, 0::2], B[:, 1::2]
        say(f"{e:11s} rooms {room.mean():6.2f}  twin rooms {twin.mean():6.2f}  difference {ci(room - twin)}")
        say(f"            pairs: both good {100*((a==1)&(b==1)).mean():4.1f}%  one good one bad {100*(((a==1)&(b==0))|((a==0)&(b==1))).mean():4.1f}%  both bad {100*((a==0)&(b==0)).mean():4.1f}%  with a no-bite {100*((a==-1)|(b==-1)).mean():4.1f}%")
        rs = 100 * v.mean(0)                                   # each room over the 24 agents
        ps = (rs[0::2] + rs[1::2]) / 2
        say(f"            room pairs with mean score above 0: {int((ps>0).sum())} of 20 (lowest {ps.min():.1f}); interval over the 20 pairs: {ci(ps)}")
        bit = B >= 0
        cuts = [(1, 1), (2, 3), (4, 10), (11, 139)]
        say("            good among bites by steps:", "  ".join(f"{lo}-{hi}: {100*(B[bit&(T>=lo)&(T<=hi)]==1).mean():.0f}% (n={int((bit&(T>=lo)&(T<=hi)).sum())})" for lo, hi in cuts if (bit&(T>=lo)&(T<=hi)).any()))
    X = {e: np.array([score(r) for r in bites(w, "worm", e, n0)]) for e in EXAMS}
    say("agent scores before:", X["before"].tolist()); say("agent scores after :", X["after"].tolist()); say("agent scores other :", X["other place"].tolist())
    say(f"rank correlation before-after {stats.spearmanr(X['before'], X['after'])[0]:.2f}")
    for e in ("before", "after"):
        say(f"{e}: sign test (above 0 / below 0) p = {stats.binomtest(int((X[e]>0).sum()), int((X[e]!=0).sum())).pvalue:.2g}; mean without the best 3 agents {np.sort(X[e])[:-3].mean():.2f}; median {np.median(X[e]):.2f}")
# ---------- 5. follow-up checks, added after seeing sections 1-4
say("\n=== 5. FOLLOW-UP CHECKS (added after seeing 1-4)")
for w, n0 in WORLDS:
    say(f"--- {w}")
    R = np.array([D[w, "random", "worm", n]["home"] for n in range(n0, n0 + 24)])
    H = np.array([D[w, "soft_big_long", "worm", n]["home"] for n in range(n0, n0 + 24)])
    say(f"random moves at home: share of good bites {100*R[:,0].sum()/R.sum():.1f}%")
    lose = [(n0 + i, H[i].tolist(), R[i].tolist()) for i in np.where(H[:, 0] <= R[:, 0])[0]]
    say("agents not above random in good bites (number, agent home, random home):", lose or "none")
    for p, e in (("worm", "before"), ("worm", "after"), ("worm", "other place"), ("stay", "after"), ("stay", "other place")):
        B, T = bites(w, p, e, n0), steps(w, p, e, n0)
        a, b, ta, tb = B[:, 0::2], B[:, 1::2], T[:, 0::2], T[:, 1::2]
        ga, gb_ = 100*(a==1).sum()/(a>=0).sum(), 100*(b==1).sum()/(b>=0).sum()
        split = ((a==1)&(b==0))|((a==0)&(b==1))
        say(f"{p} {e:11s}: good among bites, rooms {ga:.0f}% twin rooms {gb_:.0f}%; split pairs {int(split.sum())} of {split.size} (good only in twin room {int(((a==0)&(b==1)).sum())}, only in room {int(((a==1)&(b==0)).sum())}), same step in both {int((split&(ta==tb)).sum())}, of these at step 1: {int((split&(ta==tb)&(ta==1)).sum())}")
    # are the rooms the same for all agents / for before and after? (does a step-1 bite cluster by room pair?)
    one = {e: (steps(w, "worm", e, n0) == 1).reshape(24, 20, 2).any(2) for e in EXAMS}
    for e in EXAMS:
        x = one[e]; real = x.sum(0).var()
        perm = np.array([np.array([r[rng.permutation(20)] for r in x]).sum(0).var() for _ in range(2000)])
        say(f"step-1 bites per room pair over agents, {e}: {x.sum(0).tolist()}  spread {real:.1f} vs shuffled {perm.mean():.1f} (p {(1+(perm>=real).sum())/2001:.4f})")
    say(f"correlation per room pair of step-1 bites, before with after: {np.corrcoef(one['before'].sum(0), one['after'].sum(0))[0,1]:.2f}")
    sameA = np.mean([(one['before'][i] == one['after'][i]).mean() for i in range(24)])
    otherA = np.mean([(one['before'][i] == one['after'][j]).mean() for i in range(24) for j in range(24) if i != j])
    say(f"agreement before/after of step-1 pairs: same agent {sameA:.2f}, different agents {otherA:.2f}")
    # strict variants of the score
    for e in ("before", "after"):
        B, T = bites(w, "worm", e, n0), steps(w, "worm", e, n0)
        cond = np.array([100*((r==1).sum()-(r==0).sum())/max(1,(r>=0).sum()) for r in B])
        a, b = B[:, 0::2], B[:, 1::2]
        strict = 100*(((a==1)&(b==1)).mean(1) - ((a==0)&(b==0)).mean(1))
        nob = np.array([100*((r==1).mean() - (r!=1).mean()) for r in B])
        say(f"{e}: only rooms with a bite {ci(cond)} | both-good minus both-bad pairs {ci(strict)} | no bite counted as bad {ci(nob)}")
    b4, af, st = (np.array([score(r) for r in bites(w, p, e, n0)]) for p, e in (("worm","before"),("worm","after"),("stay","after")))
    say("twin after - before (what more home life gives):", ci(st - b4))
    say(f"agents that lost 30+ points before to after: {int((af-b4<=-30).sum())}, gained 30+: {int((af-b4>=30).sum())}; twins lost 30+: {int((st-b4<=-30).sum())}; agents 30+ below own twin after: {int((af-st<=-30).sum())}, 30+ above: {int((af-st>=30).sum())}")
for e in ("before", "after"):
    allX = [np.array([score(r) for r in bites(w, "worm", e, n0)]) for w, n0 in WORLDS]
    say(f"all 72 agents, {e}: {ci(np.concatenate(allX))}")
say("\n--- the easy half and the hard half (rooms / twin rooms), each alone")
for w, n0 in WORLDS:
    for e in ("before", "after"):
        B, T = bites(w, "worm", e, n0), steps(w, "worm", e, n0); v = 100*((B==1).astype(int)-(B==0))
        say(f"{w:18s} {e:7s} rooms alone {ci(v[:,0::2].mean(1))} | twin rooms alone {ci(v[:,1::2].mean(1))}")
say("5_3_4: is 3 good + 4 bad (read from the world's name) enough to explain the gap? predicted good among bites if a bite falls on a good food w times as easily as on a bad one:")
for e in ("before", "after"):
    B = bites("5_3_4_short_4000", "worm", e, 5176); a, b = B[:,0::2], B[:,1::2]
    ga, gb_ = (a==1).sum()/(a>=0).sum(), (b==1).sum()/(b>=0).sum()
    ws = np.linspace(1, 30, 5801); pa, pb = 3*ws/(3*ws+4), 4*ws/(4*ws+3); i = np.argmin(abs(pa+pb-ga-gb_))
    say(f"   {e}: w {ws[i]:.1f} predicts {100*pa[i]:.0f}% / {100*pb[i]:.0f}% (gap {100*(pb[i]-pa[i]):.1f}), seen {100*ga:.0f}% / {100*gb_:.0f}% (gap {100*(gb_-ga):.1f})")
say("--- the odd agents: [good, bad, none] of 40")
for w, n in (("11_1_1_far_11500", 5212), ("11_1_1_far_11500", 5223), ("11_1_1_far_11500", 5203), ("5_3_4_short_4000", 5195), ("5_3_4_short_4000", 5193)):
    d = {p: D[w, "soft_big_long", p, n] for p in ("worm", "stay")}
    c = lambda r: [sum(q[0] == k for q in r) for k in (1, 0, -1)]
    say(f"   {n} home {d['worm']['home']}: before {c(d['worm']['exams']['before'])} after {c(d['worm']['exams']['after'])} other {c(d['worm']['exams']['other place'])} | twin after {c(d['stay']['exams']['after'])}")
r = np.array([D["11_1_1_far_11500", "random", "worm", n]["home"] for n in range(5200, 5224)])
shuf = [len({(x, y) for x, y in zip(r[:,0], rng.permutation(r[:,1]))}) < 24 for _ in range(5000)]
say(f"chance that at least two of the 24 random files in the far world share both home numbers: about {100*np.mean(shuf):.0f}%")
OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
