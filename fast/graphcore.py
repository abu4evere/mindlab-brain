"""graphcore: Python side of SHAPE-1's graph engine (graph.cpp). Shares libbobcore with bobcore.

    tr = Trainer(params, K, steps, fade, bumps, rng, rrng); tr.start(land, code, R); tr.run_child(); tr.get()
Lands come from brain_v2/SHAPE/lands.py (make_land); the colours from w3o.codes_for(seed); R from R3.regrowth().
"""
from __future__ import annotations

import ctypes

import numpy as np

import bobcore
from lifecore import state_in, state_out

lib = bobcore._lib
_P, _I, _D, _LL = ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_longlong
lib.gr_new.argtypes = [_P, _I, _LL, _LL, _I, _P, _P]
lib.gr_new.restype = _P
lib.gr_free.argtypes = [_P]
lib.gr_npar.restype = _I
lib.gr_start_life.argtypes = [_P, _I, _I, _P, _P, _P, _P, _I, _P, _I, _I, _P, _P, _I, _P]
lib.gr_run_child.argtypes = [_P]
lib.gr_set_rng.argtypes = [_P, _P]
lib.gr_test_life.argtypes = [_P, _I, _P]
lib.gr_get.argtypes = [_P, _P, _P, _P, _P]
lib.gr_set_params.argtypes = [_P, _P]
lib.gr_world_obs.argtypes = [_P, _P]
lib.gr_world_step.argtypes = [_P, _I, _P]
lib.gr_world_step.restype = _D
lib.gr_reflex.argtypes = [_P, _I]
lib.gr_reflex.restype = _I
lib.gr_script.argtypes = [_P]
lib.gr_script.restype = _I
lib.gr_oracle.argtypes = [_P]
lib.gr_oracle.restype = _I
lib.gr_world_state.argtypes = [_P, _P]
lib.gr_table.argtypes = [_P, _P, _P]
lib.gr_plan.argtypes = [_P, _P, _P, _P, _P, _P, _P]
lib.gr_vi.argtypes = [_P, _P, _P, _D, _I, _P, _P]
lib.gr_loss_grad.argtypes = [_P, _P, _P, _I, _I, _P, _D, _P]
lib.gr_loss_grad.restype = _D
NPAR = lib.gr_npar()
KEYS = (("W0", 15), ("br", 1), ("Ws", 15), ("Wf", 15), ("Wc", 15), ("Wp", 15), ("bp", 1), ("g", 1), ("lb", 1),
        ("bs", 1), ("bm", 1), ("wv", 1), ("bv", 1))
MODES = {"brain": 0, "oracle": 1, "random": 2, "parent": 3}


def init_params(seed):
    """graph-Bob's starting numbers, as MoveVIN's: W0 ~ N(0, 0.3), Ws Wf Wc 0, Wp ~ N(0, 0.1), bp 2, g 2.2, wv 1."""
    r = np.random.default_rng(seed)
    p = {"W0": r.normal(0, 0.3, 15), "br": np.zeros(1), "Ws": np.zeros(15), "Wf": np.zeros(15), "Wc": np.zeros(15),
         "Wp": r.normal(0, 0.1, 15), "bp": np.full(1, 2.0), "g": np.full(1, 2.2), "lb": np.zeros(1),
         "bs": np.zeros(1), "bm": np.zeros(1), "wv": np.ones(1), "bv": np.zeros(1)}
    return flat(p)


def flat(p):
    return np.ascontiguousarray(np.concatenate([np.asarray(p[k], float).reshape(-1) for k, _ in KEYS]))


def unflat(x):
    out, o = {}, 0
    for k, n in KEYS:
        out[k] = np.array(x[o:o + n], float)
        o += n
    return out


def land_args(land, code, R):
    adj = np.ascontiguousarray(land["adj"], np.int32)
    P, D = adj.shape
    walls = np.ascontiguousarray(land["walls"], np.uint8)
    clus = np.ascontiguousarray(land["clus"], np.int32)
    dist = np.ascontiguousarray(land["dist"], np.int16)
    patches = np.array(land["patches"], np.int32)
    sched = np.array([v for ti in land["sched"] for v in ti] or [0], np.int32)
    reloc = state_in(np.random.default_rng(land["reloc_seed"]))
    code = np.array(code, np.int32)
    keep = (adj, walls, clus, dist, patches, sched, reloc, code)
    return keep, (int(P), int(D), adj.ctypes.data, walls.ctypes.data, clus.ctypes.data, dist.ctypes.data,
                  int(land["shelter"]), patches.ctypes.data, int(land["start"]), len(land["sched"]),
                  sched.ctypes.data, reloc.ctypes.data, int(R), code.ctypes.data)


class Trainer:
    def __init__(self, params, K=30, steps=0, fade=0, bumps=True, rng=None, rrng=None):
        self.params = np.ascontiguousarray(params, float)
        assert self.params.size == NPAR
        self.rng = rng if rng is not None else np.random.default_rng(0)
        self.rrng = rrng if rrng is not None else np.random.default_rng(1)
        st, sr = state_in(self.rng), state_in(self.rrng)
        self.h = lib.gr_new(self.params.ctypes.data, int(K), int(steps), int(fade), int(bumps), st.ctypes.data,
                            sr.ctypes.data)

    def start(self, land, code, R):
        self.land = land
        self.P, self.D = land["adj"].shape
        self._keep, args = land_args(land, code, R)
        lib.gr_start_life(self.h, *args)

    def run_child(self):
        lib.gr_run_child(self.h)

    def get(self):
        """(params, info) and the two streams back into rng and rrng. info: total, updates, t, E, F, pos, dead,
        copy, y, replay updates, this life's events and replays."""
        p, info = np.empty(NPAR), np.empty(12)
        st, sr = np.empty(6, np.uint64), np.empty(6, np.uint64)
        lib.gr_get(self.h, p.ctypes.data, info.ctypes.data, st.ctypes.data, sr.ctypes.data)
        state_out(self.rng, st)
        state_out(self.rrng, sr)
        return p, info

    def set_params(self, p):
        p = np.ascontiguousarray(p, float)
        lib.gr_set_params(self.h, p.ctypes.data)

    def set_rng(self, g):
        self.rng = g
        st = state_in(g)
        lib.gr_set_rng(self.h, st.ctypes.data)

    def test_life(self, mode):
        o = np.empty(6)
        lib.gr_test_life(self.h, MODES[mode], o.ctypes.data)
        return {"survived": float(o[0]), "t": int(o[1]), "meals": int(o[2]), "meanE": float(o[3]),
                "reflex_steps": int(o[4]), "reflex_meals": int(o[5])}

    # checks
    def obs(self):
        f = np.empty((self.P, 5))
        lib.gr_world_obs(self.h, f.ctypes.data)
        return f

    def step(self, a):
        ate = np.zeros(1, np.int32)
        cur = lib.gr_world_step(self.h, int(a), ate.ctypes.data)
        return cur, bool(ate[0])

    def reflex(self, a):
        return lib.gr_reflex(self.h, int(a))

    def script(self):
        return lib.gr_script(self.h)

    def oracle(self):
        return lib.gr_oracle(self.h)

    def state(self):
        s = np.empty(9)
        lib.gr_world_state(self.h, s.ctypes.data)
        return s

    def table(self):
        pos, neg = np.empty((8, 3)), np.empty((8, 3))
        lib.gr_table(self.h, pos.ctypes.data, neg.ctypes.data)
        return pos, neg

    def plan(self, X, lev):
        X = np.ascontiguousarray(X, float)
        lev = np.ascontiguousarray(lev, float)
        r, pas, v = np.empty(self.P), np.empty(self.P), np.empty(self.P)
        q = np.empty((self.P, self.D + 1))
        lib.gr_plan(self.h, X.ctypes.data, lev.ctypes.data, r.ctypes.data, pas.ctypes.data, v.ctypes.data,
                    q.ctypes.data)
        return r, pas, v, q

    def vi(self, r, pas, gam, K):
        r, pas = np.ascontiguousarray(r, float), np.ascontiguousarray(pas, float)
        v, q = np.empty(self.P), np.full((self.P, self.D + 1), np.nan)
        lib.gr_vi(self.h, r.ctypes.data, pas.ctypes.data, float(gam), int(K), v.ctypes.data, q.ctypes.data)
        return v, q

    def loss_grad(self, X, lev, cell, k, dl, dv):
        X, lev, dl = (np.ascontiguousarray(a, float) for a in (X, lev, dl))
        g = np.empty(NPAR)
        loss = lib.gr_loss_grad(self.h, X.ctypes.data, lev.ctypes.data, int(cell), int(k), dl.ctypes.data,
                                float(dv), g.ctypes.data)
        return loss, g

    def __del__(self):
        if getattr(self, "h", None):
            lib.gr_free(self.h)
            self.h = None


def features(adj, f):
    """The 15 features of every place (Python, for checks): f, the mean and the maximum over its links."""
    P = len(adj)
    X = np.zeros((P, 15))
    for c in range(P):
        nb = [n for n in adj[c] if n >= 0]
        X[c, :5] = f[c]
        if nb:
            X[c, 5:10] = f[nb].sum(0) / len(nb)
            X[c, 10:15] = f[nb].max(0)
    return X
