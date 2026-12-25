"""Look 22 (25 Dec 2026, night): when his rule fails, should he revise it or set a separate one beside it? (keep.py, build_core.py). The fly's cells, 48 old Bobs (4000-4047). Not a test, no rule for pass or fail.
  python keep_look.py run [workers]     every life that is not done yet (each is saved by itself, so a stop loses nothing)
  python keep_look.py show              the tables

Every Bob grows up at home (3,000 steps). Then two roads from the same grown Bob:
  MOVES    other walls and the other rule for 6,000 steps, then 1,000 at home again
  TURNED   his own walls, but the rule at home is turned, 3,000 steps (the rule changed for good); then it is turned BACK, 1,000 steps (for his eyes the same as the creator's two identical rooms)
today      the Bob we have (fly's cells, one rule)
REVISE     the creator's way: he keeps his rule and trusts it less with every bite that goes the wrong way. When it fails repeatedly where it had held before, he revises it; where it had not, he learns a separate one
SEPARATE   my way: the same, but he never revises, he always learns a separate one
told       (mark) we tell him which of two rules holds, from the first step in each house. No other Bob is told anything
random     random moves (only hunger and deaths; an exam gives 0 by design)
In both ways the new or revised rule starts as a copy of the old one. So the only difference is what becomes of the old rule and its old days. Exams with learning off, up to the first bite: 100 = always the good food first, -100 = always the bad one.
Settings, set on Bobs 4000-4005 without any exam (scale_look, places_look, ratio_look, first_look): view averaged with 0.2 a step, same place within 1.2, a bite = need moves 3 times its usual, 4 wrong bites more than right ones are enough, 2 in a place where the rule has never held.
One Bob of the six makes a false alarm while he grows up; that is left as it is.

My guesses before the first exam (25 Dec, 03:25), REVISE / SEPARATE against today:
  home after 3,000 away +30 / +35; home after 6,000 away +30 / +33; new house after 3,000 +10 / +10; turned rule after 1,000 +45 / +35, after 3,000 +30 / +25; turned back, home after 300 +10 / +45, after 1,000 +15 / +25.
  SEPARATE is better than REVISE when the rule is turned back, after 300 steps (85%). REVISE is better than SEPARATE when the rule stays turned, after 3,000 steps (60%). When he moves they are alike, less than 8 apart at home (70%).
  Both live better than today's Bob: less hunger while the rule is turned (80%) and when home again (75%)."""
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
import numpy as np
import keep as K

OUT, H = K.HERE.parents[1] / "output" / "keep_rule", K.H
WAYS, SEEDS = ("today", "revise", "separate", "told", "random"), range(4000, 4048)
NAMES = {"moves": ("home, before the change", "home, 1,000 away", "there, 1,000", "home, 3,000 away", "there, 3,000", "home, 6,000 away", "there, 6,000", "hunger there, first 1,000", "deaths there, first 3,000", "deaths there, 3,000 to 6,000", "hunger, home again", "deaths, home again", "home, 1,000 steps after he came back"),
         "turned": ("turned rule, after 300", "turned rule, after 1,000", "turned rule, after 3,000", "turned back, after 100", "turned back, after 300", "turned back, after 1,000", "hunger, turned, first 1,000", "deaths, turned, 3,000", "hunger, turned back, 1,000", "deaths, turned back, 1,000")}


def bal(L, h):
    e = L.test_in(h)[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def life(way, road, seed):
    p = OUT / f"{way}_{road}_{seed}.json"
    if p.exists():
        return
    L = K.M.X.Life(seed, "random") if way == "random" else K.bob(seed, way)
    if way == "random":
        look, good = L.houses[0]
        L.houses = (*L.houses, (look, 1 - good))
    ex, o, x = way != "random", {}, []
    exam = (lambda name, h: o.__setitem__(name, bal(L, h))) if ex else (lambda name, h: None)
    L.go((K.HOME,), 0, 3_000)
    if road == "moves":
        exam("home, before the change", K.HOME)
        for n in range(6):
            x.append(L.go((K.MOVED,), 1, 1_000))
            if n in (0, 2, 5):
                exam(f"home, {n + 1},000 away", K.HOME), exam(f"there, {n + 1},000", K.MOVED)
        b = L.go((K.HOME,), 0, 1_000)
        exam("home, 1,000 steps after he came back", K.HOME)
        o |= {"hunger there, first 1,000": 100 * x[0][:, 0].mean(), "deaths there, first 3,000": sum(y[:, 1].sum() for y in x[:3]), "deaths there, 3,000 to 6,000": sum(y[:, 1].sum() for y in x[3:]), "hunger, home again": 100 * b[:, 0].mean(), "deaths, home again": b[:, 1].sum()}
    else:
        for n, k in ((300, "300"), (700, "1,000"), (2_000, "3,000")):
            x.append(L.go((K.TURNED,), 1, n))
            exam(f"turned rule, after {k}", K.TURNED)
        x, b = np.concatenate(x), []
        for n, k in ((100, "100"), (200, "300"), (700, "1,000")):
            b.append(L.go((K.HOME,), 0, n))
            exam(f"turned back, after {k}", K.HOME)
        b = np.concatenate(b)
        o |= {"hunger, turned, first 1,000": 100 * x[:1_000, 0].mean(), "deaths, turned, 3,000": x[:, 1].sum(), "hunger, turned back, 1,000": 100 * b[:, 0].mean(), "deaths, turned back, 1,000": b[:, 1].sum()}
    if way in ("revise", "separate"):
        o |= {"notes": L.notes().tolist(), "now": L.now().tolist()}
    p.with_suffix(".part").write_text(json.dumps({k: v if isinstance(v, list) else float(v) for k, v in o.items()}))
    p.with_suffix(".part").replace(p)


def run(workers):
    OUT.mkdir(parents=True, exist_ok=True)
    jobs, t = [(w, r, s) for s in SEEDS for r in ("moves", "turned") for w in WAYS if not (OUT / f"{w}_{r}_{s}.json").exists()], time.time()
    print(len(jobs), "lives to go", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for i, f in enumerate(as_completed([ex.submit(life, *j) for j in jobs]), 1):
            f.result()
            if i % 24 == 0:
                print(time.strftime("%H:%M:%S"), i, "of", len(jobs), f"in {(time.time() - t) / 60:.0f} min", flush=True)
    print("ALL DONE", flush=True)


def load(way, road, name):
    return np.array([json.loads((OUT / f"{way}_{road}_{s}.json").read_text()).get(name, np.nan) for s in SEEDS])


def show():
    ok = lambda x: H.show(H.interval(x)) if np.isfinite(x).all() else "-"
    E = {(w, r, n): load(w, r, n) for w in WAYS for r in NAMES for n in NAMES[r]}
    for minus in (None, "today", "revise"):
        who = [w for w in WAYS if w != minus and not (minus and w == "random")]
        who = ["separate"] if minus == "revise" else who
        for r in NAMES:
            print(f"\n{r.upper() + (': 48 old Bobs' if minus is None else ', minus ' + minus + ', Bob by Bob'):40s}" + "".join(f"{w:22s}" for w in who))
            for n in NAMES[r]:
                print(f"{n:40s}" + "".join(f"{ok(E[w, r, n] - (0 if minus is None else E[minus, r, n])):22s}" for w in who))
    print("\nWhat he did with his rules, times a Bob (all 48): while he grew up | after the change | after the return")
    for w in ("revise", "separate"):
        for r, back in (("moves", 9_000), ("turned", 6_000)):
            F = [json.loads((OUT / f"{w}_{r}_{s}.json").read_text()) for s in SEEDS]
            N = [np.array(f["notes"], int).reshape(-1, 4) for f in F]
            part = lambda a, b, k: np.mean([((x[:, 0] >= a) & (x[:, 0] < b) & (x[:, 1] == k)).sum() for x in N])
            print(f"{w:9s}{r:8s}" + " | ".join("  ".join(f"{K.WHAT[k]} {part(a, b, k):.1f}" for k in (2, 3, 1, 4)) for a, b in ((0, 3_000), (3_000, back), (back, 99_999))) + f" | rules at the end {np.mean([f['now'][2] for f in F]):.1f}, places {np.mean([f['now'][3] for f in F]):.1f}, Bobs who did nothing after the change {sum(not ((x[:, 0] >= 3_000) & (x[:, 0] < back) & (x[:, 1] < 4)).any() for x in N)}, first new or revised rule after {np.median([x[(x[:, 0] >= 3_000) & (x[:, 1] < 4)][0, 0] - 3_000 if ((x[:, 0] >= 3_000) & (x[:, 1] < 4)).any() else 9_999 for x in N]):.0f} steps (median)")


if __name__ == "__main__":
    run(int(sys.argv[2]) if len(sys.argv) > 2 else 6) if sys.argv[1] == "run" else show()
