"""Look 9 (24 Dec 2026): is it the fly, or would mixtures that he LEARNS do the same? learned = 139 mixtures learned like every other weight of the predictor (20,690 learned numbers, as many as fly).
Life A as in look 6 (Bobs 4000-4023) and life B as in look 7 (4024-4047), so the numbers stand beside those. The first run of this look was wrong: the copy who takes the exam had the cells of the day of birth; all speak (tanh) in life B was run then and is right (learned_out_first.txt). Not a test, no rule.   python learned_look.py 6"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import fly_forget_look as B
import mixing_look as A


def one(a):
    life, kind, seed = a
    return A.one((kind, seed, 10_000)) if life == "A" else B.one((kind, seed))


if __name__ == "__main__":
    show, iv, KS = A.X.H.show, A.X.H.interval, ("learned", "learned, quiet start")
    jobs = [("A", k, s) for k in KS for s in range(4000, 4024)] + [("B", k, s) for k in KS for s in range(4024, 4048)]
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        got = list(ex.map(one, jobs))
    E = np.array(got[:48]).reshape(2, 24, 4, 4)
    for i, k in enumerate(KS):
        print("life A,", k)
        for q, name in enumerate(("at home", "other house", "right in both, %", "hunger before")):
            print(f"   {name:18s}" + "".join(f"{f'{m}: ' + show(iv(E[i, :, j, q])):30s}" for j, m in enumerate(A.MARKS[:4])))
    names = ["hunger at home, 3,000 steps", "after home: other walls, his rule"]
    for m in B.MARKS:
        names += [f"moved {m} steps ago: at home", f"moved {m} steps ago: there", f"moved {m} steps ago: right in both, %"]
    names += ["hunger there, first 1,000", "hunger there, 1,000 to 3,000", "deaths there"]
    E = np.array(got[48:]).reshape(2, 24, -1)
    print(f"{'life B':42s}{KS[0]:24s}{KS[1]}")
    for q, name in enumerate(names):
        print(f"{name:42s}" + "".join(f"{show(iv(E[i, :, q])):24s}" for i in range(2)))
