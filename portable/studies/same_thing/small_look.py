"""Look 6 (24 Dec 2026): the council's controls, old Bobs 4000-4047. How small may the first weights be? What does surgery on moving day do? And how much does the turned rule cost?   python small_look.py 6"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import walls_test as T

ARMS = (("today", {}), ("fades", {}), ("surgery", {}), ("small", {"small": 0.3}), ("small", {"small": 0.1}), ("small", {"small": 0.03}))


def job(a):
    seed, arm, how = a
    r, _ = T.road(seed, arm, T.SAME, exams=False, **how)
    q = T.road(seed, arm, T.TURNED, exams=False, **how)[0] if arm in ("today", "fades") else r
    L = T.Life(seed, arm, **how)
    L.go((T.HOME,), 0, T.GROW)
    e = L.test_in(T.HOME)[:, 0]
    return [100 * r[:300, 0].mean(), 100 * r[:, 0].mean(), 100 * q[:, 0].mean(), 100 * ((e == 1).mean() - (e == 0).mean())]


if __name__ == "__main__":
    seeds = range(4000, 4048)
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(job, [(s, a, h) for a, h in ARMS for s in seeds], chunksize=2))).reshape(len(ARMS), len(seeds), 4)
    show, iv = T.H.show, T.H.interval
    print("48 old Bobs. Hunger in hundredths (less is better), balance at home (more is better)")
    for j, name in enumerate(("other walls, same rule, hunger first 300", "other walls, same rule, hunger first 1,000", "other walls, turned rule, hunger first 1,000 (today, fades only)", "at home, grown up, balance")):
        print(name)
        for i, (a, h) in enumerate(ARMS):
            print(f"   {a + ' ' + str(h.get('small', '')):16s}{show(iv(X[i, :, j])):26s}" + (f"minus today {show(iv(X[i, :, j] - X[0, :, j])):26s}" if i else " " * 38) + (f"fades minus this {show(iv(X[1, :, j] - X[i, :, j]))}" if i != 1 else ""))
