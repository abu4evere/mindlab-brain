"""V2-30e: mixed food (questions.md, V230e-frozen).

V2-30d's world plus a fast bad food (fast/adult.cpp, ad_set_bad): its own 2 x 2 patch and colour, +30 at the bite and
harm H one step after it. Placed after the other patches with its own random stream, so each land's walls, ordinary,
safe and poison food are exactly V2-30d's. Arms (S = poison delay 14, L = 42), all trained in MIX:
  HAZ-S / HAZ-L       HAZ's memory, no blame, no caution
  MEAN-S / MEAN-L     + blame on the map (V2-30c)
  WARY-S / WARY-L     + the fading caution with new food (V2-30d; pi learned)
  SURE-S / SURE-L     SURE's blame on the bite move (V2-30b; a diagnostic)
  python v230e.py job WARY-S 1    adult phase (1M) and tests -> output/adult, output/test
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "V230d"))
import v230d  # noqa: E402  (patches v229 with HAZ, the blame arms and WARY)
from v230d import v230, v229, v228, W, np  # noqa: E402
import adultcore  # noqa: E402

v228.OUT = HERE / "output"                      # output/pilot/choice.json: V2-28b's (D 14 / 42, H 50), copied
SEED0 = v228.SEED0
_classes = {}


def mixify(cls):
    """The world class with the bad food's cells and colour added (none when the world has no new foods)."""
    if cls in _classes:
        return _classes[cls]

    class Mix(cls):
        def __init__(self, land, R):
            super().__init__(land, R)
            self.bad_cells, self.c_bad = set(), -1
            if not v228.SICK["new"]:
                return
            rng = np.random.default_rng([SEED0, int(land["seed"]), 9])
            taken = ({land["shelter"]} | {c for p in land["patches"] for c in W.block_cells(p)}
                     | set(self.safe_cells) | set(self.poison_cells))
            cand = [c for c in W._blocks(land["walls"], taken) if not ({land["start"]} & set(W.block_cells(c)))]
            self.bad_cells = set(W.block_cells(cand[int(rng.integers(len(cand)))]))
            free = [c for c in v228.FREE_CODES if c not in (self.c_safe, self.c_poison)]
            self.c_bad = int(free[int(rng.integers(len(free)))])

    Mix.__name__ = "Mix" + cls.__name__
    _classes[cls] = Mix
    return Mix


_v230d_configure = v229.configure


def configure(arm, seed, bumps):
    _v230d_configure(arm, seed, bumps)
    W.World = mixify(W.World)


v229.configure = configure
_start = adultcore.Adult.start


def start(self, pw, sick_on=True):
    _start(self, pw, sick_on)
    if getattr(pw, "bad_cells", None):
        self.set_bad(pw.bad_cells, pw.c_bad)


adultcore.Adult.start = start
_test_lives = v229.test_lives                     # v230d's


def test_lives(A, lands, safe_mode=False, sick_on=True):
    out = []
    for ls in lands:
        r = _test_lives(A, [ls], safe_mode, sick_on)[0]
        r.update(A.v230e_stats()[0])
        out.append(r)
    return out


v229.test_lives = test_lives


def adult_c(arm, seed, steps=v228.ADULT_STEPS, out=None):
    """v230d.adult_c (WARY learns pi at each finished life), plus the cross-blame record in the log."""
    out = Path(out or v228.OUT / "adult")
    out.mkdir(parents=True, exist_ok=True)
    if (out / f"{arm}_{seed}.npz").exists():
        return None
    kind = arm.split("-")[0]
    v230d.WARY["pi"] = 0.0
    net = v228.home_brain(seed)
    A = v229.new_adult(net, arm, seed, np.random.default_rng([v228.SEED0, seed, 7]), steps, True)
    total, life, bp, bs, t0, log, nxt, pis = 0, 0, 0, 0, time.time(), [], v229.CURVE, []
    while total < steps:
        life += 1
        pis.append(A.wary_state()["pi"])
        pw = W.World(W.make_land(v228.ADULT_LANDS + 1000 * seed + life), v228.R3.regrowth())
        A.start(pw, sick_on=True)
        A.run()
        if kind == "WARY":
            A.wary_life_end()
        info = A.get()
        total = int(info[0])
        bp += int(info[7])
        bs += int(info[8])
        if total >= nxt or total >= steps:
            A.get(net)
            log.append({"step": total, "life": life, "bites_p": bp, "bites_s": bs, "seconds": round(time.time() - t0),
                        "pi": A.wary_state()["pi"], "blame": A.v230_stats()[1], "xblame": A.v230e_stats()[1],
                        "hurt_w": v230.hurt_weights(net)})
            print(json.dumps({k: v for k, v in log[-1].items() if k not in ("hurt_w", "xblame")}), flush=True)
            while nxt <= total:
                nxt += v229.CURVE
    A.get(net)
    np.savez(out / f"{arm}_{seed}.npz", **net.p)
    (out / f"trainlog_{arm}_{seed}.json").write_text(json.dumps({
        "log": log, "lives": life, "D": v228.SICK["D"], "H": v228.SICK["H"], "blame": v230.BLAME["mode"],
        "wary": v230d.WARY["mode"], "pi_life": pis, "pi_final": A.wary_state()["pi"], "machine": v228.host(),
        "engine": "C++", "world": "MIX"}))
    print("adult done", arm, seed, flush=True)
    return net


def job(arm, seed):
    adult_c(arm, seed)
    v230d.test(arm, seed)                         # pi frozen at the brain's final value (WARY); others pi 0
    print("job done", arm, seed, flush=True)


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "job":
        job(a[2], int(a[3]))
