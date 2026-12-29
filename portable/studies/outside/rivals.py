"""The catching-up net against its strongest rival, with more situations and a small memory (design/memory_outside_v3.md). Net, pictures and asking as in days.py. A look, no test.
  python rivals.py same           with an endless memory and the world "turned", catch must be the catch of days.py letter for letter
  python rivals.py run 4 16       workers, how many nets of each kind
  python rivals.py show 16
Worlds:
  turned   home, away, home, away, home, away (as before)
  many     home, A, B, home, C, A, B, C, home, A: in A, B and C five digits each have each other's names, every time other five
Ways:
  all+     relives everything evenly, with the 100 extra lessons at the steps of catch
  catch    one net; whole days that do not fit are passed over; 100 extra lessons from the fitting days when most days change their verdict
  swap     THE RIVAL: a whole net kept for each situation. It notices at the same sign as catch. Then the net as it was 50 to 100 steps ago is put away, and of the nets put away the one that gets most of the last 40 moments right is taken out, if it gets 70 of 100; else the present one goes on as a new one. Relives the fitting days like catch
  both     swap, and the 100 extra lessons too
  catch1k, swap1k, all1k    the same with room for 1,000 old moments only; when it is full a moment chosen by dice goes. Neighbouring old days that together have not more than 100 moments left and have the same verdict become one day"""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from copy import deepcopy  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from ask import Net, usual  # noqa: E402
from sklearn.datasets import load_digits  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "outside_rivals"
WORLDS, WAYS = ("turned", "many"), ("all+", "catch", "swap", "both", "all1k", "catch1k", "swap1k")
PLAN = {"turned": "HAHAHA", "many": "HABHCABCHA"}
NEW, OLD, LAST, LOOK, DAY, HEAR, EVERY, EXTRA, AGAINST = 2, 32, 200, 10, 100, 40, 10, 100, .25
OWN = False                                                                 # True (cifar.py): the bar begins at how often near moments disagree inside one day
MIND = False                                                                # True (calm.py): nearness is taken in what the net itself makes of the pictures (its 128 inner numbers), not in what the eyes give it
CALM = 0.                                                                   # (calm.py) a day changes its verdict only when it is so much beyond the bar
STEADY = 0                                                                  # (steady.py) so many extra lessons on every step, sign or no sign
NAMES = False                                                               # (fresh.py) from days that are passed over he still relives the answers that hold there: judged answer by answer, over all those days together
SINCE = False                                                               # (holds.py) the answers judged by everything heard since the last sign, up to 200 moments, and for every stay (the time between two signs) apart
EVEN = False                                                                # (fresh.py) every answer gets the same share of the relived moments
TWIN = False                                                                # (both.py) the same life with another beginning of the net and other dice for what it relives
TELL = None                                                                 # (both.py) is shown the net before every asking and before every new moment is learned; it changes nothing
ALSO = None                                                                 # (steady.py) a folder: the 100 extra lessons come at the steps of the catch in there too
file = lambda world, way, seed: OUT / world / way / f"{seed}.json"


def life(world, way, seed):
    d = load_digits()
    dice, start, relive = (np.random.default_rng([seed, k, 2]) for k in range(3))
    if TWIN:
        start, relive = (np.random.default_rng([seed, k, 3]) for k in (1, 2))
    others, drop = np.random.default_rng([seed, 7, 2]), np.random.default_rng([seed, 8, 2])
    order = dice.permutation(len(d.data))
    X, y = d.data[order] / 16, d.target[order]
    names = {"H": np.arange(10)}
    for k in "ABC":
        five = dice.permutation(10)[:5] if k == "A" else others.permutation(10)[:5]
        names[k] = np.arange(10)
        names[k][five] = np.roll(five, 1)
    plan = PLAN[world]
    ends = np.cumsum(dice.integers(80, 121, len(plan)) * LOOK)
    net, S, room = Net(start, (X.shape[1], 128, 10)), int(ends[-1]), 1_000 if way.endswith("1k") else 10 ** 9
    mx, my, md = np.zeros((min(S * NEW, room + NEW), X.shape[1]), X.dtype), np.zeros(min(S * NEW, room + NEW), int), np.zeros(min(S * NEW, room + NEW), int)
    lx, ly = np.zeros((LAST, X.shape[1]), X.dtype), np.zeros(LAST, int)                      # the last 200 moments, always whole
    n, seen, right, near, fits, before, caught = 0, 0, [], None, np.ones(0, bool), None, []
    borrowed = json.loads(file(world, "quick" if way == "allq" else "catch" + way[3:].replace("+", ""), seed).read_text())["caught"] if way.startswith("all") else json.loads(file(world, "catch", seed).read_text())["caught"] if way == "recent+" else []
    if ALSO:
        borrowed = borrowed + json.loads((ALSO / world / "catch" / f"{seed}.json").read_text())["caught"]
    shelf, me, shots, used, inner, holds = {}, 0, [], [0], [], np.zeros((1, 10) if SINCE else 10, bool)
    cuts, true, how = [], np.zeros(min(S * NEW, room + NEW), int), []         # (SINCE) the moments at which a stay ended; what each picture truly is, and how good the judging is: only for counting

    def still(v):                                                           # (SINCE) a moment is relived if its day fits, or if its answer holds in its stay; of the day in which the last change came, what was before it counts as the old stay
        if cuts:
            of = md[:n] == cuts[-1] // DAY
            v = np.where(of, (np.arange(n) >= cuts[-1]) & (v[-1] if n < (cuts[-1] // DAY + 2) * DAY else v[(cuts[-1] // DAY + 1) * DAY]), v)
        return v | holds[np.searchsorted(cuts, np.arange(n), "right"), my[:n]]

    def old_moments(m):
        if way.startswith("all"):
            return relive.integers(0, n, m)
        if way.startswith("recent"):
            return relive.integers(n - LAST, n, m)
        verdict = np.append(fits, np.ones(max(0, seen // DAY + 1 - len(fits)), bool))
        may = np.flatnonzero(still(verdict[md[:n]]) if SINCE else verdict[md[:n]] | holds[my[:n]] if NAMES else verdict[md[:n]])
        if EVEN:
            size = np.bincount(my[may], minlength=10)
            return relive.choice(may, m, p=1 / size[my[may]] / (size > 0).sum())
        return relive.choice(may, m)

    for t in range(S):
        name = names[plan[int(np.searchsorted(ends, t, "right"))]]
        if t % LOOK == 0:
            right.append(100 * float((net.says(X[:500]) == name[y[:500]]).mean()))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = X[i], name[y[i]]
        if TELL:
            TELL(t, net, X[:500] if t % LOOK == 0 else None, name[y[:500]], x1, y1)
        x, a, w, extra = x1, y1, np.full(NEW, 1 / NEW), False
        if t % 50 == 0 and way[:4] in ("swap", "both"):
            shots = (shots + [(t, deepcopy(net))])[-3:]
        if seen >= LAST:
            if near is None or t % 20 == 0:
                near = usual(net.sees(lx) if MIND else lx)
            if not way.startswith(("all", "recent")) and t % EVERY == 0:
                D, Q, A = seen // DAY, lx[-HEAR:], ly[-HEAR:]
                here = int(np.searchsorted(md[:n], D))                      # moments of whole days
                M, day = mx[:here], md[:here]
                if MIND:
                    Q, M = net.sees(Q), net.sees(M)
                dist = (Q ** 2).sum(1)[:, None] - 2 * Q @ M.T + (M ** 2).sum(1)
                have, first = np.unique(day, return_index=True)
                low = np.minimum.reduceat(dist, first, 1)
                hit = dist == np.repeat(low, np.diff(np.append(first, here)), 1)
                nearest = np.minimum.reduceat(np.where(hit, np.arange(here), here), first, 1)
                other = my[nearest] != A[:, None]
                close = low <= near
                cnt, bad = np.zeros(D, int), np.zeros(D, int)
                cnt[have], bad[have] = close.sum(0), (close & other).sum(0)
                usually = float(np.median(inner[-10:] if MIND else inner)) if OWN and inner else 0.
                was, bar = fits, usually + AGAINST * (1 - usually)
                fits = (cnt < 4) | (bad <= bar * cnt)
                if CALM and len(was):
                    k = min(len(was), D)
                    fits[:k] = np.where(cnt[:k] < 4, was[:k], np.where(was[:k], bad[:k] <= (bar + CALM * (1 - usually)) * cnt[:k], bad[:k] <= (bar - CALM * (1 - usually)) * cnt[:k]))
                fits[-1] |= (D * DAY > seen - HEAR)
                if NAMES and not SINCE:
                    over = ~fits[have]
                    said, by, no = my[nearest][:, over], close[:, over], (close & other)[:, over]
                    holds = np.array([(by & (said == k)).sum() >= 4 and (no & (said == k)).sum() <= bar * (by & (said == k)).sum() for k in range(10)])
                if before is None:
                    before = fits
                old = have[have < len(before) - 1]
                if way == "quick":                                          # the sign from cifar.py on: most of the last five days fitted and do not fit any more
                    changed = (before[old[-5:]] & ~fits[old[-5:]]).sum() > 2
                else:
                    changed = (fits[old] != before[old]).mean() > .5 if len(old) else False
                if len(old) >= 5 and changed:
                    before = fits
                    caught.append(t)
                    if SINCE:
                        cuts.append(n - HEAR)
                    extra = way[:4] != "swap"
                    if way[:4] in ("swap", "both"):
                        score = {k: (v.says(lx[-HEAR:]) == A).mean() for k, v in shelf.items() if k != me}
                        shelf[me] = [v for s, v in shots if s <= t - 50][-1]
                        best = max(score, key=score.get) if score else None
                        if best is not None and score[best] >= .7:
                            me, net = best, deepcopy(shelf[best])
                        else:
                            me = max(used) + 1
                        used.append(me)
                        shots = [(t - 50, deepcopy(net))]
                elif len(fits) > len(before):
                    before = np.append(before, fits[len(before):])
                if SINCE:                                                   # every moment heard since the change (it came about HEAR moments before the sign) is asked: which moment of each stay is most like it, and does its answer still hold?
                    last = min(LAST, HEAR + NEW * (t - caught[-1]) if caught else LAST)
                    Q, A2 = net.sees(lx[-last:]) if MIND else lx[-last:], ly[-last:]
                    far = (Q ** 2).sum(1)[:, None] - 2 * Q @ M.T + (M ** 2).sum(1)
                    edge = [0] + [c for c in cuts if c < here] + [here]
                    holds = np.zeros((len(cuts) + 1, 10), bool)
                    for g in range(min(len(edge) - 1, len(cuts))):              # the stay that goes on is judged by its days alone, so that a new change is not overlooked
                        at = far[:, edge[g]:edge[g + 1]].argmin(1) + edge[g]
                        by = far[np.arange(last), at] <= near
                        for k in range(10):
                            c = by & (my[at] == k)
                            holds[g, k] = c.sum() >= 4 and (c & (A2 != k)).sum() <= bar * c.sum()
                if room < 10 ** 9 and t % DAY == 0:                         # neighbouring old days that have become thin and say the same are joined
                    size = np.diff(np.append(first, here))
                    k = 0
                    for b in range(1, len(have) - 1):
                        A1, B1 = have[k], have[b]
                        if size[k] + size[b] <= DAY and fits[A1] == fits[B1] and before[A1] == before[B1]:
                            md[:n][md[:n] == B1] = A1
                            size[k] += size[b]
                        else:
                            k = b
            if extra or t in borrowed:
                for _ in range(EXTRA):
                    j = old_moments(OLD)
                    net.learn(mx[j], my[j], np.full(OLD, 1 / OLD))
            for _ in range(STEADY):
                j = old_moments(OLD)
                net.learn(mx[j], my[j], np.full(OLD, 1 / OLD))
            j = old_moments(OLD)
            x, a, w = np.vstack([x1, mx[j]]), np.append(y1, my[j]), np.append(np.full(NEW, .5 / NEW), np.full(OLD, .5 / OLD))
        net.learn(x, a, w)
        if SINCE and seen >= LAST and t % LOOK == 0:
            v = still(np.append(fits, np.ones(max(0, seen // DAY + 1 - len(fits)), bool))[md[:n]])
            ok, size = name[true[:n]] == my[:n], np.bincount(my[:n][v], minlength=10)
            how.append((t, round(float((ok[v] / size[my[:n][v]]).sum() / (size > 0).sum()), 3), round(float(v[ok].mean()), 3), int((size > 0).sum())))
        mx[n:n + NEW], my[n:n + NEW], md[n:n + NEW], true[n:n + NEW] = x1, y1, seen // DAY, y[i]
        lx, ly = np.vstack([lx[NEW:], x1]), np.append(ly[NEW:], y1)
        n, seen = n + NEW, seen + NEW
        if OWN and seen % DAY == 0:                                         # a day is over: how often does a moment of it disagree with the one most like it on the same day?
            P = net.sees(lx[-DAY:]) if MIND else lx[-DAY:]
            q = (P ** 2).sum(1)
            inner.append(float((ly[-DAY:][(q[:, None] - 2 * P @ P.T + q + 1e9 * np.eye(DAY)).argmin(1)] != ly[-DAY:]).mean()))
        if n > room:
            keep = np.delete(np.arange(n), drop.choice(n, n - room, replace=False))
            mx[:room], my[:room], md[:room], n = mx[keep], my[keep], md[keep], room
    p = file(world, way, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dict(right=np.round(right, 2).tolist(), ends=ends.tolist(), caught=caught, used=used, **(dict(how=how) if SINCE else {}))))


def parts(world, way, seed):
    j = json.loads(file(world, way, seed).read_text())
    r, e, plan = np.array(j["right"]), [0] + [v // LOOK for v in j["ends"]], PLAN[world]
    known = [p for p in range(1, len(plan)) if plan[p] in plan[:p]]
    fresh = [p for p in range(1, len(plan)) if plan[p] not in plan[:p]]
    f = lambda phases, a, b: np.mean([r[e[p] + a:e[p] + b].mean() for p in phases])
    return [r[e[1]:].mean(), f(known, 1, 11), f(known, 1, 4), f(fresh, 1, 11), np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in range(1, len(plan))])]


def show(n):
    pick = np.random.default_rng(0).integers(n, size=(10_000, n))
    names = ["whole time after the first change", "back in a known world, 10-100 steps", "back in a known world, 10-30 steps", "in a new world, 10-100 steps", "last 100 steps of every stay"]
    for world in WORLDS:
        R = {w: np.array([parts(world, w, s) for s in range(n)]) for w in WAYS}
        print(f"\n{world}: right of 100 pictures never learned from, {n} nets\n{'':38s}" + "".join(f"{w:>9s}" for w in WAYS))
        for i, name in enumerate(names):
            print(f"{name:38s}" + "".join(f"{R[w][:, i].mean():9.1f}" for w in WAYS))
        for a, b in (("catch", "all+"), ("catch", "recent+"), ("catch", "swap"), ("both", "catch"), ("both", "swap"), ("catch1k", "all1k"), ("catch1k", "swap1k"), ("catch1k", "catch")):
            if a not in WAYS or b not in WAYS:                                 # cifar.py runs without "both"
                continue
            print(f"  {a + ' minus ' + b:24s}" + "   ".join(f"{(R[a][:, i] - R[b][:, i]).mean():+5.1f} [{np.percentile((R[a][:, i] - R[b][:, i])[pick].mean(1), .5):+.1f}, {np.percentile((R[a][:, i] - R[b][:, i])[pick].mean(1), 99.5):+.1f}]" for i in (0, 1)) + "   (whole time; back in a known world)")
        for w in [w for w in ("catch", "swap", "catch1k", "swap1k") if w in WAYS]:
            J = [json.loads(file(world, w, s).read_text()) for s in range(n)]
            print(f"  {w}: noticed {np.mean([len(j['caught']) for j in J]):.1f} times ({len(PLAN[world]) - 1} changes), nets kept {np.mean([len(set(j['used'])) for j in J]):.1f}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        t, n = time.time(), int(sys.argv[3])
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for some in ([w for w in WAYS if w[:3] != "all"], ["all+", "all1k"]):
                jobs = [(w, y, s) for s in range(n) for w in WORLDS for y in some if not file(w, y, s).exists()]
                list(ex.map(life, *zip(*jobs))) if jobs else None
                print(f"{len(jobs)} nets, {time.time() - t:.0f} s", flush=True)
        print("ALL DONE")
    elif sys.argv[1] == "same":
        OUT = OUT.parent / "outside_rivals_same"
        life("turned", "catch", 0)
        a, b = json.loads(file("turned", "catch", 0).read_text()), json.loads((OUT.parent / "outside_days" / "turned" / "catch" / "0.json").read_text())
        print("same life as in days.py:", a["right"] == b["right"] and a["caught"] == b["caught"])
    else:
        show(int(sys.argv[2]))
