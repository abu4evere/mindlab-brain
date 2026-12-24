"""Checks of the cells (fly test).   python check_cells.py"""
import ctypes as C
import numpy as np
import mixing as M

X, P = M.X, lambda a: a.ctypes.data_as(C.c_void_p)


def ok(name, good, more=""):
    print(f"{'ok  ' if good else 'BAD '} {name}  {more}")


def hand(ag, W, b, k, z, a):
    """What the predictor and the need head expect, summed by hand."""
    g = z @ W + b
    g = np.maximum(g - np.sort(g)[len(g) - k], 0) if k else np.tanh(g)
    pic, e, m, h = np.r_[z, g], ag._bundles[0].adapter.act_emb[a], ag.model.params, ag._bundles[0].head.params
    f, za = (pic @ m["lin_z.W"] + m["lin_z.b"]) * (e @ m["lin_a.W"] + m["lin_a.b"]), np.r_[pic, e]
    return f @ m["lin_o.W"] + m["lin_o.b"] + za @ m["lin_s.W"] + m["lin_s.b"], f @ h["lin_on.W"] + h["lin_on.b"] + za @ h["lin_sn.W"] + h["lin_sn.b"]


def read(L, grad=False):
    n = {"tanh": 200, "fly": 200, "learned": 139}[L.ag.how[0]]
    W, b, g = np.zeros((24, n)), np.zeros(n), np.zeros((24, n))
    L.L.pb_mix_read.restype, L.L.pb_mix_read.argtypes = None, [C.c_void_p] * 4
    L.L.pb_mix_read(L.ag._c, P(W), P(b), P(g) if grad else None)
    return W, b, g


old = np.load(X.HERE.parents[1] / "output" / "same_thing" / "today_4096.npz")["turned"]
L = M.life(4096, "today")
L.go((0,), 0, 3_000)
ok("without cells he is today's Bob, 4,000 steps, every number", np.array_equal(np.concatenate([L.go((1,), 1, 300), L.go((1,), 1, 700)]), old))

for kind in ("tanh", "fly", "learned"):
    L = M.life(4000, kind)
    W0, b0, k = M.cells(kind, M.KINDS[kind][1], 4000)
    L.go((0, 1), 0, 1_500)
    ag, w = L.ag, L.world
    W, b, _ = read(L)
    ok(f"{kind}: cells {'learned' if kind == 'learned' else 'never changed'}", np.array_equal(W, W0) == (kind != "learned"), f"mean change {np.abs(W - W0).mean():.4f}")
    if kind == "fly":
        ok("fly: every cell listens to 7 numbers", (np.count_nonzero(W, axis=0) == 7).all())
        z = np.random.default_rng(0).normal(size=(200, 24)) * 0.2
        g = z @ W
        ok("fly: 19 cells speak and the 20th is the line (it says 0)", all((np.maximum(q - np.sort(q)[180], 0) > 0).sum() == 19 for q in g))
    w.look, w.good = L.houses[0]
    o = w.reset(1)
    a = ag.act(o)
    z = ag.h.copy()
    x = w.step(a)
    zn, dn = hand(ag, W, b, k, z, a)
    s2, d = np.asarray(x.senses, float), np.asarray(x.needs, float) - np.asarray(o.needs, float)
    za, errs = np.zeros(24), np.zeros(3)
    keep = {q: {i: v.copy() for i, v in p.items()} for q, p in ag.parts(0).items()}
    ag._L.pb_learn1(ag._c, ag._cbody[0], a, P(z), P(s2), P(d), P(za), P(errs))
    err = lambda zn, dn: (((zn - za) ** 2).sum() + ((dn - d) ** 2).sum()) / 25
    ok(f"{kind}: his error as by hand", abs(err(zn, dn) - errs[0]) < 1e-12, f"{errs[0]:.6f}")
    if kind == "learned":
        for q, p in ag.parts(0).items():
            for i, v in p.items():
                v[...] = keep[q][i]
        g, worst = read(L, True)[2], 0
        for i, j in np.random.default_rng(1).integers(0, (24, 139), (60, 2)):
            W1, W2 = W.copy(), W.copy()
            W1[i, j] += 1e-5
            W2[i, j] -= 1e-5
            worst = max(worst, abs((err(*hand(ag, W1, b, 0, z, a)) - err(*hand(ag, W2, b, 0, z, a))) / 2e-5 - g[i, j]))
        ok("learned: the slope of 60 weights as by hand", worst < 1e-8, f"largest difference {worst:.1e}, usual slope {np.abs(g).mean():.1e}")
        L = M.life(4000, kind)
        L.go((0, 1), 0, 1_500)
        L.test_in(0)
        A, B = np.zeros((24, 139)), np.zeros(139)
        L.L.pb_mix_read(L.c._c, P(A), P(B), None)
        ok("learned: the copy who takes the exam has the learned cells", np.array_equal(A, read(L)[0]))
for kind in ("fly", "learned"):
    A, B = M.life(4001, kind), M.life(4001, kind)
    r = np.concatenate([A.go((0,), 0, 500), A.go((0,), 0, 500)])
    s = B.go((0,), 0, 500)
    B.test_in(1)
    ok(f"{kind}: taking an exam changes nothing in his life", np.array_equal(r, np.concatenate([s, B.go((0,), 0, 500)])))
