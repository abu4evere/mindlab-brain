"""Look 8 (24 Dec 2026): how many cells? The same life as look 6, the same 24 old Bobs (4000-4023). Not a test, no rule.   python dose_look.py 6"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import mixing as M
import mixing_look as K

DOSE = {"100 cells": ("fly", 100, False, 0), "400 cells": ("fly", 400, False, 0)}


def one(a):
    M.KINDS.update(DOSE)
    return K.one((*a, 10_000))


if __name__ == "__main__":
    show, iv = M.X.H.show, M.X.H.interval
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        E = np.array(list(ex.map(one, [(k, s) for k in DOSE for s in range(4000, 4024)]))).reshape(len(DOSE), 24, 4, 4)
    for i, k in enumerate(DOSE):
        for q, name in enumerate(("at home", "other house", "right in both, %", "hunger before")):
            print(f"{k:12s}{name:18s}" + "".join(f"{f'{m}: ' + show(iv(E[i, :, j, q])):30s}" for j, m in enumerate(K.MARKS[:4])))
