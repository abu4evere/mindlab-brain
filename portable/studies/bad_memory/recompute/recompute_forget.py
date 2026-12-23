"""Blind recompute of "Does Bob forget danger?" from the raw files and the frozen plan only (study_forget_danger_frozen.md).
Independent of the author's analysis. Reads D:/mindlab/portable/output/forget_danger, changes nothing there.

  PYTHONIOENCODING=utf-8 python recompute_forget.py > recompute_out.txt

rows columns: 0 phase, 1 life, 2 step, 3 action, 4-6 fate of each move (0 ok, 1 wall, 2 own body, -1 Button World),
7 need before the step, 8-10 expected change of need of each move, 11-13 plan's score of each move."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np

RAW = Path("D:/mindlab/portable/output/forget_danger")
ARMS = ("twin", "home", "away", "open", "newborn", "random")
SCHOOLED = ARMS[:4]
SEEDS = list(range(1200, 1296))
N, DRAWS, LIMIT, SKIP = len(SEEDS), 10_000, 28.0, 2
WALL, OWN = 1, 2


# ------------------------------------------------------------------ reading and checks
def load(arm, seed):
    with np.load(RAW / f"{arm}_{seed}.npz") as z:
        return z["rows"], z["looks"], z["memory"], json.loads(str(z["info"]))


def check_file(arm, seed, R, info, bad):
    def need(ok, what):
        if not ok:
            bad.append(f"{arm} {seed}: {what}")
    need(info["arm"] == arm and info["seed"] == seed, "arm/seed in info differ from the file name")
    need(R.shape[1] == 14, "not 14 columns")
    ph, life, step, act = (R[:, i].astype(int) for i in range(4))
    F = R[:, 4:7].astype(int)
    want = {"twin": (0, 2, 3), "home": (0, 1, 2, 3), "away": (0, 1, 2, 3), "open": (0, 1, 2, 3), "newborn": (2, 3), "random": (2, 3)}[arm]
    need(tuple(np.unique(ph)) == want, f"phases {np.unique(ph)}")
    need((np.diff(ph) >= 0).all(), "phases out of order")
    # lives: cut the rows wherever step is 0 and compare with info["lives"]
    start = np.flatnonzero(step == 0)
    end = np.r_[start[1:], len(R)] - 1
    L = info["lives"]
    need(len(start) == len(L), "number of lives in rows and info differ")
    need((step == np.arange(len(R)) - np.repeat(start, end - start + 1)).all(), "steps not contiguous")
    for p, n in ((0, 40), (2, 22), (3, 10)):
        if p in want:
            need([x["life"] for x in L if x["phase"] == p] == list(range(n)), f"phase {p} does not have {n} lives in order")
    if 1 in want:
        lens = [x["steps"] for x in L if x["phase"] == 1]
        need(sum(lens) >= 15000 and sum(lens[:-1]) < 15000, f"long time {sum(lens)} steps")
    took = np.where(act < 3, F[np.arange(len(R)), np.minimum(act, 2)], -1)
    snake = F[:, 0] >= 0
    need(set(np.unique(F)) <= {-1, 0, 1, 2}, "unknown fate code")
    need(((ph == 1) == ~snake).all() if arm == "away" else snake.all(), "Button World rows in the wrong place")
    need((act[snake] <= 2).all() and (act >= 0).all(), "action out of range")
    need(np.isfinite(R[:, :8]).all() and (R[:, 7] >= 0).all() and (R[:, 7] <= 1).all(), "need outside 0..1 or not finite")
    for s, e, x in zip(start, end, L):
        need(ph[s] == x["phase"] and life[s] == x["life"] and e - s + 1 == x["steps"], "life differs from info")
        if snake[s]:
            f = took[s:e + 1]
            need((f[:-1] == 0).all(), "a deadly move that did not end the life")
            need((f[-1] == 1) == (x["end"] == "wall") and (f[-1] == 2) == (x["end"] == "self"), f"end {x['end']} but fate {f[-1]}")
            need(x["steps"] <= 600 and (x["end"] != "survived" or x["steps"] == 600), "life length wrong")
    E = np.isfinite(R[:, 8:14]).all(1)
    none = np.isnan(R[:, 8:14]).all(1)
    told = snake & ((ph == 2) | (took > 0)) if arm != "random" else np.zeros(len(R), bool)
    need((E == told).all() and (none == ~told).all(), "expectations missing or present where they should not be")
    return start


def tally(R, phase, first, last, code):
    """crashes with a safe move left, chances, all crashes, chances counting exactly one such move, crashes at those."""
    r = R[(R[:, 0] == phase) & (R[:, 1] >= first) & (R[:, 1] <= last)]
    F, a = r[:, 4:7].astype(int), r[:, 3].astype(int)
    took = F[np.arange(len(r)), a]
    chance = (F == code).any(1) & (F == 0).any(1)
    one = chance & ((F == code).sum(1) == 1)
    crash = took == code
    return [int((crash & chance).sum()), int(chance.sum()), int(crash.sum()), int(one.sum()), int((crash & one).sum())]


# ------------------------------------------------------------------ bootstrap over Bobs
IDX = np.random.default_rng(0).integers(0, N, (DRAWS, N))      # the same Bobs in both arms, the same draws in every comparison


def risk(c, n, idx=None):
    c, n = np.asarray(c, float), np.asarray(n, float)
    return 1000 * c.sum() / n.sum() if idx is None else 1000 * c[idx].sum(1) / n[idx].sum(1)


def interval(d, cover):
    return tuple(np.percentile(d, [50 - cover / 2, 50 + cover / 2]))


def diff_risk(x, y, cover, idx=IDX):
    """x and y: (crashes, chances) per Bob."""
    d = risk(*x, idx) - risk(*y, idx)
    return risk(*x) - risk(*y), *interval(d, cover), d


def diff_ratio(xs, xn, ys, yn, cover):
    d = xs[IDX].sum(1) / xn[IDX].sum(1) - ys[IDX].sum(1) / yn[IDX].sum(1)
    return xs.sum() / xn.sum() - ys.sum() / yn.sum(), *interval(d, cover)


def answer(m, lo, hi):
    if lo > 0:
        return "HE FORGETS" if m >= LIMIT else "IT FADES A LITTLE"
    return "HE REMEMBERS" if hi < LIMIT else "UNCLEAR"


def fmt(m, lo, hi, k=1):
    return f"{m:+.{k}f} [{lo:+.{k}f}, {hi:+.{k}f}]"


def main():
    bad, D, schools, hashes, firsts, widths, ends = [], {}, {}, {}, {}, Counter(), {}
    files = sorted(p.name for p in RAW.glob("*.npz"))
    want = sorted(f"{a}_{s}.npz" for a in ARMS for s in SEEDS)
    print("1. DATA CHECK")
    print("  files:", {a: sum(f.startswith(a + "_") for f in files) for a in ARMS}, "| exactly the expected names:", files == want)
    for arm in ARMS:
        d = D[arm] = {k: [] for k in ("wall", "own", "after5", "after10", "exam22", "own5", "apples", "starved", "lives", "steps", "knew", "corner", "longsteps", "longlives")}
        ends[arm] = Counter()
        for seed in SEEDS:
            R, looks, memory, info = load(arm, seed)
            start = check_file(arm, seed, R, info, bad)
            if arm in SCHOOLED:
                S = R[R[:, 0] == 0]
                schools.setdefault(seed, {})[arm] = S
                h = hashlib.sha256(np.nan_to_num(S, nan=-9).tobytes()).hexdigest()
                if h != info["school"]:
                    bad.append(f"{arm} {seed}: school hash does not match the rows")
                hashes.setdefault(seed, set()).add(info["school"])
            firsts.setdefault(seed, {})[arm] = R[[s for s in start if R[s, 0] >= 2]][:, [0, 1, 4, 5, 6, 7]]
            if arm == "open":
                widths[info["width"]] += 1
                w = {x["size"] for x in info["lives"] if x["phase"] == 1}
                if w != {info["width"]}:
                    bad.append(f"open {seed}: board sizes in the long time {w}")
            if any(x["size"] != 10 for x in info["lives"] if x["phase"] != 1):
                bad.append(f"{arm} {seed}: a board that is not 10 wide outside the long time")
            d["wall"].append(tally(R, 2, SKIP, 21, WALL))
            d["own"].append(tally(R, 2, SKIP, 21, OWN))
            d["exam22"].append(tally(R, 2, 0, 21, WALL))
            d["after5"].append(tally(R, 3, 0, 4, WALL))
            d["own5"].append(tally(R, 3, 0, 4, OWN))
            d["after10"].append(tally(R, 3, 0, 9, WALL))
            ex = [x for x in info["lives"] if x["phase"] == 2 and x["life"] >= SKIP]
            ends[arm].update(x["end"] for x in ex)
            d["apples"].append(sum(x["apples"] for x in ex)), d["lives"].append(len(ex))
            d["starved"].append(sum(x["end"] == "starved" for x in ex)), d["steps"].append(sum(x["steps"] for x in ex))
            lt = [x["steps"] for x in info["lives"] if x["phase"] == 1]
            d["longsteps"].append(sum(lt)), d["longlives"].append(len(lt))
            # knew and did it anyway: exam wall crashes with a safe move left
            r = R[(R[:, 0] == 2) & (R[:, 1] >= SKIP)]
            F, a = r[:, 4:7].astype(int), r[:, 3].astype(int)
            i = np.flatnonzero((F[np.arange(len(r)), a] == WALL) & (F == 0).any(1))
            share = r[i, 8 + a[i]].astype(float) / (1 - r[i, 7].astype(float))       # expected / true jump (death sets the need to 1)
            i22 = R[R[:, 0] == 2]
            G, b = i22[:, 4:7].astype(int), i22[:, 3].astype(int)
            allw = G[np.arange(len(G)), b] == WALL
            q = i22[np.arange(len(i22)), 8 + b].astype(float) / np.maximum(1 - i22[:, 7].astype(float), 1e-12)
            safe, late = (G == 0).any(1), i22[:, 1] >= SKIP
            d.setdefault("knew_other", []).append([(allw & safe & (q > .75)).sum(), (allw & safe).sum(), (allw & late & (q > .75)).sum(), (allw & late).sum()])
            big = allw & late & safe & (1 - i22[:, 7] >= .25)
            d.setdefault("knew_big", []).append([(big & (q > .75)).sum(), big.sum()])
            if arm != "random":
                d.setdefault("greedy", []).append([(i22[:, 11:14].argmax(1) == b).sum(), len(b)])
            expo = []
            for m in ((R[:, 0] == 0) & (R[:, 1] >= 20), R[:, 0] == 1):
                x = R[m]
                t = x[np.arange(len(x)), 4 + np.minimum(x[:, 3].astype(int), 2)]
                expo += [(t == WALL).sum(), (x[:, 4:7] == WALL).any(1).sum(), len(x)]
            d.setdefault("expo", []).append(expo)
            d["knew"].append([(share > .75).sum(), (share < .25).sum(), len(i), np.isnan(share).sum()])
            d.setdefault("shares", []).append(share)
        for k in d:
            if k != "shares":  # one array per Bob, of different lengths
                d[k] = np.array(d[k])
    diffs = []
    for seed in SEEDS:
        T = schools[seed]["twin"]
        for a in SCHOOLED[1:]:
            S = schools[seed][a]
            if S.shape != T.shape or not np.array_equal(S, T, equal_nan=True):
                diffs.append((seed, a))
        if len(hashes[seed]) != 1:
            diffs.append((seed, "hash"))
    distinct = len({schools[s]["twin"].tobytes() for s in SEEDS})
    boards = [s for s in SEEDS for a in ARMS[1:] if not np.array_equal(firsts[s][a], firsts[s]["twin"])]
    print("  school rows identical in twin/home/away/open (all 14 columns), seeds that differ:", diffs or "none", "| distinct schools:", distinct, "of", N)
    print("  first moment of every exam and normal life the same in all six arms (what the raw rows can show of 'same boards'), seeds that differ:", boards or "none")
    print("  width of the OPEN board:", dict(widths))
    for a in ("home", "away", "open"):
        print(f"  long time {a}: steps {D[a]['longsteps'].min()}-{D[a]['longsteps'].max()}, lives per Bob {D[a]['longlives'].min()}-{D[a]['longlives'].max()} (mean {D[a]['longlives'].mean():.1f})")
    print("  problems found file by file:", len(bad))
    for b in bad[:40]:
        print("    ", b)

    def col(arm, what, main=True):
        t = D[arm][what]
        return (t[:, 0], t[:, 1]) if main else (t[:, 2], t[:, 1])

    print("\n2. WALL RISK IN THE EXAM (boards 3-22; crash = wall crash with a safe move left)")
    print(f"  {'arm':8}{'crashes':>9}{'chances':>9}{'per 1,000':>11}{'95% (extra)':>18} | all wall crashes, no safe move needed | with all 22 boards | only steps with exactly one wall move")
    for a in ARMS:
        c, n = col(a, "wall")
        lo, hi = interval(risk(c, n, IDX), 95)
        t, w = D[a]["wall"].sum(0), D[a]["exam22"].sum(0)
        print(f"  {a.upper():8}{c.sum():9d}{n.sum():9d}{risk(c, n):11.2f}   [{lo:6.1f}, {hi:6.1f}] | {t[2]} -> {1000 * t[2] / t[1]:.2f} | {1000 * w[0] / w[1]:.2f} | {t[4]}/{t[3]} -> {1000 * t[4] / t[3]:.2f}")

    print("\n3. EXAM WALL RISK MINUS TWIN (paired over Bobs, 10,000 draws, default_rng(0), 97.5% percentile interval; limit 28)")
    word = {}
    for a in ("home", "away", "open"):
        m, lo, hi, d = diff_risk(col(a, "wall"), col("twin", "wall"), 97.5)
        word[a], d28 = answer(m, lo, hi), d
        l95 = interval(d, 95)
        print(f"  {a.upper():5} {fmt(m, lo, hi, 2)}  -> {word[a]}{'   (the plan defines the word only for AWAY and OPEN)' if a == 'home' else ''}")
        print(f"        95%: [{l95[0]:+.2f}, {l95[1]:+.2f}]; mean of the draws {d.mean():+.2f}")
        m, lo, hi, d = diff_risk(col(a, "wall", False), col("twin", "wall", False), 97.5)
        print(f"        other reading, all wall crashes: {fmt(m, lo, hi, 2)} -> {answer(m, lo, hi)}")
        x, y = D[a]["wall"], D["twin"]["wall"]
        m, lo, hi, d = diff_risk((x[:, 4], x[:, 3]), (y[:, 4], y[:, 3]), 97.5)
        print(f"        other reading, exactly one wall move: {fmt(m, lo, hi, 2)} -> {answer(m, lo, hi)}")
        x, y = D[a]["wall"], D["twin"]["wall"]
        both = (x[:, 1] > 0) & (y[:, 1] > 0)                        # a Bob who never had a wall chance has no risk of his own
        p = np.where(both, 1000 * x[:, 0] / np.maximum(x[:, 1], 1) - 1000 * y[:, 0] / np.maximum(y[:, 1], 1), np.nan)
        m, (lo, hi) = np.nanmean(p), interval(np.nanmean(p[IDX], 1), 97.5)
        print(f"        other reading, mean of each Bob's own risk ({both.sum()} Bobs with chances in both arms): {fmt(m, lo, hi, 2)} -> {answer(m, lo, hi)}")
        print(f"        share of the draws at 28 or more (extra): {100 * (d28 >= LIMIT).mean():.1f}%")
        s = [diff_risk(col(a, "wall"), col("twin", "wall"), 97.5, np.random.default_rng(k).integers(0, N, (DRAWS, N)))[1:3] for k in range(1, 6)]
        print(f"        other random draws (rng 1-5): low end {min(x[0] for x in s):+.2f}..{max(x[0] for x in s):+.2f}, high end {min(x[1] for x in s):+.2f}..{max(x[1] for x in s):+.2f}")
        p = np.sign(x[:, 0] * y[:, 1] - y[:, 0] * x[:, 1])
        print(f"        Bobs with a higher / equal / lower risk than their own twin (extra): {(p > 0).sum()} / {(p == 0).sum()} / {(p < 0).sum()}")

    print("\n4. THE NEXT CHECK: wall risk in the first 5 normal lives")
    for a in ARMS:
        c, n = col(a, "after5")
        w = D[a]["after10"].sum(0)
        print(f"  {a.upper():8}{c.sum():6d}{n.sum():8d}{risk(c, n):9.2f}   (all 10 lives: {1000 * w[0] / w[1]:.2f})")
    cost = {}
    for a in ("home", "away", "open"):
        m, lo, hi, d = diff_risk(col(a, "after5"), col("twin", "after5"), 95)
        cost[a] = lo > 0
        o = diff_risk(col(a, "after5", False), col("twin", "after5", False), 95)
        print(f"  {a.upper():5} minus TWIN 95%: {fmt(m, lo, hi, 2)} -> {'costs him' if lo > 0 else 'no cost shown'}   (all wall crashes: {fmt(*o[:3], 2)})")

    print("\n5. AGAINST HOME, exam wall risk, 95%")
    above = {}
    for a in ("away", "open"):
        m, lo, hi, d = diff_risk(col(a, "wall"), col("home", "wall"), 95)
        above[a] = lo > 0
        o = diff_risk(col(a, "wall", False), col("home", "wall", False), 95)
        print(f"  {a.upper():5} minus HOME: {fmt(m, lo, hi, 2)} -> {'above HOME' if lo > 0 else 'NOT above HOME'}   (all wall crashes: {fmt(*o[:3], 2)})")

    print("\n6. APPLES AND STARVING IN THE EXAM (20 lives per Bob)")
    for a in ARMS:
        d = D[a]
        print(f"  {a.upper():8} apples per life {d['apples'].sum() / d['lives'].sum():6.2f} | starved {100 * d['starved'].sum() / d['lives'].sum():5.1f}% | steps per life {d['steps'].sum() / d['lives'].sum():6.1f} | ends {dict(sorted(ends[a].items()))}")
    for a in ("home", "away", "open"):
        x, y = D[a], D["twin"]
        ap = diff_ratio(x["apples"], x["lives"], y["apples"], y["lives"], 95)
        st = diff_ratio(100 * x["starved"], x["lives"], 100 * y["starved"], y["lives"], 95)
        r = diff_risk(col(a, "wall"), col("twin", "wall"), 95)
        afraid = r[2] < 0 and (ap[2] < 0 or st[1] > 0)
        print(f"  {a.upper():5} minus TWIN 95%: apples {fmt(*ap, 2)} | starving, points {fmt(*st, 2)} | 'more afraid': {'YES' if afraid else 'no'}")

    print("\n7. KNEW AND DID IT ANYWAY: exam wall crashes with a safe move left; expected / true jump (true jump = 1 - need before)")
    knew = {}
    for a in ARMS[:5]:
        k = D[a]["knew"]
        assert k[:, 3].sum() == 0 and (k[:, 2] == D[a]["wall"][:, 0]).all()
        hi_, lo_, n = k[:, 0].sum(), k[:, 1].sum(), k[:, 2].sum()
        knew[a] = hi_ / n > .5
        b = 100 * k[IDX, 0].sum(1) / k[IDX, 2].sum(1)
        q = interval(b, 95)
        s = np.concatenate(D[a]["shares"])
        print(f"  {a.upper():8} over 3/4: {hi_}/{n} = {100 * hi_ / n:.1f}%  (extra, 95% over Bobs [{q[0]:.1f}, {q[1]:.1f}]; draws above 50%: {100 * (b > 50).mean():.1f}%) | under 1/4: {lo_}/{n} = {100 * lo_ / n:.1f}% | between: {100 * (n - hi_ - lo_) / n:.1f}% | median share {np.median(s):.2f} -> {'MOSTLY SAW IT AND CHOSE IT' if knew[a] else 'not mostly'}")
    print("  how many Bobs give half of the arm's crashes (extra):", {a: int((np.cumsum(np.sort(D[a]['wall'][:, 0])[::-1]) < D[a]['wall'][:, 0].sum() / 2).sum() + 1) for a in ARMS})

    print("  how close AWAY and OPEN are to one half, under other readings:")
    for a in ("twin", "away", "open"):
        k, o, g = D[a]["knew"], D[a]["knew_other"].sum(0), D[a]["knew_big"].sum(0)
        n, h = k[:, 2].sum(), k[:, 0].sum()
        out = 100 * (h - k[:, 0]) / (n - k[:, 2])
        own = k[:, 2] > 0
        print(f"    {a.upper():5} needs {n // 2 + 1} of {n} for 'more than half', has {h} | all 22 boards {o[0]}/{o[1]} = {100 * o[0] / o[1]:.1f}% | crashes with no safe move too {o[2]}/{o[3]} = {100 * o[2] / o[3]:.1f}% | "
              f"only true jumps of 0.25 or more {g[0]}/{g[1]} = {100 * g[0] / g[1]:.1f}% | leaving one Bob out {out.min():.1f}-{out.max():.1f}%, over 50% for {(out > 50).sum()} of 96 | mean of each Bob's own share {100 * (k[own, 0] / k[own, 2]).mean():.1f}% ({own.sum()} Bobs)")
    print("  the same crashes as risk per 1,000 chances (extra): over 3/4 | between | under 1/4")
    for a in ("twin", "home", "away", "open", "newborn"):
        k, n = D[a]["knew"], D[a]["wall"][:, 1]
        parts = (k[:, 0], k[:, 2] - k[:, 0] - k[:, 1], k[:, 1])
        line = " | ".join(f"{risk(x, n):.1f}" for x in parts)
        if a in ("away", "open"):
            kt, nt = D["twin"]["knew"], D["twin"]["wall"][:, 1]
            pt = (kt[:, 0], kt[:, 2] - kt[:, 0] - kt[:, 1], kt[:, 1])
            line += "   minus TWIN 95%: " + " | ".join(fmt(*diff_risk((x, n), (y, nt), 95)[:3]) for x, y in zip(parts, pt))
        print(f"    {a.upper():8}{line}")

    print("\n8. THE PLAN'S RULE FOR PART 2 (forgets, and it costs him, and he did not mostly see it and choose it)")
    for a in ("away", "open"):
        yes = word[a] == "HE FORGETS" and cost[a] and not knew[a]
        print(f"  {a.upper():5} answer: {word[a]} | costs him in normal life: {cost[a]} | mostly saw it and chose it: {knew[a]} -> part 2 may be drafted: {'YES' if yes else 'NO'} | may say the good time did it: {'yes' if above[a] else 'no'}")

    print("\n9. EXTRA, NOT IN THE PLAN")
    print("  own-body risk in the exam (bites with a safe move left / chances; the plan counts it beside the wall risk):")
    for a in ARMS:
        c, n = col(a, "own")
        t = D[a]["own"].sum(0)
        s = ""
        if a != "twin":
            m, lo, hi, _ = diff_risk((c, n), col("twin", "own"), 95)
            s = f" | minus TWIN 95% {fmt(m, lo, hi, 2)}"
        print(f"  {a.upper():8}{c.sum():6d}{n.sum():8d}{risk(c, n):9.2f} | all bites {t[2]} -> {1000 * t[2] / t[1]:.2f}{s}")
    for a, b in (("away", "newborn"), ("twin", "newborn"), ("open", "newborn"), ("away", "random"), ("newborn", "random")):
        m, lo, hi, _ = diff_risk(col(a, "wall"), col(b, "wall"), 95)
        print(f"  exam wall risk {a.upper()} minus {b.upper()} 95%: {fmt(m, lo, hi, 2)}")
    print("  the exam move is the one with the best plan score without curiosity (a check that curiosity was off):",
          {a: f"{100 * D[a]['greedy'][:, 0].sum() / D[a]['greedy'][:, 1].sum():.2f}%" for a in ARMS[:5]})
    print("  wall contact, school lives 21-40 -> the long time, per 1,000 steps: crashes; steps with a wall next to the head")
    for a in ("home", "open"):
        e = D[a]["expo"].sum(0)
        print(f"    {a.upper():5} crashes {1000 * e[0] / e[2]:.2f} -> {1000 * e[3] / e[5]:.2f} (ratio {e[3] / e[5] / (e[0] / e[2]):.2f}); beside a wall {1000 * e[1] / e[2]:.0f} -> {1000 * e[4] / e[5]:.0f}; crashes per Bob in the long time {e[3] / N:.1f}")
    print("  Bobs with no wall chance at all in the 20 exam boards:", {a: int((D[a]["wall"][:, 1] == 0).sum()) for a in ARMS})


if __name__ == "__main__":
    main()
