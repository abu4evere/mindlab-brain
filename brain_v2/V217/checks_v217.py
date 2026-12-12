"""V2-17 checks (before any data). python checks_v217.py [quick] -> PASS/FAIL per check and 'All: PASS'."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v217  # noqa: E402
import numpy as np  # noqa: E402
from v217 import v215, W, R3, w3m  # noqa: E402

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
    mem = v217.Mem()

    def lv(w):
        s, s_eff = mem.observe(w)
        return v217.lev(w, s_eff)
    a = trace(lv)
    b = trace(v215.levels)
    check("C1 zero memory = V2-15's brain, step by step", a == b, f"{a[1]} steps")


class Fake:
    def __init__(self, s):
        self.s, self.E, self.t = s, 100.0, 0

    def deficits(self):
        return self.s, 0.0

    def season(self):
        return 0.0

    def curiosity_level(self):
        return 0.0


def c2_td():
    """Constant deficit 0.5 -> V = 0.5 / (1 - 0.995) = 100 (traces constant too)."""
    p, f = v217.Mem(learn=True), Fake(0.5)
    for _ in range(300_000):
        p.observe(f)
        f.t += 1
    v = float(p.w @ v217.features(f, peek=True))
    check("C2 TD(0) learns the discounted hunger (target 100)", abs(v - 100.0) < 1.0, f"V {v:.2f}")


def c3_death():
    """Death pulls V toward s + 0.995 x 200 (about 199); a life that reaches its end leaves V alone."""
    p, f = v217.Mem(learn=True), Fake(1.0)
    p.observe(f)
    p.end_life(True)
    x = v217.features(f, peek=True)
    up = float(p.w @ x)
    q = v217.Mem(learn=True)
    q.observe(f)
    q.end_life(False)
    check("C3 death is the worst hunger; a cut life is not", up > 0 and float(q.w @ x) == 0.0,
          f"V after one death {up:.3f} (step toward 200)")


def c4_scale():
    m = v217.Mem(w=np.zeros(11), vbar=20.0)
    x = np.zeros(11)
    x[0] = 1.0
    m.w[0] = 110.0                                   # V 110, Vbar 20 -> (90) / (180) = 0.5
    h1 = m.h(x)
    m.w[0] = 10.0                                    # below the baseline -> 0
    h0 = m.h(x)
    m.w[0] = 500.0                                   # beyond the worst -> 1
    hc = m.h(x)
    check("C4 h = clip((V - Vbar) / (Vmax - Vbar), 0, 1)", abs(h1 - 0.5) < 1e-12 and h0 == 0.0 and hc == 1.0,
          f"{h1}, {h0}, {hc}")


def c5_traces():
    """Traces move once per step: a peek and a stored call at the same step agree; two calls do not double-move."""
    v215.configure(2, "W")
    land, R = W.make_land(996001), R3.regrowth()
    w = W.World(land, R)
    x0 = v217.features(w)
    w.step(4)
    pk = v217.features(w, peek=True)
    st = v217.features(w)
    st2 = v217.features(w)
    b = v217.body(w)
    want = x0[6:] + (b - x0[6:]) / 100.0
    check("C5 traces: one move per step; peek = stored", np.allclose(pk, st) and np.allclose(st, st2)
          and np.allclose(st[6:], want), "")


def c6_smoke(tmp):
    v217.OUT = tmp
    for arm in ("ANTIC2R", "ANTIC2-U"):
        v217.train(arm, 1, steps=3000)
    with np.load(tmp / "net_ANTIC2R_1.npz") as z:
        mw = z["mem_w"]
    v215.TEST_W = range(996001, 996003)
    v217.test("ANTIC2R", 1, "W")
    rows = [json.loads(x) for x in (tmp / "test" / "W_ANTIC2R_1.jsonl").read_text().splitlines()]
    v217.GATE_STEPS = 3000
    v215.PILOT_LANDS = range(999101, 999103)
    for world in ("W", "U"):
        v217.gate_train(1, world)
    v217.gate_eval(1)
    v217.gate_behave(1)
    ev = json.loads((tmp / "gate" / "eval_1.json").read_text())
    be = json.loads((tmp / "gate" / "behave_1.json").read_text())
    check("C6 train, test, gate run; the memory learns; records written",
          np.abs(mw).sum() > 0 and len(rows) == 2 and "h_by_phase" in rows[0] and "W" in ev and "clamped" in be,
          f"mem_w {np.round(mw, 3).tolist()[:6]}...; behave {be['plain']:.2f} -> {be['clamped']:.2f}")


if __name__ == "__main__":
    tmp = HERE / "_checks_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    try:
        c1_zero_memory()
        c2_td()
        c3_death()
        c4_scale()
        c5_traces()
        if "quick" not in sys.argv:
            c6_smoke(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("All: PASS" if all(RES) else "All: FAIL", f"({sum(RES)}/{len(RES)})")
