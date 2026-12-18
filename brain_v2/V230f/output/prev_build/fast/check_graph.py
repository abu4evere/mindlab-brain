"""SHAPE-1 checks before data (brain_v2/SHAPE/questions.md, "Build"). python check_graph.py -> check_graph_<host>.log
1 on a 15 x 15 lattice, graph value iteration equals today's grid planner (bobcore) for the same reward and
  passability maps: values and every existing move's q;
2 graph-Bob's backprop against central finite differences, in every world, planning and NO-PLAN;
3 the C++ graph world against the independent Python reference (brain_v2/SHAPE/ref_world.py), step by step: the
  5 channels, the body, the table, the reflex's, the parent script's and the oracle's choices, food moves;
4 determinism: a 3,000-step childhood twice;
5 ORACLE and RANDOM test lives run in every world.
"""
from __future__ import annotations

import ctypes
import socket
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "SHAPE"))
sys.path.insert(0, str(MIND / "brain_v2" / "V28"))
import lands  # noqa: E402
import graphcore as gc  # noqa: E402
import bobcore  # noqa: E402
import v28  # noqa: E402
from v28 import w3k  # noqa: E402
from w3r import w3o, code_of  # noqa: E402

R = w3k.R3.regrowth()
LOG = []
_P, _I, _D = ctypes.c_void_p, ctypes.c_int, ctypes.c_double
bobcore._lib.bob_plan_c.argtypes = [_I, _I, _I, _P, _P, _P, _D, _P, _D, _D, _P, _P, _P, _P, _P, _P, _P]
bobcore._lib.bob_plan_c.restype = None


def report(name, ok, detail=""):
    LOG.append(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    print(LOG[-1], flush=True)


def codes(seed):
    return [code_of(r) for r in w3o.codes_for(seed)]


def trainer_on(land, params=None, K=30):
    tr = gc.Trainer(params if params is not None else gc.init_params(1), K=K)
    tr.start(land, codes(land["seed"]), R)
    return tr


def check_vi():
    N = 15
    adj = lands.lattice((N, N))                    # slots: y-1, y+1, x-1, x+1
    slot_move = {0: 0, 1: 1, 2: 3, 3: 2}           # grid MOVES order: N(y-1), S(y+1), E(x+1), W(x-1)
    land = {"adj": adj, "walls": np.zeros(N * N, bool), "clus": np.full((N * N, 4), -1, np.int32),
            "dist": np.zeros((N * N, N * N), np.int16), "shelter": 0, "patches": [0, 0, 0], "start": 0, "sched": [],
            "reloc_seed": 1, "seed": 1}
    for c in (0, 1, 2):
        land["clus"][c] = [c, c, c, c]
    worst_v = worst_q = 0.0
    for rep in range(5):
        rg = np.random.default_rng(rep)
        maps = rg.random((1, 5, N, N))
        lev = rg.random((1, 3))
        Wst = rg.normal(0, 0.5, (4, 45))
        Wp = rg.normal(0, 0.5, 45)
        T, K = 1, 30
        r, pas, v = np.empty((1, N, N)), np.empty((1, N, N)), np.empty((1, N, N))
        pn, q = np.empty((4, 1, N, N)), np.empty((5, 1, N, N))
        vtr, amtr = np.empty((K, 1, N, N)), np.empty((K, 1, N, N), np.uint8)
        gam = 0.9
        bobcore._lib.bob_plan_c(5, T, 4, maps.ctypes.data, lev.ctypes.data, Wst.ctypes.data, 0.1, Wp.ctypes.data, 0.3,
                                gam, r.ctypes.data, pas.ctypes.data, pn.ctypes.data, vtr.ctypes.data,
                                amtr.ctypes.data, q.ctypes.data, v.ctypes.data)
        tr = trainer_on(land)
        gv, gq = tr.vi(r.reshape(-1), pas.reshape(-1), gam, K)
        worst_v = max(worst_v, float(np.abs(gv - v.reshape(-1)).max()))
        for c in range(N * N):
            y, x = divmod(c, N)
            for s in range(4):
                if adj[c, s] >= 0:
                    worst_q = max(worst_q, abs(gq[c, s] - q[slot_move[s], 0, y, x]))
            worst_q = max(worst_q, abs(gq[c, 4] - q[4, 0, y, x]))
    report("1 graph value iteration = grid planner on a 15 x 15 lattice", worst_v == 0.0 and worst_q == 0.0,
           f"5 random maps; largest difference: values {worst_v:.1e}, q {worst_q:.1e}")


def check_grad():
    worst, n = 0.0, 0
    for kind in lands.KINDS:
        for K in (30, 0):
            land = lands.make_land(kind, 921001)
            rg = np.random.default_rng(7)
            params = gc.init_params(3) + rg.normal(0, 0.2, gc.NPAR)
            tr = trainer_on(land, params, K)
            P, D = land["adj"].shape
            f = rg.random((P, 5))
            X = gc.features(land["adj"], f)
            lev = rg.random(3)
            cell = int(np.flatnonzero(~land["walls"])[3])
            dl = rg.normal(0, 1, D + 1)
            dl[:D][land["adj"][cell] < 0] = 0.0
            dv = 0.7
            _, g = tr.loss_grad(X, lev, cell, 3, dl, dv)
            eps = 1e-6
            fd = np.empty(gc.NPAR)
            for i in range(gc.NPAR):
                pp, pm = params.copy(), params.copy()
                pp[i] += eps
                pm[i] -= eps
                tr.set_params(pp)
                lp, _ = tr.loss_grad(X, lev, cell, 3, dl, dv)
                tr.set_params(pm)
                lm, _ = tr.loss_grad(X, lev, cell, 3, dl, dv)
                fd[i] = (lp - lm) / (2 * eps)
            tr.set_params(params)
            rel = np.abs(g - fd) / np.maximum(1e-6, np.abs(g) + np.abs(fd))
            worst = max(worst, float(rel.max()))
            n += 1
    report("2 backprop = finite differences (every world, planning and NO-PLAN)", worst < 1e-4,
           f"{n} cases x {gc.NPAR} numbers; largest relative difference {worst:.1e}")


def check_determinism():
    out = []
    for _ in range(2):
        tr = gc.Trainer(gc.init_params(2), K=30, steps=3000, fade=2000, bumps=True, rng=np.random.default_rng(5),
                        rrng=np.random.default_rng(6))
        total, life = 0, 0
        while total < 3000:
            life += 1
            land = lands.make_land("3D", lands.train_land(2, life))
            tr.start(land, codes(land["seed"]), R)
            tr.run_child()
            p, info = tr.get()
            total = int(info[0])
        out.append(p)
    report("4 determinism: a 3,000-step 3D childhood twice", np.array_equal(out[0], out[1]))


def check_scripts():
    rows = []
    for kind in lands.KINDS:
        surv = {}
        for mode in ("oracle", "random"):
            s = []
            for ls in list(lands.PILOT_LANDS)[:5]:
                land = lands.make_land(kind, ls)
                tr = trainer_on(land)
                tr.set_rng(np.random.default_rng(ls))
                s.append(tr.test_life(mode)["survived"])
            surv[mode] = float(np.mean(s))
        rows.append(f"{kind} oracle {surv['oracle']:.2f} random {surv['random']:.2f}")
    report("5 ORACLE and RANDOM test lives run in every world (5 pilot lands each)", True, "; ".join(rows))


if __name__ == "__main__":
    which = sys.argv[1:] or ["vi", "grad", "ref", "det", "scripts"]
    if "vi" in which:
        check_vi()
    if "grad" in which:
        check_grad()
    if "ref" in which:
        import ref_world
        ok, detail = ref_world.compare_all(R, codes)
        report("3 the C++ graph world = the Python reference, step by step", ok, detail)
    if "det" in which:
        check_determinism()
    if "scripts" in which:
        check_scripts()
    ok = all(x.startswith("PASS") for x in LOG)
    LOG.append(f"All: {'PASS' if ok else 'FAIL'} ({sum(x.startswith('PASS') for x in LOG)}/{len(LOG)}) on "
               f"{socket.gethostname()}")
    print(LOG[-1])
    (HERE / f"check_graph_{socket.gethostname()}.log").write_text("\n".join(LOG) + "\n")
