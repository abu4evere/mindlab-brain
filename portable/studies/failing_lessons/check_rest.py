"""Checks of the resting moments.   python check_rest.py"""
import ctypes as C
import numpy as np
import fail as F


def ok(name, good, more=""):
    print(f"{'ok  ' if good else 'BAD '} {name}  {more}")


def live(b, steps=1_000):
    return np.concatenate([b.go((0,), 0, F.T.GROW), b.go((F.T.TURNED,), 1, steps)])


S = 4024
plain = F.M.life(S, "fly")
r0 = live(plain)
b = F.Bob(S)
ok("a Bob who only looks at his surprise lives the same life, 4,000 steps, every number", np.array_equal(r0, live(b.l)))
old = np.load(F.HERE.parents[1] / "output" / "wrong_rule" / "rest_look.npy")
for name, j, rest in (("never", 0, False), ("1,000 steps", 2, True)):  # look 12 cut his life at its exams, so it is cut there here too
    c = F.Bob(S)
    c.l.go((0,), 0, F.T.GROW)
    if rest:
        c.l.only_new_days()
    h = 100 * np.concatenate([c.l.go((F.T.TURNED,), 1, n) for n in (300, 200, 500)])[:, 0].mean()
    ok(f"the same life as in look 12, old days rest {name} (hunger in the first 1,000 steps there)", abs(old[1, j, 0, -3] - h) < 1e-9, f"{h:.4f}")
u = [t for t in b.noticed if t >= 3_000]
print("     he notices at", u[:3])

# what pb_big gives, against what happened; his picture of the newest moment by hand from the engine's own step
q, d, a, z, v = b.big()
m, _, kept = b.ag.memory()
want = [t for t, x in enumerate(b.did) if abs(x) > b.line() and kept[t]]
ok("the big moments are the ones that happened", list(q) == want and np.allclose(d, [b.did[t] for t in q]), f"{len(q)}")
ok("each holds one food or a stop at the top", all(b.food[t] >= 0 for t in q))

# resting: chosen moments are not relived, the others are, about evenly
b = F.Bob(S)
b.l.go((0,), 0, 2_000)
m0, v0, _ = b.ag.memory()
f = np.zeros(2_000, np.uint8)
f[np.random.default_rng(0).permutation(1_990)[:400]] = 1
b.l.L.pb_rest(b.ag._c, F.P(f), len(f))
b.l.go((0,), 0, 1_000)
m1, v1, kept = b.ag.memory()
dm, dv, r = m1[:2_000] - m0, v1[:2_000] - v0, f > 0
ok("resting moments are never relived", dm[r].sum() == 0 and dv[r].sum() == 0, f"{int(r.sum())} rest")
ok("the others are", dv[~r].mean() > 0, f"scorer, per moment: oldest 800 {dv[:800][~r[:800]].mean():.2f}, next 800 {dv[800:1_600][~r[800:1_600]].mean():.2f}")
ok("they stay in his memory", kept[:2_000][r].all())
b.l.L.pb_rest(b.ag._c, F.P(np.zeros(1, np.uint8)), 1)
b.l.go((0,), 0, 500)
m2, v2, _ = b.ag.memory()
ok("woken up, they are relived again", (v2[:2_000] - v1[:2_000])[r].sum() > 0, f"{(v2[:2_000] - v1[:2_000])[r].mean():.2f} per moment, the others {(v2[:2_000] - v1[:2_000])[~r].mean():.2f}")

# `all` is look 12's rest, only the day is his own
b = F.Bob(S, way="all")
live(b.l)
q0 = b.first
m, v, _ = b.ag.memory()
ok("all: he begins to rest when he notices, 1,000 steps", b.noticed[0] == u[0] and b.until in (None, u[0] + F.REST), f"first of the 5: {q0}, noticed {b.noticed[0]}")
for way in ("alike", "five"):
    b = F.Bob(S, way=way)
    r = live(b.l)
    ok(f"{way}: the same life until he notices", np.array_equal(r[:u[0]], r0[:u[0]]) and not np.array_equal(r, r0), f"(step, old big moments, of them resting) {b.log[:3]}")
