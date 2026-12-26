"""Checks before the first life of the looks. Practice Bobs (1900 on) and saved Bobs of the big test only; no score is printed.   python check_ways.py"""
import ctypes as C
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

if len(sys.argv) > 1:                                                         # one life in a process of its own: which engine, arm, seed, folder
    which, arm, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    if which == "old":
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "forgetting_cure"))
        import run_cure as R
    else:
        import ways
        R = ways.R
    R.run(arm, seed, Path(out))
    sys.exit()

import numpy as np
import ways as W

T = W.HERE.parents[1] / "output" / "split_size_check"
ok = []


def say(name, good, more=""):
    ok.append(bool(good))
    print("ok   " if good else "WRONG", name, more, flush=True)


def lives(jobs):
    with ThreadPoolExecutor(6) as ex:
        t = list(ex.map(lambda j: subprocess.run([sys.executable, __file__, *map(str, j)], check=True), jobs))
    return len(t)


same = lambda a, b: W.R.same(a, b)
# 1. With the old ways of reliving the new engine lives the old lives, bit for bit
base = [(k, s) for s in (1900, 1901) for k in ("today", "new", "big", "small", "own")]
lives([(e, k, s, T / e) for k, s in base for e in ("old", "copy")])
say("the copied engine = the engine of the big test, 5 kinds of Bob x 2, every move and the last weights", all(same(W.R.path(T / "old", k, s), W.R.path(T / "copy", k, s)) for k, s in base))
# 2. Does this PC live the lives of the rented machine? (only told: rounding may send a Bob another way)
az = [(k, s) for s in range(3000, 3006) for k in ("new", "small")]
lives([("copy", k, s, T / "pc") for k, s in az])


def moves(p):
    with np.load(p) as f:
        return f["moves"]


eq = [np.array_equal(moves(W.R.path(T / "pc", k, s)), moves(W.R.path(W.OLD, k, s))) for k, s in az]
print("told  this PC against the rented machine, same moves in", sum(eq), "of", len(eq), "lives", flush=True)
# 3. The new way: every old moment is picked as said, counted again in numpy
L = W.B.lib()
L.pb_store.restype = L.pb_picked.restype = C.c_int
L.pb_store.argtypes, L.pb_picked.argtypes = [C.c_void_p, C.c_void_p, C.c_void_p], [C.c_void_p, C.c_void_p]
ptr = lambda a: a.ctypes.data_as(C.c_void_p)


def picks(kind, lives_=6):
    w, ag, bad, n, real = W.SnakeWorld(size=10, n_apples=2, life=600), W.B.Bob(kind, 1902), 0, [0, 0, 0], L.pb_learn3
    turn = [0]

    def spy(c, k, old, u, rec, uni):
        m = L.pb_store(c, None, None)
        pri, seq = np.zeros(m), np.zeros(m, np.int64)
        L.pb_store(c, ptr(pri), ptr(seq))
        g = lambda p, t, z: np.ctypeslib.as_array(C.cast(p, C.POINTER(t)), (z,)).copy()
        o = g(old, C.c_uint8, k).astype(bool)
        uu, rr = g(u, C.c_double, max(1, o.sum())), g(rec, C.c_int64, max(1, k - o.sum()))
        cum, want, io, ir = np.cumsum(pri), [], 0, 0
        for i in range(k):
            if not o[i]:
                want.append(seq[rr[ir]]); ir += 1; n[0] += 1
                continue
            even = kind == "new" or kind == "half" and turn[0] % 2 == 0
            turn[0] += 1
            j = int(uu[io] * m) if even else int(np.searchsorted(cum, uu[io] * cum[-1], side="right"))
            want.append(seq[min(m - 1, j)]); io += 1; n[1 if even else 2] += 1
        real(c, k, old, u, rec, uni)
        got = np.zeros(k, np.int64)
        L.pb_picked(c, ptr(got))
        nonlocal bad
        bad += not np.array_equal(got, want)
    ag._L = type("L", (), {"__getattr__": lambda s, a: spy if a == "pb_learn3" else getattr(L, a)})()
    ag.attach(w)
    for j in range(lives_):
        o = W.check_obs(w.reset(j), w)
        while not o.done:
            a = ag.act(o); x = W.check_obs(w.step(a), w); ag.learn(o, a, x); o = x
    return bad, n


for kind in ("surprise", "half", "new"):
    bad, n = picks(kind)
    say(f"{kind}: every relived moment is the one it should be", bad == 0 and sum(n) > 1000, f"(from the last 500 steps, evenly, by surprise: {n})")
# 4. Sizes
for k, v in {"small": 32, "big": 73, **{k: v[3] for k, v in W.KINDS.items()}}.items():
    ag = W.B.Bob(k, 1)
    ag.attach(W.SnakeWorld(size=10, n_apples=2, life=600)), ag.attach(W.R.ButtonWorld())
    one = sum(a.size for q in ("predictor", "scorer") for a in ag.parts(0)[q].values())
    apart = all(ag.parts(0)[q][x] is not ag.parts(1)[q][x] for q in ("predictor", "scorer") for x in ag.parts(0)[q])
    say(f"{k}: {v} inner cells", one == W.knowhow(v) and apart == bool(W.B.KINDS[k][2]), f"know-how for two bodies {one * (2 if apart else 1)} numbers = {one * (2 if apart else 1) / 3393:.1f} x small, {'apart' if apart else 'shared'}")
# 5. How long does a life take?
for k in W.KINDS:
    t = time.time()
    W.R.run(k, 1903, T / "time")
    print(f"told  {k}: one life alone {time.time() - t:.0f} s", flush=True)
print("ALL OK" if all(ok) else "SOMETHING IS WRONG")
