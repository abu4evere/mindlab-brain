"""V2-10's home bank (questions.md, V210-frozen): BEST seed s lives whole home lives, learning off, until >= 20,000
decisions are stored. Runs in Mind Lab's main Python (V2-9's world code).
  python v210_bank.py SEED   -> output/bank_home_{SEED}.npz
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
MIND = HERE.parents[1]
sys.path.insert(0, str(MIND / "brain_v2" / "V29"))
import v29  # noqa: E402  (V2-9's configure, load_best; W3r's chain)
import numpy as np  # noqa: E402
from v29 import W, R3, w3m  # noqa: E402

OUT = HERE / "output"
BANK_LANDS, BANK_MIN = 87_000_000, 20_000


def bank(seed):
    OUT.mkdir(exist_ok=True)
    net = v29.load_best(seed)
    v29.configure(seed, "home", bumps=False)
    rec = {k: [] for k in ("maps", "levels", "cells", "acts", "mu", "rews", "done", "life")}
    i, lives = 0, []
    while len(rec["acts"]) < BANK_MIN:
        i += 1
        ls = BANK_LANDS + 1000 * seed + i
        land, R = W.make_land(ls), R3.regrowth()
        rng = np.random.default_rng(ls)
        rfx = w3m.Reflex()
        w = W.World(land, R)
        n = 0
        while not w.done():
            m, lev, cell = w.obs_map(), R3.levels(w, "D3"), w.pos
            a_net, pi, _ = net.act(m, lev, cell, rng)
            a = rfx.act(w, a_net)
            d0 = w.drive()
            cur, _ = w.step(a)
            r = R3.reward("D3", d0, w.drive(), cur, w.dead)
            for k, x in (("maps", m), ("levels", lev), ("cells", cell), ("acts", a), ("mu", pi), ("rews", r),
                         ("done", False), ("life", i)):
                rec[k].append(x)
            n += 1
        rec["done"][-1] = True
        lives.append({"land": ls, "decisions": n, "survived": bool(not w.dead), "lifespan": int(w.t)})
    np.savez_compressed(OUT / f"bank_home_{seed}.npz",
                        maps=np.asarray(rec["maps"], np.float64), levels=np.asarray(rec["levels"], np.float64),
                        cells=np.asarray(rec["cells"], np.int64), acts=np.asarray(rec["acts"], np.int64),
                        mu=np.asarray(rec["mu"], np.float64), rews=np.asarray(rec["rews"], np.float64),
                        done=np.asarray(rec["done"], bool), life=np.asarray(rec["life"], np.int64))
    (OUT / f"bank_home_{seed}.json").write_text(json.dumps({"seed": seed, "lives": lives, "decisions": len(rec["acts"]),
                                                            "machine": v29.machine()}))
    print("bank", seed, len(rec["acts"]), "decisions", len(lives), "lives", flush=True)


if __name__ == "__main__":
    bank(int(sys.argv[1]))
