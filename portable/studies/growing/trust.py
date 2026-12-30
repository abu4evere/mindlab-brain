"""The fifth number (design/portable_brain/fifth_number_v1.md; the creator, 29 Dec 2026, about 21:50: "yes build that copy, ask council first"). Children inherit how much they trust what each move adds (picture/everywhere.py, way "with"); nothing else about a Bob can change.
  trust     choice = what his imagination says of a move + trust x what the move adds. The first ones have 0 and are the first parent. A child gets its parent's trust plus a throw, middle 0, spread STEP; below 0 is mistrust, there is no wall
  sham      the same, but the gains he learns from are those of other moments of his life
  nothing   a number passed on by the same throws and never read
  python trust.py run 10 1100 1116 160000        both arms; what is done is skipped
  python trust.py state | show 1100 1116
  python trust.py newborns 10 1150 1198 8000     four neighbourhoods on every land: 12 ordinary or late ones among 36 ordinary or late ones
  python trust.py compare 1150 1198
  python trust.py dose 10 77 82                  check lands, before the plan: how do newborns fare with a trust of -.5 to 4, all alike?
  python trust.py check 1|2|3"""
import gc
import json
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "picture"), str(HERE)]
import long  # noqa: E402  sets one thread for each worker
import numpy as np  # noqa: E402
import slope  # noqa: E402
from build import FIRST_PARENT  # noqa: E402
from portable.worlds import growing  # noqa: E402
from portable.worlds.growing import More  # noqa: E402

OUT, STEP, ARMS, LAST, THROWS = HERE.parents[1] / "output" / "trust", .1, ("trust", "sham"), .1, 2_000
HOODS, FEW = tuple((who, among) for who in ("ordinary", "late") for among in ("ordinary", "late")), 12
file = lambda arm, s: OUT / arm / f"{s}.json"
name = lambda who, among: f"{who}_among_{among}"


def born(trust, seed, sham):
    import everywhere as W
    ag = W.born(FIRST_PARENT, seed, "with")
    ag.adds.weight = trust
    if sham:
        ag.adds.mixed = np.random.default_rng([seed, 74])
    return ag


def live(seed, steps, first, numbers, sham=False, step=STEP, laws=None, note=None):
    """One land; as long.live, only with trust in the place of the build."""
    growing.Mortal = long.Quick
    t0, dice, dice2 = time.time(), np.random.default_rng([seed, 97]), np.random.default_rng([seed, 99])
    land = long.QuickGround(seed, len(first), laws or replace(More(), size=slope.SIZE, most=slope.MOST))
    brains, now, trust, nothing, lives, bodies = {}, {}, {}, {}, [], []

    def wake(b):
        trust[b.k] = trust[b.parent.k] + float(dice.normal(0, step)) if b.parent else float(first[b.k])
        nothing[b.k] = nothing[b.parent.k] + float(dice2.normal(0, step)) if b.parent else 0.0
        ag = brains[b.k] = born(trust[b.k], numbers + b.k, sham)
        ag.attach(b)
        now[b.k] = b._obs()
        b.ate_at = []

    def write(b, t):
        lives.append(dict(name=b.k, parent=b.parent.k if b.parent else -1, generation=b.generation, born=t - b.t, lived=b.t, why=b.why, children=b.children, trust=trust[b.k], nothing=nothing[b.k], meals=sum(x <= 2_000 for x in b.ate_at)))
    for b in land.bodies:
        wake(b)
    for t in range(1, steps + 1):
        who = list(land.bodies)
        out = land.step([brains[b.k].act(now[b.k]) for b in who])
        obs = {b.k: o for b, o in zip(land.bodies, out)}
        moves = {b.k: brains[b.k].prev_action for b in who}
        for b in who:
            if b.ate == 1:
                b.ate_at.append(b.t)
            if b.ended:
                write(b, t)
                brains.pop(b.k)
                now.pop(b.k)
                b.parent = b.parent and long.Name(b.parent.k)
            else:
                brains[b.k].learn(now[b.k], moves[b.k], obs[b.k])
                now[b.k] = obs[b.k]
        for b in land.born:
            wake(b)
        if t % 1_000 == 0:
            bodies.append(len(land.bodies))
            gc.collect()
            if note:
                note(t, bodies)
        if not land.bodies:
            break
    for b in land.bodies:
        write(b, t)
    return dict(lives=sorted(lives, key=lambda x: x["name"]), bodies=bodies, end=t, steps=steps, alive=len(land.bodies), full=land.full, seconds=time.time() - t0, machine=long.platform.node())


def keep(arm, s, steps):
    far = file(arm, s).with_suffix(".far")

    def note(t, bodies):
        if t % 5_000 == 0:
            far.parent.mkdir(parents=True, exist_ok=True)
            far.write_text(json.dumps(dict(step=t, bodies=bodies)))
    r = live(s, steps, [0.0] * slope.FIRST, 8_000_000 + 10_000 * (s - 1_100), arm == "sham", note=note)
    long.save(file(arm, s), r)
    return arm, s, r


def throw(lives, dice, n=THROWS):
    """The trust of a whole family tree thrown again n times: (n, lives)."""
    X, row = np.zeros((n, len(lives))), {x["name"]: i for i, x in enumerate(lives)}
    for i, x in enumerate(lives):
        if x["parent"] >= 0:
            X[:, i] = X[:, row[x["parent"]]] + dice.normal(0, STEP, n)
    return X


def weight(r, part=9, of=10):
    """How many steps of one tenth of the time each Bob lived in; the last tenth is what is read."""
    a, b = part * r["steps"] / of, (part + 1) * r["steps"] / of
    return np.array([max(0.0, min(b, x["born"] + x["lived"]) - max(a, x["born"])) for x in r["lives"]])


def show(seeds):
    for arm in ARMS:
        R = [(s, json.loads(file(arm, s).read_text())) for s in seeds if file(arm, s).exists()]
        on = [(s, r) for s, r in R if r["alive"]]
        if len(on) < 2:
            print(arm, len(R), "lands, too few live on")
            continue
        print(f"\n{arm}: {len(R)} lands, {len(on)} live on; died out at {[r['end'] for _, r in R if not r['alive']]}; generations {[max(x['generation'] for x in r['lives']) for _, r in on]}; limit of bodies reached {sum(r['full'] for _, r in R)} times")
        print("  bodies, by tenths of the time:", np.round(np.mean([[np.mean(q) for q in np.array_split(np.array(r["bodies"]), 10)] for _, r in on], 0), 1).tolist())
        for what in ("trust", "nothing"):
            V = [np.array([x[what] for x in r["lives"]]) for _, r in on]
            real = np.array([v @ weight(r) / weight(r).sum() for v, (_, r) in zip(V, on)])
            luck = np.array([throw(r["lives"], np.random.default_rng([s, 5 + len(what)])) @ weight(r) / weight(r).sum() for s, r in on])
            D, M = luck.mean(0), real.mean()
            lo, hi = np.percentile(D, [.5, 99.5])
            print(f"  {what:8s} at the end {M:+.3f} | by dice alone, 99 of 100: {lo:+.3f} to {hi:+.3f}{'   ABOVE' if M > hi else '   BELOW' if M < lo else ''} | lands above 0: {(real > 0).sum()} of {len(on)} | land by land " + " ".join(f"{x:+.2f}" for x in real))
            print("           by tenths of the time:", " ".join(f"{np.mean([v @ weight(r, p) / max(1, weight(r, p).sum()) for v, (_, r) in zip(V, on)]):+.2f}" for p in range(10)))


def late(n, seed=12, home=range(1100, 1116)):
    """The trust of n late Bobs, the same number from every land that lives on."""
    dice, on = np.random.default_rng(seed), [r for r in (json.loads(file("trust", s).read_text()) for s in home if file("trust", s).exists()) if r["alive"]]
    W = [weight(r) for r in on]
    return [on[j % len(on)]["lives"][int(dice.choice(len(W[j % len(on)]), p=W[j % len(on)] / W[j % len(on)].sum()))]["trust"] for j in range(n)]


def hood(who, among, s, steps):
    L, thrown = late(4_096), np.random.default_rng([s, 96])
    seats = set(np.random.default_rng([s, 98]).permutation(slope.FIRST)[:FEW].tolist())
    drawn = [L[int(thrown.integers(len(L)))] for _ in range(slope.FIRST)]
    first = [drawn[i] if (who if i in seats else among) == "late" else 0.0 for i in range(slope.FIRST)]
    r = live(s, steps, first, 8_000_000 + 10_000 * (s - 1_100))
    for x in r["lives"]:
        x["asked"] = x["parent"] < 0 and x["name"] in seats
    long.save(file(name(who, among), s), r)
    return name(who, among), s, r


def compare(seeds):
    R = {h: {s: json.loads(file(name(*h), s).read_text()) for s in seeds if file(name(*h), s).exists()} for h in HOODS}
    S = [s for s in seeds if all(s in R[h] for h in HOODS)]
    dice = np.random.default_rng(0)
    pick = dice.integers(len(S), size=(10_000, len(S)))
    print(f"{len(S)} lands in all four neighbourhoods; {FEW} newborns asked in each")
    O, L = "ordinary", "late"
    for what, f in (("steps lived", lambda x: x["lived"]), ("meals in the first 2,000 steps", lambda x: x["meals"]), ("children of 100", lambda x: 100 * x["children"])):
        m = {h: np.array([np.mean([f(x) for x in R[h][s]["lives"] if x["asked"]]) for s in S]) for h in HOODS}
        print(f"{what}: " + ", ".join(f"{a} among {b} {m[a, b].mean():.2f}" for a, b in HOODS))
        for line, d in (("the bar went up: ordinary among late - ordinary among ordinary", m[O, L] - m[O, O]), ("they climbed it: late among late - ordinary among late", m[L, L] - m[O, L]),
                        ("late among ordinary - ordinary among ordinary", m[L, O] - m[O, O]), ("where it ends: late among late - ordinary among ordinary", m[L, L] - m[O, O])):
            lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5])
            print(f"   {line}: {d.mean():+.2f} [{lo:+.2f}, {hi:+.2f}]{' CLEAR' if lo * hi > 0 else ''}")


def dose(w, s, sham=False):
    r = live(s, 8_000, [w] * 12, 9_100_000 + 10_000 * s, sham, step=0.0)
    return w, s, sham, [x for x in r["lives"] if x["parent"] < 0]


def check(part):
    import everywhere as W
    if part == 1:                                                           # trust 0 is the first parent, and the land is the land of the long look
        r = live(80, 1_500, [0.0] * 12, 9_000_000, step=0.0)
        o = long.live("0", 80, 1_500, [FIRST_PARENT] * 12, 9_000_000, change=0.0)
        key = lambda r: [(x["name"], x["parent"], x["born"], x["lived"], x["why"], x["children"]) for x in r["lives"]]
        print("1. trust 0 lives the life of the first parent:", key(r) == key(o), len(r["lives"]))
    if part == 2:                                                           # trust 1 is the "both" of worlds_v1.md
        a, b = born(1.0, 9_000_000, False), W.born(FIRST_PARENT, 9_000_000, "with")
        land = [long.QuickGround(81, 1, replace(More(), size=20, most=5)) for _ in range(2)]
        now, same = [l.bodies[0]._obs() for l in land], True
        for ag, l in zip((a, b), land):
            ag.attach(l.bodies[0])
        for t in range(1_200):
            m = [ag.act(o) for ag, o in zip((a, b), now)]
            same &= m[0] == m[1]
            out = [l.step([x])[0] for l, x in zip(land, m)]
            if land[0].bodies == [] or land[1].bodies == []:
                break
            for ag, o, x, q in zip((a, b), now, m, out):
                ag.learn(o, x, q)
            now = out
        print("2. trust 1 takes the same moves as 'both', steps", t + 1, ":", same)
    if part == 3:                                                           # births for nothing: the throws, and how often dice alone are called clear
        r = live(999, 26, [0.0] * 8, 9_000_000, laws=replace(More(), size=slope.SIZE, most=300, birth=.02, gift=.03, lost=0.0))
        by = {x["name"]: x for x in r["lives"]}
        K = [x for x in r["lives"] if x["parent"] >= 0]
        for what in ("trust", "nothing"):
            d = [x[what] - by[x["parent"]][what] for x in K]
            print(f"3. {what}: {len(K)} children, generation {max(x['generation'] for x in K)}, far from the parent: middle {np.mean(d):+.3f}, spread {np.std(d):.3f}")
        q = np.random.default_rng(1)
        tree = [dict(name=i, parent=-1 if i < 12 else int(q.integers(max(0, i - 14), i)), born=i * 100, lived=1500) for i in range(400)]
        w = weight(dict(lives=tree, steps=40_000))
        P, X = throw(tree, np.random.default_rng(3), 10_000) @ w / w.sum(), throw(tree, np.random.default_rng(4), 10_000) @ w / w.sum()
        lo, hi = np.percentile(P, [.5, 99.5])
        print("   called clear though only dice (should be about .01):", ((X < lo) | (X > hi)).mean())


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] in ("run", "newborns"):
        n = int(a[4])
        jobs = [(w, s) for s in range(int(a[2]), int(a[3])) for w in (ARMS if a[0] == "run" else HOODS) if not file(w if a[0] == "run" else name(*w), s).exists()]
        print(len(jobs), "lands to go", flush=True)
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for i, f in enumerate(as_completed([ex.submit(keep, w, s, n) if a[0] == "run" else ex.submit(hood, *w, s, n) for w, s in jobs]), 1):
                w, s, r = f.result()
                print(f"{time.strftime('%H:%M:%S')} {w} {s}: {r['alive']} alive at step {r['end']}, {r['seconds']:.0f} s; {i} of {len(jobs)}", flush=True)
        print("TRUST DONE" if a[0] == "run" else "HOODS DONE", flush=True)
    elif a[0] == "dose":
        T = {}
        with ProcessPoolExecutor(int(a[1]), max_tasks_per_child=1) as ex:
            for f in as_completed([ex.submit(dose, w, s, h) for s in range(int(a[2]), int(a[3])) for w, h in [(w, False) for w in (-.5, 0.0, .1, .25, .5, 1.0, 2.0, 4.0)] + [(.5, True), (1.0, True)]]):
                w, s, h, L = f.result()
                T.setdefault((h, w), []).extend(L)
        for (h, w), L in sorted(T.items()):
            print(f"{'sham ' if h else ''}trust {w:+.2f}: {len(L)} newborns, steps lived {np.mean([x['lived'] for x in L]):.0f}, meals in the first 2,000 {np.mean([x['meals'] for x in L]):.1f}, children of 100 {100 * np.mean([x['children'] for x in L]):.0f}")
        print("DOSE DONE")
    elif a[0] == "state":
        for arm in ARMS:
            for p in sorted((OUT / arm).glob("*.far")):
                r = json.loads(p.read_text())
                print(f"{arm} {p.stem}: step {r['step']}, bodies {r['bodies'][-1]}{', done' if p.with_suffix('.json').exists() else ''}")
    elif a[0] in ("show", "compare"):
        (show if a[0] == "show" else compare)(range(int(a[1]), int(a[2])))
    else:
        check(int(a[1]))
