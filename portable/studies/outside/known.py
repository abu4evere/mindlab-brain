"""The best known ways beside the recipe, in the very same lives (design/memory_outside_v9.md). A look, no test.
  EYES=self python known.py same           the plain net in here must live the life of all+ in rivals.py to the last bit
  EYES=self python known.py try 900 sam,nse,amr,amrsign,keep      practice net
  EYES=self python known.py run 4 | show   the race
Ways:
  long     the recipe as in memory_outside_v8.md (rivals.py, calm.py)
  sam      SAM-kNN (Losing, Hammer & Wersing 2017, written anew from the paper and the authors' program): no net, it asks the five nearest old moments. A short memory of the present, whose length it picks by its own errors,
           and a long one, from which goes, for ever, what the present contradicts. Room for 5,000 moments, as in the paper (room for everything changed nothing in practice)
  nse      Learn++.NSE (Elwell & Polikar 2011, from memory): a new net for every stretch of so many moments, all kept, their votes weighed by how well they do now and did lately
  amr      Adaptive Memory Realignment (arXiv 2507.02310), and more than that: a name whose pictures changed has all its old moments replaced by new ones. Its own detector looks only at the pictures and cannot see a change of names;
           so it is TOLD, at the very step, which names changed, and gets the extra lessons 20 steps later
  amrsign  the same, but it is told only when the recipe has noticed something, and gets the extra lessons then
  evensign (asked after v13) like keepeven, but told only at the recipe's own signs; until then it relives what held in the stay before
  keep     told like amr, at the very step, but nothing is replaced: it relives only the old moments that hold now, and keeps the others for later. Against amr this is the one difference: kept or replaced"""
import json
import sys
import time

import calm  # first: it sets the threads and the eyes
import cifar as C
import numpy as np
import rivals as R
from ask import Net
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

calm.HOW["long"] = dict(MIND=True, EXTRA=300)
SETTING = dict(chunk=500, lessons=300, extra=300, wait=20)


SEEDS, WAYS = range(200, 208), ("long", "amrsign", "amr", "keep", "sam", "nse")     # eyes 0 to 7 once more, with new dice for photos, names and changes; long comes first, amrsign borrows its steps


class Lives:
    """The same photos, names and changes as in rivals.py, from the same dice."""
    def __init__(self, world, seed):
        z = np.load(calm.HOME / f"seen_{seed}.npz")
        self.dice, self.start, self.relive = (np.random.default_rng([seed, k, 2]) for k in range(3))
        others = np.random.default_rng([seed, 7, 2])
        order = self.dice.permutation(len(z["data"]))
        self.X, self.y = z["data"][order] / 16, z["target"][order]
        names = {"H": np.arange(10)}
        for k in "ABC":
            five = self.dice.permutation(10)[:5] if k == "A" else others.permutation(10)[:5]
            names[k] = np.arange(10)
            names[k][five] = np.roll(five, 1)
        self.name = [names[k] for k in R.PLAN[world]]
        self.ends = np.cumsum(self.dice.integers(80, 121, len(self.name)) * R.LOOK)

    def steps(self):
        for t in range(int(self.ends[-1])):
            ph = int(np.searchsorted(self.ends, t, "right"))
            i = self.dice.integers(500, len(self.X), R.NEW)
            yield t, ph, self.X[i], self.name[ph][self.y[i]]


class Memory:
    def __init__(self, wide, room=4_096):
        self.x, self.q, self.y, self.n = np.zeros((room, wide), np.float32), np.zeros(room, np.float32), np.zeros(room, int), 0

    def add(self, x, y):
        m = len(y)
        while self.n + m > len(self.y):
            self.x, self.q, self.y = (np.concatenate([a, np.zeros_like(a)]) for a in (self.x, self.q, self.y))
        s = slice(self.n, self.n + m)
        self.x[s], self.q[s], self.y[s], self.n = x, (x ** 2).sum(1), y, self.n + m

    def keep(self, i):
        m = len(i)
        self.x[:m], self.q[:m], self.y[:m], self.n = self.x[i], self.q[i], self.y[i], m

    def far(self, x, a=0):
        return np.maximum((x ** 2).sum(-1)[..., None] - 2 * x @ self.x[a:self.n].T + self.q[a:self.n], 0)


def vote(d, y, k):
    """The names of the k nearest, each weighed by 1 / distance."""
    if d.shape[1] > k:
        i = np.argpartition(d, k - 1, 1)[:, :k]
        d, y = np.take_along_axis(d, i, 1), y[i]
    else:
        y = np.broadcast_to(y, d.shape)
    w, out = 1 / np.maximum(np.sqrt(d), 1e-4), np.zeros((len(d), 10))
    np.add.at(out, (np.arange(len(d))[:, None], y), np.where(np.isfinite(d), w, 0))
    return out.argmax(1)


def middles(x, m, dice):
    """k-means++: m middles of x."""
    far = lambda c: np.maximum((x ** 2).sum(1)[:, None] - 2 * x @ c.T + (c ** 2).sum(1), 0)
    pick = [int(dice.integers(len(x)))]
    near = far(x[pick])[:, 0]
    while len(pick) < m:
        pick.append(int(dice.choice(len(x), p=near / near.sum())) if near.sum() > 0 else int(dice.integers(len(x))))
        near = np.minimum(near, far(x[pick[-1:]])[:, 0])
    c = x[pick].copy()
    for _ in range(30):
        i = far(c).argmin(1)
        size = np.bincount(i, minlength=m)
        new = np.zeros_like(c)
        np.add.at(new, i, x)
        new = np.where(size[:, None] > 0, new / np.maximum(size, 1)[:, None], c).astype(np.float32)
        if np.allclose(new, c):
            break
        c = new
    return c


class Sam:
    k, least = 5, 50

    def __init__(self, wide, most):
        self.short, self.long, self.most, self.hits, self.cache = Memory(wide), Memory(wide), most, [], {}

    def ask(self, x):
        """What the short, the long and both memories say."""
        S, L = self.short, self.long
        a = S.far(x)
        s = vote(a, S.y[:S.n], self.k) if S.n else np.zeros(len(x), int)
        if not L.n:
            return s, np.full(len(x), -1), s
        b = L.far(x)
        return s, vote(b, L.y[:L.n], self.k), vote(np.concatenate([a, b], 1), np.append(S.y[:S.n], L.y[:L.n]), self.k)

    def best(self):
        return int(np.sum(self.hits[-max(1, self.short.n):], 0).argmax()) if self.hits else 0

    def says(self, x):
        return self.ask(x)[self.best()]

    def exact(self, a):
        """Every moment of the short memory from a on, asked with those before it."""
        S = self.short
        d = S.far(S.x[a:S.n], a)
        d[np.triu_indices(len(d))] = np.inf
        return list(vote(d, S.y[a:S.n], self.k)[self.k:] == S.y[a + self.k:S.n])

    def clean(self, d_in, same, d_out, y_out, y):
        """Which of the k nearest outside contradict this moment: other name, and not farther than the farthest of its k nearest in the short memory with its own name."""
        i = np.argpartition(d_in, self.k - 1)[:self.k] if len(d_in) > self.k else np.arange(len(d_in))
        i = i[same[i]]
        if not len(i) or not len(d_out):
            return np.zeros(0, int)
        far = d_in[i].max()
        o = np.argpartition(d_out, self.k - 1)[:self.k] if len(d_out) > self.k else np.arange(len(d_out))
        return o[(y_out[o] != y) & (d_out[o] <= far)]

    def learn(self, x, y):
        S, L, k = self.short, self.long, self.k
        self.hits.append([int(v[0]) == y for v in self.ask(x[None])])
        d = S.far(x[None])[0]
        S.add(x[None], np.array([y]))
        n = S.n
        if n > k and L.n:
            bad = self.clean(d, S.y[:n - 1] == y, L.far(x[None])[0], L.y[:L.n], y)
            if len(bad):
                L.keep(np.delete(np.arange(L.n), bad))
        if n >= 2 * self.least:
            sizes = [n]
            while sizes[-1] // 2 >= self.least:
                sizes.append(sizes[-1] // 2)
            old, self.cache = self.cache, {}
            for w in sizes:
                a = n - w
                if a in old or a - 1 in old:
                    h = old[a] if a in old else old[a - 1][1:]
                    h = h + [vote(d[None, a:], S.y[a:n - 1], k)[0] == y]
                else:
                    h = self.exact(a)
                self.cache[a] = h
            err = [round(1 - float(np.mean(self.cache[n - w])), 4) for w in sizes]
            if np.argmin(err):
                full = err[0]
                for j, w in enumerate(sizes):
                    if err[j] < full:
                        self.cache[n - w] = self.exact(n - w)
                        err[j] = round(1 - float(np.mean(self.cache[n - w])), 4)
                a = n - sizes[int(np.argmin(err))]
                if a:
                    self.shrink(a)
        if self.short.n + L.n > self.most:
            self.press()

    def shrink(self, a):
        S, L, k = self.short, self.long, self.k
        ox, oy = S.x[:a].copy(), S.y[:a].copy()
        S.keep(np.arange(a, S.n))
        self.cache = {b - a: h for b, h in self.cache.items() if b >= a}
        inside, out, here = S.far(S.x[:S.n]), np.maximum((S.x[:S.n] ** 2).sum(1)[:, None] - 2 * S.x[:S.n] @ ox.T + (ox ** 2).sum(1), 0), np.arange(a)
        np.fill_diagonal(inside, np.inf)
        for i in range(S.n):
            bad = self.clean(inside[i], S.y[:S.n] == S.y[i], out[i, here], oy[here], S.y[i])
            if len(bad):
                here = np.delete(here, bad)
        L.add(ox[here], oy[here])

    def press(self):
        """Too full: of the long memory every name's moments are pressed into half as many middles (k-means); if the long memory is not over its share, the oldest of the short one go there first."""
        S, L, share = self.short, self.long, int(.4 * self.most)
        if L.n <= share:
            m = share - L.n + 1
            L.add(S.x[:m].copy(), S.y[:m].copy())
            S.keep(np.arange(m, S.n))
            self.cache = {}
        x, y = L.x[:L.n].copy(), L.y[:L.n].copy()
        L.n = 0
        for c in np.unique(y):
            q = x[y == c]
            m = max(1, len(q) // 2)
            L.add(middles(q, m, np.random.default_rng(0)), np.full(m, c))


class Nse:
    a, b = .5, 10

    def __init__(self, dice, wide, relive):
        self.dice, self.relive, self.wide, self.nets, self.beta, self.W, self.x, self.y = dice, relive, wide, [], [], np.zeros(0), [], []

    def says(self, x):
        out = np.zeros((len(x), 10))
        for v, w in zip(self.nets, self.W):
            if w > 0:
                out[np.arange(len(x)), v.says(x)] += w
        return out.argmax(1)

    def learn(self, x, y):
        self.x.append(x), self.y.append(y)
        if len(self.y) * R.NEW < SETTING["chunk"]:
            return
        X, Y, self.x, self.y = np.concatenate(self.x), np.concatenate(self.y), [], []
        m = len(Y)
        D = np.ones(m)
        if self.nets:
            ok = self.says(X) == Y
            D[ok] = max(1e-3, 1 - ok.mean())
        D /= D.sum()
        v = Net(self.dice, (self.wide, 128, 10))
        for _ in range(SETTING["lessons"]):
            j = self.relive.integers(0, m, R.OLD)
            v.learn(X[j], Y[j], np.full(R.OLD, 1 / R.OLD))
        self.nets.append(v), self.beta.append([])
        T = len(self.nets) - 1
        for k, v in enumerate(self.nets):
            e = min(.5, float(D[v.says(X) != Y].sum()))
            self.beta[k].append(max(1e-3, e / (1 - e)))
        self.W = np.zeros(T + 1)
        for k in range(T + 1):
            w = 1 / (1 + np.exp(-self.a * (np.arange(k, T + 1) - k - self.b)))
            self.W[k] = np.log(1 / float((w / w.sum()) @ self.beta[k]))


def life(world, way, seed, borrowed=None):
    L = Lives(world, seed)
    wide, right, S = L.X.shape[1], [], int(L.ends[-1])
    brain = Sam(wide, 10 ** 9 if way == "samall" else 5_000) if way[:3] == "sam" else Nse(L.start, wide, L.relive) if way == "nse" else Net(L.start, (wide, 128, 10))
    mx, my, n, since, told = np.zeros((S * R.NEW, wide), L.X.dtype), np.zeros(S * R.NEW, int), 0, np.zeros(10, int), []
    thing, began, sees = np.zeros(S * R.NEW, int), 0, 0                     # what the photo truly shows (only for keep, which is told); when this stay began; the stay whose names the memory is in order with
    more = lambda m: L.relive.integers(0, n, m)

    def old_moments(m):
        if way[:4] == "keep" or way == "evensign":
            may = np.flatnonzero(L.name[sees if way == "evensign" else ph][thing[:n]] == my[:n])
            if way in ("keepeven", "evensign"):                                               # asked after v11: told like keep, and every answer gets the same share
                size = np.bincount(my[may], minlength=10)
                return L.relive.choice(may, m, p=1 / size[my[may]] / (size > 0).sum())
            return L.relive.choice(may, m)
        if way[:6] == "recent":                                               # recent200, recent1000 ...: only the last so many moments
            return L.relive.integers(max(0, n - int(way[6:])), n, m)
        j = more(m)
        if way[:3] == "amr":                                                    # a place in the memory whose name changed holds a newer moment of that name now
            for i in np.flatnonzero(j < since[my[j]]):
                new = since[my[j[i]]] + np.flatnonzero(my[since[my[j[i]]]:n] == my[j[i]])
                j[i] = L.relive.choice(new) if len(new) else -1
            j = j[j >= 0]
        return j

    was = 0
    for t, ph, x1, y1 in L.steps():
        if R.TELL:
            R.TELL(t, brain, L.X[:500] if t % R.LOOK == 0 else None, L.name[ph][L.y[:500]], x1, y1)
        if t % R.LOOK == 0:
            right.append(100 * float((brain.says(L.X[:500]) == L.name[ph][L.y[:500]]).mean()))
        if way[:3] == "sam":
            for x, y in zip(x1, y1):
                brain.learn(x, int(y))
            continue
        if way == "nse":
            brain.learn(x1, y1)
            continue
        if ph != was:
            was, began = ph, n
            told.append(t)
        if sees != ph and (way not in ("amrsign", "evensign") or t in borrowed):
            since[np.argsort(L.name[ph]) != np.argsort(L.name[sees])] = began  # the names that mean other pictures now
            sees = ph
        x, a, w = x1, y1, np.full(R.NEW, 1 / R.NEW)
        if n >= R.LAST:
            if t in borrowed if borrowed is not None else (told and t == told[-1] + SETTING["wait"]):
                for _ in range(SETTING["extra"]):
                    j = old_moments(R.OLD)
                    if len(j):                                              # a sign in the very step of a change that touched every answer: nothing of it is heard yet
                        brain.learn(mx[j], my[j], np.full(len(j), 1 / len(j)))
            j = old_moments(R.OLD)
            if len(j):
                x, a, w = np.vstack([x1, mx[j]]), np.append(y1, my[j]), np.append(np.full(R.NEW, .5 / R.NEW), np.full(len(j), .5 / len(j)))
        brain.learn(x, a, w)
        mx[n:n + R.NEW], my[n:n + R.NEW], thing[n:n + R.NEW] = x1, y1, np.argsort(L.name[ph])[y1]
        n += R.NEW
    return dict(right=np.round(right, 2).tolist(), ends=L.ends.tolist(), caught=told, used=[0])


def one(job):
    t, (way, world, seed, setting, folder) = time.time(), job
    if way == "long":
        r = calm.one(("long", world, "catch", seed))[1]
        return job, r[5], r[1]
    SETTING.update(setting)
    borrowed = None
    if way in ("amrsign", "evensign") or way[:6] == "recent":
        R.OUT = calm.HOME.parent / f"{calm.HOME.name}_long"
        borrowed = json.loads(R.file(world, "catch", seed).read_text())["caught"]
    R.OUT = calm.HOME.parent / f"{calm.HOME.name}_{folder}"
    p = R.file(world, way, seed)
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(life(world, way, seed, borrowed)))
    return job, np.round(R.parts(world, way, seed), 1).tolist(), round(time.time() - t)


def look(world, way, s):
    R.OUT = calm.HOME.parent / f"{calm.HOME.name}_{'long' if way == 'long' else 'known'}"
    return R.parts(world, "catch" if way == "long" else way, s)


if __name__ == "__main__":
    if sys.argv[1] == "same":
        SETTING["extra"] = 100
        old = json.loads(R.file("turned", "all+", 0).read_text())
        new = life("turned", "all", 0, json.loads(R.file("turned", "catch", 0).read_text())["caught"])
        print("same lives:", old["right"] == new["right"] and old["ends"] == new["ends"])
    elif sys.argv[1] == "try":
        s = int(sys.argv[2])
        with ProcessPoolExecutor(4) as ex:
            for some in (("long",), sys.argv[3].split(",")):
                for (way, world, *_), p, sec in ex.map(one, [(w, k, s, {}, "known") for w in some for k in R.WORLDS]):
                    print(f"{way:8s}{world:8s} whole {p[0]:5.1f}  back {p[1]:5.1f}  first {p[2]:5.1f}  end of stay {p[4]:5.1f}   {sec} s", flush=True)
        print("TRIED", flush=True)
    elif sys.argv[1] == "run":
        for s in SEEDS:
            if not (calm.HOME / f"seen_{s}.npz").exists():
                (calm.HOME / f"seen_{s}.npz").symlink_to(calm.HOME / f"seen_{s - 200}.npz")
        t = time.time()
        with ProcessPoolExecutor(int(sys.argv[2])) as ex:
            for some in (WAYS[:1], WAYS[1:]):
                for (way, world, s, *_), _, sec in ex.map(one, [(w, k, s, {}, "known") for w in some for s in SEEDS for k in R.WORLDS]):
                    print(f"{time.time() - t:.0f} s", way, world, s, sec, flush=True)
        print("KNOWN DONE", flush=True)
    else:
        n = len(SEEDS)
        pick = np.random.default_rng(0).integers(n, size=(10_000, n))
        for w in R.WORLDS:
            V = {k: np.array([look(w, k, s) for s in SEEDS]) for k in WAYS}
            print(f"\n{w}: right of 100 pictures never learned from, {n} nets\n{'':40s}" + "".join(f"{y:>9s}" for y in V))
            for i, name in enumerate(("whole time after the first change", "back in a known world, 10-100 steps", "back in a known world, 10-30 steps", "in a new world, 10-100 steps", "last 100 steps of every stay")):
                print(f"{name:40s}" + "".join(f"{V[y][:, i].mean():9.1f}" for y in V))
            for a, b in [("long", y) for y in WAYS[1:]] + [("keep", "amr")]:
                d = V[a][:, :2] - V[b][:, :2]
                lo, hi = np.percentile(d[pick].mean(1), [.5, 99.5], axis=0)
                print(f"  {a + ' minus ' + b:20s}" + "   ".join(f"{d[:, i].mean():+6.2f} [{lo[i]:+.2f}, {hi[i]:+.2f}]" for i in (0, 1)) + "   (whole time; back in a known world)")
