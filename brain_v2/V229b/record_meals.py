"""V2-29b stage 1, part 1: meal histories from V2-29's trained MEM brains (questions_draft.md, Stage 1).
  python record_meals.py D SEED     -> output/stage1/meals_{S|L}_{SEED}.json
Each life on the pilot lands 911001-911020 (used by no study): every bite (step, colour code, food: P poison, S safe,
O ordinary) and every sickness (step, count), with the life's colour codes. The brain lives as in V2-29's tests
(learning off, the table learning within the life by MEM's rule, no felt ledger).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V229"))
import v229  # noqa: E402
from v229 import v228, W, R3, w3m, np, c228, host  # noqa: E402

LANDS = range(911001, 911021)


def life(net, ls):
    w = W.World(W.make_land(ls), R3.regrowth())
    rng = np.random.default_rng(ls)
    rfx = w3m.Reflex()
    bites, sick = [], []
    c_ord = w.c_ord()
    while not w.done():
        a = rfx.act(w, net.act(w.obs_map(), v229.levels(w), w.pos, rng)[0])
        before = len(w.hist)
        bp, bs = w.bites_p, w.bites_s
        w.step(a)
        if len(w.hist) > before:
            t, c = w.hist[-1]
            food = "P" if w.bites_p > bp else ("S" if w.bites_s > bs else "O")
            bites.append([t, int(c), food])
        if w.harm_now > 0:
            sick.append([w.t, int(round(w.harm_now / v228.SICK["H"]))])
    return {"land": ls, "t": w.t, "survived": float(w.t >= W.LIFE and not w.dead), "c_poison": int(w.c_poison),
            "c_safe": int(w.c_safe), "c_ord": c_ord, "bites": bites, "sick": sick,
            "hurt_end": [w.hurt_of(w.c_poison), w.hurt_of(w.c_safe), w.hurt_of(c_ord)]}


def main(dl, seed):
    out = HERE / "output" / "stage1"
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"meals_{dl}_{seed}.json"
    if path.exists():
        return
    arm = f"MEM-{dl}"
    net = c228.load(HERE.parent / "V229" / "output" / "adult" / f"{arm}_{seed}.npz")
    v229.configure(arm, seed, bumps=False)
    lives = [life(net, ls) for ls in LANDS]
    path.write_text(json.dumps({"arm": arm, "seed": seed, "D": v228.SICK["D"], "H": v228.SICK["H"], "lives": lives,
                                "machine": host()}))
    print("recorded", arm, seed, flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
