"""V2-33: an independent Python reference of the 1D eye's rule (questions.md, "The eye"), for the checks.

A ring of nr receptors; receptor k looks along angle 2*pi*k/nr (x to the right, y down the grid) from the centre of
Bob's cell. The ray goes cell by cell; it stops at the first opaque cell (never Bob's own) it enters within the fog,
reporting the entry distance and that cell's colour. At an exact corner crossing (both a vertical and a horizontal grid
line at once) it goes on diagonally unless both side cells are opaque: then it stops, reporting the side cell along x.
Written from the rule, not from the C++ (which walks the same grid traversal).
"""
from __future__ import annotations

import math

TOL = 1e-9


def cells_along(n, pos, k, nr, fog):
    """Every grid crossing of ray k from the centre of cell pos within distance fog, in order: tuples
    ('cell', c, t) for an ordinary entry, ('corner', (a, b, diag), t) at an exact corner crossing."""
    ang = 2.0 * math.pi * k / nr
    dx, dy = math.cos(ang), math.sin(ang)
    if abs(dx) < TOL:
        dx = 0.0
    if abs(dy) < TOL:
        dy = 0.0
    x0, y0 = pos % n + 0.5, pos // n + 0.5
    # all crossings with vertical lines x = integer and horizontal lines y = integer, by distance
    ev = []
    if dx:
        xs = range(int(math.floor(x0)) + 1, n + 1) if dx > 0 else range(int(math.floor(x0)), -1, -1)
        for gx in xs:
            t = (gx - x0) / dx
            if t > fog + TOL:
                break
            ev.append((t, "x"))
    if dy:
        ys = range(int(math.floor(y0)) + 1, n + 1) if dy > 0 else range(int(math.floor(y0)), -1, -1)
        for gy in ys:
            t = (gy - y0) / dy
            if t > fog + TOL:
                break
            ev.append((t, "y"))
    ev.sort()
    ix, iy = pos % n, pos // n
    sx = 1 if dx > 0 else (-1 if dx < 0 else 0)
    sy = 1 if dy > 0 else (-1 if dy < 0 else 0)
    out, i = [], 0
    while i < len(ev):
        t, kind = ev[i]
        if t > fog:
            break
        if i + 1 < len(ev) and abs(ev[i + 1][0] - t) < TOL and ev[i + 1][1] != kind:
            ax, by = ix + sx, iy + sy
            if not (0 <= ax < n and 0 <= by < n):
                break
            out.append(("corner", (iy * n + ax, by * n + ix, by * n + ax), t))
            ix, iy = ax, by
            i += 2
            continue
        if kind == "x":
            ix += sx
        else:
            iy += sy
        if not (0 <= ix < n and 0 <= iy < n):
            break
        out.append(("cell", iy * n + ix, t))
        i += 1
    return out


def look(n, pos, nr, fog, opaque, colour):
    """Receptors: list of (hit, dist, colour, corner) and, per receptor, the cells light passed and the hit cell."""
    rec, passed, hits = [], [], []
    for k in range(nr):
        r, p, h = (0, -1.0, 0, 0), [], None
        for kind, c, t in cells_along(n, pos, k, nr, fog):
            if kind == "corner":
                a, b, d = c
                if a != pos and b != pos and opaque(a) and opaque(b):
                    r, h = (1, t, colour(a), 1), a
                    break
                c = d
            if c != pos and opaque(c):
                r, h = (1, t, colour(c), 0), c
                break
            p.append(c)
        rec.append(r)
        passed.append(p)
        hits.append(h)
    return rec, passed, hits
