"""CC2: an oracle ceiling for the hungry worlds (the creator's "ok", 10 Dec; follows CC1's findings).

ORACLE sees the true world (every full food cell now, the real walls and tiles, the shelter) and follows fixed rules:
  - rest: if tiredness >= 80 and energy >= 60, walk to the shelter and stay until tiredness is 0 (or energy < 50);
  - eat: otherwise walk the shortest true path to the nearest full food cell; when energy >= EMAX - 25 and standing
    next to nothing better, stay (to avoid wasting meals).
No reflexes (the oracle is the whole brain). It is the best forager we can write with full knowledge, not the optimum.
Same test lands as CC1 (H 997001-050, PN 995001-050); brain share = (Bob - RAND) / (ORACLE - RAND).
  python cc2.py  -> output/{H,PN}_ORACLE.jsonl, output/analysis_cc2.md"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import cc1  # noqa: E402
import numpy as np  # noqa: E402
from cc1 import W, R3, v29, v212, OUT, LANDS, SEEDS, BV2, share, by_land, bob_lands  # noqa: E402


class Oracle:
    def __init__(self):
        self.resting = False

    def act(self, w):
        passable = lambda c: not w.walls[c[1], c[0]]
        if self.resting and (w.F <= 0 or w.E < 50):
            self.resting = False
        if not self.resting and w.F >= 80 and w.E >= 60:
            self.resting = True
        if self.resting:
            if w.pos == w.shelter:
                return 4
            a = W.bfs_path(passable, w.pos, [w.shelter])
            if a is not None:
                return a
            self.resting = False
        full = [c for c in w.food if w.food_full(c)]
        if w.E >= W.EMAX - 25:
            return 4
        a = W.bfs_path(passable, w.pos, full) if full else None
        return 4 if a is None else a


def life(ls):
    land, R = W.make_land(ls), R3.regrowth()
    w = W.World(land, R)
    o = Oracle()
    meals = 0
    while not w.done():
        E0 = w.E
        w.step(o.act(w))
        if hasattr(w.mod, "buf"):
            w.mod.buf.clear()
        meals += w.E > E0 + 5
    return {"land": ls, "survived": float(w.t >= W.LIFE and not w.dead), "lifespan": int(w.t),
            "meals_per_100": 100.0 * meals / max(1, w.t)}


def main():
    for world in ("H", "PN"):
        if world == "H":
            v29.configure(1, "H", bumps=False)
        else:
            v212.configure(1, "PN", bumps=False)
        with open(OUT / f"{world}_ORACLE.jsonl", "w") as f:
            for ls in LANDS[world]:
                f.write(json.dumps(life(ls)) + "\n")
    L = ["# CC2: brain share against the ORACLE = (Bob - RAND) / (ORACLE - RAND), survival", "",
         "| world: Bob | Bob | RAND | ORACLE | brain share [95%] |", "|---|---|---|---|---|"]
    res = {}
    for world, bobs in (("H", {"BEST (frozen)": ("V29", "H_FROZEN_{s}.jsonl"), "FREE (adult learner)": ("V29", "H_FREE_{s}.jsonl")}),
                        ("PN", {"BEST (frozen)": ("V212", "PN_FROZEN_{s}.jsonl"), "STALE (adult learner)": ("V212", "PN_STALE_{s}.jsonl")})):
        orc = {ls: r["survived"] for ls, r in by_land(OUT / f"{world}_ORACLE.jsonl").items()}
        ra = {ls: r["survived"] for ls, r in by_land(OUT / f"{world}_RAND.jsonl").items()}
        for name, (study, pat) in bobs.items():
            r = share(bob_lands([BV2 / study / "output" / pat.format(s=s) for s in SEEDS]), ra, orc)
            res[f"{world}: {name}"] = r
            L.append(f"| {world}: {name} | {r['bob']:.3f} | {r['rand']:.3f} | {r['script']:.3f} | {r['share']:.2f} "
                     f"[{r['lo']:.2f}, {r['hi']:.2f}] |")
        o = list(by_land(OUT / f"{world}_ORACLE.jsonl").values())
        L.append(f"| {world}: ORACLE detail | lifespan {np.mean([x['lifespan'] for x in o]):.0f} | meals/100 "
                 f"{np.mean([x['meals_per_100'] for x in o]):.2f} | | |")
    (OUT / "analysis_cc2.json").write_text(json.dumps(res, indent=1))
    (OUT / "analysis_cc2.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
