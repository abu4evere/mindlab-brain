"""Look 3 (23 Dec 2026): was he too old already in look 2? The same with a Bob who leaves after 300 steps. And one line that was missing: new days at home shown to him with everything in them. Old Bobs 4024-4047. Not a test, no rule.
  python younger_look.py 6"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import home as H

AWAY = 5_000
ARMS = ("300: as he left", "300: stayed at home", "300: sees the days in B", "300: sees new days at home", "300: new days at home, shown with everything", "1,000: as he left", "1,000: stayed at home", "1,000: new days at home, shown with everything")


def bob(seed):
    out = []

    def new(leave):
        L = H.Life(seed)
        L.live(0, 0, leave, exactly=True)
        return L

    def put(L):
        out.append(L.exam(L.self_now(), L.day()))

    for leave in (300, 1_000):
        L = new(leave)
        put(L)
        home = L.live(0, 2, AWAY, exactly=True)
        put(L)
        if leave == 300:
            away = new(leave).live(1, 1, AWAY, exactly=True)
            for film in (away, home):
                L = new(leave)
                L.L.pb_ways(L.ag._c, 0, 1), L.L.pb_lesson(L.ag._c, 1, 0)
                L.shown(film, False, AWAY)
                put(L)
        L = new(leave)
        L.shown(home, True, AWAY)
        put(L)
    return np.array(out)


if __name__ == "__main__":
    with ProcessPoolExecutor(int(sys.argv[1])) as ex:
        X = np.array(list(ex.map(bob, range(4024, 4048))))
    B = np.array([[H.balance(a) for a in x] for x in X])
    print(f"{len(X)} old Bobs. Exam at home, 40 rooms. Balance = good minus bad first bites per 100 rooms.")
    for i, name in enumerate(ARMS):
        r, base = X[:, i, :, 0], 0 if i < 5 else 5
        print(f"   {name:48s} {H.show(H.interval(B[:, i])):22s} good {100 * np.mean(r == 1):3.0f} bad {100 * np.mean(r == 0):3.0f} none {100 * np.mean(r == -1):3.0f}   minus 'as he left' {H.show(H.interval(B[:, i] - B[:, base]))}")
