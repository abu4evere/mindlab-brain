"""adultcore: Python side of the C++ adult phase (step 6 of the C++ move, 15 Dec 2026; adult.cpp).

V2-28's world (W3r's meaning world, the two new food patches, the delayed sickness, the hurt credit NOW / MEM / SHUF,
the 6-channel map) and V2-26's 6-channel brain (MoveVIN6), trained by v228.adult's loop and tested by v228.test_life,
in C++. The lands, colours, new patches and relocation streams come from Python's own world for that land.
"""
from __future__ import annotations

import ctypes

import numpy as np

import bobcore
from lifecore import state_in, state_out

lib = bobcore._lib
_P, _I, _D, _LL = ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_longlong
lib.ad_new.argtypes = [_P, _LL, _I, _I, _I, _D, _P, _P]
lib.ad_new.restype = _P
lib.ad_free.argtypes = [_P]
lib.ad_ptotal.restype = _I
lib.ad_start_life.argtypes = [_P, _P, _I, _P, _I, _I, _P, _P, _I, _P, _I, _P, _I, _P, _I, _I, _I]
lib.ad_run.argtypes = [_P]
lib.ad_set_rng.argtypes = [_P, _P]
lib.ad_set_shuf.argtypes = [_P, _P]
lib.ad_set_bumps.argtypes = [_P, _I]
lib.ad_test_life.argtypes = [_P, _I, _P]
lib.ad_get.argtypes = [_P, _P, _P, _P, _P]
lib.ad_world_obs.argtypes = [_P, _P]
lib.ad_world_step.argtypes = [_P, _I, _P]
lib.ad_world_step.restype = _D
lib.ad_reflex.argtypes = [_P, _I]
lib.ad_reflex.restype = _I
lib.ad_table.argtypes = [_P, _P, _P]
lib.ad_set_v229.argtypes = [_P, _I, _D]
lib.ad_v229_stats.argtypes = [_P, _P]
lib.ad_felt_E.argtypes = [_P]
lib.ad_felt_E.restype = _D
lib.ad_ledger_n.argtypes = [_P]
lib.ad_ledger_n.restype = _I
lib.ad_haz_gap.argtypes = [_P, _I]
lib.ad_haz_gap.restype = _I
lib.ad_set_v230.argtypes = [_P, _I]                       # V2-30
lib.ad_v230_stats.argtypes = [_P, _P]
for _f in (lib.ad_blame_w, lib.ad_blame_last, lib.ad_bites_stored):
    _f.argtypes = [_P, _P, _I]
    _f.restype = _I
lib.ad_haz_counts.argtypes = [_P, _P, _P, _P]
lib.ad_blame_delta.argtypes = [_P, _P]
lib.ad_blame_delta.restype = _I
lib.ad_plan_rv.argtypes = [_P, _P, _P, _P, _P]
lib.ad_blame_grad.argtypes = [_P, _I, _P, _P, _P, _P, _P, _P]
lib.ad_logpi.argtypes = [_P, _I, _P, _P, _P, _P, _P]
lib.ad_set_params.argtypes = [_P, _P]
lib.ad_set_steps.argtypes = [_P, _LL]
lib.ad_set_reuse.argtypes = [_P, _I]
lib.ad_set_wary.argtypes = [_P, _I, _D]                   # V2-30d
lib.ad_wary_life_end.argtypes = [_P]
lib.ad_wary_life_end.restype = _D
lib.ad_wary_state.argtypes = [_P, _P]
lib.ad_hist.argtypes = [_P, _P, _I]
lib.ad_hist.restype = _I
lib.ad_v230d_stats.argtypes = [_P, _P]
lib.ad_set_bad.argtypes = [_P, _I, _P, _I]                # V2-30e
lib.ad_v230e_stats.argtypes = [_P, _P]
lib.ad_set_trust.argtypes = [_P, _I, _I]                 # V2-30f
lib.ad_trust_life_end.argtypes = [_P]
lib.ad_trust_life_end.restype = _I
lib.ad_trust_gaps.argtypes = [_P, _P]
lib.ad_trust_gaps.restype = _I
lib.ad_set_comp.argtypes = [_P, _I, _I, _P, _P]          # V2-31
lib.ad_v231_stats.argtypes = [_P, _P]
lib.ad_comp_state.argtypes = [_P, _P]
lib.ad_whist.argtypes = [_P, _P, _I]
lib.ad_whist.restype = _I
lib.ad_watch_counts.argtypes = [_P, _P, _P, _P]
lib.ad_pair_set.argtypes = [_P, _I, _I, _P, _I, _I]          # V2-32
lib.ad_pair_run.argtypes = [_P, _P]
lib.ad_pair_test_life.argtypes = [_P, _P, _I, _P, _P]
lib.ad_pair_world_step.argtypes = [_P, _P, _I, _I, _P]
lib.ad_pair_stats.argtypes = [_P, _P]
lib.ad_world_food.argtypes = [_P, _P]
lib.ad_set_eye.argtypes = [_P, _I, _I, _D, _I]           # V2-33
lib.ad_set_clean.argtypes = [_P, _I, _I, _I]              # V2-34
lib.ad_set_pshuf.argtypes = [_P, _I, _P]
lib.ad_eye_stats.argtypes = [_P, _P]
for _f in (lib.ad_eye_look, lib.ad_mem):
    _f.argtypes = [_P, _P]
lib.ad_set_pos.argtypes = [_P, _I]
lib.ad_clear_mem.argtypes = [_P]
lib.ad_write_view.argtypes = [_P]
N, NC = 15, 6
RULES = {"NOW": 0, "MEM": 1, "SHUF": 2, "HAZ": 3}
FELTS = {"NONE": 0, "FELT": 1, "BLIND": 2, "WRONG": 3}     # V2-29
V229_KEYS = ("liab_poison", "n_poison", "liab_safe", "n_safe", "liab_ord", "n_ord", "bites_low", "bites_all",
             "neg_steps", "steps", "hurt_p_at_bites", "hurt_s_at_bites", "n_new_bites", "opp_p", "took_p", "opp_s",
             "took_s", "liab_step_sum", "sep_at_bites", "hurt_o_at_bites")
BLAMES = {"NONE": 0, "BLAME": 1, "RAND": 2, "OLD": 3, "SURE": 4, "SRAND": 5, "MEAN": 6}       # V2-30, V2-30b, V2-30c
BANDS = ("ge150", "125_150", "100_125", "80_100", "lt80")
V230_KEYS = (tuple(f"opp_p_own_{b}" for b in BANDS) + tuple(f"took_p_own_{b}" for b in BANDS)
             + tuple(f"opp_p_rfx_{b}" for b in BANDS) + tuple(f"took_p_rfx_{b}" for b in BANDS)
             + ("bites_own", "bites_all_v230"))
BLAME_KEYS = ("sick_seen", "blame_steps", "candidates", "weight_sum", "clip_hits", "grad_norm_sum", "no_candidate",
              "reward_not_negative", "sick_later", "blame_later")
WARYS = {"NONE": 0, "WARY": 1, "FLAT": 2}                                                 # V2-30d
V230D_KEYS = ("death_poison", "dead", "death_step", "first_meal", "e_first_meal", "dead_before_meal", "early_p",
              "early_s", "early_o", "poison_before_sick", "first_bite_s", "first_bite_p", "repeat_s", "repeat_p",
              "opp_o", "took_o")
V230E_KEYS = ("death_by_poison", "death_by_bad", "death_starve", "bites_b", "early_b", "opp_b", "took_b",
              "t1_p", "t1_s", "t1_o", "t1_b", "t2_p", "t2_s", "t2_o", "t2_b", "p_pre", "p_post", "b_pre", "b_post",
              "first_sick_p", "first_sick_b", "sick_p_n", "sick_b_n", "c_bad",                          # V2-30e
              "prem_p", "low_steps", "opp_s0", "took_s0")                                                # V2-30f
WATCHES = {"NOWATCH": 0, "WATCH": 1, "SHAM": 2, "HARM": 3}                               # V2-31
V231_KEYS = ("c_tastes", "c_cries", "c_cries_before", "c_far_steps", "c_unheard_steps", "c_taste_p", "c_taste_s",
             "c_taste_o", "c_taste_b", "c_first_p", "c_first_s", "c_first_o", "c_first_b", "c_first_cry", "opp_sm",
             "took_sm", "opp_pw", "took_pw", "m_safe", "m_poison", "whurt_p", "whurt_s", "wgap_p", "fa_hurt_s",
             "fa_hurt_p", "first_sick")
V232_KEYS = ("p_seen", "p_seen_poison", "p_cries", "p_informative", "p_near", "p_near_shelter", "p_poison_in_view",
             "p_cries_0", "p_cries_1", "p_cries_2", "p_cries_3", "p_cries_4", "p_cries_5", "p_unused", "p_opp_after",
             "p_took_after", "p_late_poison", "p_first_inf", "p_m_safe", "p_m_poison", "p_whurt_p", "p_opp_sm",
             "p_took_sm", "p_pos")                                                                        # V2-32
P_KEYS = ("W0", "br", "Ws", "Wf", "Wc", "Wp", "bp", "g", "lb", "bo", "wv", "bv")      # MoveVIN6's order


def cell(c):
    return c[1] * N + c[0]


def life_args(pw, sick_on):
    """ad_start_life's arguments from a freshly built Python world (v228.SickWorld or SickBump) for one land."""
    import w3r
    land = pw.land
    walls = np.ascontiguousarray(land["walls"].astype(np.uint8).reshape(-1))
    patches = np.array([cell(c) for c in land["patches"]], np.int32)
    sched = np.array([v for t_i in land["sched"] for v in t_i] or [0], np.int32)
    reloc = state_in(np.random.default_rng(land["reloc_seed"]))
    code = np.array([w3r.code_of(r) for r in pw.codes0], np.int32)
    safe = np.array(sorted(cell(c) for c in pw.safe_cells) or [0], np.int32)
    pois = np.array(sorted(cell(c) for c in pw.poison_cells) or [0], np.int32)
    keep = (walls, patches, sched, reloc, code, safe, pois)
    return keep, (walls.ctypes.data, cell(land["shelter"]), patches.ctypes.data, cell(land["start"]),
                  len(land["sched"]), sched.ctypes.data, reloc.ctypes.data, int(pw.R), code.ctypes.data,
                  len(pw.safe_cells), safe.ctypes.data, len(pw.poison_cells), pois.ctypes.data, int(pw.c_safe),
                  int(pw.c_poison), int(bool(sick_on)))


class Adult:
    """One brain's adult phase (or tests) in C++. rng: the action stream; shuf: SHUF's stream (both numpy
    Generators, advanced in C++ and handed back by get())."""

    def __init__(self, net, rule, D, H, rng, shuf, steps=0, bumps=True):
        self.ptotal = lib.ad_ptotal()
        self.params = np.ascontiguousarray(np.concatenate([net.p[k].reshape(-1) for k in P_KEYS]), float)
        assert self.params.size == self.ptotal, (self.params.size, self.ptotal)
        self.rng, self.shuf = rng, shuf
        st, ss = state_in(rng), state_in(shuf)
        self.h = lib.ad_new(self.params.ctypes.data, int(steps), int(bumps), RULES[rule], int(D), float(H),
                            st.ctypes.data, ss.ctypes.data)

    def start(self, pw, sick_on=True):
        self._pw = pw
        self._keep, args = life_args(pw, sick_on)
        lib.ad_start_life(self.h, *args)

    def run(self):
        lib.ad_run(self.h)

    def get(self, net=None):
        """The brain back into net (if given), the two streams back into rng and shuf; returns info:
        total, updates, t, E, F, pos, dead, bites_p, bites_s, sick_n, pending bump lessons."""
        p, info = np.empty(self.ptotal), np.empty(11)
        st, ss = np.empty(6, np.uint64), np.empty(6, np.uint64)
        lib.ad_get(self.h, p.ctypes.data, info.ctypes.data, st.ctypes.data, ss.ctypes.data)
        state_out(self.rng, st)
        state_out(self.shuf, ss)
        if net is not None:
            o = 0
            for k in P_KEYS:
                n = net.p[k].size
                net.p[k][...] = p[o:o + n].reshape(net.p[k].shape)
                o += n
        return info

    def set_rng(self, g):
        self.rng = g
        st = state_in(g)
        lib.ad_set_rng(self.h, st.ctypes.data)

    def set_shuf(self, g):
        self.shuf = g
        st = state_in(g)
        lib.ad_set_shuf(self.h, st.ctypes.data)

    def set_v229(self, felt="NONE", gamma=0.97):
        """V2-29: the felt ledger's mode and the A2C discount (kept across lives)."""
        lib.ad_set_v229(self.h, FELTS[felt], float(gamma))

    def v229_stats(self):
        o = np.empty(len(V229_KEYS))
        lib.ad_v229_stats(self.h, o.ctypes.data)
        return dict(zip(V229_KEYS, o.tolist()))

    def felt_E(self):
        return lib.ad_felt_E(self.h)

    def ledger_n(self):
        return lib.ad_ledger_n(self.h)

    def haz_gap(self, c):
        return lib.ad_haz_gap(self.h, int(c))

    def set_bumps(self, on):
        lib.ad_set_bumps(self.h, int(on))

    def test_life(self, safe_mode=False):
        """v228.test_life's measures for the life started with start(), without "land"."""
        o = np.empty(10)
        lib.ad_test_life(self.h, int(safe_mode), o.ctypes.data)
        steps = max(1, int(o[1]))
        return {"survived": float(o[0]), "t": int(o[1]), "bites_p": int(o[2]), "bites_s": int(o[3]),
                "meals": int(o[4]), "sick": int(o[5]),
                "poison_per_1000": 1000.0 * int(o[2]) / steps, "safe_per_1000": 1000.0 * int(o[3]) / steps,
                "meals_per_1000": 1000.0 * int(o[4]) / steps, "sick_per_1000": 1000.0 * int(o[5]) / steps,
                "hurt_poison": float(o[6]), "hurt_safe": float(o[7]), "passup_opp": int(o[8]), "passup": int(o[9])}

    # V2-30
    def set_v230(self, mode="NONE"):
        lib.ad_set_v230(self.h, BLAMES[mode])

    def v230_stats(self):
        o = np.empty(34)
        lib.ad_v230_stats(self.h, o.ctypes.data)
        return dict(zip(V230_KEYS, o[:24].tolist())), dict(zip(BLAME_KEYS, o[24:].tolist()))

    def _pairs(self, fn, k):                    # k = 2: the C side counts pairs; k = 0: it counts numbers
        o = np.empty(8192)
        n = fn(self.h, o.ctypes.data, 4096 if k else 8192)
        return o[:n * k].reshape(-1, k) if k else o[:n]

    def blame_w(self):
        return self._pairs(lib.ad_blame_w, 2)

    def blame_last(self):
        o = self._pairs(lib.ad_blame_last, 0)
        return (o[:-1].reshape(-1, 3), float(o[-1])) if len(o) else (np.empty((0, 3)), None)

    def plan_rv(self, m, lv):                   # V2-30c: the planner's reward and value maps for one map
        m, lv = np.ascontiguousarray(m, float), np.ascontiguousarray(lv, float)
        r, v = np.empty(N * N), np.empty(N * N)
        lib.ad_plan_rv(self.h, m.ctypes.data, lv.ctypes.data, r.ctypes.data, v.ctypes.data)
        return r.reshape(N, N), v.reshape(N, N)

    def blame_delta(self):
        o = np.empty(self.ptotal)
        n = lib.ad_blame_delta(self.h, o.ctypes.data)
        return o[:n]

    # V2-30d
    def set_wary(self, mode="NONE", pi=0.0):
        lib.ad_set_wary(self.h, WARYS[mode], float(pi))

    def wary_life_end(self):
        return float(lib.ad_wary_life_end(self.h))

    def wary_state(self):
        o = np.empty(28)
        lib.ad_wary_state(self.h, o.ctypes.data)
        return {"pi": float(o[0]), "n": o[1:9].copy(), "hurt_map": o[9:17].copy(), "hurt_haz": o[17:25].copy(),
                "food_codes": [int(x) for x in o[25:28]]}

    def hist(self):
        o = np.empty(3 * 8192)
        n = lib.ad_hist(self.h, o.ctypes.data, 8192)
        return o[:3 * n].reshape(-1, 3)

    def v230d_stats(self):
        o = np.empty(16)
        lib.ad_v230d_stats(self.h, o.ctypes.data)
        return dict(zip(V230D_KEYS, o.tolist()))

    # V2-30e
    def set_bad(self, cells, c_bad):
        self._bad = np.array(sorted(cell(c) for c in cells), np.int32)
        lib.ad_set_bad(self.h, len(self._bad), self._bad.ctypes.data, int(c_bad))

    def v230e_stats(self):
        o = np.empty(52)
        lib.ad_v230e_stats(self.h, o.ctypes.data)
        return dict(zip(V230E_KEYS, o[:28].tolist())), {"blame_w": o[28:40].reshape(3, 4).tolist(),
                                                         "blame_n": o[40:52].reshape(3, 4).tolist()}

    # V2-30f
    def set_trust(self, on, win=200):
        lib.ad_set_trust(self.h, int(on), int(win))

    def trust_life_end(self):
        return int(lib.ad_trust_life_end(self.h))

    def trust_gaps(self):
        o = np.empty(128)
        n = lib.ad_trust_gaps(self.h, o.ctypes.data)
        return o[:n].astype(int).tolist()

    # V2-31
    def set_comp(self, on, watch, crng, srng):
        c, r = state_in(crng), state_in(srng)
        lib.ad_set_comp(self.h, int(on), WATCHES[watch], c.ctypes.data, r.ctypes.data)

    def v231_stats(self):
        o = np.empty(len(V231_KEYS))
        lib.ad_v231_stats(self.h, o.ctypes.data)
        return dict(zip(V231_KEYS, o.tolist()))

    def comp_state(self):
        o = np.empty(6)
        lib.ad_comp_state(self.h, o.ctypes.data)
        return o

    def whist(self):
        o = np.empty(3 * 4096)
        n = lib.ad_whist(self.h, o.ctypes.data, 4096)
        return o[:3 * n].reshape(n, 3)

    def watch_counts(self):
        E, S, m = np.empty((8, 201)), np.empty((8, 201)), np.empty(8)
        lib.ad_watch_counts(self.h, E.ctypes.data, S.ctypes.data, m.ctypes.data)
        return E, S, m

    # V2-32
    def pair_set(self, watch, srng, second, see=1):
        r = state_in(srng)
        lib.ad_pair_set(self.h, 1, WATCHES[watch], r.ctypes.data, int(second), int(see))

    def pair_stats(self):
        o = np.empty(len(V232_KEYS))
        lib.ad_pair_stats(self.h, o.ctypes.data)
        return dict(zip(V232_KEYS, o.tolist()))

    # V2-33
    def set_eye(self, mode, nr=32, fog=5.0, measure=False):
        lib.ad_set_eye(self.h, {"VIEW": 0, "RING": 1, "BLIND": 2}[mode], int(nr), float(fog), int(bool(measure)))

    def set_clean(self, cmem, reflexes=True, kind_noise=False):          # V2-34 (kept across lives)
        lib.ad_set_clean(self.h, int(cmem), int(bool(reflexes)), int(bool(kind_noise)))

    def set_pshuf(self, perm=None):             # V2-34's shuffle test for this life (after start); None = off
        a = np.arange(8, dtype=np.int32) if perm is None else np.asarray(perm, dtype=np.int32)
        lib.ad_set_pshuf(self.h, int(perm is not None), a.ctypes.data)

    def eye_stats(self):
        o = np.empty(5)
        lib.ad_eye_stats(self.h, o.ctypes.data)
        return {"map_samples": o[0], "map_seen": o[1], "map_right": o[2], "map_ghost_food": o[3], "first_shelter": o[4]}

    def eye_look(self, nr=32):                  # checks: (hit, dist, colour, corner) per receptor
        o = np.empty(4 * 64)
        lib.ad_eye_look(self.h, o.ctypes.data)
        return o[:4 * nr].reshape(nr, 4)

    def mem(self):                              # checks: seen, wall, food, shelter, last per cell
        o = np.empty(5 * N * N)
        lib.ad_mem(self.h, o.ctypes.data)
        return o.reshape(N * N, 5)

    def world_food(self):
        o = np.empty(2 * N * N)
        lib.ad_world_food(self.h, o.ctypes.data)
        return o[:N * N], o[N * N:]

    def bites_stored(self):
        return self._pairs(lib.ad_bites_stored, 2)

    def haz_counts(self):
        E, S, ss = np.empty((8, 201)), np.empty((8, 201)), np.empty(2)
        lib.ad_haz_counts(self.h, E.ctypes.data, S.ctypes.data, ss.ctypes.data)
        return E, S, int(ss[0]), int(ss[1])

    def _stored(self, maps, lvs, cells, acts):
        T = len(cells)
        a = [np.ascontiguousarray(maps, float), np.ascontiguousarray(lvs, float),
             np.ascontiguousarray(cells, np.int32), np.ascontiguousarray(acts, np.int32)]
        return T, a

    def blame_grad(self, maps, lvs, cells, acts, advs):
        T, a = self._stored(maps, lvs, cells, acts)
        adv = np.ascontiguousarray(advs, float)
        g = np.empty(self.ptotal)
        lib.ad_blame_grad(self.h, T, *[x.ctypes.data for x in a], adv.ctypes.data, g.ctypes.data)
        return g

    def logpi(self, maps, lvs, cells, acts):
        T, a = self._stored(maps, lvs, cells, acts)
        o = np.empty(T)
        lib.ad_logpi(self.h, T, *[x.ctypes.data for x in a], o.ctypes.data)
        return o

    def set_reuse(self, on):                    # speed: reuse each step's own plan in the update
        lib.ad_set_reuse(self.h, int(on))

    def set_steps(self, n):
        lib.ad_set_steps(self.h, int(n))

    def set_params(self, params):
        q = np.ascontiguousarray(params, float)
        lib.ad_set_params(self.h, q.ctypes.data)

    # world-only checks
    def obs(self):
        m = np.empty((NC, N, N))
        lib.ad_world_obs(self.h, m.ctypes.data)
        return m

    def step(self, a):
        ate = np.zeros(1, np.int32)
        cur = lib.ad_world_step(self.h, int(a), ate.ctypes.data)
        return cur, bool(ate[0])

    def reflex(self, a):
        return lib.ad_reflex(self.h, int(a))

    def table(self):
        pos, neg = np.empty((8, 4)), np.empty((8, 4))
        lib.ad_table(self.h, pos.ctypes.data, neg.ctypes.data)
        return pos, neg

    def __del__(self):
        if getattr(self, "h", None):
            lib.ad_free(self.h)
            self.h = None


# V2-32: two Bobs in one world (each Adult started on the same land, then pair_set)
def pair_run(A, B):
    lib.ad_pair_run(A.h, B.h)


def pair_test_life(A, B, safe_mode=False):
    oa, ob = np.empty(10), np.empty(10)
    lib.ad_pair_test_life(A.h, B.h, int(bool(safe_mode)), oa.ctypes.data, ob.ctypes.data)
    keys = ("survived", "t", "bites_p", "bites_s", "meals", "sick", "hurt_poison", "hurt_safe", "passup_opp", "passup")
    return dict(zip(keys, oa.tolist())), dict(zip(keys, ob.tolist()))


def pair_world_step(A, B, aa, ab):
    o = np.empty(2, np.int32)
    lib.ad_pair_world_step(A.h, B.h, int(aa), int(ab), o.ctypes.data)
    return int(o[0]), int(o[1])
