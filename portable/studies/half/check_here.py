"""Before the first life of look 32.   python check_here.py      (old and practice Bobs; no score is printed)"""
import ctypes as C
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import here as N

K, T = N.K, N.K.OUT / "check"


def as_saved(a):
    """The old ways in the new engine: the life up to the first homecoming, against the saved one."""
    arm, seed = a
    N.trips(arm, seed, T / "new_engine", 1)
    with np.load(K.R.path(T / "new_engine", arm, seed)) as x, np.load(K.R.path(K.W.OUT if arm == "half" else K.W.OLD, arm, seed)) as y:
        return f"{arm} {seed}: the life already saved", all(np.array_equal(x[q], y[q]) for q in ("lives", "moves", "need"))


def like_half(seed):
    """HERE and HALF are one Bob until he gets his second body, and not after it."""
    N.trips("here", seed, T / "here", 1)
    with np.load(K.R.path(T / "here", "here", seed)) as x, np.load(K.R.path(K.W.OUT, "half", seed)) as y:
        L, M = x["lives"], y["lives"]
        n = (L[:, 0] < 2).sum()
        m = L[:n, 2].sum()
        return f"here {seed}: as HALF until the trip, another after it", np.array_equal(L[:n], M[:n]) and np.array_equal(x["moves"][:m], y["moves"][:m]) and not np.array_equal(x["moves"], y["moves"])


def picks(_=0):
    """Every relived moment, counted again in numpy: 10 lives of Snake, 4 of Button World, 4 of Snake."""
    L = K.B.lib()
    L.pb_store.restype = L.pb_picked.restype = C.c_int
    L.pb_store.argtypes, L.pb_picked.argtypes = [C.c_void_p] * 3, [C.c_void_p] * 2
    ptr = lambda a: a.ctypes.data_as(C.c_void_p)  # noqa: E731
    snake, buttons, ag, real = K.W.SnakeWorld(size=10, n_apples=2, life=600), K.R.ButtonWorld(), K.B.Bob("here", 1904), L.pb_learn3
    body_of, turn, n, bad = [], [0], dict(fresh=0, evenly=0, away=0, surprise=0), [0]

    def spy(c, k, old, u, rec, uni):
        body_of.append(now[0])
        m = L.pb_store(c, None, None)
        pri, seq = np.zeros(m), np.zeros(m, np.int64)
        L.pb_store(c, ptr(pri), ptr(seq))
        g = lambda p, t, z: np.ctypeslib.as_array(C.cast(p, C.POINTER(t)), (z,)).copy()  # noqa: E731
        o = g(old, C.c_uint8, k).astype(bool)
        uu, rr = g(u, C.c_double, max(1, o.sum())), g(rec, C.c_int64, max(1, k - o.sum()))
        his = np.array(body_of)[seq] == now[0]
        cum, want, io, ir = np.cumsum(pri * his), [], 0, 0
        for i in range(k):
            if not o[i]:
                want.append(seq[rr[ir]]); ir += 1; n["fresh"] += 1
                continue
            v, even = uu[io], turn[0] % 2 == 0
            io += 1; turn[0] += 1
            j = min(m - 1, int(v * m))
            if even:
                n["evenly"] += 1
            elif not his[j]:
                n["away"] += 1
            else:
                if not his.all():
                    v = v * m - j
                j = min(m - 1, int(np.searchsorted(cum, v * cum[-1], side="right"))); n["surprise"] += 1
                bad[0] += not his[j]
            want.append(seq[j])
        real(c, k, old, u, rec, uni)
        got = np.zeros(k, np.int64)
        L.pb_picked(c, ptr(got))
        bad[0] += not np.array_equal(got, want)
    ag._L = type("L", (), {"__getattr__": lambda s, a: spy if a == "pb_learn3" else getattr(L, a)})()
    now = [0]
    for w, b, lives in ((snake, 0, 10), (buttons, 1, 4), (snake, 0, 4)):
        now[0] = b
        ag.attach(w)
        for j in range(lives):
            o = K.check_obs(w.reset(j), w)
            while not o.done:
                a = ag.act(o); x = K.check_obs(w.step(a), w); ag.learn(o, a, x); o = x
    return f"every relived moment is the one it should be {n}", bad[0] == 0 and min(n.values()) > 200


if __name__ == "__main__":
    t, ok = time.time(), []
    with ProcessPoolExecutor(2) as ex:                                        # look 30 is running beside it
        for f in [ex.submit(picks)] + [ex.submit(as_saved, j) for j in (("today", 3003), ("new", 3004), ("half", 3005))] + [ex.submit(like_half, s) for s in (3006, 3007)]:
            name, good = f.result()
            ok.append(good)
            print("ok   " if good else "WRONG", name, flush=True)
    print("ALL OK" if all(ok) else "SOMETHING IS WRONG", f"{time.time() - t:.0f} s")
