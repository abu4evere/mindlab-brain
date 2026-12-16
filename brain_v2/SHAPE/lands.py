"""SHAPE-1 lands (questions.md, SHAPE1-frozen): the six worlds as graphs, and one land's layout from its seed.

Worlds: lattices "1D" 200; "2D" 14 x 14; "3D" 6^3; "4D" 4^4; "5D" 3^5 (straight links, 2d per place inside the box);
"IRR" about 200 places placed at random in the unit square, each linked to its 4 nearest (links made two-way), more
nearest-pair links added until connected. Places are numbered; each place's links are listed in a fixed slot order
(lattices: axis 0 down, axis 0 up, axis 1 down, ...; IRR: nearest first).
A land: about 10% of places are walls (redrawn until the open places connect); one shelter; three food patches, each
the first 4 open places of a breadth-first search from its centre (the "cluster"); a start place; each patch moves twice
per life at steps in [500, 2700] at least 400 apart (world3's rule); the relocation stream's seed. A patch may move to
any free cluster whose centre is at least 5 links from the old centre (links counted on the whole graph, walls
included) and that does not contain the agent.
  python lands.py stats     -> lands_stats.json (each world's places, links, diameter, path lengths, food distance)
"""
from __future__ import annotations

import json
import sys
from collections import deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SHAPE_SEED = 20261230
KINDS = ("1D", "2D", "3D", "4D", "5D", "IRR")
DIMS = {"1D": (200,), "2D": (14, 14), "3D": (6, 6, 6), "4D": (4, 4, 4, 4), "5D": (3, 3, 3, 3, 3)}
WALL_SHARE, IRR_P, IRR_K = 0.10, 200, 4
REL_LO, REL_HI, REL_GAP, REL_FAR = 500, 2700, 400, 5
PATCH = 4
TEST_LANDS = range(920001, 920051)
PILOT_LANDS = range(921001, 921051)


def train_land(seed, life):
    return 50_000_000 + 1000 * seed + life


def lattice(dims):
    """Adjacency (P, 2d) with -1 where the box ends."""
    P = int(np.prod(dims))
    d = len(dims)
    idx = np.arange(P).reshape(dims)
    adj = np.full((P, 2 * d), -1, np.int32)
    coords = np.stack(np.unravel_index(np.arange(P), dims), 1)
    for p in range(P):
        for ax in range(d):
            for s, step in enumerate((-1, 1)):
                c = coords[p].copy()
                c[ax] += step
                if 0 <= c[ax] < dims[ax]:
                    adj[p, 2 * ax + s] = idx[tuple(c)]
    return adj


def irregular(rng):
    pts = rng.random((IRR_P, 2))
    dd = np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
    np.fill_diagonal(dd, np.inf)
    nb = [set(np.argsort(dd[i])[:IRR_K].tolist()) for i in range(IRR_P)]
    for i in range(IRR_P):
        for j in list(nb[i]):
            nb[j].add(i)
    while True:                                   # join components by their nearest pair until connected
        comp = components(nb, np.ones(IRR_P, bool))
        if comp.max() == 0:
            break
        a = np.flatnonzero(comp == 0)
        b = np.flatnonzero(comp != 0)
        sub = dd[np.ix_(a, b)]
        i, j = np.unravel_index(np.argmin(sub), sub.shape)
        nb[a[i]].add(int(b[j]))
        nb[b[j]].add(int(a[i]))
    D = max(len(s) for s in nb)
    adj = np.full((IRR_P, D), -1, np.int32)
    for i in range(IRR_P):
        order = sorted(nb[i], key=lambda j: (dd[i, j], j))
        adj[i, :len(order)] = order
    return adj


def neighbours(adj, p):
    return [int(q) for q in adj[p] if q >= 0]


def components(nb, open_):
    """Component label per place (only open places; walls -1). nb: adjacency array or list of sets."""
    P = len(open_)
    lab = np.full(P, -1)
    k = 0
    for s in range(P):
        if not open_[s] or lab[s] >= 0:
            continue
        lab[s] = k
        q = deque([s])
        while q:
            c = q.popleft()
            for n in (nb[c] if isinstance(nb, list) else neighbours(nb, c)):
                if open_[n] and lab[n] < 0:
                    lab[n] = k
                    q.append(n)
        k += 1
    return lab


def bfs_dist(adj, src, open_=None):
    P = len(adj)
    dist = np.full(P, -1, np.int32)
    dist[src] = 0
    q = deque([src])
    while q:
        c = q.popleft()
        for n in neighbours(adj, c):
            if dist[n] < 0 and (open_ is None or open_[n]):
                dist[n] = dist[c] + 1
                q.append(n)
    return dist


def cluster(adj, walls, centre):
    """The first PATCH open places of a breadth-first search from centre (centre included), or None."""
    if walls[centre]:
        return None
    seen, out, q = {centre}, [], deque([centre])
    while q and len(out) < PATCH:
        c = q.popleft()
        out.append(c)
        for n in neighbours(adj, c):
            if n not in seen and not walls[n]:
                seen.add(n)
                q.append(n)
    return out if len(out) == PATCH else None


GRAPHS = {}
DISTS = {}


def graph(kind, rng=None):
    if kind == "IRR":
        return irregular(rng)
    if kind not in GRAPHS:
        GRAPHS[kind] = lattice(DIMS[kind])
    return GRAPHS[kind]


def make_land(kind, seed):
    rng = np.random.default_rng([SHAPE_SEED, KINDS.index(kind), seed])
    adj = graph(kind, rng)
    P = len(adj)
    nw = int(round(WALL_SHARE * P)) if kind != "1D" else 0      # 1D: any inner wall cuts the line (amendment A1)
    while True:
        walls = np.zeros(P, bool)
        walls[rng.choice(P, nw, replace=False)] = True
        if components(adj, ~walls).max() == 0:
            break
    open_cells = np.flatnonzero(~walls)
    shelter = int(open_cells[rng.integers(len(open_cells))])
    clus = np.full((P, PATCH), -1, np.int32)
    for c in range(P):
        cl = cluster(adj, walls, c)
        if cl is not None:
            clus[c] = cl
    taken = {shelter}
    patches = []
    for _ in range(3):
        cand = [c for c in range(P) if clus[c, 0] >= 0 and not (set(clus[c].tolist()) & taken)]
        c = cand[int(rng.integers(len(cand)))]
        patches.append(c)
        taken |= set(clus[c].tolist())
    free = [c for c in open_cells.tolist() if c not in taken]
    start = free[int(rng.integers(len(free)))]
    sched = []
    for i in range(3):
        while True:
            t1, t2 = sorted(int(t) for t in rng.integers(REL_LO, REL_HI + 1, size=2))
            if t2 - t1 >= REL_GAP:
                break
        sched += [(t1, i), (t2, i)]
    sched.sort()
    reloc_seed = int(rng.integers(0, 2**31 - 1))
    if kind != "IRR" and kind in DISTS:                                         # a lattice's distances never change
        dist = DISTS[kind]
    else:
        dist = np.stack([bfs_dist(adj, s) for s in range(P)]).astype(np.int16)  # whole graph, walls included
        if kind != "IRR":
            DISTS[kind] = dist
    return {"kind": kind, "seed": seed, "adj": adj, "walls": walls, "shelter": shelter, "patches": patches,
            "clus": clus, "start": start, "sched": sched, "reloc_seed": reloc_seed, "dist": dist}


def stats(kind, seeds=PILOT_LANDS):
    """Per world, over lands: places, open places, links per open place (open neighbours), diameter and mean path
    length on the open graph, mean distance from an open place to the nearest food at the start."""
    rows = []
    for s in seeds:
        L = make_land(kind, s)
        adj, walls = L["adj"], L["walls"]
        op = ~walls
        deg = [sum(1 for n in neighbours(adj, p) if op[n]) for p in np.flatnonzero(op)]
        dmat = np.stack([bfs_dist(adj, p, op) for p in np.flatnonzero(op)])[:, op]
        off = dmat[~np.eye(len(dmat), dtype=bool)]
        food = sorted({c for pc in L["patches"] for c in L["clus"][pc].tolist()})
        fd = np.min(np.stack([bfs_dist(adj, f, op) for f in food]), 0)[op]
        rows.append({"places": len(adj), "open": int(op.sum()), "deg": float(np.mean(deg)), "deg_sd": float(np.std(deg)),
                     "diam": int(off.max()), "mean_path": float(off.mean()), "food_dist": float(fd.mean())})
    keys = rows[0].keys()
    return {k: float(np.mean([r[k] for r in rows])) for k in keys}


if __name__ == "__main__":
    if sys.argv[1] == "stats":
        out = {k: stats(k) for k in KINDS}
        (HERE / "lands_stats.json").write_text(json.dumps(out, indent=1))
        for k, v in out.items():
            print(k, {a: round(b, 2) for a, b in v.items()})
