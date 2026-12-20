"""lifecore: Python side of the C++ life (step 2 of the C++ move). Shares libbobcore with bobcore.

numpy's PCG64 state <-> the 6 numbers the C++ side keeps (state hi/lo, inc hi/lo, has_uint32, uinteger).
"""
from __future__ import annotations

import ctypes

import numpy as np

import bobcore

lib = bobcore._lib
_P, _I = ctypes.c_void_p, ctypes.c_int
lib.rng_draw.argtypes = [_P, _I, _I, _P, _I, _P]
lib.rng_draw.restype = None
M64 = (1 << 64) - 1


def state_in(g):
    s = g.bit_generator.state
    st, inc = s["state"]["state"], s["state"]["inc"]
    return np.array([st >> 64, st & M64, inc >> 64, inc & M64, s["has_uint32"], s["uinteger"]], np.uint64)


def state_out(g, a):
    s = g.bit_generator.state
    s["state"]["state"] = (int(a[0]) << 64) | int(a[1])
    s["state"]["inc"] = (int(a[2]) << 64) | int(a[3])
    s["has_uint32"], s["uinteger"] = int(a[4]), int(a[5])
    g.bit_generator.state = s


def draw(g, kind, n=0, p=None, count=1):
    """kind 0 random(), 1 choice(n, p), 2 integers(0, n): count draws in C++, advancing g as numpy would."""
    st = state_in(g)
    p = np.ascontiguousarray(p if p is not None else np.zeros(1), float)
    out = np.empty(count)
    lib.rng_draw(st.ctypes.data, kind, n, p.ctypes.data, count, out.ctypes.data)
    state_out(g, st)
    return out


# ---------------------------------------------------------------- the C++ trainer
_D = ctypes.c_double
_LL = ctypes.c_longlong
lib.tr_new.argtypes = [_I, _P, _D, _I, _I, _I, _P, _P, _D, _P, _LL, _I, _P]
lib.tr_new.restype = _P
lib.tr_free.argtypes = [_P]
lib.tr_set_eye.argtypes = [_P, ctypes.c_int, ctypes.c_int, _D]  # V2-33: mode, receptors, fog
lib.tr_set_clean.argtypes = [_P, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_longlong, ctypes.c_int]  # V2-34
lib.tr_start_life.argtypes = [_P, _P, _I, _P, _I, _I, _P, _P, _I, _P, _I, _I, _I, _P, _I, _P]
lib.tr_set_rng.argtypes = [_P, _P]
lib.tr_set_mem.argtypes = [_P, _P, _D, _I]
lib.tr_test_life.argtypes = [_P, _I, _P, _P, _P, _P, _P]
PHASES = ("calm", "other", "early", "late", "winter")
lib.tr_run.argtypes = [_P]
lib.tr_run.restype = _I
lib.tr_get.argtypes = [_P, _P, _P, _P, _P, _P]
lib.tr_onset_count.argtypes = [_P]
lib.tr_onset_count.restype = _I
lib.tr_world_obs.argtypes = [_P, _P]
lib.tr_world_step.argtypes = [_P, _I, _P]
lib.tr_world_step.restype = _D
lib.tr_reflex.argtypes = [_P, _I]
lib.tr_reflex.restype = _I
lib.tr_set_nf.argtypes = [_P, _D]                      # V2-34's checks
lib.tr_world_mem.argtypes = [_P, _P]
lib.tr_check_cmem.argtypes = [_P, _P]
lib.tr_set_v235.argtypes = [_P, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, _D]  # V2-35
lib.tr_light.argtypes = [_P, _P]
lib.tr_script_act.argtypes = [_P, ctypes.c_int, _P]
lib.tr_script_act.restype = ctypes.c_int
lib.tr_script_diag.argtypes = [_P, ctypes.c_int, _P, ctypes.c_int]
lib.tr_script_diag.restype = ctypes.c_int
lib.tr_trace_life.argtypes = [_P, _P, _P, _P, ctypes.c_int]
lib.tr_trace_life.restype = ctypes.c_int
lib.tr_world_state.argtypes = [_P, _P]
P_KEYS = ("W0", "br", "Ws", "Wf", "Wc", "Wp", "bp", "g", "lb", "bo", "wv", "bv", "Wa")
N = 15


def life_args(pw):
    """tr_start_life's arguments from a freshly built Python world (its land, calendar and colours)."""
    import w3r
    import v215
    land = pw.land
    walls = np.ascontiguousarray(land["walls"].astype(np.uint8).reshape(-1))
    cell = lambda c: c[1] * N + c[0]                                               # noqa: E731
    patches = np.array([cell(c) for c in land["patches"]], np.int32)
    sched = np.array([v for t_i in land["sched"] for v in t_i], np.int32)
    reloc = state_in(np.random.default_rng(land["reloc_seed"]))
    code = np.array([w3r.code_of(r) for r in pw.codes0], np.int32)
    auts, wins = np.array(pw.auts or [0], np.int32), np.array(pw.wins or [0], np.int32)
    keep = (walls, patches, sched, reloc, code, auts, wins)
    return keep, (walls.ctypes.data, cell(land["shelter"]), patches.ctypes.data, cell(land["start"]),
                  len(land["sched"]), sched.ctypes.data, reloc.ctypes.data, int(pw.R), code.ctypes.data, int(pw.L),
                  int(v215.AUT), len(pw.auts), auts.ctypes.data, len(pw.wins), wins.ctypes.data)


class Trainer:
    def __init__(self, net, mem_w, vbar, taus, scale, rng, steps, snaps=(), mem_learn=True, hurts=True, bumps=True):
        self.params = np.concatenate([net.p[k].reshape(-1) for k in P_KEYS]).astype(float)
        assert self.params.size == 281
        self.taus = np.ascontiguousarray(taus, float)
        self.nx = 6 + 5 * len(taus)
        mw = np.ascontiguousarray(mem_w, float)
        st = state_in(rng)
        sn = np.array(snaps or [0], np.int64)
        self.h = lib.tr_new(len(taus), self.taus.ctypes.data, float(scale), int(mem_learn), int(hurts), int(bumps),
                            self.params.ctypes.data, mw.ctypes.data, float(vbar), st.ctypes.data, int(steps),
                            len(snaps), sn.ctypes.data)
        self.rng = rng

    def start(self, pw):
        self._pw = pw
        self._keep, args = life_args(pw)
        lib.tr_start_life(self.h, *args)

    def run(self):
        return lib.tr_run(self.h)

    def get(self, net=None):
        """Copies the brain back into net (if given) and the action rng back into self.rng; returns (mem_w, info, onsetE)."""
        p, mw, info, st = np.empty(281), np.empty(self.nx), np.empty(11), np.empty(6, np.uint64)
        on = np.empty(max(1, lib.tr_onset_count(self.h)))
        lib.tr_get(self.h, p.ctypes.data, mw.ctypes.data, info.ctypes.data, st.ctypes.data, on.ctypes.data)
        state_out(self.rng, st)
        if net is not None:
            o = 0
            for k in P_KEYS:
                n = net.p[k].size
                net.p[k][...] = p[o:o + n].reshape(net.p[k].shape)
                o += n
        return mw, info, on[:int(info[5])]

    def obs(self):
        m = np.empty((5, N, N))
        lib.tr_world_obs(self.h, m.ctypes.data)
        return m

    def step(self, a):
        ate = np.zeros(1, np.int32)
        cur = lib.tr_world_step(self.h, int(a), ate.ctypes.data)
        return cur, bool(ate[0])

    def set_rng(self, g):
        st = state_in(g)
        lib.tr_set_rng(self.h, st.ctypes.data)

    def set_mem(self, mem_w, vbar, swap_from=-1):
        mw = np.ascontiguousarray(mem_w, float)
        lib.tr_set_mem(self.h, mw.ctypes.data, float(vbar), int(swap_from))

    def test_life(self, has_mem):
        """v220.life's measures for the life started with start() (v215.life_measures plus h by phase, calm and
        warned energy, died outside winter); as Python builds them, except "R" and the identifiers."""
        info, on, ae, hm, ho = np.empty(16), np.empty(4), np.empty(4), np.empty(5), np.zeros(5, np.int32)
        lib.tr_test_life(self.h, int(has_mem), info.ctypes.data, on.ctypes.data, ae.ctypes.data, hm.ctypes.data,
                         ho.ctypes.data)
        pw = self._pw
        m = {"survived": float(info[0]), "lifespan": int(info[1]), "onsetE": [float(x) for x in on[:int(info[2])]],
             "winters_reached": int(info[2]), "winters_survived": int(info[3]), "past_last_winter": float(info[4]),
             "aut_endE": [float(x) for x in ae[:int(info[5])]], "meals_in": [int(info[6]), int(info[7])],
             "meals_out": [int(info[8]), int(info[9])], "auts": pw.auts, "wins": pw.wins, "L": pw.L}
        m.update({"h_by_phase": {PHASES[k]: float(hm[k]) for k in ho[:int(info[15])]},
                  "calmE": float(info[11]) if info[10] else None, "warnE": float(info[13]) if info[12] else None,
                  "died_outside_winter": bool(info[14]), "R": int(pw.R)})
        return m

    def reflex(self, a):
        return lib.tr_reflex(self.h, int(a))

    def state(self):
        s = np.empty(8)
        lib.tr_world_state(self.h, s.ctypes.data)
        return s

    def __del__(self):
        if getattr(self, "h", None):
            lib.tr_free(self.h)
            self.h = None
