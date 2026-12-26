"""Look 32 (design/portable_brain/half_looks_v1.md): HERE = HALF, but the surprise turn stays with the body he is in; what he lived in another body he goes back over evenly.
  python here.py build      builds the engine of this folder
  python here.py run 6      the life of look 31 (school, then four times away and home again), Bobs 3000-3239
Nothing about the results is printed."""
import sys

import looks as K

KIND = {"here": (3, 1, 1, 32)}
K.B.HERE, K.B.LIB = K.HERE, K.OUT.with_name("half_engine") / K.B.LIB.name
K.B.engine.LIB, K.B.engine._lib = K.B.LIB, None
K.B.KINDS.update(KIND), K.R.ARMS.update(here="here")
BOBS = range(3000, 3240)


def trips(arm, seed, out=K.OUT / "trips", rounds=K.ROUNDS):
    K.trips(arm, seed, out, rounds)


if __name__ == "__main__":
    if sys.argv[1] == "build":
        print("built", K.B.make())
    else:
        K.go(trips, [("here", s) for s in BOBS if not K.R.done(K.R.path(K.OUT / "trips", "here", s))], int(sys.argv[2]))
