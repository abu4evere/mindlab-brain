"""Only to set the scales, no exam and no hunger is read (Bobs 4000-4005): when does he revise or set a new rule, at home (should be never) and after a change (should be soon)?   python first_look.py separate|revise [fresh]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import keep as K

LIVES = {"stays": ((0, 3_000), (0, 3_000)), "moves": ((0, 3_000), (1, 2_000), (0, 500)), "turned and back": ((0, 3_000), (3, 2_000), (0, 500))}


def one(a):
    way, life, seed, fresh = a
    L = K.bob(seed, way, fresh=fresh)
    for i, (h, n) in enumerate(LIVES[life]):
        L.go((h,), (0, 1, 2)[i] if life != "stays" else 0, n)
    return L.notes(), L.now()


if __name__ == "__main__":
    J = [(sys.argv[1], l, s, int(sys.argv[2]) if len(sys.argv) > 2 else K.FRESH) for l in LIVES for s in range(4000, 4006)]
    with ProcessPoolExecutor(6) as ex:
        for j, (N, now) in zip(J, ex.map(one, J)):
            t = N[:, 0]
            cut = np.cumsum([0] + [n for _, n in LIVES[j[1]]])
            print(f"{j[0]:9s}{j[1]:16s}{j[2]}  rules {now[2]} places {now[3]} judged {now[4]:4d} | " + " | ".join(" ".join(f"{int(x[0] - a)}:{('', 'fits', 'REVISED', 'NEW', 'look', 'FULL')[x[1]]}{x[2]}" for x in N[(t >= a) & (t < b)]) or "-" for a, b in zip(cut, cut[1:])))
