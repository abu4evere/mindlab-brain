"""Inside the old Bobs of look 40, "white", when they come home: how much of home is still among his 5,000 stored moments, and how often did he go back to it while he was away?   python diary.py
12 of the 24 (every second one), lived again without the exams, which change nothing in him."""
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import look40
import worm as W
from dial import by_dice

SEEDS = list(look40.SEEDS)[::2]


def one(seed):
    life, away = look40.Life(seed, "white"), by_dice(seed)[1]
    r = life.go(W.HOME, 6_000)
    before = np.asarray(life.ag.memory()[0]).copy()
    n = len(before)
    life.go(W.AWAY, away)
    m, _, kept = life.ag.memory()
    bites = np.flatnonzero(r[:, 2] + r[:, 3])                               # the steps at home with a bite, good or bad
    k = kept[:len(r)]
    again = (m[:n] - before).sum()
    return seed, away, kept[:n].sum(), kept[n:].sum(), 100 * k[bites].mean(), 100 * np.delete(k, bites).mean(), 100 * again / (16 * away), n


if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(one, SEEDS))
    print("Bob, steps away | moments of home he still has, of the other place | of his bites at home still there %, of the other moments of home % | share of all reliving away that went to home %")
    for r in sorted(R, key=lambda r: r[1]):
        print(f"{r[0]} {r[1]:5d} | {r[2]:5d} {r[3]:5d} | {r[4]:4.0f} {r[5]:4.0f} | {r[6]:4.0f}   ({r[7]} moments lived at home)")
    print("all:", " ".join(f"{x:.0f}" for x in np.mean([r[1:7] for r in R], 0)))
