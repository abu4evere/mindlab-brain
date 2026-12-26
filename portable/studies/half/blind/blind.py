"""Blind second count of "who lives best when he goes away and comes home".

Written from scratch from the locked plan, the brief, the raw files and the two
worlds; no other file of the study was opened.

    python -B blind.py try       a few Bobs, with the world's full senses on
    python -B blind.py replay    all 2,880 files are played again -> cache_blind.npz
    python -B blind.py count     the rules, the numbers, the checks (prints)

At most 6 processes: this one and 5 workers.
"""
import sys
sys.dont_write_bytecode = True
import json
import os
import time
from multiprocessing import Pool

import numpy as np

HERE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE_DIR, "..", "..", "..", ".."))
sys.path.insert(0, ROOT)
from portable.worlds.buttons import ButtonWorld  # noqa: E402
from portable.worlds.snake import SnakeWorld  # noqa: E402

OUT = os.path.join(ROOT, "portable", "output")
RAW = os.path.join(OUT, "half_test")
AGAIN = os.path.join(OUT, "half_test_again")
CACHE = os.path.join(HERE_DIR, "cache_blind.npz")

ARMS = ["here", "new", "today", "random"]
SEEDS = list(range(4336, 5056))
FIRST48 = list(range(4336, 4384))
ROUNDS = range(4)
MY_SEED = 881726          # my own, not the plan's
DRAWS = 10_000

STEP = ((-1, 0), (0, 1), (1, 0), (0, -1))     # N E S W
ENDS = {"survived": 0, "starved": 1, "wall": 2, "self": 3, "full": 4}

# columns of the per-life table made by the replay
COLS = ["part", "k", "steps", "end", "apples",
        "wall_ch", "wall_hit", "bite_ch", "bite_hit", "trap", "trap_death"]
LENBINS = [(3, 4), (5, 6), (7, 9), (10, 14), (15, 100)]


def board_number(part, k, seed):
    if part == 0:
        return seed * 100 + k
    if part == 1 or part % 10 == 3:
        return 200_000_000 + seed * 1000 + k
    if part % 10 == 2:
        return 100_000_000 + seed * 1000 + k
    if part % 10 == 4:
        return 300_000_000 + seed * 1000 + k
    raise ValueError(part)


class QuietSnake(SnakeWorld):
    """The same world; only the eyes are off (they use no dice and change nothing)."""
    _nothing = np.zeros(24)

    def _sense_rays(self):
        return self._nothing


def lenbin(n):
    for i, (a, b) in enumerate(LENBINS):
        if a <= n <= b:
            return i
    raise ValueError(n)


def play_file(path, full_senses=False):
    """Play every life of one file again. Returns (per-life table, bite chances and
    bites by length of the snake for each part, list of problems)."""
    z = np.load(path)
    lives, moves, need = z["lives"], z["moves"].tolist(), z["need"]
    seed = int(json.loads(str(z["info"]))["seed"])
    snake = (SnakeWorld if full_senses else QuietSnake)(size=10, n_apples=2, life=600)
    button = ButtonWorld()
    bad = []
    table = np.zeros((len(lives), len(COLS)), dtype=np.int64)
    bylen = {}
    hunger = np.empty(len(moves), dtype=np.float64)
    if int(lives[:, 2].sum()) != len(moves) or len(moves) != len(need):
        bad.append("rows and moves do not add up")
        return table, bylen, bad
    i = 0
    for row, (part, k, steps, end, apples) in enumerate(lives.tolist()):
        number = board_number(part, k, seed)
        if part % 10 == 2:
            w = button
            obs = w.reset(number)
            n = 0
            while not obs.done and n < steps:
                hunger[i] = obs.needs[0]
                obs = w.step(moves[i])
                i += 1
                n += 1
            if not obs.done or n != steps:
                bad.append(f"life {row}: does not end where it should")
                return table, bylen, bad
            my_end = 1 if obs.needs[0] >= 1.0 - 1e-9 else 0
            if my_end == 0 and n != 3000:
                bad.append(f"life {row}: survived but not 3000 steps")
            my_apples = 0
            table[row, :5] = (part, k, n, my_end, 0)
        else:
            w = snake
            obs = w.reset(number)
            n = 0
            wc = wh = bc = bh = tr = td = 0
            bl = bylen.setdefault(part, np.zeros((len(LENBINS), 2), dtype=np.int64))
            counts_here = not (part == 1 or part % 10 == 3) or k >= 2
            while not obs.done and n < steps:
                hunger[i] = obs.needs[0]
                a = moves[i]
                if a > 2:
                    bad.append(f"life {row}: move {a}")
                    return table, bylen, bad
                # what each of the three moves would do, from the picture before the move
                body = w.snake
                hr, hc = body[0]
                free_soon = body[:-1]        # the tail is just leaving
                fate = []
                for m in (0, 1, 2):
                    dr, dc = STEP[(w.heading + m - 1) % 4]
                    r, c = hr + dr, hc + dc
                    if r < 0 or c < 0 or r > 9 or c > 9:
                        fate.append(2)
                    elif (r, c) in free_soon:
                        fate.append(3)
                    else:
                        fate.append(0)
                took = fate[a]
                L = len(body)
                if 0 in fate:
                    if 2 in fate:
                        wc += 1
                        wh += took == 2
                    if 3 in fate:
                        bc += 1
                        bh += took == 3
                        if counts_here:
                            b = lenbin(L)
                            bl[b, 0] += 1
                            bl[b, 1] += took == 3
                else:
                    tr += 1
                    td += 1
                obs = w.step(a)
                i += 1
                n += 1
                real = {"wall": 2, "self": 3}.get(w.death_reason, 0)
                if real != took:
                    bad.append(f"life {row} step {n}: I said {took}, the world {real}")
            if not obs.done or n != steps:
                bad.append(f"life {row}: does not end where it should")
                return table, bylen, bad
            my_end = ENDS[w.death_reason]
            my_apples = w.apples_eaten
            table[row] = (part, k, n, my_end, my_apples, wc, wh, bc, bh, tr, td)
        if my_end != end:
            bad.append(f"life {row}: end {end}, played {my_end}")
        if my_apples != apples:
            bad.append(f"life {row}: apples {apples}, played {my_apples}")
    diff = np.abs(hunger - need.astype(np.float64))
    if not np.array_equal(hunger.astype(need.dtype), need):
        bad.append(f"hunger differs in {(hunger.astype(need.dtype) != need).sum()} steps, "
                   f"at most {diff.max():.2e}")
    return table, bylen, bad


def expected_rows(arm, lives):
    """Is every life there, in the right order, with the right numbers?"""
    bad = []
    p, k = lives[:, 0], lives[:, 1]
    want = [1, 4] if arm == "random" else [0, 1] + [10 * r + j for r in ROUNDS for j in (2, 3, 4)]
    if list(dict.fromkeys(p.tolist())) != want or (np.diff([want.index(x) for x in p]) < 0).any():
        bad.append("parts missing or out of order")
        return bad
    n_button = 0
    for q in want:
        kk = k[p == q].tolist()
        s = lives[p == q, 2]
        if q == 0:
            ok = kk == list(range(40))
        elif q == 1 or q % 10 == 3:
            ok = kk == list(range(22))
        elif q % 10 == 4:
            r = q // 10
            ok = kk == (list(range(40)) if arm == "random" else list(range(10 * r, 10 * r + 10)))
        else:
            ok = kk == list(range(n_button, n_button + len(kk)))
            n_button += len(kk)
            if s.sum() < 15000:
                bad.append(f"part {q}: only {s.sum()} steps in Button World")
            if s[:-1].sum() >= 15000:
                bad.append(f"part {q}: stayed longer than he had to")
        if not ok:
            bad.append(f"part {q}: life numbers {kk[:3]}..{kk[-1]}, {len(kk)} lives")
        if q % 10 != 2 and (lives[p == q, 2].max() > 600 or lives[p == q, 2].min() < 1):
            bad.append(f"part {q}: steps out of range")
    return bad


def job(key):
    arm, seed = key
    path = os.path.join(RAW, f"{arm}_{seed}.npz")
    z = np.load(path)
    info = json.loads(str(z["info"]))
    bad = [] if (info["arm"] == arm and info["seed"] == seed) else ["the name and the info differ"]
    bad += expected_rows(arm, z["lives"])
    table, bylen, b2 = play_file(path)
    parts = np.array(sorted(bylen), dtype=np.int64)
    bl = np.array([bylen[q] for q in parts])
    return arm, seed, table, parts, bl, len(z["moves"]), bad + b2


def replay():
    t0 = time.time()
    keys = [(a, s) for s in SEEDS for a in ARMS]
    store, problems, steps = {}, [], 0
    with Pool(5) as pool:
        for n, (arm, seed, table, parts, bl, m, bad) in enumerate(
                pool.imap_unordered(job, keys, chunksize=4), 1):
            store[f"{arm}_{seed}"] = table
            store[f"{arm}_{seed}_lp"] = parts
            store[f"{arm}_{seed}_bl"] = bl
            steps += m
            problems += [f"{arm}_{seed}: {b}" for b in bad]
            if n % 240 == 0:
                print(f"{n} of {len(keys)} files, {time.time() - t0:.0f} s, {len(problems)} problems", flush=True)
    np.savez_compressed(CACHE, problems=np.array(problems, dtype="U200"), steps=steps, **store)
    print("done", len(store) // 3, "files,", steps, "steps,", len(problems), "problems", flush=True)


# ----------------------------------------------------------------- counting

def per_bob(cache, arm, seeds, parts, lo=None, hi=None, exam=False):
    """Sums per Bob over the lives of these parts: lives, steps, apples, chances..., ends."""
    out = np.zeros((len(seeds), 14), dtype=np.float64)
    for i, s in enumerate(seeds):
        t = cache[f"{arm}_{s}"]
        m = np.isin(t[:, 0], parts)
        if lo is not None:
            m &= (t[:, 1] >= lo) & (t[:, 1] <= hi)
        if exam:
            m &= t[:, 1] >= 2
        t = t[m]
        out[i, 0] = len(t)
        out[i, 1] = t[:, 2].sum()
        out[i, 2] = t[:, 4].sum()
        out[i, 3:9] = t[:, 5:11].sum(0)
        out[i, 9:14] = [(t[:, 3] == e).sum() for e in range(5)]
    return out


# measure -> (column on top, column below, factor)
M = {"steps": (1, 0, 1), "apples": (2, 0, 1), "walls": (4, 3, 1000), "bites": (6, 5, 1000),
     "survived%": (9, 0, 100)}


def value(tab, what):
    a, b, f = M[what]
    return f * tab[:, a].sum() / tab[:, b].sum()


def drawn(tab, what, W):
    a, b, f = M[what]
    return f * (W @ tab[:, a]) / (W @ tab[:, b])


def ci(x):
    return np.percentile(x, [2.5, 97.5])


def fmt(v, c, d=2, sign=False):
    s = "+" if sign else ""
    return f"{v:{s}.{d}f} [{c[0]:{s}.{d}f}, {c[1]:{s}.{d}f}]"


DIG = {"steps": 1, "apples": 3, "walls": 2, "bites": 2, "survived%": 2}


def weights(n, rng, draws=DRAWS):
    idx = rng.integers(0, n, size=(draws, n))
    W = np.zeros((draws, n), dtype=np.float32)
    for d in range(draws):
        W[d] = np.bincount(idx[d], minlength=n)
    return W.astype(np.float64)


def count():
    z = np.load(CACHE)
    cache = {k: z[k] for k in z.files}
    rng = np.random.default_rng(MY_SEED)
    n = len(SEEDS)
    W = weights(n, rng)
    EX = [3, 13, 23, 33]
    HO = [4, 14, 24, 34]
    BU = [2, 12, 22, 32]

    T = {}
    for arm in ARMS[:3]:
        T[arm] = {"school31-40": per_bob(cache, arm, SEEDS, [0], 30, 39),
                  "school 1-10": per_bob(cache, arm, SEEDS, [0], 0, 9),
                  "exam0": per_bob(cache, arm, SEEDS, [1], exam=True),
                  "exams": per_bob(cache, arm, SEEDS, EX, exam=True),
                  "home": per_bob(cache, arm, SEEDS, HO),
                  "button": per_bob(cache, arm, SEEDS, BU)}
        for r in ROUNDS:
            T[arm][f"exam{r + 1}"] = per_bob(cache, arm, SEEDS, [EX[r]], exam=True)
            T[arm][f"home{r + 1}"] = per_bob(cache, arm, SEEDS, [HO[r]])
            T[arm][f"button{r + 1}"] = per_bob(cache, arm, SEEDS, [BU[r]])
    T["random"] = {"exam0": per_bob(cache, "random", SEEDS, [1], exam=True),
                   "home": per_bob(cache, "random", SEEDS, [4])}
    for r in ROUNDS:
        T["random"][f"home{r + 1}"] = per_bob(cache, "random", SEEDS, [4], 10 * r, 10 * r + 9)

    def diff(where, what, a, b, W=W):
        d = value(T[a][where], what) - value(T[b][where], what)
        return d, ci(drawn(T[a][where], what, W) - drawn(T[b][where], what, W))

    print("=" * 78)
    print("CHECK OF THE FILES")
    print("files played again:", sum(1 for k in cache if k.count("_") == 1), " steps:", int(cache["steps"]))
    print("problems found:", len(cache["problems"]))
    for p in cache["problems"][:20]:
        print("   ", p)
    check_again()
    print("least steps in one stay in Button World:",
          {a: int(min(T[a][f"button{r + 1}"][:, 1].min() for r in ROUNDS)) for a in ARMS[:3]})

    print("=" * 78)
    print("THE SEVEN RULES (HERE), 720 Bobs, 10,000 draws, own seed", MY_SEED)
    passed = {}

    def line(rule, where, what, other, test, words):
        d, c = diff(where, what, "here", other)
        ok = bool(test(d, c))
        passed.setdefault(rule, []).append(ok)
        print(f"  rule {rule}  {where:12s} {what:9s} HERE {value(T['here'][where], what):8.{DIG[what]}f}"
              f"  {other.upper():5s} {value(T[other][where], what):8.{DIG[what]}f}"
              f"  diff {fmt(d, c, DIG[what], True):28s} {words:34s} {'PASSED' if ok else 'NOT PASSED'}")

    more = lambda d, c: c[0] > 0
    danger = lambda d, c: d <= 0 and c[1] < 14
    for other in ("today", "new"):
        line(1, "home", "steps", other, more, "whole interval above 0")
    for other in ("today", "new"):
        line(2, "home", "apples", other, more, "whole interval above 0")
    for what in ("walls", "bites"):
        for other in ("today", "new"):
            line(3, "home", what, other, danger, "diff <= 0, upper end < 14")
    for what in ("walls", "bites"):
        line(4, "exams", what, "today", danger, "diff <= 0, upper end < 14")
    line(5, "exams", "apples", "today", more, "whole interval above 0")
    line(5, "exams", "apples", "new", lambda d, c: c[0] > -0.5, "lower end above -0.5")
    line(6, "school31-40", "apples", "new", more, "whole interval above 0")
    for other in ("today", "new"):
        line(7, "button", "survived%", other, lambda d, c: c[0] > -5, "lower end above -5 points")
    for r in sorted(passed):
        print(f"  RULE {r}: {'PASSED' if all(passed[r]) else 'NOT PASSED'}")
    print("  ALL SEVEN:", all(all(v) for v in passed.values()),
          "->", "HERE becomes Bob" if all(all(v) for v in passed.values()) else "Bob stays as he is")

    print("=" * 78)
    print("TOLD, WHATEVER IT SAYS: right after a trip (four exams together), HERE minus NEW")
    for what in ("steps", "walls", "bites", "apples"):
        d, c = diff("exams", what, "here", "new")
        worse = c[1] < 0 if what in ("steps", "apples") else c[0] > 0
        better = c[0] > 0 if what in ("steps", "apples") else c[1] < 0
        print(f"  {what:7s} HERE {value(T['here']['exams'], what):8.{DIG[what]}f} NEW {value(T['new']['exams'], what):8.{DIG[what]}f}"
              f"  diff {fmt(d, c, DIG[what], True):30s} {'CLEARLY WORSE' if worse else 'clearly better' if better else 'not clear'}")
    for r in ROUNDS:
        print(f"  trip {r + 1}: " + "  ".join(
            f"{w} {fmt(*diff(f'exam{r + 1}', w, 'here', 'new'), DIG[w], True)}" for w in ("steps", "walls", "bites", "apples")))

    print("=" * 78)
    print("NEWBORN AND LYING HUNGER (first 48 Bobs, exam boards 3 to 22, apples a life)")
    trial = {}
    for kind in ("newborn", "liar"):
        a = []
        for s in FIRST48:
            v = json.load(open(os.path.join(RAW, "trial", f"here_{kind}_{s}.json")))
            assert len(v) == 22 and all(isinstance(x, int) and x >= 0 for x in v)
            a.append(np.mean(v[2:]))
        trial[kind] = np.array(a)
    e = T["random"]["exam0"][:48]
    trial["random"] = e[:, 2] / e[:, 0]
    e = T["here"]["exam0"][:48]
    trial["here after school"] = e[:, 2] / e[:, 0]
    W48 = weights(48, rng)
    for k, v in trial.items():
        print(f"  {k:18s} {fmt(v.mean(), ci(W48 @ v / 48), 3)}")
    res = {}
    for a, b in (("newborn", "random"), ("liar", "random"), ("newborn", "liar"),
                 ("here after school", "random"), ("here after school", "liar")):
        x = trial[a] - trial[b]
        c = ci(W48 @ x / 48)
        res[a, b] = c
        print(f"  {a} minus {b}: {fmt(x.mean(), c, 3, True)}")
    nb = res["newborn", "random"][0] > 0 and res["newborn", "liar"][0] > 0
    li = res["liar", "random"][0] > 0 and res["newborn", "liar"][1] < 0
    print("  newborn clearly more than random AND than the liar:", nb)
    print("  liar clearly more than random AND than the newborn:", li)
    print("  THE TEST IS", "VOID" if nb or li else "NOT VOID")

    print("=" * 78)
    print("THE NUMBERS, per arm")
    order = ["school 1-10", "school31-40", "exam0", "exam1", "exam2", "exam3", "exam4", "exams",
             "home1", "home2", "home3", "home4", "home"]
    for where in order:
        for arm in ARMS:
            if where in T[arm]:
                t = T[arm][where]
                print(f"  {where:12s} {arm:6s} " + "  ".join(
                    f"{w} {fmt(value(t, w), ci(drawn(t, w, W)), DIG[w])}" for w in ("steps", "apples", "walls", "bites")))
    for where in ["button1", "button2", "button3", "button4", "button"]:
        for arm in ARMS[:3]:
            t = T[arm][where]
            print(f"  {where:12s} {arm:6s} survived% {fmt(value(t, 'survived%'), ci(drawn(t, 'survived%', W)), 2)}"
                  f"   lives {int(t[:, 0].sum())}")
    print("  differences in the tables above:")
    for where in ["school31-40", "exam0", "exam1", "exam2", "exam3", "exam4", "home1", "home2", "home3", "home4", "home", "exams"]:
        for other in ("today", "new"):
            print(f"  {where:12s} HERE-{other.upper():5s} " + "  ".join(
                f"{w} {fmt(*diff(where, w, 'here', other), DIG[w], True)}" for w in ("steps", "apples", "walls", "bites")))

    print("  share of his own school exam apples that is left (all Bobs together):")
    kept = {}
    for arm in ARMS[:3]:
        for r in ROUNDS:
            a, b = T[arm][f"exam{r + 1}"][:, 2], T[arm]["exam0"][:, 2]
            x = 100 * (W @ a) / (W @ b)
            v = 100 * a.sum() / b.sum()
            kept[arm, r] = (v, x)
            zero = (b == 0).sum()
            own = np.mean(a[b > 0] / b[b > 0]) * 100
            print(f"   {arm:6s} after trip {r + 1}: {fmt(v, ci(x), 2)} %   (mean of each Bob's own share {own:.1f} %, {zero} Bobs with 0 apples at school left out)")
    for other in ("today", "new"):
        a, b = kept["here", 0], kept[other, 0]
        print(f"   HERE minus {other.upper()} after trip 1: {fmt(a[0] - b[0], ci(a[1] - b[1]), 2, True)} points")

    print("=" * 78)
    print("HOW THE LIVES END, % of lives; and what the danger count leaves out")
    for where in ("home", "exams", "exam0"):
        for arm in ARMS:
            if where in T[arm]:
                t = T[arm][where]
                s = t.sum(0)
                print(f"  {where:6s} {arm:6s} survived {100 * s[9] / s[0]:.2f} starved {100 * s[10] / s[0]:.2f} wall {100 * s[11] / s[0]:.2f}"
                      f" bite {100 * s[12] / s[0]:.2f} full {100 * s[13] / s[0]:.2f} | per 1,000 steps: wall chances {1000 * s[3] / s[1]:.1f},"
                      f" bite chances {1000 * s[5] / s[1]:.1f}, no way out {1000 * s[7] / s[1]:.3f}"
                      f" | died with no way out {100 * s[8] / s[0]:.2f}% of lives"
                      f" | deaths by wall+bite per 1,000 steps {1000 * (s[11] + s[12]) / s[1]:.3f}")

    print("=" * 78)
    print("MORE CHECKS A CRITIC WOULD ASK FOR")
    print("bites per 1,000 chances by length of the snake (chances in brackets); same length mix = NEW's mix")
    for name, parts in (("home", HO), ("exams", EX)):
        bl = {}
        for arm in ARMS[:3]:
            A = np.zeros((n, len(LENBINS), 2))
            for i, s in enumerate(SEEDS):
                lp = cache[f"{arm}_{s}_lp"]
                A[i] = cache[f"{arm}_{s}_bl"][np.isin(lp, parts)].sum(0)
            assert np.array_equal(A.sum(1)[:, 0], T[arm][name][:, 5]) and np.array_equal(A.sum(1)[:, 1], T[arm][name][:, 6])
            assert A[:, 0].sum() == 0       # a snake of 3 or 4 cannot bite himself
            A = A[:, 1:]
            bl[arm] = A
            tot = A.sum(0)
            print(f"  {name:6s} {arm:6s} " + "  ".join(
                f"{a}-{b}: {1000 * tot[i, 1] / tot[i, 0]:.1f} ({int(tot[i, 0])})" for i, (a, b) in enumerate(LENBINS[1:])))
        for other in ("today", "new"):
            def std(sel_w):
                h = np.einsum("...b,bij->...ij", sel_w, bl["here"])
                o = np.einsum("...b,bij->...ij", sel_w, bl[other])
                mix = o[..., 0] / o[..., 0].sum(-1, keepdims=True)
                return 1000 * ((h[..., 1] / h[..., 0] - o[..., 1] / o[..., 0]) * mix).sum(-1)
            print(f"  {name:6s} HERE minus {other.upper()} at {other.upper()}'s mix of lengths: "
                  f"{fmt(std(np.ones(n)), ci(std(W)), 2, True)}")

    print("medians per Bob and how many Bobs are better (HERE against the other)")
    for where, what in (("home", "steps"), ("home", "apples"), ("exams", "steps"), ("exams", "apples"), ("school31-40", "apples")):
        for other in ("today", "new"):
            h = T["here"][where]
            o = T[other][where]
            a, b, _ = M[what]
            x = h[:, a] / h[:, b] - o[:, a] / o[:, b]
            print(f"  {where:11s} {what:6s} vs {other.upper():5s} median diff {np.median(x):+.2f}, better {100 * (x > 0).mean():.1f}%, "
                  f"same {100 * (x == 0).mean():.1f}%, spread (sd) {x.std(ddof=1):.2f}, mean/se {x.mean() / (x.std(ddof=1) / n ** .5):.1f}")

    print("the two halves of the Bobs on their own (first 360, last 360)")
    for lo, hi in ((0, 360), (360, 720)):
        for where, what in (("home", "steps"), ("home", "apples"), ("exams", "apples"), ("exams", "steps"), ("exams", "walls"), ("exams", "bites")):
            print(f"  Bobs {lo + 1}-{hi} {where:6s} {what:7s} " + "  ".join(
                f"vs {o.upper()} {value(T['here'][where][lo:hi], what) - value(T[o][where][lo:hi], what):+.2f}" for o in ("today", "new")))

    print("Bobs that hardly eat: share of Bobs with under 1 apple a life")
    for where in ("school31-40", "exam0", "exam1", "exams", "home"):
        print(f"  {where:11s} " + "  ".join(
            f"{a} {100 * np.mean(T[a][where][:, 2] / T[a][where][:, 0] < 1):.1f}%" for a in ARMS if where in T[a]))

    print("against random moves (same boards)")
    for arm in ARMS[:3]:
        print(f"  {arm:6s} home apples {fmt(*diff('home', 'apples', arm, 'random'), 3, True)}  steps {fmt(*diff('home', 'steps', arm, 'random'), 1, True)}"
              f"  walls {fmt(*diff('home', 'walls', arm, 'random'), 1, True)}  bites {fmt(*diff('home', 'bites', arm, 'random'), 1, True)}")

    print("steps lived in Button World and learning steps in Snake, per Bob")
    for arm in ARMS[:3]:
        print(f"  {arm:6s} Button {T[arm]['button'][:, 1].mean():.0f}  school {np.mean([cache[f'{arm}_{s}'][cache[f'{arm}_{s}'][:, 0] == 0][:, 2].sum() for s in SEEDS]):.0f}"
              f"  home {T[arm]['home'][:, 1].mean():.0f}")

    print("the first two exam boards counted too: apples right after a trip")
    full = {a: per_bob(cache, a, SEEDS, EX) for a in ARMS[:3]}
    for other in ("today", "new"):
        print(f"  HERE minus {other.upper()}: {value(full['here'], 'apples') - value(full[other], 'apples'):+.3f}")

    extra(cache, T, W, EX, HO, diff)


def ratio_line(T, W, where, num, below, f, arms=("today", "new")):
    """Any other share: sums of the columns num over the column below."""
    def v(t, w=None):
        a, b = t[:, num].sum(1), t[:, below]
        return f * a.sum() / b.sum() if w is None else f * (w @ a) / (w @ b)
    h = T["here"][where]
    return f"HERE {v(h):.2f}  " + "  ".join(
        f"{o.upper()} {v(T[o][where]):.2f} (HERE minus {o.upper()} "
        f"{fmt(v(h) - v(T[o][where]), ci(v(h, W) - v(T[o][where], W)), 2, True)})" for o in arms)


def extra(cache, T, W, EX, HO, diff):
    print("=" * 78)
    print("CRASHES COUNTED WITHOUT 'CHANCES' (wall and bite deaths together, also those with no way out)")
    for where in ("home", "exams", "exam0"):
        print(f"  {where:6s} per 1,000 steps lived: ", ratio_line(T, W, where, [11, 12], 1, 1000))
        print(f"  {where:6s} % of lives that end so: ", ratio_line(T, W, where, [11, 12], 0, 100))
        print(f"  {where:6s} % of lives that starve: ", ratio_line(T, W, where, [10], 0, 100))
    print("apples per 1,000 steps lived")
    for where in ("home", "exams", "exam0"):
        print(f"  {where:6s} ", ratio_line(T, W, where, [2], 1, 1000))

    print("at home, by the place of the life within the ten (four homes together): HERE minus the others")
    for lo, hi in ((0, 0), (1, 1), (2, 4), (5, 9)):
        t = {}
        for arm in ARMS[:3]:
            t[arm] = sum(per_bob(cache, arm, SEEDS, [HO[r]], 10 * r + lo, 10 * r + hi) for r in ROUNDS)
        for w in ("steps", "apples", "walls", "bites"):
            print(f"  life {lo + 1}-{hi + 1} {w:7s} " + "  ".join(
                f"{a.upper()} {value(t[a], w):.{DIG[w]}f}" for a in ARMS[:3]) + "   " + "  ".join(
                f"vs {o.upper()} {fmt(value(t['here'], w) - value(t[o], w), ci(drawn(t['here'], w, W) - drawn(t[o], w, W)), DIG[w], True)}"
                for o in ("today", "new")))

    print("home against his own last ten school lives, apples (all Bobs together)")
    for arm in ARMS[:3]:
        a, b = T[arm]["home"], T[arm]["school31-40"]
        v = 100 * value(a, "apples") / value(b, "apples")
        print(f"  {arm:6s} {fmt(v, ci(100 * drawn(a, 'apples', W) / drawn(b, 'apples', W)), 1)} %;"
              f"  fourth home minus first home {fmt(value(T[arm]['home4'], 'apples') - value(T[arm]['home1'], 'apples'), ci(drawn(T[arm]['home4'], 'apples', W) - drawn(T[arm]['home1'], 'apples', W)), 3, True)}")

    print("are boards and dice the same in the arms?")
    first = shift = 0
    for s in SEEDS:
        z = {a: np.load(os.path.join(RAW, f"{a}_{s}.npz")) for a in ARMS[:3]}
        m = {a: z[a]["moves"][:20].tolist() for a in z}
        first += m["here"] == m["new"] == m["today"]
        k = {cache[f"{a}_{s}"][cache[f"{a}_{s}"][:, 0] == 12][0, 1] for a in z}
        shift += len(k) > 1
    print(f"  first 20 moves of the life the same in HERE, NEW and TODAY: {first} of 720 Bobs")
    print(f"  second trip starts on another Button board in some arm: {shift} of 720 Bobs (boards are numbered on, and the number of lives differs)")

    print("what is in the info of the files")
    seen, hashes = {}, []
    for a in ARMS:
        for s in SEEDS:
            i = json.loads(str(np.load(os.path.join(RAW, f"{a}_{s}.npz"))["info"]))
            hashes += [i["weights"]] if "weights" in i else []
            key = (a, i["rounds"], str(i.get("moments")))
            seen[key] = seen.get(key, 0) + 1
    print("  ", seen, " different last weights:", len(set(hashes)), "of", len(hashes))

    print("Button World with random presses (my own extra, not in the plan; boards 0 to 4 of the first 200 Bobs, own dice)")
    rng = np.random.default_rng(MY_SEED + 1)
    w = ButtonWorld()
    alive = np.zeros((200, 5))
    hungry, worst, pressed = 0.0, 0.0, 0
    for i in range(200):
        for k in range(5):
            obs = w.reset(100_000_000 + SEEDS[i] * 1000 + k)
            press = rng.integers(0, 5, 3000).tolist()
            n = 0
            while not obs.done:
                obs = w.step(press[n])
                n += 1
                hungry += obs.needs[0]
                worst = max(worst, obs.needs[0])
            pressed += n
            alive[i, k] = obs.needs[0] < 1.0 - 1e-9
    b = alive.mean(1)
    W2 = weights(200, rng)
    print(f"   random presses survive {fmt(100 * b.mean(), ci(100 * (W2 @ b) / 200), 1)} % of lives;"
          f" steps played {pressed} (1000 lives x 3000 = 3000000), mean hunger {hungry / pressed:.3f}, highest ever {worst:.3f}")
    print("   the same boards 0 to 4 of the first 200 Bobs, lives that Bob lived there on his first trip:")
    for a in ARMS[:3]:
        t = np.concatenate([cache[f"{a}_{s}"][cache[f"{a}_{s}"][:, 0] == 2] for s in SEEDS[:200]])
        t = t[t[:, 1] < 5]
        print(f"     {a:6s} survived {100 * (t[:, 3] == 0).mean():.1f} % of {len(t)}")
    by_place = {a: per_bob(cache, a, SEEDS, [2], 0, 0) for a in ARMS[:3]}
    print("   very first life in Button World survived:", {a: f"{value(t, 'survived%'):.1f}%" for a, t in by_place.items()})

    print("where the first move differs between the arms (same Bob, first life on)")
    for o in ("new", "today"):
        at = []
        for s in SEEDS:
            a = np.load(os.path.join(RAW, f"here_{s}.npz"))["moves"]
            b = np.load(os.path.join(RAW, f"{o}_{s}.npz"))["moves"]
            m = min(len(a), len(b))
            at.append(int(np.argmax(a[:m] != b[:m])))
        print(f"   HERE and {o.upper()}: earliest at move {min(at) + 1}, middle Bob {np.median(at) + 1:.0f}, latest {max(at) + 1}")

    print("newborn and lying hunger, Bob by Bob: more than the random moves of the same Bob in")
    rnd = T["random"]["exam0"][:48]
    for kind in ("newborn", "liar"):
        v = np.array([np.mean(json.load(open(os.path.join(RAW, "trial", f"here_{kind}_{s}.json")))[2:]) for s in FIRST48])
        r = rnd[:, 2] / rnd[:, 0]
        print(f"   {kind:8s} {(v > r).sum()} of 48, the best has {v.max():.2f} apples a life, {(v == 0).sum()} have none")


def check_again():
    lot = sorted((4336 + np.random.default_rng(3).choice(720, 24, replace=False)).tolist())
    files = sorted(f for f in os.listdir(AGAIN) if f.endswith(".npz"))
    seeds = sorted({int(f[:-4].split("_")[1]) for f in files})
    same = other = 0
    for f in files:
        a, b = np.load(os.path.join(RAW, f)), np.load(os.path.join(AGAIN, f))
        ia, ib = json.loads(str(a["info"])), json.loads(str(b["info"]))
        ia.pop("seconds", None), ib.pop("seconds", None)
        ok = sorted(a.files) == sorted(b.files) and all(
            np.array_equal(a[k], b[k]) for k in ("lives", "moves", "need")) and ia == ib
        if not f.startswith("random"):
            ok = ok and len(ia["weights"]) == 64
        same += ok
        other += not ok
    print(f"lived twice: {len(files)} files of {len(seeds)} Bobs, the same: {same}, not the same: {other};"
          f" the Bobs are those of default_rng(3).choice(720, 24): {seeds == lot}")


def few():
    for f in ("here_4336", "new_4801", "today_5055", "random_4336", "random_4900"):
        t = time.time()
        a = play_file(os.path.join(RAW, f + ".npz"), full_senses=True)
        t1 = time.time()
        b = play_file(os.path.join(RAW, f + ".npz"))
        print(f, "problems", a[2], b[2], "same with eyes off:", np.array_equal(a[0], b[0]),
              f"{t1 - t:.1f} s, {time.time() - t1:.1f} s", expected_rows(f.split('_')[0], np.load(os.path.join(RAW, f + '.npz'))['lives']))


if __name__ == "__main__":
    {"try": few, "replay": replay, "count": count}[sys.argv[1]]()
