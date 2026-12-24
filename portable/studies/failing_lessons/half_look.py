"""Look 19 (24 Dec 2026): a house where only HALF of what he knows is wrong. In looks 15 to 17 all his old lessons were wrong or none was; there a simple "how much rests" could do as well as choosing. Here he must choose.
The little world of studies/come_home/four_foods.py: X and Y (what is good at home is bad in the other house) and V and W (the same everywhere). The fly's cells, old numbers. Not a test, no rule.
  python half_look.py 6 4024      5 ways of resting (fail.py): never, all, alike, dice, told
3,000 steps at home with all four foods, 3,000 behind the other walls, 1,000 at home again. Exams with learning off, one pair of foods in the room at a time."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import fail as F

sys.path.insert(0, str(F.HERE.parent / "come_home"))
from four_foods import FourFoods  # noqa: E402

WAYS, T, H, OUT = ("never", "all", "alike", "dice", "told"), F.T, F.H, F.HERE.parents[1] / "output" / "wrong_rule"
TURNED, SAME, ALL4 = (0, 1), (2, 3), (0, 1, 2, 3)
NAMES = ("at home, grown up: X Y", "at home, grown up: V W", "there after 1,000: X Y (turned)", "there after 1,000: V W (the same)", "at home after 1,000: X Y", "at home after 1,000: V W", "there after 3,000: X Y", "there after 3,000: V W", "at home after 3,000: X Y", "at home after 3,000: V W",
         "hunger there, first 1,000", "hunger there, 1,000 to 3,000", "deaths there", "hunger, home again", "deaths, home again", "notices within 1,000, %", "old X Y lessons at rest, %", "old V W lessons at rest, %")


class World(FourFoods):
    """The exam only asks `ate == good`; for a room with V and W the answer is told in these words. Nothing he senses changes."""

    def step(self, a):
        o = super().step(a)
        if self.kinds == SAME and self.ate >= 2:
            self.ate = self.good if self.right(self.ate) else 1 - self.good
        return o


def born(seed, way):
    old, H.TwoHouses = H.TwoHouses, lambda: World(good_new=seed // 4 % 2)
    try:
        b = F.Bob(seed, way=way)
    finally:
        H.TwoHouses = old
    b.l.n = np.zeros(48)
    b.l.world.kinds = ALL4
    return b


def bal(L, h, kinds):
    L.test.kinds = kinds
    e = L.test_in(h, np.ones(48))[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def one(a):
    way, seed = a
    b = born(seed, way)
    L, share = b.l, [np.nan, np.nan]
    L.go((0,), 0, T.GROW)
    ex = [bal(L, 0, TURNED), bal(L, 0, SAME)]
    if way == "told":
        b.tell()
    learn, start = b.ag.learn, []

    def step(o, a, x):  # 300 steps after he noticed: whose lessons rest?
        learn(o, a, x)
        if b.now >= 3_000 and b.until is not None and not start:
            start.append(b.now)
        if start and b.now == start[0] + 300:
            q, r = b.failing() if way != "told" else (np.array([], int), np.array([], bool))
            if way == "dice" and r.any():
                u = np.random.default_rng([seed, 66]).random(20_000)[q]
                r = u <= np.sort(u)[r.sum() - 1]
            f = np.array([b.food[t] for t in q])
            if len(q) and way in ("alike", "dice"):
                share[:] = 100 * r[f < 2].mean(), 100 * r[f >= 2].mean()
    b.ag.learn = step
    r = [L.go((T.TURNED,), 1, 1_000)]
    ex += [bal(L, h, k) for h in (T.TURNED, 0) for k in (TURNED, SAME)]
    r += [L.go((T.TURNED,), 1, 1_000) for _ in range(2)]
    ex += [bal(L, h, k) for h in (T.TURNED, 0) for k in (TURNED, SAME)]
    h, r = L.go((0,), 0, 1_000), np.concatenate(r)
    n = np.array(b.noticed)
    return ex + [100 * r[:1_000, 0].mean(), 100 * r[1_000:, 0].mean(), r[:, 1].sum(), 100 * h[:, 0].mean(), h[:, 1].sum(), 100 * ((n >= 3_000) & (n < 4_000)).any()] + share


def table(E, ways):
    show = H.show
    iv = lambda x: H.interval(x[np.isfinite(x)]) if np.isfinite(x).any() else None
    cell = lambda x: "-" if iv(x) is None else show(iv(x))
    for base in (None, 0, 3):
        w = [i for i in range(len(ways)) if base is None or i not in (base, 0)]
        print(f"\n{f'{E.shape[1]} old Bobs, four foods' if base is None else 'minus ' + ways[base] + ', Bob by Bob':36s}" + "".join(f"{ways[i]:24s}" for i in w))
        for q, name in enumerate(NAMES):
            print(f"{name:36s}" + "".join(f"{cell(E[i, :, q] - (0 if base is None else E[base, :, q])):24s}" for i in w))


if __name__ == "__main__":
    if sys.argv[1] == "show":
        E = np.concatenate([np.load(OUT / f"half_{s}.npy") for s in (4000, 4024)], 1)
    else:
        first, E = int(sys.argv[2]), []
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            for i, e in enumerate(ex.map(one, [(w, s) for w in WAYS for s in range(first, first + 24)])):
                E.append(e)
                if i % 12 == 11:
                    print(i + 1, "of", len(WAYS) * 24, file=sys.stderr, flush=True)
        E = np.array(E, float).reshape(len(WAYS), 24, -1)
        np.save(OUT / f"half_{first}.npy", E)
    table(E, WAYS)
