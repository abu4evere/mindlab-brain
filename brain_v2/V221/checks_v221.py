"""V2-21 checks before data (scratch output).  python checks_v221.py"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
import v221  # noqa: E402
from v221 import v215, v217, W, R3, w3m, N  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def states(brain, seed, world, n=60):
    """n states from the start of one life (map, levels, cell)."""
    v221.configure(seed, world)
    net, mem = v221.load(brain, seed)
    ls = v221.LANDS[world][0]
    w = W.World(W.make_land(ls), R3.regrowth())
    rng, rfx = np.random.default_rng(ls), w3m.Reflex()
    out = []
    while not w.done() and len(out) < n:
        if mem is not None:
            s, s_eff = mem.observe(w)
            lev = v217.lev(w, s_eff)
        else:
            lev = v215.levels(w)
        m, cell = w.obs_map(), w.pos
        out.append((m, lev, cell))
        w.step(rfx.act(w, net.act(m, lev, cell, rng)[0]))
    return net, out


def life(brain, seed, world, ls, read):
    """One life's moves, with or without the reader."""
    v221.configure(seed, world)
    net, mem = v221.load(brain, seed)
    w = W.World(W.make_land(ls), R3.regrowth())
    rng, rfx = np.random.default_rng(ls), w3m.Reflex()
    vrng = np.random.default_rng(7)
    moves, nq = [], 0
    while not w.done():
        if mem is not None:
            s, s_eff = mem.observe(w)
            h = mem.h(v217.features(w, peek=True))
            lev = v217.lev(w, s_eff)
        else:
            s, h, lev = float(w.deficits()[0]), 0.0, v215.levels(w)
        m, cell = w.obs_map(), w.pos
        q1b = brain == "ANTIC2R" and world == "W" and w.season() > 0 and s == 0.0 and h > 0.0
        if read and (w.t % v221.EVERY == 0 or q1b):
            v221.read_step(net, w, m, lev, cell, s, h, vrng, q1b)
            nq += q1b
        a = rfx.act(w, net.act(m, lev, cell, rng)[0])
        moves.append(a)
        w.step(a)
    return moves, int(w.t), nq


def main():
    # 1-2. the pieces sum to the planner's r; the variant code reproduces the brain's own policy
    worst_r, worst_p = 0.0, 0.0
    for brain, seed, world in (("FROZEN", 1, "W"), ("FREE", 2, "HOME"), ("ANTIC2R", 3, "W")):
        net, st = states(brain, seed, world)
        for m, lev, cell in st:
            fw = net.plan(m[None], np.asarray(lev, float)[None])
            pc, _ = v221.pieces(net, m, lev)
            worst_r = max(worst_r, float(np.abs(v221.total(pc) - fw[3][0]).max()))
            z, _ = net.head(fw, np.array([cell[1] * N + cell[0]]))
            e = np.exp(z[0] - z[0].max())
            worst_p = max(worst_p, float(np.abs(v221.policy(net, m, v221.total(pc), cell) - e / e.sum()).max()))
    check("1 the pieces sum to the planner's own wanting map", worst_r < 1e-9, f"max diff {worst_r:.1e}")
    check("2 the variant code with no change gives the brain's own policy", worst_p < 1e-9, f"max diff {worst_p:.1e}")
    # 3. the reader does not touch the brain or the world
    same = True
    for brain, seed, world in (("FROZEN", 1, "W"), ("ANTIC2R", 1, "W"), ("FREE", 3, "HOME")):
        ls = v221.LANDS[world][1]
        a, la, _ = life(brain, seed, world, ls, read=False)
        b, lb, nq = life(brain, seed, world, ls, read=True)
        same &= a == b and la == lb
    check("3 a read life and an unread life take identical moves", same)
    # 4. V2-17's saved test row reproduced (ANTIC2R seed 1, world W, first land), and the memory pulls in autumn
    v221.configure(1, "W")
    saved = [json.loads(x) for x in open(v217.OUT / "test" / "W_ANTIC2R_1.jsonl")]
    ls = v221.LANDS["W"][0]
    row = next(r for r in saved if r["land"] == ls)
    _, lifespan, _ = life("ANTIC2R", 1, "W", ls, read=False)
    nqs = sum(life("ANTIC2R", 1, "W", l, read=True)[2] for l in list(v221.LANDS["W"])[:3])
    check("4 V2-17's saved life reproduced; the memory alone pulls on some autumn steps (Q1b steps exist)",
          lifespan == row["lifespan"] and nqs > 0, f"lifespan {lifespan} vs saved {row['lifespan']}, Q1b steps {nqs}")
    # 5. HOME has no seasons; W has them
    v221.configure(1, "HOME")
    wh = W.World(W.make_land(993001), R3.regrowth())
    v221.configure(1, "W")
    ww = W.World(W.make_land(996001), R3.regrowth())
    check("5 HOME has no autumns or winters, W has both", not wh.auts and not wh.wins and ww.auts and ww.wins)
    # 6. a short real run writes one line per life with readings
    v221.OUT = HERE / "output_checks"
    shutil.rmtree(v221.OUT, ignore_errors=True)
    keep = v221.LANDS["W"]
    v221.LANDS["W"] = range(996001, 996003)
    v221.run("ANTIC2R", 2, "W")
    v221.LANDS["W"] = keep
    lines = [json.loads(x) for x in open(v221.OUT / "read" / "W_ANTIC2R_2.jsonl")]
    keys = set().union(*[set(s) for l in lines for s in l["steps"]])
    check("6 a run writes one line per life with Q1 and Q2 readings", len(lines) == 2 and {"fw", "c1", "tw", "tgt_need"} <= keys,
          f"{sum(len(l['steps']) for l in lines)} readings")
    shutil.rmtree(v221.OUT, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
