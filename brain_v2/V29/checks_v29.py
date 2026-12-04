"""V2-9 checks before data (questions.md, "Checks before data"). Each prints PASS/FAIL; the last line is All: PASS/FAIL.
Short runs on seed 1 into a scratch folder (not study data).
  python checks_v29.py
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v29  # noqa: E402
import numpy as np  # noqa: E402

SCR = HERE / "output_checks"
N = 3000
RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def fresh():
    shutil.rmtree(SCR, ignore_errors=True)
    SCR.mkdir()
    v29.OUT = SCR


def run(arm, steps=N, gate_g=None, lr0=None, bumps=True, yoked=None):
    """train() for a few steps, optionally forcing the gate's g or the base rate; returns the net's weights."""
    orig_g, orig_lr = v29.Gate.g, v29.B.LR
    if gate_g is not None:
        v29.Gate.g = lambda self, kind, x: gate_g
    if lr0 is not None:
        v29.B.LR = lr0
    orig_bump = v29.v28.make_bump_world
    if not bumps:
        v29.v28.make_bump_world = lambda base: base
    try:
        if yoked is not None:
            np.savez(SCR / "gate_STRESS-D_2.npz", mult=np.asarray(yoked, float))
        v29.train(arm, 1, steps)
    finally:
        v29.Gate.g, v29.B.LR = orig_g, orig_lr
        v29.v28.make_bump_world = orig_bump
    with np.load(SCR / f"net_{arm}_1.npz") as z:
        return {k: z[k].copy() for k in z.files}


def same(a, b):
    return all(np.array_equal(a[k], b[k]) for k in a)


def main():
    fresh()
    best = {k: v.copy() for k, v in v29.load_best(1).p.items()}
    # 1. g == 1 -> FREE bit for bit; rate 0 (and no bump lessons) -> FROZEN
    free = run("FREE")
    stress1 = run("STRESS-D", gate_g=1.0)
    check("1a STRESS-D with g = 1 equals FREE bit for bit", same(free, stress1))
    zero = run("FREE", lr0=0.0, bumps=False)
    check("1b learning rate 0, no bump lessons: the weights stay BEST's", same(zero, best))
    check("1c FREE's weights moved", not same(free, best))
    # 2. the gate: past only, the clip, the first segment
    g = v29.Gate("STRESS-D", 1)
    m0 = g.multiplier(5.0, 1.0)
    for _ in range(150):
        g.multiplier(1.0, 1.0)
    m_hi = g.multiplier(100.0, 1.0)
    g2 = v29.Gate("STRESS-D", 1)
    g2.past["D"] = [1.0] * 99 + [7.0]
    exp = 3.0 / np.mean([1.0] * 99 + [7.0])
    check("2a the first segment has g = 1 (no past)", m0 == 1.0)
    check("2b g is clipped at 4", m_hi == 4.0)
    check("2c g = this segment / the mean of the last 100 past segments (not including itself)",
          abs(g2.multiplier(3.0, 1.0) - exp) < 1e-12)
    log = json.loads((SCR / "trainlog_STRESS-D_1.json").read_text())
    check("2d a gated run's dose is logged", "dose" in log)
    # 3. the yoked sham applies the recorded sequence (seed 1 takes seed 2's), wrapping if it runs out
    seq = [0.5, 2.0, 1.5]
    run("SHAM-D", yoked=seq)
    with np.load(SCR / "gate_SHAM-D_1.npz") as z:
        mult = z["mult"]
    check("3 SHAM-D applies seed 2's recorded multipliers in order (wrapping)",
          np.allclose(mult, [seq[i % 3] for i in range(len(mult))]), f"{len(mult)} updates")
    # 4. H differs from home only in the energy cost: with the extra cost off, an H life equals a home life
    net = v29.load_best(1)
    v29.METAB["on"] = False
    v29.configure(1, "H")
    a = [v29.life_test(net, 1, ls) for ls in (900001, 900002)]
    v29.METAB["on"] = True
    v29.configure(1, "A")
    b = [v29.life_test(net, 1, ls) for ls in (900001, 900002)]
    v29.configure(1, "H")
    c = [v29.life_test(net, 1, ls) for ls in (900001, 900002)]
    check("4a H with the extra cost switched off = home, life for life", a == b, str(a))
    check("4b H with the extra cost is harder (shorter or equal lives)",
          all(x["lifespan"] <= y["lifespan"] for x, y in zip(c, b)), f"H {c} home {b}")
    # 5. determinism: the same run twice
    free2 = run("FREE")
    check("5 determinism: FREE twice, identical weights", same(free, free2))
    ok = all(RES)
    print(f"All: {'PASS' if ok else 'FAIL'} ({sum(RES)}/{len(RES)})")
    shutil.rmtree(SCR, ignore_errors=True)


if __name__ == "__main__":
    main()
