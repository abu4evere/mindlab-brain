"""V2-25 mechanism measures (descriptive, not gated; questions.md secondaries). They depend only on each seed's codes
and the maps, not on learning, so they are measured on fixed maps: 5 home lands (910001-910005), random walks of
600 steps, a map every 10 steps; each map read as at home and with DARK's cue (never-seen cells' staleness 0).
Per seed (1-16) and code (FLY, RTOPK):
  union      share of the 1,800 units active somewhere on the map in one step (the map-wide union)
  overlap    per cell, the share of its 45 units kept when the cue is applied, over cells next to never-seen ground
             (the decision cells of DARK), and over all cells whose patch the cue changes
  dead       share of units never active over all maps; hub = share of units active in more than 20% of cells
  ties       share of cells whose 45th and 46th unit values are equal (FLY only)
  python mech_v225.py   -> output/mech.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v225  # noqa: E402
from v225 import np, W, R3  # noqa: E402

N = 15


def maps_of(seed):
    v225.configure("DENSE", seed, dark=False, bumps=False)
    out = []
    for ls in range(910001, 910006):
        w = W.World(W.make_land(ls), R3.regrowth())
        rng = np.random.default_rng([ls, 1])
        for t in range(600):
            if w.done():
                break
            if t % 10 == 0:
                m = w.obs_map().copy()
                out.append((m, ~w.m_seen.copy()))
            w.step(int(rng.integers(5)))
    return out


def ties(net, maps):
    n = t = 0
    for m, _ in maps:
        cols = np.pad(m, ((0, 0), (1, 1), (1, 1)))
        for y in range(N):
            for x in range(N):
                xv = np.append(cols[:, y:y + 3, x:x + 3].reshape(-1), 1.0)
                act = (net.pw * xv[net.pidx]).sum(1)
                s = np.sort(act)[::-1]
                t += s[44] == s[45]
                n += 1
    return t / n


def main():
    res = {}
    for code in ("FLY", "RTOPK"):
        rows = []
        for seed in range(1, 17):
            v225.ARM["name"] = code
            net = v225.CodedVIN(seed)
            maps = maps_of(seed)
            count = np.zeros(v225.M_UNITS)
            cells, union, ov_front, ov_all = 0, [], [], []
            for m, unseen in maps:
                dm = m.copy()
                dm[W.CH_UNC][unseen] = 0.0
                ih, _ = net.codes(np.ascontiguousarray(m[None], float))
                idk, _ = net.codes(np.ascontiguousarray(dm[None], float))
                ih, idk = ih[0], idk[0]
                union.append(len(np.unique(ih)) / v225.M_UNITS)
                np.add.at(count, ih.ravel(), 1)
                cells += N * N
                up = np.pad(unseen, 1)
                for c in range(N * N):
                    y, x = divmod(c, N)
                    if not up[y:y + 3, x:x + 3].any():
                        continue                      # the cue does not change this patch
                    o = len(set(ih[c]) & set(idk[c])) / v225.K_ACT
                    ov_all.append(o)
                    if not unseen[y, x]:
                        ov_front.append(o)            # a seen cell next to never-seen ground
            rows.append({"seed": seed, "union": float(np.mean(union)), "overlap_frontier": float(np.mean(ov_front)),
                         "overlap_changed": float(np.mean(ov_all)), "dead": float((count == 0).mean()),
                         "hub": float((count / cells > 0.2).mean()),
                         "ties": float(ties(net, maps[:6])) if code == "FLY" else None})
            print(code, json.dumps(rows[-1]), flush=True)
        res[code] = {k: float(np.mean([r[k] for r in rows])) for k in rows[0] if k not in ("seed", "ties")}
        if code == "FLY":
            res[code]["ties"] = float(np.mean([r["ties"] for r in rows]))
        res[code]["per_seed"] = rows
    (HERE / "output").mkdir(exist_ok=True)
    (HERE / "output" / "mech.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
