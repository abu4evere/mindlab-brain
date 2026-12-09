"""Inside Bob for V2-12 (read-only): record one test life of a V2-12 brain in the PN world, every step's inside.
  python inside_v212.py ARM SEED LAND   -> viewer/inside/v212_{ARM}_{SEED}_{LAND}.json
Same life loop as v212.life_test (the test generator, the reflexes on, no learning)."""
from __future__ import annotations

import json
import string
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "brain_v2" / "V212"))
import v212  # noqa: E402
import numpy as np  # noqa: E402
from v212 import W, R3, w3m, w3r  # noqa: E402

DIG = string.digits + string.ascii_lowercase
NAMES = ["north", "south", "east", "west", "stay"]


def main(arm, seed, ls):
    net = v212.load(arm, seed)
    v212.configure(seed, "PN", bumps=False)
    land, R = W.make_land(ls), R3.regrowth()
    rng, rfx = np.random.default_rng(ls), w3m.Reflex()
    w = W.World(land, R)
    lay = w.lay
    wall, food, shel = (w3r.code_of(r) for r in w.codes())
    kinds = {lay["pc"]: "puzzle", lay["nc"]: "noise", wall: "wall", food: "food", shel: "shelter"}
    N, steps = W.N, []
    while not w.done():
        m, lev = w.obs_map(), R3.levels(w, "D3")
        fw = net.plan(m[None], np.asarray(lev, float)[None])
        v = fw[9].reshape(N, N)
        mine, pi, val = net.act(m, lev, w.pos, rng)
        a = rfx.act(w, mine)
        tgt = None
        if a != 4:
            dx, dy = W.MOVES[a]
            tgt = (w.pos[0] + dx, w.pos[1] + dy)
        kind = ("puzzle" if tgt in lay["puz"] else "noise" if tgt in lay["noise"] else
                "wall" if tgt is not None and land["walls"][tgt[1], tgt[0]] else "open") if tgt else "stay"
        p = w.mod.pred()
        here = w.pos
        E0 = w.E
        w.step(a)
        w.mod.buf.clear()
        steps.append({"t": w.t, "p": list(here), "E": round(E0, 1), "F": round(w.F, 1), "mine": NAMES[int(mine)],
                      "did": NAMES[int(a)], "led": bool(a != mine or rfx.on or getattr(rfx, "hungry", False)),
                      "into": kind, "moved": w.pos != here, "lev": [round(float(x), 3) for x in lev],
                      "pi": {NAMES[i]: round(float(x), 3) for i, x in enumerate(pi) if x > 0.03},
                      "value_here": round(float(val), 3),
                      "blocked_belief": {kinds.get(c, str(c)): round(float(p[c, 0]), 2) for c in kinds},
                      "fed_belief_food": round(float(p[food, 1]), 2)})
    out = {"arm": arm, "seed": seed, "land": ls, "lifespan": w.t, "dead": w.dead, "colours": {v_: k for k, v_ in kinds.items()},
           "puzzle_cells": sorted(lay["puz"]), "noise_cells": sorted(lay["noise"]), "steps": steps}
    path = ROOT / "viewer" / "inside" / f"v212_{arm}_{seed}_{ls}.json"
    path.write_text(json.dumps(out, separators=(",", ":")))
    tries = {k: sum(s["into"] == k for s in steps) for k in ("puzzle", "noise", "wall")}
    print(arm, seed, ls, "lifespan", w.t, "dead" if w.dead else "survived", "tries", tries,
          "reflex-led", sum(s["led"] for s in steps))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
