"""Before the first life of looks 33 and 34.   python check_keep.py      (old and practice Bobs; no score is printed)"""
import ctypes as C
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import keep as N

K, T, M = N.K, N.OUT / "check", (1 << 64) - 1


def die(x):
    x = (x + 0x9E3779B97F4A7C15) & M
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & M
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & M
    return x ^ (x >> 31)


def as_saved(a):
    arm, seed = a
    N.trips(arm, seed, T / "new_engine", 1)
    with np.load(K.R.path(T / "new_engine", arm, seed)) as x, np.load(K.R.path(K.W.OUT if arm == "half" else K.W.OLD, arm, seed)) as y:
        return f"{arm} {seed}: the life already saved", all(np.array_equal(x[q], y[q]) for q in ("lives", "moves", "need"))


def house_as_saved(seed):
    N.house("half", "bob", seed, T / "houses")
    return f"half {seed}: the house life already saved", K.H.same(K.H.path(T / "houses", "half", "bob", seed), K.H.path(K.OUT / "houses", "half", "bob", seed))


def store(ag):
    L, p = K.B.lib(), lambda a: a.ctypes.data_as(C.c_void_p)
    L.pb_store.restype, L.pb_store.argtypes = C.c_int, [C.c_void_p] * 3
    m = L.pb_store(ag._c, None, None)
    pri, seq = np.zeros(m), np.zeros(m, np.int64)
    L.pb_store(ag._c, p(pri), p(seq))
    return pri, seq


def who_stays(a):
    """At every step the moments in his memory must be those of the rule, sorted out here in Python from the whole past."""
    kind, seed = a
    snake, buttons, ag = K.W.SnakeWorld(size=10, n_apples=2, life=600), K.R.ButtonWorld(), K.B.Bob(kind, seed)
    luck, pri, key, looked, bad, n = die(seed), {}, [], 0, 0, 0
    order = lambda q, k: sorted(q, key=k, reverse=True)  # noqa: E731
    ag.attach(snake)
    for j in range(400):
        w = buttons if 30 <= j < 36 else snake
        ag.attach(w)
        o = K.check_obs(w.reset(j), w)
        while not o.done:
            x = ag.act(o); nx = K.check_obs(w.step(x), w); ag.learn(o, x, nx); o = nx
            key.append(die(luck ^ die(n // 16))); n += 1
            if len(pri) < n - 40 or n % 61 == 0:
                p, s = store(ag)
                pri.update(zip(s.tolist(), p.tolist()))
            if n > 5300 and n % 61 == 0:
                # a moment thrown out before this look has a lower rank than all that stayed, so ranks need only what was ever seen
                left, was = range(n - 500), range(n - 501)
                by_die, by_pri = (lambda q: (key[q], q)), (lambda q: (pri.get(q, -1.0), q))
                if kind == "keep":
                    want = set(order(was, by_die)[:4499]) | {n - 501}
                elif kind == "half":
                    want = set(order(was, by_pri)[:4499]) | {n - 501}
                else:
                    S0, S = set(order(was, by_pri)[:2250]), set(order(left, by_pri)[:2250])
                    lost0, lost = set(was) - S0, set(left) - S
                    want = S | set(order(lost0, by_die)[:2249]) | (lost - lost0)
                bad += set(s.tolist()) != want | set(range(n - 500, n)); looked += 1
        if n > 12_000:
            break
    unseen = sum(q not in pri for q in range(n - 500))
    return f"{kind} {seed}: the right moments stay, looked {looked} times in {n} steps, wrong {bad} times (older moments never seen: {unseen})", bad == 0 and looked > 80 and unseen == 0


def like_half(a):
    """The same Bob as HALF as long as his old memory lies in the same order: 500 steps for KEEP (from then on the order is by dice, so the same dice pick other moments), 2,750 for BOTH."""
    kind, seed = a
    N.trips(kind, seed, T / "new", 1)
    with np.load(K.R.path(T / "new", kind, seed)) as x, np.load(K.R.path(K.W.OUT, "half", seed)) as y:
        m = {"keep": 500, "both": 2750}[kind]
        return f"{kind} {seed}: as HALF for the first {m} steps, another after it", np.array_equal(x["moves"][:m], y["moves"][:m]) and not np.array_equal(x["moves"], y["moves"])


def holds(a):
    """No check: what is in his memory when he comes home from the first trip (practice Bobs)."""
    kind, seed = a
    snake, buttons, ag = K.W.SnakeWorld(size=10, n_apples=2, life=600), K.R.ButtonWorld(), K.B.Bob(kind, seed)
    life = []

    def live(w, phase, k, tag):
        o, n = K.check_obs(w.reset(K.R.board(seed, phase, k)), w), 0
        while not o.done:
            x = ag.act(o); nx = K.check_obs(w.step(x), w); ag.learn(o, x, nx); o = nx; life.append(tag); n += 1
        return n
    ag.attach(snake)
    for k in range(K.R.SCHOOL):
        live(snake, 0, k, k)
    ag.attach(buttons)
    n = k = 0
    while n < K.R.LONG:
        n, k = n + live(buttons, 2, k, -1), k + 1
    p, q = store(ag)
    life = np.array(life)
    home, has = life[q] >= 0, set(q.tolist())
    old = q[home]
    return kind, len(life), (life >= 0).sum(), 100 * home.mean(), len(set(life[old].tolist())), 100 * np.mean([x - 1 in has for x in old.tolist()]), 100 * p[home].sum() / p.sum()


if __name__ == "__main__":
    t, ok = time.time(), []
    with ProcessPoolExecutor(2) as ex:                                        # look 31 is running beside it
        jobs = [ex.submit(who_stays, (k, 1905)) for k in ("half", "keep", "both")] + [ex.submit(house_as_saved, 4000)] + [ex.submit(as_saved, j) for j in (("today", 3003), ("half", 3005))]
        for f in jobs + [ex.submit(like_half, j) for j in (("keep", 3006), ("both", 3007))]:
            name, good = f.result()
            ok.append(bool(good))
            print("ok   " if good else "WRONG", name, flush=True)
        print("ALL OK" if all(ok) else "SOMETHING IS WRONG", f"{time.time() - t:.0f} s", flush=True)
        rows = list(ex.map(holds, [(k, s) for s in (1907, 1908, 1909) for k in ("half", "keep", "both")]))
    print("When he comes home from the first trip, mean of 3 practice Bobs: of all his steps so far | of his 5,000 memories: from Snake | from how many of the 40 school lives | Snake memories with the moment before them still there | Snake's share of all surprise")
    for k in ("half", "keep", "both"):
        r = np.array([x[1:] for x in rows if x[0] == k], float).mean(0)
        print(f"  {k:5s} {100 * r[1] / r[0]:.0f}% Snake steps of {r[0]:.0f} | {r[2]:.0f}% | {r[3]:.0f} | {r[4]:.0f}% | {r[5]:.0f}%")
