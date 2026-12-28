"""Ask whole days, and catch up from the days that fit (design/memory_outside_v2.md). The same small net and the same pictures as in ask.py. A look, no test.
  python days.py run 4 12       workers, how many nets of each kind
  python days.py show 12
The world changes at moments nobody tells: home, away, home, away, home, away, each 800 to 1,200 steps long, two new pictures a step. Three worlds:
  turned   away, five of the ten digits have each other's names
  noisy    the same, and one of ten answers is wrong by chance, always
  looks    away, every picture is a negative, all names stay (nothing old is wrong)
Ways, always 32 old moments a step:
  recent   from the last 200 moments
  all      from everything, evenly
  ask      from everything, but passes over a moment that the last 200 contradict (the way of the first look)
  days     his memory is cut into days of 100 moments. Every 10 steps each day is asked: of the last 40 moments that have a near picture in that day, how many had another answer there? More than a quarter: that day does not fit now, and is passed over. It is kept and asked again
  catch    the same as days, and when more than half of the old days (five at least) change their verdict he stops for 100 extra lessons from the days that fit
  recent+, all+, ask+    the same as recent, all, ask, with 100 extra lessons at the very steps at which the catch net with the same number took them (so more learning is not mistaken for better memories)
  told+    somebody tells which old moments hold and when it changes: 100 extra lessons 20 steps after every change. No fair way, a mark"""
import json
import os
import sys
import time

os.environ.update(OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
from concurrent.futures import ProcessPoolExecutor  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
from ask import Net, contradicted, usual  # noqa: E402
from sklearn.datasets import load_digits  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "output" / "outside_days"
WORLDS, WAYS = ("turned", "noisy", "looks"), ("recent", "all", "ask", "days", "catch", "recent+", "all+", "ask+", "told+")
PHASES, NEW, OLD, LAST, LOOK, DAY, HEAR, EVERY, EXTRA = 6, 2, 32, 200, 10, 100, 40, 10, 100
file = lambda world, way, seed: OUT / world / way / f"{seed}.json"


def life(world, way, seed):
    d = load_digits()
    dice, start, relive, noise = (np.random.default_rng([seed, k, 2]) for k in range(4))
    order = dice.permutation(len(d.data))
    X, y = d.data[order] / 16, d.target[order]
    pairs = dice.permutation(10)[:5]
    turned = np.arange(10)
    turned[pairs] = np.roll(pairs, 1)
    ends = np.cumsum(dice.integers(80, 121, PHASES) * LOOK)
    net, S = Net(start), int(ends[-1])
    N = S * NEW
    mx, my, home, old_name = np.zeros((N, 64)), np.zeros(N, int), np.zeros(N, bool), np.zeros(N, int)
    n, right, near, fits, before, caught = 0, [], None, np.ones(0, bool), None, []
    borrowed = json.loads(file(world, "catch", seed).read_text())["caught"] if way in ("recent+", "all+", "ask+") else []

    def old_moments(m, away):
        if way.startswith("recent"):
            return relive.integers(n - LAST, n, m)
        if way.startswith("all"):
            return relive.integers(0, n, m)
        if way in ("days", "catch"):
            ok = np.append(np.repeat(fits, DAY), np.ones(n - len(fits) * DAY, bool))
            return relive.choice(np.flatnonzero(ok), m)
        j = np.zeros(0, int)
        for _ in range(4):
            q = relive.integers(0, n, 2 * m)
            if way == "told+":
                ok = (home[q] != away) | (world == "looks") | ~np.isin(old_name[q], pairs)
            else:
                ok = ~contradicted(mx[q], my[q], mx[n - LAST:n], my[n - LAST:n], near)
            j = np.append(j, q[ok])
            if len(j) >= m:
                break
        return j[:m]

    for t in range(S):
        ph = int(np.searchsorted(ends, t, "right"))
        away = ph % 2 == 1
        see = (lambda q: 1 - q) if away and world == "looks" else (lambda q: q)
        name = turned if away and world != "looks" else np.arange(10)
        if t % LOOK == 0:
            right.append(100 * float((net.says(see(X[:500])) == name[y[:500]]).mean()))
        i = dice.integers(500, len(X), NEW)
        x1, y1 = see(X[i]), name[y[i]].copy()
        if world == "noisy":
            wrong = noise.random(NEW) < .1
            y1[wrong] = noise.integers(0, 10, wrong.sum())
        x, a, w = x1, y1, np.full(NEW, 1 / NEW)
        extra = False
        if n >= LAST:
            if near is None or t % 20 == 0:
                near = usual(mx[n - LAST:n])
            if way in ("days", "catch") and t % EVERY == 0:
                D = n // DAY
                Q, A, M = mx[n - HEAR:n], my[n - HEAR:n], mx[:D * DAY]
                dist = ((Q ** 2).sum(1)[:, None] - 2 * Q @ M.T + (M ** 2).sum(1)).reshape(HEAR, D, DAY)
                k = dist.argmin(2)
                close = dist.min(2) <= near
                other = my[:D * DAY].reshape(D, DAY)[np.arange(D), k] != A[:, None]
                cnt, bad = close.sum(0), (close & other).sum(0)
                fits = (cnt < 4) | (bad <= .25 * cnt)
                fits[-1] |= (D * DAY > n - HEAR)                            # the day he is in the middle of always counts
                if way == "catch":
                    if before is None:
                        before = fits
                    m = len(before) - 1
                    if m >= 5 and (fits[:m] != before[:m]).mean() > .5:
                        extra, before = True, fits
                        caught.append(t)
                    elif len(fits) > len(before):
                        before = np.append(before, fits[len(before):])
            extra = extra or t in borrowed or (way == "told+" and ph > 0 and t == ends[ph - 1] + 20)
            if extra:
                for _ in range(EXTRA):
                    j = old_moments(OLD, away)
                    net.learn(mx[j], my[j], np.full(len(j), 1 / len(j)))
            j = old_moments(OLD, away)
            if len(j):
                x, a, w = np.vstack([x1, mx[j]]), np.append(y1, my[j]), np.append(np.full(NEW, .5 / NEW), np.full(len(j), .5 / len(j)))
        net.learn(x, a, w)
        mx[n:n + NEW], my[n:n + NEW], home[n:n + NEW], old_name[n:n + NEW] = x1, y1, not away, name[y[i]]
        n += NEW
    p = file(world, way, seed)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dict(right=np.round(right, 2).tolist(), ends=ends.tolist(), caught=caught)))


def parts(world, way, seed):
    j = json.loads(file(world, way, seed).read_text())
    r, e = np.array(j["right"]), [0] + [v // LOOK for v in j["ends"]]
    f = lambda phases, a, b: np.mean([r[e[p] + a:e[p] + b].mean() for p in phases])
    return [r[e[1]:].mean(), f([1, 3, 5], 1, 11), np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in (1, 3, 5)]), f([2, 4], 0, 1), f([2, 4], 1, 11), np.mean([r[e[p + 1] - 10:e[p + 1]].mean() for p in (2, 4)])]


def show(n):
    pick = np.random.default_rng(0).integers(n, size=(10_000, n))
    names = ["whole time after the first change", "  away, first 100 steps", "  away, last 100 steps", "  home again, at the door", "  home again, first 100 steps", "  home again, last 100 steps"]
    for world in WORLDS:
        R = {w: np.array([parts(world, w, s) for s in range(n)]) for w in WAYS}
        print(f"\n{world}: right of 100 pictures never learned from, {n} nets\n{'':36s}" + "".join(f"{w:>9s}" for w in WAYS))
        for i, name in enumerate(names):
            print(f"{name:36s}" + "".join(f"{R[w][:, i].mean():9.1f}" for w in WAYS))
        for i in (0, 4):
            print(f"  catch minus, {names[i].strip()}:")
            for w in WAYS:
                if w != "catch":
                    e = R["catch"][:, i] - R[w][:, i]
                    lo, hi = np.percentile(e[pick].mean(1), [.5, 99.5])
                    print(f"    {w:8s} {e.mean():+5.1f} [{lo:+.1f}, {hi:+.1f}]")
        J = [json.loads(file(world, "catch", s).read_text()) for s in range(n)]
        late = [min([c - e for c in j["caught"] if c >= e] + [10 ** 6]) for j in J for e in j["ends"][:-1]]
        print(f"  he caught up {np.mean([len(j['caught']) for j in J]):.1f} times a life (5 changes); steps after a change until he did, middle one: {np.median(late):.0f}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        t, n = time.time(), int(sys.argv[3])
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for some in (WAYS[:5] + WAYS[8:], WAYS[5:8]):                   # the borrowing ways need the catch nets first
                jobs = [(w, y, s) for s in range(n) for w in WORLDS for y in some if not file(w, y, s).exists()]
                list(ex.map(life, *zip(*jobs))) if jobs else None
                print(f"{len(jobs)} nets, {time.time() - t:.0f} s", flush=True)
        print("ALL DONE")
    else:
        show(int(sys.argv[2]))
