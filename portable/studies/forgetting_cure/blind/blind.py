"""Blind second count of "the cure for forgetting". Own code, written from BRIEF.md and the locked plan only.
  python blind.py test             the code on things with a known answer
  python blind.py table CACHE.npz  read the 7,680 files once (4 processes) into one table (kept outside the repository)
  python blind.py count CACHE.npz  everything the plan decides, from that table
"""
import hashlib, json, os, sys
import numpy as np

RAW = "D:/mindlab/portable/output/forgetting_cure/"
ARMS = ["today", "new", "big", "small", "own", "newborn_new", "newborn_big", "random"]
SNAKE = ["today", "new", "big", "small", "own", "random"]          # arms with exams
SEEDS = np.arange(3000, 3960)
SCHOOL, EXAM1, BUTTON, EXAM2, HOME = range(5)
MY_SEED = 20261225
DRAWS = 10_000

# ---------------------------------------------------------------- one Bob in one arm
PARTCOLS = ["lives", "steps", "apples", "end0", "end1", "end2", "end3", "end4",
            "wchance", "wcrash", "bchance", "bcrash", "wall_all", "bite_all"]


def summarise(lives, moves, fate, need):
    """-> table[5 parts, PARTCOLS] and a list of file faults. In the exams lives 0 and 1 are left out."""
    out = np.zeros((5, len(PARTCOLS)), np.int64)
    faults = []
    part, num, steps, end, apples = lives.T.astype(np.int64)
    n = int(steps.sum())
    if not (len(moves) == len(fate) == len(need) == n):
        faults.append(f"steps {n} moves {len(moves)} fate {len(fate)} need {len(need)}")
        return out, faults
    if (steps < 1).any() or (np.diff(part) < 0).any():
        faults.append("life without steps, or parts out of order")
    for p in np.unique(part):
        if not np.array_equal(num[part == p], np.arange((part == p).sum())):
            faults.append(f"life numbers of part {p}")
    snake = part != BUTTON
    if not (np.isin(end[snake], [0, 1, 2, 3, 4]).all() and np.isin(end[~snake], [0, 1]).all()):
        faults.append("strange ending")
    if (apples[~snake] != 0).any():
        faults.append("apples in Button World")
    of_life = np.repeat(np.arange(len(lives)), steps)              # which life each step belongs to
    counted = ~(((part == EXAM1) | (part == EXAM2)) & (num < 2))
    sp, sc = part[of_life], counted[of_life]
    st_snake = sp != BUTTON
    if (fate[~st_snake] != 9).any() or not np.isin(fate[st_snake], [0, 1, 2]).all():
        faults.append("fate codes")
    if (moves[st_snake] > 2).any():
        faults.append("Snake move above 2")
    chosen = np.full(n, 9)
    chosen[st_snake] = fate[np.nonzero(st_snake)[0], np.minimum(moves[st_snake], 2)]
    # the move that was taken and the end of the life must tell the same story
    last = np.cumsum(steps) - 1
    is_last = np.zeros(n, bool); is_last[last] = True
    if (chosen[st_snake & ~is_last] != 0).any():
        faults.append("a deadly move in the middle of a life")
    want = np.where(end == 2, 1, np.where(end == 3, 2, 0))
    if (chosen[last][snake] != want[snake]).any():
        faults.append(f"last move and ending differ in {(chosen[last][snake] != want[snake]).sum()} lives")
    # apples once more, from the hunger: it rises every step and falls (or stays 0) after an apple
    same_life = of_life[1:] == of_life[:-1]
    ate = same_life & (np.diff(need) <= 0) & st_snake[1:]
    seen = np.bincount(of_life[1:][ate], minlength=len(lives))
    miss = apples[snake] - seen[snake]                             # an apple on the last step cannot be seen
    if not np.isin(miss, [0, 1]).all():
        faults.append(f"apples and hunger differ in {(~np.isin(miss, [0, 1])).sum()} lives")

    safe = (fate == 0).any(1)
    wch = st_snake & (fate == 1).any(1) & safe
    bch = st_snake & (fate == 2).any(1) & safe
    for p in range(5):
        L = (part == p) & counted
        S = (sp == p) & sc
        out[p, 0], out[p, 1], out[p, 2] = L.sum(), steps[L].sum(), apples[L].sum()
        for e in range(5):
            out[p, 3 + e] = (end[L] == e).sum()
        out[p, 8] = (S & wch).sum();  out[p, 9] = (S & wch & (chosen == 1)).sum()
        out[p, 10] = (S & bch).sum(); out[p, 11] = (S & bch & (chosen == 2)).sum()
        out[p, 12] = (S & (chosen == 1)).sum(); out[p, 13] = (S & (chosen == 2)).sum()
    return out, faults


def slow(lives, moves, fate):
    """The same table by plain loops, as a check of summarise()."""
    out = np.zeros((5, len(PARTCOLS)), np.int64); t = 0
    for p, k, s, e, a in lives.tolist():
        use = not (p in (1, 3) and k < 2)
        if use:
            out[p, 0] += 1; out[p, 1] += s; out[p, 2] += a; out[p, 3 + e] += 1
        for i in range(t, t + s):
            f = fate[i].tolist()
            if not use or p == 2:
                continue
            took = f[moves[i]]
            if 1 in f and 0 in f:
                out[p, 8] += 1; out[p, 9] += took == 1
            if 2 in f and 0 in f:
                out[p, 10] += 1; out[p, 11] += took == 2
            out[p, 12] += took == 1; out[p, 13] += took == 2
        t += s
    return out


def digest(z, upto_exam1):
    """fingerprint of school + first exam (or of the whole record)"""
    L = z["lives"]; h = hashlib.sha256()
    keep = L[:, 0] <= EXAM1 if upto_exam1 else np.ones(len(L), bool)
    n = int(L[keep, 2].sum())
    for a in (L[keep], z["moves"][:n], z["fate"][:n], z["need"][:n]):
        h.update(np.ascontiguousarray(a).tobytes())
    return h.hexdigest()


def one_seed(seed):
    tab = np.zeros((len(ARMS), 5, len(PARTCOLS)), np.int64)
    bw = np.full((len(ARMS), 40), -1, np.int64)                    # Button World lives in order: 1 survived, 0 not
    aux = np.zeros((len(ARMS), 6)); faults = []; dig = {}
    for i, arm in enumerate(ARMS):
        with np.load(f"{RAW}{arm}_{seed}.npz") as f:
            z = {k: f[k] for k in f.files}
        info = json.loads(str(z["info"])); L = z["lives"]
        tab[i], fa = summarise(L, z["moves"], z["fate"], z["need"])
        if info["seed"] != seed or info["arm"] != arm:
            fa.append("name inside the file differs")
        parts = {0: 40, 1: 22, 3: 22, 4: 10}
        if arm == "random": parts[0] = 0
        if arm.startswith("newborn"): parts = {0: 0, 1: 0, 3: 0, 4: 0}
        for p, n in parts.items():
            if (L[:, 0] == p).sum() != n: fa.append(f"part {p}: {(L[:, 0] == p).sum()} lives, not {n}")
        b = L[L[:, 0] == BUTTON]
        if b[:, 2].sum() < 15000: fa.append(f"only {b[:, 2].sum()} steps in Button World")
        if b[:-1, 2].sum() >= 15000: fa.append("one Button World life too many")
        if (b[b[:, 3] == 0, 2] != 3000).any() or (b[b[:, 3] == 1, 2] >= 3000).any(): fa.append("Button World length")
        bw[i, :len(b)] = b[:, 3] == 0
        s = L[L[:, 0] != BUTTON]
        aux[i] = [s[s[:, 3] == 0, 2].min(initial=99999), s[s[:, 3] == 0, 2].max(initial=0),
                  z["need"].max(), len(b), b[:, 2].sum(), info["seconds"]]
        dig[arm] = (digest(z, True) if arm in SNAKE else "", digest(z, False), info.get("weights", ""))
        # the two exams start from the same state: the same hunger
        if arm in SNAKE and arm != "random":
            start = np.cumsum(np.r_[0, L[:, 2]])[:-1]
            a, c = start[(L[:, 0] == EXAM1)][0], start[(L[:, 0] == EXAM2)][0]
            if z["need"][a] != z["need"][c] or not np.array_equal(z["fate"][a], z["fate"][c]):
                fa.append("the two exams do not start alike")
        faults += [(seed, arm, x) for x in fa]
    return tab, bw, aux, faults, dig


# ---------------------------------------------------------------- draws
def weights(n, draws, seed):
    """how often each Bob is drawn, [draws, n]: whole Bobs, with putting back"""
    idx = np.random.default_rng(seed).integers(0, n, (draws, n))
    w = np.zeros((draws, n)); np.add.at(w, (np.arange(draws)[:, None], idx), 1)
    return w


def ci(x):
    return np.percentile(x, [2.5, 97.5])


def ratio(w, a, b):
    """sum a / sum b: measured, and in every draw"""
    return a.sum() / b.sum(), (w @ a) / (w @ b)


# ---------------------------------------------------------------- known answers
def test():
    # 1. a record written by hand; the right numbers were counted with a pencil
    lives = np.array([[1, 0, 1, 2, 0], [1, 1, 1, 3, 0], [1, 2, 4, 2, 1], [2, 0, 2, 1, 0],
                      [3, 0, 1, 2, 0], [3, 1, 1, 2, 0], [3, 2, 3, 3, 1], [3, 3, 2, 2, 0]], np.int32)
    fate = np.array([[1, 0, 0], [2, 0, 0],
                     [0, 1, 0], [0, 0, 2], [1, 0, 2], [1, 0, 0],
                     [9, 9, 9], [9, 9, 9],
                     [1, 0, 0], [0, 0, 1],
                     [1, 0, 0], [2, 2, 0], [0, 2, 1],
                     [0, 0, 0], [1, 1, 2]], np.uint8)              # the last step: no safe move, so no chance
    moves = np.array([0, 0, 0, 0, 1, 0, 5, 1, 0, 2, 1, 2, 1, 1, 0], np.uint8)
    need = np.array([.3, .3, .3, .305, 0, .005, .3, .31, .3, .3, .3, 0, .005, .3, .305], np.float32)
    out, fa = summarise(lives, moves, fate, need)
    d = lambda p: dict(zip(PARTCOLS, out[p].tolist()))
    e1, e3 = d(1), d(3)
    assert not fa, fa
    assert (e1["lives"], e1["steps"], e1["apples"], e1["wchance"], e1["wcrash"], e1["bchance"], e1["bcrash"]) == (1, 4, 1, 3, 1, 2, 0), e1
    assert (e3["lives"], e3["steps"], e3["apples"], e3["wchance"], e3["wcrash"], e3["bchance"], e3["bcrash"], e3["wall_all"], e3["bite_all"]) == (2, 5, 1, 2, 0, 2, 1, 1, 1), e3
    assert d(2)["end1"] == 1 and d(2)["lives"] == 1
    assert np.array_equal(out, slow(lives, moves, fate))
    bad = moves.copy(); bad[3] = 2                                  # a deadly move in mid-life must be found
    assert summarise(lives, bad, fate, need)[1]
    assert summarise(lives, moves[:-1], fate, need)[1]
    print("test 1, hand-made record: all numbers as counted by hand; two planted faults are found")
    # 2. fast against slow on real files
    for arm in SNAKE:
        for seed in (3007, 3500, 3959):
            with np.load(f"{RAW}{arm}_{seed}.npz") as z:
                a, _ = summarise(z["lives"], z["moves"], z["fate"], z["need"]); b = slow(z["lives"], z["moves"], z["fate"])
            assert np.array_equal(a, b), (arm, seed)
    print("test 2, 18 real files: the fast and the slow count agree in every cell (no result printed)")
    # 3. the draws against known answers
    w = weights(960, DRAWS, 1); assert (w.sum(1) == 960).all()
    x = np.random.default_rng(5).normal(3, 2, 960)
    lo, hi = ci(w @ x / 960); se = x.std() / 960 ** .5
    print(f"test 3a, mean of 960: draws [{lo:.4f}, {hi:.4f}], formula [{x.mean()-1.96*se:.4f}, {x.mean()+1.96*se:.4f}]")
    assert abs(lo - (x.mean() - 1.96 * se)) < .1 * se and abs(hi - (x.mean() + 1.96 * se)) < .1 * se
    # 3b. pretend tests with a known truth: how often does the interval hold it? (should be about 95%)
    r = np.random.default_rng(6); w = weights(960, 1000, 2); hit = np.zeros(3); N = 400
    for _ in range(N):
        g = r.gamma(2, .5, 960)                                     # a Bob's own skill, the same in both arms
        a1, a3 = r.poisson(70 * g), r.poisson(70 * g * .30)
        c1, c3 = r.poisson(56 * g), r.poisson(56 * g * .60)
        rt = lambda a, b: (w @ a) / (w @ b)
        for k, (v, truth) in enumerate([(rt(c3, c1) - rt(a3, a1), .30), ((w @ c1 - w @ a1) / (w @ a1), -.20), (w @ (c3 - a3) / 960 / 20, (33.6 - 21) / 20)]):
            lo, hi = ci(v); hit[k] += lo <= truth <= hi
    print("test 3b, share kept / school price / apples: the 95% interval held the truth in", (100 * hit / N).round(1), "% of", N)
    assert (hit / N > .91).all() and (hit / N < .985).all()
    print("ALL TESTS PASSED")


def table(cache):
    from multiprocessing import Pool
    with Pool(4) as p:
        r = p.map(one_seed, SEEDS.tolist(), chunksize=8)
    np.savez(cache, tab=np.array([x[0] for x in r]), bw=np.array([x[1] for x in r]), aux=np.array([x[2] for x in r]),
             faults=json.dumps([y for x in r for y in x[3]]), dig=json.dumps([x[4] for x in r]))
    print("table written:", len(r), "Bobs")


# ---------------------------------------------------------------- the count
def count(cache):
    z = np.load(cache); tab, bw, aux = z["tab"], z["bw"], z["aux"]
    faults, dig = json.loads(str(z["faults"])), json.loads(str(z["dig"]))
    N = len(tab); C = {c: i for i, c in enumerate(PARTCOLS)}; A = {a: i for i, a in enumerate(ARMS)}
    g = lambda arm, part, col: tab[:, A[arm], part, C[col]].astype(float)
    w = weights(N, DRAWS, MY_SEED)

    print("=" * 100, "\nTHE FILES")
    names = {f for f in os.listdir(RAW) if f.endswith(".npz")}
    want = {f"{a}_{s}.npz" for a in ARMS for s in SEEDS}
    print(f"files {len(names)}, wanted {len(want)}, missing {len(want - names)}, too many {len(names - want)}; Bobs {N}")
    print(f"faults found: {len(faults)}")
    for f in faults[:20]: print("   ", f)
    same = lambda a, b, k: sum(d[a][k] == d[b][k] for d in dig)
    print("the same school and first exam, every life, move, fate and hunger:", {f"{a}={b}": same(a, b, 0) for a, b in [("new", "small"), ("today", "small"), ("new", "own"), ("today", "new"), ("new", "big")]})
    print("the same whole record: new=small", same("new", "small", 1), "| new=own", same("new", "own", 1), "| today=new", same("today", "new", 1), "| newborn_new=newborn_big", same("newborn_new", "newborn_big", 1))
    for a in ARMS:
        i = A[a]
        print(f"  {a:12s} different records {len({d[a][1] for d in dig})}, different last weights {len({d[a][2] for d in dig})}; Button World steps {aux[:,i,4].min():.0f}-{aux[:,i,4].max():.0f}, lives {aux[:,i,3].min():.0f}-{aux[:,i,3].max():.0f}; survived Snake lives have {aux[:,i,0].min():.0f}-{aux[:,i,1].max():.0f} steps; highest hunger {aux[:,i,2].max():.3f}")

    # the parts of every number, one line per Bob
    M, V = {}, {}
    for a in SNAKE:
        M[a, "a1"], V[a, "a1"] = ratio(w, g(a, EXAM1, "apples"), g(a, EXAM1, "lives"))
        M[a, "a3"], V[a, "a3"] = ratio(w, g(a, EXAM2, "apples"), g(a, EXAM2, "lives"))
        M[a, "kept"], V[a, "kept"] = ratio(w, g(a, EXAM2, "apples"), g(a, EXAM1, "apples"))
        for p, t in ((EXAM1, "1"), (EXAM2, "3")):
            M[a, "wall" + t], V[a, "wall" + t] = ratio(w, 1000 * g(a, p, "wcrash"), g(a, p, "wchance"))
            M[a, "bite" + t], V[a, "bite" + t] = ratio(w, 1000 * g(a, p, "bcrash"), g(a, p, "bchance"))
            M[a, "p100" + t], V[a, "p100" + t] = ratio(w, 100 * g(a, p, "apples"), g(a, p, "steps"))
        M[a, "home"], V[a, "home"] = ratio(w, g(a, HOME, "apples"), g(a, HOME, "lives"))
    for a in ARMS:
        M[a, "bw"], V[a, "bw"] = ratio(w, 100 * g(a, BUTTON, "end0"), g(a, BUTTON, "lives"))
    diff = lambda a, b, k: (M[a, k] - M[b, k], V[a, k] - V[b, k])

    def show(m, v, d=3): lo, hi = ci(v); return f"{m:+.{d}f} [{lo:+.{d}f}, {hi:+.{d}f}]"
    def plain(a, k, d, f=1): lo, hi = ci(V[a, k]) * f; return f"{M[a,k]*f:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"

    print("=" * 100, "\nTHE NUMBERS PER ARM (95% intervals)")
    print(f"{'arm':12s} {'apples after school':24s} {'apples after the trip':24s} {'share kept %':22s} {'wall /1000, exam 2':24s} {'bite /1000, exam 2':24s} {'Button lives survived %':24s}")
    for a in ARMS:
        if a in SNAKE:
            print(f"{a:12s} {plain(a,'a1',3):24s} {plain(a,'a3',3):24s} {plain(a,'kept',2,100):22s} {plain(a,'wall3',2):24s} {plain(a,'bite3',2):24s} {plain(a,'bw',2):24s}")
        else:
            print(f"{a:12s} {'-':24s} {'-':24s} {'-':22s} {'-':24s} {'-':24s} {plain(a,'bw',2):24s}")

    print("=" * 100, "\nTHE SIX RULES")
    passed = {}
    for c in ("new", "big"):
        ok = []
        def rule(n, text, m, v, good, d=3):
            lo, hi = ci(v); y = bool(good(m, lo, hi)); ok.append(y)
            print(f"  {n}. {text:58s} {show(m, v, d):34s} {'PASSED' if y else 'NOT PASSED'}")
        print(c.upper(), "against TODAY")
        rule(1, "apples after the trip, difference (above 0)", *diff(c, "today", "a3"), lambda m, l, h: l > 0)
        m, v = diff(c, "today", "kept"); rule(2, "share kept, difference in points (above 0)", 100*m, 100*v, lambda m, l, h: l > 0, 2)
        rule(3, "wall crashes per 1,000 (average <= 0, upper end < +14)", *diff(c, "today", "wall3"), lambda m, l, h: m <= 0 and h < 14, 2)
        rule(4, "bites per 1,000 (average <= 0, upper end < +14)", *diff(c, "today", "bite3"), lambda m, l, h: m <= 0 and h < 14, 2)
        m = M[c, "a1"] / M["today", "a1"] - 1; v = V[c, "a1"] / V["today", "a1"] - 1
        rule(5, "apples after school, % of TODAY's (lower end > -25)", 100*m, 100*v, lambda m, l, h: l > -25, 2)
        print("       the same in apples:", show(*diff(c, "today", "a1")))
        rule(6, "Button World lives survived, points (lower end > -5)", *diff(c, "today", "bw"), lambda m, l, h: l > -5, 2)
        passed[c] = ok; print("   ", sum(ok), "of 6")

    m, v = diff("new", "big", "a3"); beats = bool(ci(v)[0] > 0)
    N6, B6 = all(passed["new"]), all(passed["big"])
    who = "NEW" if N6 and (beats or not B6) else ("BIG" if B6 else "as he is today")
    print("=" * 100, "\nWHO BECOMES BOB")
    print(f"  NEW all six: {N6}; BIG all six: {B6}; NEW minus BIG, apples after the trip: {show(m, v)} -> NEW beats BIG: {beats}  =>  {who}")

    print("=" * 100, "\nWHAT WE MAY SAY")
    for text, b in [("NEW is more than a bigger brain (NEW-BIG)", "big"), ("own predictor and scorer help (NEW-SMALL)", "small"), ("refreshing helps, own know-how (NEW-OWN)", "own")]:
        m, v = diff("new", b, "a3"); print(f"  {text:50s} {show(m, v):34s} {'ALLOWED' if ci(v)[0] > 0 else 'NOT ALLOWED'}")
    y = passed["big"][0] and passed["big"][1]
    print(f"  {'bigger shared brain, refreshed, forgets less':50s} BIG rules 1 and 2: {passed['big'][:2]}   {'ALLOWED' if y else 'NOT ALLOWED'}")
    for a in ("new", "big", "today", "small", "own"):
        print(f"  {'keeps at least three quarters: ' + a.upper():50s} {plain(a,'kept',2,100):34s} {'ALLOWED' if ci(V[a,'kept'])[0] > .75 else 'NOT ALLOWED'}")

    print("=" * 100, "\nTOLD BESIDE THE RULES")
    print("other differences, apples after the trip:")
    for a, b in [("big", "small"), ("small", "today"), ("own", "today"), ("today", "random"), ("new", "random"), ("big", "random")]:
        print(f"  {a}-{b}: {show(*diff(a, b, 'a3'))}")
    print("share kept, points: NEW-BIG", show(*(100 * x for x in diff("new", "big", "kept")), 2), "| NEW-SMALL", show(*(100 * x for x in diff("new", "small", "kept")), 2), "| NEW-OWN", show(*(100 * x for x in diff("new", "own", "kept")), 2))
    print("apples lost on the trip:", {a: round(float(M[a, 'a1'] - M[a, 'a3']), 3) for a in SNAKE})
    print("above RANDOM, share kept %:", {a: round(float(100*(M[a,'a3']-M['random','a3'])/(M[a,'a1']-M['random','a1'])), 1) for a in SNAKE if a != "random"})
    print("Button World, points: NEW-newborn", show(*diff("new", "newborn_new", "bw"), 2), "| BIG-newborn", show(*diff("big", "newborn_big", "bw"), 2), "| TODAY-RANDOM", show(*diff("today", "random", "bw"), 2), "| NEW-RANDOM", show(*diff("new", "random", "bw"), 2), "| BIG-RANDOM", show(*diff("big", "random", "bw"), 2))
    print("Button World survival % by life number 1..5 (every Bob lived at least five):")
    for a in ARMS:
        b = bw[:, A[a]]; print(f"  {a:12s}", [round(100 * float((b[:, k] == 1).sum() / (b[:, k] >= 0).sum()), 1) for k in range(5)], " lives lived", int(g(a, BUTTON, "lives").sum()), "survived", int(g(a, BUTTON, "end0").sum()))
    print("lives by ending in the counted exam lives (survived, starved, wall, bite, board full), steps per life, apples per 100 steps, chances (wall, bite), crashes at a chance (wall, bite), all crashes (wall, bite):")
    for a in SNAKE:
        for p, t in ((EXAM1, "exam 1"), (EXAM2, "exam 2"), (HOME, "home  ")):
            s = tab[:, A[a], p].sum(0)
            print(f"  {a:7s} {t} {s[3:8].tolist()} steps/life {s[1]/s[0]:.1f}  apples/100 steps {100*s[2]/s[1]:.3f}  chances {s[8]}, {s[10]}  crashes {s[9]}, {s[11]}  all {s[12]}, {s[13]}")
    print("wall and bite per 1,000 chances in the first exam:")
    for a in SNAKE: print(f"  {a:7s} {plain(a,'wall1',2)}   {plain(a,'bite1',2)}")
    print("apples per life in the 10 lives at home:")
    for a in SNAKE: print(f"  {a:7s} {plain(a,'home',3)}")
    for a, b in (("new", "today"), ("big", "today"), ("new", "big")): print(f"  {a}-{b} {show(*diff(a, b, 'home'))}")
    print("Button World deaths per 100,000 steps (a count that does not depend on how many lives fit into the trip):")
    for a in ARMS:
        m, v = ratio(w, 1e5 * g(a, BUTTON, "end1"), g(a, BUTTON, "steps")); lo, hi = ci(v); print(f"  {a:12s} {m:.3f} [{lo:.3f}, {hi:.3f}]")
    print("how the apples lie over the Bobs, apples per life: 10%, half, 90%, most; share of all apples eaten by the best tenth:")
    for a in SNAKE:
        for p, t in ((EXAM1, "exam 1"), (EXAM2, "exam 2")):
            x = np.sort(g(a, p, "apples") / 20); print(f"  {a:7s} {t} {np.percentile(x, 10):.2f} {np.median(x):.2f} {np.percentile(x, 90):.2f} {x[-1]:.2f}   {100*x[-96:].sum()/x.sum():.1f}%")

    print("=" * 100, "\nDO MY CHOICES MATTER?")
    for name, cr in (("wall", "wall_all"), ("bite", "bite_all")):
        ch = name[0] + "chance"
        for c in ("new", "big"):
            m1, v1 = ratio(w, 1000*g(c, EXAM2, cr), g(c, EXAM2, ch)); m0, v0 = ratio(w, 1000*g("today", EXAM2, cr), g("today", EXAM2, ch))
            print(f"  {c} {name}: all crashes, also those without a safe move, over the same chances: {show(m1-m0, v1-v0, 2)}")
    for c in ("new", "big"):
        k = lambda a: g(a, EXAM2, "apples") / np.maximum(g(a, EXAM1, "apples"), 1)
        d = k(c) - k("today"); zero = (g(c, EXAM1, "apples") == 0).sum(); print(f"  {c}: Bobs with no apple in the first exam {zero}; Bobs who ate more than TODAY after the trip {(g(c,EXAM2,'apples')>g('today',EXAM2,'apples')).mean()*100:.1f}%, less {(g(c,EXAM2,'apples')<g('today',EXAM2,'apples')).mean()*100:.1f}%")
    print("  the ends of the deciding intervals with five other draw seeds:")
    keys = [(c, r) for c in ("new", "big") for r in range(1, 7)] + [("new-big", 1), ("new-small", 1), ("new-own", 1), ("new kept", 0), ("big kept", 0)]
    ends = {k: [] for k in keys}
    for s in range(1, 6):
        ww = weights(N, DRAWS, s); R = lambda a, p, q, c1, c2: (ww @ g(a, p, c1)) / (ww @ g(a, q, c2))
        for c in ("new", "big"):
            D = lambda *k: R(c, *k) - R("today", *k)
            for r, v in enumerate([D(3, 3, "apples", "lives"), 100*D(3, 1, "apples", "apples"), 1000*D(3, 3, "wcrash", "wchance"), 1000*D(3, 3, "bcrash", "bchance"),
                                   100*(R(c, 1, 1, "apples", "lives")/R("today", 1, 1, "apples", "lives")-1), 100*D(2, 2, "end0", "lives")], 1):
                ends[c, r].append(ci(v))
            ends[c + " kept", 0].append(ci(100*R(c, 3, 1, "apples", "apples")))
        for b in ("big", "small", "own"):
            ends["new-" + b, 1].append(ci(R("new", 3, 3, "apples", "lives") - R(b, 3, 3, "apples", "lives")))
    for k, e in ends.items():
        e = np.array(e); print(f"    {str(k):18s} lower {e[:,0].min():+.3f} to {e[:,0].max():+.3f}   upper {e[:,1].min():+.3f} to {e[:,1].max():+.3f}")


if __name__ == "__main__":
    {"test": lambda: test(), "table": lambda: table(sys.argv[2]), "count": lambda: count(sys.argv[2])}[sys.argv[1]]()
