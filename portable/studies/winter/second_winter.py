"""The second count of the winter copy, written before the first life and without the first one's code: the same lines, other ways (loops and a table of moments; the interval by leaving signs to chance: all 2^8 ways of turning the lands' signs).
  python second_winter.py folder"""
import sys
from itertools import product
from pathlib import Path

import numpy as np

root, YEAR = Path(sys.argv[1]), 800


def chance(v):
    """How often of all ways of turning signs the mean is at least as large as the one seen (one-sided; 0.025 is the line)."""
    v = [x for x in v if x == x]
    if not v:
        return float("nan"), float("nan")
    m = sum(v) / len(v)
    w = [sum(a * b for a, b in zip(v, s)) / len(v) for s in product((1, -1), repeat=len(v))]
    return m, sum(x >= m - 1e-9 for x in w) / len(w)


def table(p):
    """name -> list of (time, age, fat, hunger lately, good taken minus bad taken when full, of 100)"""
    out = {}
    for row in np.load(p)["exams"].tolist():
        out.setdefault(int(row[1]), []).append((int(row[0]), row[2], row[3], row[4], (row[5] - row[8]) / 12 * 100))
    return out


for who in sorted(p.name for p in root.iterdir() if p.is_dir()):
    T = {law: {int(p.stem): table(p) for p in sorted((root / who / law).glob("[0-9]*.npz")) if ".part" not in p.name} for law in ("old", "new", "still")}
    lands = sorted(set(T["old"]) & set(T["new"]) & set(T["still"]))
    late, rise, sea = {l: {} for l in T}, {l: {} for l in T}, {l: {} for l in T}
    for law in T:
        for s in lands:
            a, b, c = [], [], []
            for rows in T[law][s].values():
                o, y = [r[4] for r in rows if r[1] >= 2000], [r[4] for r in rows if 200 <= r[1] <= 600]
                if o:
                    a.append(sum(o) / len(o))
                    if y:
                        b.append(a[-1] - sum(y) / len(y))
                when = {r[0]: r[4] for r in rows if r[1] >= 1000}
                for t, v in when.items():
                    if t % YEAR == 600:
                        n = [when[u] for u in (t - 400, t + 400) if u in when]
                        if n:
                            c.append(sum(n) / len(n) - v)
            late[law][s], rise[law][s], sea[law][s] = (sum(x) / len(x) if x else float("nan") for x in (a, b, c))
    d = lambda X, p, q: [X[p][s] - X[q][s] for s in lands]
    f = lambda v: "%+.0f (chance %.3f)" % chance(v)
    print(f"{who:8s} {len(lands)} lands | FIRST new minus old {f(d(late, 'new', 'old'))}, risen {f(d(rise, 'new', 'old'))} | SECOND autumn minus spring {f(list(sea['new'].values()))}, more than without seasons {f(d(sea, 'new', 'still'))}")
