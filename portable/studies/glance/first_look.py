"""Only to see that it works, no exam and no hunger is read (Bobs 4000-4005): when does he act at home (should be never), after a change (soon), and how soon does he take the old rule out again when he is home (should be the first steps)?   python first_look.py [workers]"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import glance as G

LIVES = {"stays": ((0, 3_000), (0, 3_000)), "moves": ((0, 3_000), (1, 2_000), (0, 500)), "turned and back": ((0, 3_000), (3, 2_000), (0, 500))}
WHAT = ("", "fits", "REVISED", "NEW", "look", "FULL")


def one(a):
    way, life, seed, on = a
    L = G.bob(seed, way, on)
    for i, (h, n) in enumerate(LIVES[life]):
        L.go((h,), (0, 1, 2)[i] if life != "stays" else 0, n)
    return L.notes(), L.now()


if __name__ == "__main__":
    J = [(w, l, s, on) for on in (1, 0) for w in ("separate", "revise") for l in ("moves", "turned and back", "stays") for s in range(4000, 4006) if on or l == "turned and back"]
    with ProcessPoolExecutor(int(sys.argv[1]) if len(sys.argv) > 1 else 2) as ex:
        for j, (N, now) in zip(J, ex.map(one, J)):
            t, cut = N[:, 0], np.cumsum([0] + [n for _, n in LIVES[j[1]]])
            print(f"glance {j[3]} {j[0]:9s}{j[1]:16s}{j[2]}  rules {now[2]} places {now[3]} judged {now[4]:4d} | " + " | ".join((" ".join(f"{int(x[0] - a)}:{WHAT[x[1]]}{x[2]}" for x in N[(t >= a) & (t < b)][:9]) + (f" ... {((t >= a) & (t < b)).sum()} in all" if ((t >= a) & (t < b)).sum() > 9 else "")) or "-" for a, b in zip(cut, cut[1:])), flush=True)
