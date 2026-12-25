"""Only to set the scales, no exam (Bobs 4000-4005, he only counts): how wrong is his rule at a bite, at home and after a change? 1 = as wrong as expecting nothing.   python ratio_look.py"""
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import keep as K

LIVES = {"stays": 0, "moves": 1, "turned": 3}


def one(a):
    life, seed = a
    L = K.bob(seed, "counts")
    L.go((0,), 0, 3_000)
    L.go((LIVES[life],), 1, 1_500)
    return L.ratio()


if __name__ == "__main__":
    J = [(l, s) for l in LIVES for s in range(4000, 4006)]
    with ProcessPoolExecutor(6) as ex:
        E = dict(zip(J, ex.map(one, J)))
    way = lambda x: f"n {len(x):4d}   the wrong way (below 0): {100 * (x < 0).mean():3.0f}%   below 0.2: {100 * (x < .2).mean():3.0f}%"
    for l in LIVES:
        for a, b in ((1_000, 3_000), (3_000, 3_150), (3_150, 3_500), (3_500, 4_500)) if l == "stays" else ((3_000, 3_150), (3_150, 3_500), (3_500, 4_500)):
            x = np.concatenate([E[l, s][(E[l, s][:, 0] >= a) & (E[l, s][:, 0] < b)] for s in range(4000, 4006)])
            print(f"{l:7s}{a}-{b}  good bites {way(x[x[:, 2] < 0, 3])}  |  bad bites {way(x[x[:, 2] > 0, 3])}")

    def full(x, a, b, line, h):
        """Doubt: +1 for a bite that went the wrong way, -1 for one that went the right way, never below 0. When is it h?"""
        k, at = 0, []
        for t, _, _, w in x:
            if t < b:
                k = k + 1 if w < line else max(0, k - 1)
                if k >= h:
                    at.append(int(t - a)) if t >= a else None
                    k = 0
        return at
    for line in (0.0, 0.2):
        for h in (3, 4, 5, 6):
            print(f"line {line} doubt {h}: at home, steps 1,000-4,500, times a Bob: {[len(full(E['stays', s], 1_000, 4_500, line, h)) for s in range(4000, 4006)]}   first after moving {[(full(E['moves', s], 3_000, 4_500, line, h) + ['-'])[0] for s in range(4000, 4006)]}   after the turn {[(full(E['turned', s], 3_000, 4_500, line, h) + ['-'])[0] for s in range(4000, 4006)]}")
