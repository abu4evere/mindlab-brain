"""Look 16 (24 Dec 2026): he notices by himself; what should rest? The fly's cells, old numbers 4024-4047, no help from us. Not a test, no rule.   python lives_look.py 6 > lives_out.txt
Look 17: 48 old Bobs, more ways (fail.py).   python lives_look.py 6 told,lately 4024 and python lives_look.py 6 never,all,alike,told,lately 4000, then python lives_look.py show
never   nothing rests (FLY)
all     every old day, 1,000 steps (NOTICE of draft 1)
drop    every old day, for ever (as if thrown away)
alike   only the old big moments that fail: the most alike of his new big moments went the other way (fail.py), 1,000 steps
Road A: 3,000 steps at home, 3,000 behind other walls with the other rule, 1,000 at home again. Road B: 3,000 at home, 1,000 behind other walls with his rule."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import fail as F

WAYS, T = ("never", "all", "drop", "alike"), F.T
OUT = F.HERE.parents[1] / "output" / "wrong_rule"
NAMES = ("A: at home after 1,000", "A: there after 1,000", "A: at home after 3,000", "A: there after 3,000", "A: hunger there, first 1,000", "A: hunger there, 1,000 to 3,000", "A: deaths there", "A: hunger, home again", "A: deaths, home again",
         "B: there after 1,000", "B: at home after 1,000", "B: hunger there, 1,000", "B: deaths there", "A: notices within 300, %", "B: notices within 1,000, %", "at home, notices after 1,500, %")


def bal(L, h):
    e = L.test_in(h)[:, 0]
    return 100 * ((e == 1).mean() - (e == 0).mean())


def one(a):
    way, seed = a
    b = F.Bob(seed, way=way)
    L = b.l
    L.go((0,), 0, T.GROW)
    if way == "told":
        b.tell()
    r = [L.go((T.TURNED,), 1, 1_000)]
    ex = [bal(L, 0), bal(L, T.TURNED)]
    r.append(L.go((T.TURNED,), 1, 1_000))
    r.append(L.go((T.TURNED,), 1, 1_000))
    ex += [bal(L, 0), bal(L, T.TURNED)]
    h, r = L.go((0,), 0, 1_000), np.concatenate(r)
    deaths = [r[i:j, 1].sum() for i, j in ((0, 300), (300, 1_000), (1_000, 3_000))]
    out = ex + [100 * r[:1_000, 0].mean(), 100 * r[1_000:, 0].mean(), r[:, 1].sum(), 100 * h[:, 0].mean(), h[:, 1].sum()]
    n = np.array(b.noticed)
    c = F.Bob(seed, way=way)
    c.l.go((0,), 0, T.GROW)
    if way == "told":
        c.tell()
    r = c.l.go((T.SAME,), 1, 1_000)
    m = np.array(c.noticed)
    return out + [bal(c.l, T.SAME), bal(c.l, 0), 100 * r[:, 0].mean(), r[:, 1].sum(), 100 * ((n >= 3_000) & (n < 3_300)).any(), 100 * (m >= 3_000).any(), 100 * ((n >= 1_500) & (n < 3_000)).any()] + deaths


if __name__ == "__main__":
    show, iv = F.H.show, F.H.interval
    if sys.argv[1] == "show":
        ways = ("never", "all", "alike", "lately", "told")
        a, b, c = (np.load(OUT / f) for f in ("lives_never_all_drop_alike.npy", "lives_told_lately_4024.npy", "lives_never_all_alike_told_lately_4000.npy"))
        m = len(NAMES)
        E, n = np.concatenate([np.stack([a[0, :, :m], a[1, :, :m], a[3, :, :m], b[1, :, :m], b[0, :, :m]]), c[[0, 1, 2, 4, 3]][:, :, :len(NAMES)]], 1), 48
        D = c[[0, 1, 2, 4, 3]][:, :, len(NAMES):]
        for q, name in enumerate(("deaths there, steps 0 to 300", "300 to 1,000", "1,000 to 3,000")):
            print(f"{name + ' (Bobs 4000-4023)':46s}" + "".join(f"{w} {show(iv(D[i, :, q]))}   " for i, w in enumerate(ways)))
    else:
        ways, first = sys.argv[2].split(",") if len(sys.argv) > 2 else WAYS, int(sys.argv[3]) if len(sys.argv) > 3 else 4024
        SEEDS, n = range(first, first + 24), 24
        with ProcessPoolExecutor(int(sys.argv[1])) as ex:
            E = []
            for i, e in enumerate(ex.map(one, [(w, s) for w in ways for s in SEEDS])):
                E.append(e)
                if i % 12 == 11:
                    print(i + 1, "of", len(ways) * 24, file=sys.stderr, flush=True)
        E = np.array(E).reshape(len(ways), 24, -1)
        np.save(OUT / f"lives_{'_'.join(ways)}_{first}.npy", E)
    for minus in (False, True):
        print(f"\n{'minus ' + ways[0] + ', Bob by Bob' if minus else f'{n} old Bobs with the fly cells':36s}" + "".join(f"{w:24s}" for w in ways[minus:]))
        for q, name in enumerate(NAMES):
            print(f"{name:36s}" + "".join(f"{show(iv(E[i, :, q] - minus * E[0, :, q])):24s}" for i in range(int(minus), len(ways))))
