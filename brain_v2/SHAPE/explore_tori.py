"""Exploratory, for designing SHAPE-1b (16 Dec 2026; not data of any study; no brain is grown).
Wrap-around worlds (tori) of 2 to 5 dimensions at several sizes: how big must each be before a random walker dies as in
2D, and what does a planning step cost there? Per size, on 30 exploration lands (931001-931030, used by no study):
ORACLE and RANDOM survival, mean distance to the nearest food at the start, mean path (exact for a torus without
walls), and the time of one brain step (random starting weights, 30 rounds of planning).
  python explore_tori.py [PROCS]   -> output/explore_tori.json
"""
import json
import sys
import time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import lands  # noqa: E402

SIZES = {2: (14, 20, 28, 40), 3: (6, 8, 10, 13), 4: (4, 5, 6, 7), 5: (3, 4, 5, 6)}
EXPLORE = range(931001, 931031)


def name(d, L):
    return f"T{d}_{L}"


def torus(d, L):
    P = L ** d
    coords = np.stack(np.unravel_index(np.arange(P), (L,) * d), 1)
    idx = np.arange(P).reshape((L,) * d)
    adj = np.empty((P, 2 * d), np.int32)
    for ax in range(d):
        for s, step in enumerate((-1, 1)):
            c = coords.copy()
            c[:, ax] = (c[:, ax] + step) % L
            adj[:, 2 * ax + s] = idx[tuple(c.T)]
    dist = np.zeros((P, P), np.int16)
    for ax in range(d):
        a = np.abs(coords[:, None, ax] - coords[None, :, ax]).astype(np.int16)
        dist += np.minimum(a, L - a)
    return adj, dist


def setup():
    for d, Ls in SIZES.items():
        for L in Ls:
            lands.KINDS = lands.KINDS + (name(d, L),)


def run(cfg):
    d, L = cfg
    setup()
    k = name(d, L)
    adj, dist = torus(d, L)
    lands.GRAPHS[k], lands.DISTS[k] = adj, dist
    import shape1                                    # after the worlds exist (as explore_ring.py)
    tr = shape1.gc.Trainer(shape1.gc.init_params(1), K=30)
    out = {"d": d, "L": L, "places": L ** d, "mean_path": float(dist.mean() * len(dist) / (len(dist) - 1)),
           "diameter": int(dist.max())}
    for m in ("oracle", "random"):
        lv = shape1.lives(tr, k, EXPLORE, m)
        out[m] = float(np.mean([x["survived"] for x in lv]))
    fd = []
    for s in EXPLORE[:10]:
        Ld = lands.make_land(k, s)
        op = ~Ld["walls"]
        food = sorted({c for pc in Ld["patches"] for c in Ld["clus"][pc].tolist()})
        fd.append(float(np.min(np.stack([lands.bfs_dist(adj, f, op) for f in food]), 0)[op].mean()))
    out["food_dist"] = float(np.mean(fd))
    t0 = time.time()
    lv = shape1.lives(tr, k, EXPLORE[:2], "brain")
    steps = sum(x["t"] for x in lv)
    out["ms_per_brain_step"] = 1000 * (time.time() - t0) / max(1, steps)
    print(json.dumps(out), flush=True)
    return out


if __name__ == "__main__":
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    cfgs = sorted(((d, L) for d, Ls in SIZES.items() for L in Ls), key=lambda c: -c[1] ** c[0])
    with Pool(procs) as p:
        res = p.map(run, cfgs, chunksize=1)
    res.sort(key=lambda r: (r["d"], r["L"]))
    (HERE / "output" / "explore_tori.json").write_text(json.dumps(res, indent=1))
