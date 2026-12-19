"""bobcore: the C++ planner for Bob (step 1 of the C++ move, 14 Dec 2026).

    import bobcore; bobcore.install()     # MoveVIN and MoveVINA plan/backprop now run in C++ (head, update unchanged)

The forward tuple keeps MoveVIN's layout (T, c_x, lev_cells, r, pas, pn, gam, trace, q, v), so head() and every caller
that reads q and v work unchanged; c_x and lev_cells are None (the C++ side recomputes the patches), and trace holds
the C++ arrays. Build: python build.py (g++ -O2 -ffp-contract=off).
"""
from __future__ import annotations

import ctypes
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
LIB = HERE / ("libbobcore.dll" if sys.platform == "win32" else "libbobcore.so")
_lib = ctypes.CDLL(str(LIB))
_P = ctypes.c_void_p
_I, _D = ctypes.c_int, ctypes.c_double
_lib.bob_plan.argtypes = [_I, _I, _P, _P, _P, _D, _P, _D, _D, _P, _P, _P, _P, _P, _P, _P]
_lib.bob_plan.restype = None
_lib.bob_backprop.argtypes = [_I, _I, _P, _P, _D, _D, _D, _P, _P, _P, _P, _P, _P, _P, _I, _P, _P, _P, _P, _P, _P, _P]
_lib.bob_backprop.restype = None
_dims = (ctypes.c_int * 3)()
_lib.bob_dims(_dims)
N, C, K = _dims[0], _dims[1], _dims[2]
ORIG = {}


def _ptr(a):
    return a.ctypes.data


def _keys(p):
    return [k for k in ("W0", "Ws", "Wf", "Wc", "Wa") if k in p]


def plan(self, maps, levels):
    p = self.p
    maps = np.ascontiguousarray(maps, dtype=np.float64)
    T = maps.shape[0]
    assert maps.shape[1:] == (C, N, N)
    keys = _keys(p)
    nlev = len(keys)
    levels = np.ascontiguousarray(np.asarray(levels, float).reshape(T, -1)[:, :nlev - 1])
    W = np.ascontiguousarray(np.stack([p[k].reshape(-1) for k in keys]))
    Wp = np.ascontiguousarray(p["Wp"].reshape(-1), dtype=np.float64)
    gam = float(1.0 / (1.0 + np.exp(-p["g"][0])))
    r, pas, v = np.empty((T, N, N)), np.empty((T, N, N)), np.empty((T, N, N))
    pn, q = np.empty((4, T, N, N)), np.empty((5, T, N, N))
    vtr, amtr = np.empty((K, T, N, N)), np.empty((K, T, N, N), np.uint8)
    _lib.bob_plan(T, nlev, _ptr(maps), _ptr(levels), _ptr(W), float(p["br"][0]), _ptr(Wp), float(p["bp"][0]), gam,
                  _ptr(r), _ptr(pas), _ptr(pn), _ptr(vtr), _ptr(amtr), _ptr(q), _ptr(v))
    return (T, None, None, r, pas, list(pn), gam, (maps, levels, nlev, pn, vtr, amtr), q, v)


def backprop(self, fw, rows, dl, dv):
    p = self.p
    T, _, _, r, pas, _, gam, (maps, levels, nlev, pn, vtr, amtr), q, v = fw
    rows = np.ascontiguousarray(rows, dtype=np.int32)
    dl = np.ascontiguousarray(dl, dtype=np.float64)
    dv = np.ascontiguousarray(dv, dtype=np.float64)
    gW, gWp, scal, gbo = np.empty((nlev, 9 * C)), np.empty(9 * C), np.empty(6), np.empty(5)
    _lib.bob_backprop(T, nlev, _ptr(maps), _ptr(levels), float(np.exp(p["lb"][0])), float(p["wv"][0]), gam,
                      _ptr(r), _ptr(pas), _ptr(pn), _ptr(vtr), _ptr(amtr), _ptr(q), _ptr(v),
                      len(rows), _ptr(rows), _ptr(dl), _ptr(dv), _ptr(gW), _ptr(gWp), _ptr(scal), _ptr(gbo))
    g = {k: np.zeros_like(x) for k, x in p.items()}
    for j, k in enumerate(_keys(p)):
        g[k] += gW[j].reshape(1, C, 3, 3)
    g["Wp"] += gWp.reshape(1, C, 3, 3)
    for i, k in enumerate(("br", "bp", "g", "lb", "wv", "bv")):
        g[k] += scal[i]
    g["bo"] += gbo
    return g


def install(*classes):
    """Swap plan/backprop of the given planner classes (default: MoveVIN and, if loaded, V2-15's MoveVINA)."""
    if not classes:
        import brain_mv
        classes = [brain_mv.MoveVIN]
        if "v215" in sys.modules:
            classes.append(sys.modules["v215"].MoveVINA)
    for cls in classes:
        ORIG.setdefault(cls, (cls.__dict__.get("plan"), cls.__dict__.get("backprop")))
        cls.plan, cls.backprop = plan, backprop


def uninstall():
    for cls, (pl, bp) in ORIG.items():
        for name, f in (("plan", pl), ("backprop", bp)):
            if f is None:
                if name in cls.__dict__:
                    delattr(cls, name)
            else:
                setattr(cls, name, f)
    ORIG.clear()
