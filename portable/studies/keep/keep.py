"""Looks 33 and 34 (design/portable_brain/keep_look_v1.md): HALF, but another choice of WHICH old moments stay when his memory of 5,000 is full.
KEEP: an even sample of the stretches (16 moments each) of his whole life. BOTH: one half the most surprising moments, the other half an even sample of the rest.
Today, and in HALF: the least surprising old moment always goes first. The last 500 moments always stay. How he relives is that of HALF.
  python keep.py build           builds the engine of this folder
  python keep.py houses 6        look 33: the two houses, Bobs 4000-4047
  python keep.py trips 6 keep    look 34: the life of look 31 (school, then four times away and home again), Bobs 3000-3191; or: both
  python keep.py trial 6         newborns and Bobs whose hunger lied in school, Bobs 3000-3023
What is done is skipped. Nothing about the results is printed."""
import ctypes as C
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "half"))
import looks as K  # noqa: E402

HOW = {"keep": 1, "both": 2}  # pb_keep; every other Bob: 0, as always
K.B.HERE, K.B.LIB = HERE, K.OUT.with_name("keep_engine") / K.B.LIB.name
K.B.engine.LIB, K.B.engine._lib = K.B.LIB, None
K.B.KINDS.update({k: K.B.KINDS["half"] for k in HOW})
K.R.ARMS.update({k: k for k in HOW})
OUT = K.OUT.with_name("keep")
Plain = K.B.Bob


class Bob(Plain):
    def __init__(self, kind, seed):
        super().__init__(kind, seed)
        f = K.B.lib().pb_keep
        f.restype, f.argtypes = None, [C.c_void_p, C.c_int, C.c_uint64]
        f(self._c, HOW.get(kind, 0), seed)


K.B.Bob = Bob


def trips(arm, seed, out=OUT / "trips", rounds=K.ROUNDS):
    K.trips(arm, seed, out, rounds)


def house(kind, arm, seed, out=OUT / "houses"):
    K.house(kind, arm, seed, out)


def trial(kind, what, seed):
    K.W.liar(kind, what, seed, OUT)


if __name__ == "__main__":
    what, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
    if what == "build":
        print("built", K.B.make())
    elif what == "houses":
        K.go(house, [(k, a, s) for k in HOW for s in K.HOUSES for a in ("bob", "stayed") if not K.H.done(K.H.path(OUT / "houses", k, a, s))], n)
    elif what == "trips":
        K.go(trips, [(sys.argv[3], s) for s in K.TRIPS if not K.R.done(K.R.path(OUT / "trips", sys.argv[3], s))], n)
    elif what == "trial":
        K.go(trial, [(k, w, s) for k in HOW for w in ("newborn", "liar") for s in K.W.TRIAL if not (OUT / "trial" / f"{k}_{w}_{s}.json").exists()], n)
