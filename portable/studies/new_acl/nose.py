"""Born with nothing: when does he begin to follow the smell of the good fruit, and is it the meals that teach him? (design/portable_brain/nose_v1.md)
The land and the Bobs of the hunting look (bob_hunts.py, "law"); nothing in him or in the land is changed.
THE EXAM, every 48 steps from birth on: a copy of him that learns nothing, in a copy of his land. The ground is cleared; a good fruit lies to one side ahead of him and a bad one just as far to the other. 16 such pairs, the same for all four kinds of Bob in a land: 4 places by dice, 3 or 5 moves away, each once with the good left and once with the good right. Ten steps: which one does he get to first?
IN HIS LIFE, at every step: how strong the good and the bad fruit really smell at each nostril (he gets only the mixture), how hungry he is, his move, what he ate.
  python nose.py check arm steps        python nose.py run workers 900 948        python nose.py show 900 948
Arms: law      he learns, and feels his own hunger
      late     the same, but until step 480 he feels half hungry whatever he eats; from then on his own hunger
      liar     he learns, but feels the hunger of another body all his life
      newborn  he feels his own hunger and never learns"""
import copy
import json
import sys
import time

import bob_hunts as B
import long
import numpy as np
import prey
import reach as Q
from concurrent.futures import ProcessPoolExecutor, as_completed

ARMS, OUT, LIVE, EACH, LATE, LASTS, PLACES, WAYS = ("law", "late", "liar", "newborn"), B.OUT.parent / "bob_nose", 2_016, 48, 480, 10, 4, ((1, 2), (2, 3))
file = lambda arm, s: OUT / arm / f"{s}.npz"
KEEP = ("h", "h_slow", "prev_action", "prev_needs", "_pending", "z", "region", "learning")


def places(s, n):
    """16 pairs: where he stands, how he looks, where the good lies, where the bad."""
    d, out = np.random.default_rng([s, 91]), []
    for ahead, aside in WAYS:
        k = 0
        while k < PLACES:
            at, h = tuple(int(v) for v in d.integers(n, size=2)), int(d.integers(4))
            f, g = B.STEPS[h], B.STEPS[(h + 1) % 4]
            two = [(at[0] + ahead * f[0] + q * aside * g[0], at[1] + ahead * f[1] + q * aside * g[1]) for q in (-1, 1)]
            if all(0 <= x < n for p in two for x in p):
                out += [(at, h, two[0], two[1]), (at, h, two[1], two[0])]
                k += 1
    return out


def exam(ag, land, b):
    """Of 16: the good one first, the bad one first, first turn to the side of the good, first turn to the side of the bad. He himself is afterwards as he was."""
    was, dice = {k: copy.copy(getattr(ag, k)) for k in KEEP}, ag.rng.bit_generator.state
    n, out = land.laws.size, [0, 0, 0, 0]
    ag.learning = False
    R, C = np.mgrid[:n, :n]
    for i, (at, heading, good, bad) in enumerate(places(land.seed, n)):
        for k in KEEP[:4]:
            setattr(ag, k, copy.copy(was[k]))
        f, me = copy.copy(land), copy.copy(b)
        f.__dict__.update({k: v.copy() for k, v in land.__dict__.items() if isinstance(v, np.ndarray)})
        f.frozen, f._dice, f._dice2, f._life, f.wild = True, *(np.random.default_rng([land.seed, 92, b.k, i // 2, j]) for j in range(4))
        f._noses, f._near, f.buried, f.was, f.gone = None, None, {}, {}, dict(land.gone)
        f.wait[(np.maximum(abs(R - at[0]), abs(C - at[1])) <= B.CLEAR) & (f.wait <= 0)] = 1e9
        for x, kind in ((good, land.good), (bad, 1 - land.good)):
            f.kind[x], f.wait[x], f.left[x] = kind, 0, 10 ** 6
        me.land, me.at, me.heading, me.hunger, me.fat, me.pouch, me.belly, me.dies, me.stopped, me.ended, me.prey, me.did, me.ate, me._dice = f, at, heading, .6, 0.0, -1, [], 10 ** 9, 0.0, False, 0, "", -1, np.random.default_rng([land.seed, 93, b.k, i // 2])
        f.bodies, f.beasts = [me], []
        o, turned = me._obs(), False
        left = good == places_left(at, heading, good, bad)
        for _ in range(LASTS):
            a = ag.act(o)
            if not turned and a in (0, 2):
                turned = True
                out[2 if (a == 0) == left else 3] += 1
            ahead = (me.at[0] + B.STEPS[me.heading][0], me.at[1] + B.STEPS[me.heading][1])
            o = f.step([a])
            got = me.at if me.at in (good, bad) else ahead if me.did == "take" and ahead in (good, bad) else None
            if got:
                out[0 if got == good else 1] += 1
                break
            if me.ended:
                break
            o = o[0]
    for k, v in was.items():
        setattr(ag, k, v)
    ag.rng.bit_generator.state = dice
    return out


def places_left(at, h, p, q):
    g = B.STEPS[(h - 1) % 4]
    return p if (p[0] - at[0]) * g[0] + (p[1] - at[1]) * g[1] > 0 else q


def live(arm, s, steps=LIVE):
    t0 = time.time()
    prey.BEASTS.update(B.NUMBERS, first=20)
    land = Q.Still(s, B.FIRST, B.More())
    brains, exams, book, lives, first = {}, [], [], [], {b.k for b in land.bodies}

    def wake(b):
        ag = brains[b.k] = B.born(B.FIRST_PARENT, 5_000_000 + 10_000 * s + b.k)
        ag.learning = arm != "newborn"
        ag.attach(b)
        look(b)

    def look(b):
        if b.k in first and b.t % EACH == 0:
            exams.append([b.k, b.t] + exam(brains[b.k], land, b))

    def feel():
        obs = {b.k: b._obs() for b in land.bodies}
        if arm == "liar":
            ks = list(obs)
            real = {k: obs[k].needs for k in ks}
            obs = {k: B.Obs(obs[k].senses, real[ks[(i + 1) % len(ks)]] if len(ks) > 1 else np.array([.5]), obs[k].done) for i, k in enumerate(ks)}
        if arm == "late":
            obs = {b.k: B.Obs(obs[b.k].senses, np.array([.5]), obs[b.k].done) if b.t < LATE else obs[b.k] for b in land.bodies}
        return obs
    for b in land.bodies:
        wake(b)
    now = feel()
    for t in range(1, steps + 1):
        who, moves = list(land.bodies), []
        for b in who:
            if b.k in first:
                n, g = b.smells(), land.good
            a = brains[b.k].act(now[b.k])
            moves.append(a)
            if b.k in first:
                book.append((b.k, b.t, a, n[0, g], n[1, g], n[0, 1 - g], n[1, 1 - g], b.hunger, b.ate))     # ate: what he bit the step before (1 good, 0 bad, -1 nothing)
        land.step(moves)
        for b in land.born:
            wake(b)
        obs = feel()
        for b, a in zip(who, moves):
            if b.ended:
                lives.append((b.k, b.t))
                brains.pop(b.k)
                b.parent = b.parent and long.Name(b.parent.k)
                continue
            if arm != "newborn":
                brains[b.k].learn(now[b.k], a, obs[b.k])
            look(b)
        now = obs
        if t % 500 == 0:
            long.gc.collect()
        if not land.bodies:
            break
    lives += [(b.k, b.t) for b in land.bodies]
    return dict(exams=np.array(exams, np.int32), book=np.array(book, np.float32), lives=np.array(sorted(x for x in lives if x[0] in first))), len(land.bodies), time.time() - t0


def one(arm, s, steps=LIVE, keep=True):
    r, alive, sec = live(arm, s, steps)
    if keep:
        f = file(arm, s)
        f.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(f.with_suffix(".part.npz"), **r)
        f.with_suffix(".part.npz").replace(f)
    return arm, s, r, alive, sec


def show(seeds):
    D = {}
    for arm in ARMS:
        for s in seeds:
            if file(arm, s).exists():
                with np.load(file(arm, s)) as z:
                    D[arm, s] = {k: z[k] for k in z.files}
    both = [s for s in seeds if all((arm, s) in D for arm in ARMS)]
    pick = np.vstack([np.arange(len(both)), np.random.default_rng(0).integers(len(both), size=(10_000, len(both)))])
    print(f"{len(both)} lands that all four have; first ones alive at {LIVE}: " + ", ".join(f"{a} {sum((D[a, s]['lives'][:, 1] >= LIVE).sum() for s in both)} of {sum(len(D[a, s]['lives']) for s in both)}" for a in ARMS))
    say = lambda v: f"{v[0]:+6.1f} [{np.percentile(v[1:], .5):+.1f}, {np.percentile(v[1:], 99.5):+.1f}]"
    above = lambda v: bool(np.percentile(v[1:], .5) > 0)

    def over(L):
        L = np.array(L, float)
        return np.nanmean(L[pick], 1)

    def E(arm, lo, hi, f=lambda e: e[:, 2] - e[:, 3]):
        """Of 100 tries: each Bob the mean of his exams at these ages, the mean of a land's Bobs, the mean of the lands."""
        L = []
        for s in both:
            e = D[arm, s]["exams"].astype(float)
            e = e[(e[:, 1] >= lo) & (e[:, 1] <= hi)]
            v = f(e) * 100 / 16
            L.append(np.mean([v[e[:, 0] == k].mean() for k in np.unique(e[:, 0])]) if len(e) else np.nan)
        return over(L)
    G = {a: E(a, 1_008, LIVE) for a in ARMS}
    print("\nTHE EXAM, good first minus bad first, of 100, from 1,008 to 2,016 steps: " + "; ".join(f"{a} {say(G[a])}" for a in ARMS))
    one_, two = above(G["law"]) and above(G["law"] - G["newborn"]), above(G["law"] - G["liar"])
    early = E("law", 480, 720) - E("late", 480, 720)
    three = above(early) and above(G["late"])
    print(f"  LINE 1 'He learned which fruit to go to': law minus newborn {say(G['law'] - G['newborn'])}   {'YES' if one_ else 'no'}")
    print(f"  LINE 2 'His own hunger taught him': law minus liar {say(G['law'] - G['liar'])}   {'YES' if one_ and two else 'no'}")
    print(f"  LINE 3 'The meals did it, not the age': law minus late, 480 to 720 steps {say(early)}; late, grown {say(G['late'])}   {'YES' if one_ and three else 'no'}")
    print(f"  told: late minus law, 1,488 to 2,016 steps {say(E('late', 1_488, LIVE) - E('law', 1_488, LIVE))}")
    print("\nBY AGE, of 100: good first / bad first")
    for lo in (0, 48, 144, 240, 336, 480, 720, 960, 1_200, 1_440, 1_680, 1_920):
        hi = {0: 0, 48: 96, 144: 192, 240: 288, 336: 432, 480: 672}.get(lo, lo + 192)
        print(f"  {lo:5d} to {min(hi, LIVE):5d}  " + "   ".join(f"{a} {E(a, lo, hi, lambda e: e[:, 2])[0]:4.1f} / {E(a, lo, hi, lambda e: e[:, 3])[0]:4.1f}" for a in ARMS))
    print("\nBY MEALS, exam (good minus bad), law, until 1,008 steps: good fruits eaten so far | bad ones so far, whatever the other")
    S = {}
    for s in both:
        e, m = D["law", s]["exams"], D["law", s]["book"]
        for k in np.unique(e[:, 0]):
            x, b = e[e[:, 0] == k], m[m[:, 0] == k]
            good, bad = [[int(((b[:, 8] == q) & (b[:, 1] <= t)).sum()) for t in x[:, 1]] for q in (1, 0)]
            for i in range(len(x)):
                if x[i, 1] <= 1_008:
                    v = (x[i, 2] - x[i, 3]) * 100 / 16
                    S.setdefault(("good", min(good[i], 12)), {}).setdefault(s, []).append(v)
                    S.setdefault(("bad", min(bad[i], 12)), {}).setdefault(s, []).append(v)
                    if 0 < i:
                        S.setdefault(("step", x[i, 1] // 240, good[i] > good[i - 1]), {}).setdefault(s, []).append(v - (x[i - 1, 2] - x[i - 1, 3]) * 100 / 16)
    C = lambda key: over([np.mean(S.get(key, {}).get(s, [np.nan])) for s in both])
    n = lambda key: sum(len(v) for v in S.get(key, {}).values())
    for q in range(13):
        print(f"  {q:2d}{'+' if q == 12 else ' '} good: {say(C(('good', q)))} ({n(('good', q))} exams)   |  {q:2d}{'+' if q == 12 else ' '} bad: {say(C(('bad', q)))} ({n(('bad', q))})")
    print("\nWITHIN ONE BOB: how the exam changes in 48 steps, with a good meal in between | without")
    for g in range(5):
        print(f"  age {240 * g} to {240 * g + 239}: {say(C(('step', g, True)))} ({n(('step', g, True))}) | {say(C(('step', g, False)))} ({n(('step', g, False))})")

    def turns(arm, lo, hi, col, least=0.0, need=None):
        """Of 100 turns in his own life, how many to the side where this fruit smells stronger; `least`: as strong as this, mean of both nostrils."""
        L = []
        for s in both:
            m = D[arm, s]["book"]
            d, st = m[:, col] - m[:, col + 1], m[:, col:col + 2].mean(1)
            m_ = (m[:, 1] >= lo) & (m[:, 1] < hi) & np.isin(m[:, 2], (0, 2)) & (d != 0) & (st >= least)
            if need:
                m_ &= (m[:, 7] >= need[0]) & (m[:, 7] < need[1])
            v = [np.mean(((d > 0) == (m[:, 2] == 0))[m_ & (m[:, 0] == k)]) for k in np.unique(m[:, 0]) if (m_ & (m[:, 0] == k)).sum() >= 10]
            L.append(100 * np.mean(v) if v else np.nan)
        return over(L)
    print("\nTURNS IN HIS OWN LIFE, of 100, to the side where the good fruit smells stronger | the bad (fly larva, one smell only: 73.9, Gomez-Marin 2011)")
    for a in ARMS:
        print(f"  {a:8s} first 100 steps {say(turns(a, 0, 100, 3))} | {say(turns(a, 0, 100, 5))};  from 1,008 {say(turns(a, 1_008, 9e9, 3))} | {say(turns(a, 1_008, 9e9, 5))};  the same, as strong as one ripe fruit 3 steps away {say(turns(a, 1_008, 9e9, 3, 1 / 9))} | {say(turns(a, 1_008, 9e9, 5, 1 / 9))}")
    print("  law from 1,008, strong, by hunger, good: " + "; ".join(f"{a} to {b}: {say(turns('law', 1_008, 9e9, 3, 1 / 9, (a, b)))}" for a, b in ((0, .3), (.3, .6), (.6, 1.01))))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        arm, s, r, alive, sec = one(a[1], int(a[3]) if len(a) > 3 else 77, int(a[2]), keep=False)
        e, m = r["exams"], r["book"]
        print(arm, s, f"{sec:.0f} s,", alive, "alive; exam, of 100: age, good first, bad first, turned to the good, to the bad", [(int(t), *(100 * e[(e[:, 1] >= t) & (e[:, 1] < t + 240), 2:].mean(0) / 16).round().astype(int).tolist()) for t in range(0, int(a[2]), 240)], "good bites", int((m[:, 8] == 1).sum()))
    elif a[0] == "run":
        todo = [(arm, s) for s in range(int(a[2]), int(a[3])) for arm in ARMS if not file(arm, s).exists()]
        t0, n = time.time(), 0
        with ProcessPoolExecutor(int(a[1])) as ex:
            for f in as_completed([ex.submit(one, *x) for x in todo]):
                arm, s, r, alive, sec = f.result()
                n += 1
                print(f"{time.strftime('%H:%M:%S')} {arm} {s}: {alive} alive, {sec:.0f} s; {n} of {len(todo)}, about {(time.time() - t0) / n * (len(todo) - n) / 60:.0f} min to go", flush=True)
        print("NOSE DONE", flush=True)
    elif a[0] == "show":
        show(range(int(a[1]), int(a[2])))
