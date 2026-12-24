"""The lives and exams of one Bob in one arm, for the test "the fly's cells" (design/portable_brain/study_fly_cells_frozen.md).

today      the Bob we have
big        no cells, a wider middle layer in predictor and scorer: as many learned numbers as fly
all speak  200 random mixtures (tanh) behind his inner picture, all speak all the time
learned    139 mixtures that are learned like every other weight of the predictor: as many learned numbers as fly
fly        200 cells, each listens to 7 of the 24 numbers, fixed; only the strongest speak
one rule   today's Bob, life A with the same rule in both houses (a mark)
random     random moves

Life A: from birth in both houses in turn, one life here, one there, opposite rules. Life B: grows up at home, then lives in the other house with the other rule."""
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "wrong_rule"))
import mixing as M  # noqa: E402

X = M.X
HOME, OTHER, SAME = 0, X.T.TURNED, X.T.SAME
KINDS = {"today": "today", "big": "big", "all speak": "tanh", "learned": "learned", "fly": "fly", "one rule": "today", "random": "today"}
MARKS_A, GROW, MARKS_B = (3_000, 6_000, 10_000), 3_000, (0, 300, 1_000, 2_000, 3_000)
HUNGER, DIED, GOOD, BAD, STOOD = range(5)


def dice(L):
    """This one moves at random, in his life and in his exams, and learns nothing."""
    L.kind = "random"
    L.test_in(HOME)  # makes the copy who takes the exams
    g = np.random.default_rng([L.seed, 99])
    L.c.plan_fn = lambda *_: (int(g.integers(3)), 0)
    return L


def new(seed, arm):
    L = M.life(seed, KINDS[arm])
    return dice(L) if arm == "random" else L


def life_a(seed, arm):
    """steps (10,000 x 5) and exams (mark, house, room, (1 good 0 bad -1 none, steps))"""
    L, other, rows, ex, n = new(seed, arm), SAME if arm == "one rule" else OTHER, [], [], 0
    for m in MARKS_A:
        rows.append(L.go((HOME, other), 0, m - n))
        n = m
        ex.append([L.test_in(h) for h in (HOME, other)])
    return np.concatenate(rows), np.array(ex)


def life_b(seed, arm):
    """steps at home, steps there, exams (mark, house, room, 2), and the exam behind the other walls with his rule when grown up"""
    L = new(seed, arm)
    home, rows = L.go((HOME,), 0, GROW), []
    same, ex = L.test_in(SAME), [[L.test_in(h) for h in (HOME, OTHER)]]
    for a, b in zip(MARKS_B, MARKS_B[1:]):
        rows.append(L.go((OTHER,), 1, b - a))
        ex.append([L.test_in(h) for h in (HOME, OTHER)])
    return home, np.concatenate(rows), np.array(ex), same
