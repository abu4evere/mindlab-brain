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
