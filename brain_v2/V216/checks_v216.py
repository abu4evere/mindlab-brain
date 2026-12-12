"""V2-16 checks (before any data). python checks_v216.py -> PASS/FAIL per check and 'All: PASS'."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v216  # noqa: E402
import numpy as np  # noqa: E402
from v216 import v215, W, R3, w3m  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {info}", flush=True)


def trace(levels_fn, seed=3, ls=996004, steps=700):
    v215.configure(seed, "W")
    net = v215.load_best(seed)
    land, R = W.make_land(ls), R3.regrowth()
    w, rng, rfx = W.World(land, R), np.random.default_rng(ls), w3m.Reflex()
    h = hashlib.sha256()
    for _ in range(steps):
        if w.done():
            break
        w.step(rfx.act(w, net.act(w.obs_map(), levels_fn(w), w.pos, rng)[0]))
        h.update(np.float64([w.E, w.F, w.pos[0], w.pos[1]]).tobytes())
    return h.hexdigest(), w.t


def c1_zero_memory():
    """A memory that has learned nothing (w = 0) leaves Bob exactly as V2-15's brain, step by step."""
    pred = v216.Pred()
    a = trace(lambda w: v216.levels(w, pred))
    b = trace(v215.levels)
    check("C1 zero memory = V2-15's brain, step by step", a == b, f"{a[1]} steps")


class Fake:
    def __init__(self, s):
        self.s, self.E = s, 100.0

    def deficits(self):
        return self.s, 0.0

    def season(self):
        return 0.0

    def curiosity_level(self):
        return 0.0


def c2_td():
    """TD(0) converges to the discounted sum: constant deficit 0.5 -> V = 0.5 / (1 - 0.995) = 100."""
    p = v216.Pred(learn=True)
    f = Fake(0.5)
    for _ in range(300_000):            # the error shrinks by about 6e-5 a step: slow by design
        p.observe(f)
    v = float(p.w @ v216.Pred.features(f)[0])
    check("C2 TD(0) learns the discounted hunger (target 100)", abs(v - 100.0) < 1.0, f"V {v:.2f}, Vbar {p.vbar:.2f}")


def c3_baseline_and_feel():
    p = v216.Pred(w=np.zeros(6), vbar=50.0)
    x = np.array([1.0, 0, 0, 0, 1.0, 0])
    p.w[4] = 150.0                                   # V = 150 with a = 1, Vbar 50 -> h = 0.005 * 100 = 0.5
    h1 = p.h(x)
    p.w[4] = 20.0                                    # below the baseline -> nothing felt
    h0 = p.h(x)
    check("C3 only more-than-usual expected hunger is felt", abs(h1 - 0.5) < 1e-12 and h0 == 0.0, f"{h1}, {h0}")


def c4_same_r3():
    sys.path.insert(0, str(v216.MIND / "brain_v2" / "V27"))
    import v27
    check("C4 the battery reads levels through the same module the patch replaces", v27.R3 is R3 and
          v27.w3i.R3 is R3 if hasattr(v27.w3i, "R3") else v27.R3 is R3)


def c5_smoke(tmp):
    v216.OUT = tmp
    for arm in ("ANTIC", "ANTIC-U"):
        v216.train(arm, 1, steps=3000)
    with np.load(tmp / "net_ANTIC_1.npz") as z:
        pw, vb = z["pred_w"], float(z["pred_vbar"])
    v215.TEST_W = range(996001, 996003)
    for world in ("W", "AO"):
        v216.test("ANTIC", 1, world)
    rows = [json.loads(x) for x in (tmp / "test" / "W_ANTIC_1.jsonl").read_text().splitlines()]
    log = json.loads((tmp / "trainlog_ANTIC-U_1.json").read_text())
    check("C5 training and tests run; the memory learns; records written",
          np.abs(pw).sum() > 0 and len(rows) == 2 and "h_pre" in rows[0] and log["world"] == "U",
          f"pred_w {np.round(pw, 3).tolist()}, Vbar {vb:.3f}")


if __name__ == "__main__":
    tmp = HERE / "_checks_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    try:
        c1_zero_memory()
        c2_td()
        c3_baseline_and_feel()
        c4_same_r3()
        if "quick" not in sys.argv:
            c5_smoke(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("All: PASS" if all(RES) else "All: FAIL", f"({sum(RES)}/{len(RES)})")
