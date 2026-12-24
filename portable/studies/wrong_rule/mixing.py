"""Bob with mixing cells (24 Dec 2026): behind his inner picture of the moment (24 numbers) stand fixed cells, each a random mixture of these numbers. They are set by dice at birth and never learn. His predictor reads the picture and the cells
(in "+ scorer" his scorer too). Nothing about foods, walls or places is written into them.
tanh   every cell speaks: tanh(4 * mixture)
fly    each cell listens to 7 of the 24 numbers, and of all cells only the strongest tenth speaks (as the Kenyon cells of a fly are wired)"""
import contextlib
import ctypes as C
import numpy as np
import wrong as X

B, KIND = X.H.brain, {"now": (None, 0, False, 0)}
KINDS = {"today": (None, 0, False, 0), "big": (None, 0, False, 169), "tanh": ("tanh", 200, False, 0), "fly": ("fly", 200, False, 0), "tanh + scorer": ("tanh", 200, True, 0), "fly + scorer": ("fly", 200, True, 0)}
Plain = B.Bob


def cells(kind, n, seed):
    g = np.random.default_rng([seed, 77])
    W = g.normal(size=(24, n))
    if kind == "fly":
        for j in range(n):
            W[g.permutation(24)[7:], j] = 0
        return W, np.zeros(n), max(1, n // 10)
    return 4 * W / np.sqrt(24), g.uniform(-1, 1, n), 0


@contextlib.contextmanager
def with_cells(kind, n, scorer, seed):
    L = X.H.lib()
    L.pb_mix.restype, L.pb_mix.argtypes = None, [C.c_int, C.c_void_p, C.c_void_p, C.c_int, C.c_int]
    W, b, k = cells(kind, n, seed) if kind else (np.zeros((24, 0)), np.zeros(0), 0)
    n = W.shape[1]
    W = np.ascontiguousarray(W)
    L.pb_mix(n, W.ctypes.data, b.ctypes.data, k, int(scorer))
    lin, mlp = B.model_mod.Linear, B.value_mod.MLP
    B.model_mod.Linear = lambda i, o, rng: lin(i + n if i in (24, 30) else i, o, rng)
    B.value_mod.MLP = lambda s, rng: mlp([s[0] + (n if scorer else 0), *s[1:]], rng)
    try:
        yield
    finally:
        B.model_mod.Linear, B.value_mod.MLP = lin, mlp
        L.pb_mix(0, W.ctypes.data, b.ctypes.data, 0, 0)


class Bob(Plain):
    def __init__(self, kind, seed):
        self.how = KIND["now"]
        c, n, scorer, big = self.how
        self.at = c, n, scorer, seed
        old = B.KINDS["today"]
        if big:
            B.KINDS["today"] = (*old[:3], big)
        try:
            with with_cells(*self.at):
                super().__init__(kind, seed)
        finally:
            B.KINDS["today"] = old

    def attach(self, body):
        with with_cells(*self.at):
            return super().attach(body)


B.Bob = Bob


def life(seed, kind):
    KIND["now"] = KINDS[kind]
    return X.Life(seed)
