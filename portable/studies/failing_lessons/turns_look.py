"""Look 18 (24 Dec 2026), the creator's question: "Is it possible to give this sleep phase without sleeping". In sleeping mice new and old memories come back at different moments (Chang et al. 2025); Bob relives them mixed, wide awake, at every step.
What if they take turns, with just as much reliving? The fly's cells, old numbers. Not a test, no rule.   python turns_look.py 6 4024, python turns_look.py 6 4000, python turns_look.py show
mixed     the Bob we have (FLY): half of what his predictor relives is from his newest 500 moments, half from all he has; his scorer takes all evenly from all he has
half      the scorer half and half too, like the predictor; everything still mixed (the fair twin of the turns: same diet)
turns 10  the same diet as half, but 10 steps only new ones, then 10 steps only from all he has, and so on
turns 100 the same with 100 steps"""
import ctypes as C
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import fail as F

WAYS, T, OUT = ("mixed", "half", "turns 10", "turns 100"), F.T, F.HERE.parents[1] / "output" / "wrong_rule"
NAMES = ("at home, grown up", "A: at home after 1,000", "A: there after 1,000", "A: at home after 3,000", "A: there after 3,000", "A: hunger there, first 1,000", "A: hunger there, 1,000 to 3,000", "A: deaths there", "A: hunger, home again", "A: deaths, home again",
         "B: there after 1,000", "B: at home after 1,000", "B: hunger there, 1,000", "B: deaths there")


class Turns:
    """Stands before the engine and changes only which moments are relived, never how many. Its dice are its own."""

    def __init__(self, engine, ag, n, seed):
        self.e, self.ag, self.n, self.t, self.dice, self.count = engine, ag, n, 0, np.random.default_rng([seed, 55]), np.zeros((2, 2), int)

    def __getattr__(self, name):
        return getattr(self.e, name)

    def pb_learn3(self, c, k, *_):
        recent, whole = map(int, self.ag._sizes)
        new = np.arange(k) % 2 == 0 if self.n == 0 else np.full(k, self.t // self.n % 2 == 0)
        self.t += 1
        old = (~new).astype(np.uint8)
        u, rec = self.dice.random(k), self.dice.integers(0, recent, k)
        uni = np.where(new, self.dice.integers(0, recent, k), self.dice.integers(0, whole, k)).astype(np.int64)
        self.count += [[new.sum(), k - new.sum()], [(uni < recent).sum(), (uni >= recent).sum()]]
        self.e.pb_learn3(c, k, *(a.ctypes.data for a in (old, u, rec, uni)))


def bob(seed, way):
    L = F.M.life(seed, "fly")
    if way != "mixed":
        L.ag._L = Turns(L.ag._L, L.ag, {"half": 0, "turns 10": 10, "turns 100": 100}[way], seed)
    L.go((0,), 0, T.GROW)
    return L


def bal(L, h):
    e = L.test_in(h)[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def one(a):
    way, seed = a
    L = bob(seed, way)
    ex, r = [bal(L, 0)], [L.go((T.TURNED,), 1, 1_000)]
    ex += [bal(L, 0), bal(L, T.TURNED)]
    r += [L.go((T.TURNED,), 1, 1_000) for _ in range(2)]
    ex += [bal(L, 0), bal(L, T.TURNED)]
    h, r = L.go((0,), 0, 1_000), np.concatenate(r)
    c = bob(seed, way)
    s = c.go((T.SAME,), 1, 1_000)
    return ex + [100 * r[:1_000, 0].mean(), 100 * r[1_000:, 0].mean(), r[:, 1].sum(), 100 * h[:, 0].mean(), h[:, 1].sum(), bal(c, T.SAME), bal(c, 0), 100 * s[:, 0].mean(), s[:, 1].sum()]


def check():
    a, b = bob(4024, "half"), bob(4024, "turns 100")
    for w, L in (("half", a), ("turns 100", b)):
        c = L.ag._L
        print(w, "predictor: new, from all", c.count[0], "scorer: newest 500, older", c.count[1], "steps", c.t)
        m, v, _ = L.ag.memory()
        print("   relived in all: predictor", m.sum(), "scorer", v.sum())
    L = bob(4024, "mixed")
    m, v, _ = L.ag.memory()
    print("mixed: relived in all: predictor", m.sum(), "scorer", v.sum())


if __name__ == "__main__":
    show, iv = F.H.show, F.H.interval
    if sys.argv[1] == "check":
        sys.exit(check())
    if sys.argv[1] == "show":
        E = np.concatenate([np.load(OUT / f"turns_{s}.npy") for s in (4000, 4024)], 1)
    else:
        first = int(sys.argv[2])
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            E = []
            for i, e in enumerate(ex.map(one, [(w, s) for w in WAYS for s in range(first, first + 24)])):
                E.append(e)
                if i % 12 == 11:
                    print(i + 1, "of", len(WAYS) * 24, file=sys.stderr, flush=True)
        E = np.array(E).reshape(len(WAYS), 24, -1)
        np.save(OUT / f"turns_{first}.npy", E)
    for base in (None, 0, 1):
        w = [i for i in range(len(WAYS)) if base is None or i > base]
        print(f"\n{f'{E.shape[1]} old Bobs with the fly cells' if base is None else 'minus ' + WAYS[base] + ', Bob by Bob':36s}" + "".join(f"{WAYS[i]:24s}" for i in w))
        for q, name in enumerate(NAMES):
            print(f"{name:36s}" + "".join(f"{show(iv(E[i, :, q] - (0 if base is None else E[base, :, q]))):24s}" for i in w))
