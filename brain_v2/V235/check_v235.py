"""V2-35 build checks:  python check_v235.py [STEPS]
1 every new switch off: an old-style adult training (V2-17's felt forecast, season sense, 3 x 3 view, reflexes) equals
  the build before V2-35 (tag V234-done) bit for bit (brain, forecast weights, onset energies).
2 no season sense in Bob: with the light off, moving the calendar's autumns (the season clock) changes nothing in a
  V2-35 training (FELT) by one bit.
3 the light: in W the eye's reach follows 5 -> 3 over the fade, 3 in winter, 5 otherwise, exactly.
4 the forecast's inputs hold no world truth: the kind memory overwritten with noise changes nothing (V2-34's swap check).
5 PREDICT's fourth level is the forecast (and FREE's is 0).
6 determinism: a V2-35 FELT training twice.
"""
from __future__ import annotations

import ctypes
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SCR = HERE / "output" / "checks"
RES, LOG = [], []


def check(name, ok, info=""):
    RES.append(bool(ok))
    LOG.append(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""))
    print(LOG[-1], flush=True)


def prev_fast():
    d = SCR / "prev"
    if not any((d / "fast").glob("libbobcore.*")):
        d.mkdir(parents=True, exist_ok=True)
        tar = subprocess.run(["git", "-C", str(HERE.parents[1]), "archive", "V234-done", "fast/*.cpp", "fast/*.hpp",
                              "fast/*.py"], capture_output=True, check=True).stdout
        tarfile.open(fileobj=io.BytesIO(tar)).extractall(d)
        subprocess.run([sys.executable, str(d / "fast" / "build.py")], check=True, capture_output=True)
    return d / "fast"


OLD = r"""
import sys, json, numpy as np
sys.path.insert(0, r'{fast}')
sys.path.insert(0, r'{v215}')
import v215, lifecore, brain_mv
from v215 import W, R3
v215.SEASON['L'] = 165
v215.configure(1, 'W', bumps=True)
net = brain_mv.MoveVIN.__new__(brain_mv.MoveVIN)
with np.load(r'{clean}') as z:
    net.p = {{k: z[k].copy() for k in z.files}}
net.fixed_map, net.frozen = False, set()
na = v215.with_season(net)
tr = lifecore.Trainer(na, np.zeros(16), 0.0, (30.0, 100.0), 0.7, np.random.default_rng(3), {steps}, mem_learn=True, hurts=True, bumps=True)
life, total = 0, 0
while total < {steps}:
    life += 1
    pw = W.World(W.make_land(v215.TRAIN_LIVES + 1000 + life), R3.regrowth())
    tr.start(pw)
    tr.run()
    mw, info, onset = tr.get(na)
    total = int(info[1])
np.savez(r'{out}', **na.p, mw=mw, onset=np.asarray(onset, float))
"""


def old_run(fast, out, steps):
    code = OLD.format(fast=fast, v215=HERE.parent / "V215", clean=HERE.parent / "V234" / "output" / "child" / "CLEAN_CS_1.npz",
                      steps=steps, out=out)
    subprocess.run([sys.executable, "-c", code], check=True)
    with np.load(out) as z:
        return {k: z[k].copy() for k in z.files}


def same(a, b):
    return a.keys() == b.keys() and all(np.array_equal(a[k], b[k]) for k in a)


def c1(steps):
    a = old_run(prev_fast(), SCR / "c1_prev.npz", steps)
    b = old_run(HERE.parents[1] / "fast", SCR / "c1_new.npz", steps)
    check("1 every new switch off equals the build before V2-35 (old-style adult training)", same(a, b),
          f"{steps:,} steps, {len(a['onset'])} winter onsets")


sys.path.insert(0, str(HERE))
import v235  # noqa: E402
from v235 import W, R3, lib, v215  # noqa: E402


def v235_run(arm, steps, schedule=None, light=True, noise=False, seed=1):
    v235.L_WINTER["L"] = 165
    if schedule is not None:
        v215.schedule = schedule
    v235.configure(seed, "W", bumps=True)
    net = v235.clean_net(seed, arm)
    tr = v235.trainer(net, arm, np.random.default_rng(5), steps)
    if not light:
        lib.tr_set_v235(tr.h, 1, 1, v235.flags(arm)[2], 0, 0.97)
    if noise:
        lib.tr_set_clean(tr.h, 1, 0, 0, 0, 1)
    life, total = 0, 0
    while total < steps:
        life += 1
        pw = W.World(W.make_land(v215.TRAIN_LIVES + 2000 + life), R3.regrowth())
        tr.start(pw)
        tr.run()
        mw, info, onset = tr.get(net)
        total = int(info[1])
    v215.schedule = v235.schedule
    return {**{k: x.copy() for k, x in net.p.items()}, "mw": mw.copy(), "onset": np.asarray(onset, float)}


def c2(steps):
    def moved(ls, world, L, probe=None):
        auts, wins = v235.schedule(ls, world, L, probe)
        r = np.random.default_rng([int(ls), 99])
        return sorted(int(r.integers(0, W.LIFE - v215.AUT + 1)) for _ in auts), wins
    a = v235_run("FELT", steps, light=False)
    b = v235_run("FELT", steps, schedule=moved, light=False)
    check("2 no season sense in Bob: moving the autumns (light off) changes nothing in a FELT training", same(a, b),
          f"{steps:,} steps")


def c3():
    v235.L_WINTER["L"] = 165
    v235.configure(1, "W")
    tr = v235.trainer(v235.clean_net(1, "FREE"), "FREE", np.random.default_rng(1), 1, learn=False)
    pw = W.World(W.make_land(996001), R3.regrowth())
    tr.start(pw)
    auts, wins, L = list(pw.auts), list(pw.wins), int(pw.L)
    bad, n, o = 0, 0, np.zeros(4)
    rest = ctypes.c_int(0)
    nf = nw = 0
    for _ in range(W.LIFE):
        s = tr.state()
        if s[4] or s[0] >= W.LIFE:
            break
        t = int(s[0])
        lib.tr_light(tr.h, o.ctypes.data)
        if any(w0 <= t < w0 + L for w0 in wins):
            want = 3.0
            nw += 1
        else:
            want = 5.0
            for a0 in auts:
                if a0 <= t < a0 + v215.AUT:
                    want = 5.0 - 2.0 * (t - a0 + 1) / v215.AUT
                    nf += 1
        bad += abs(o[0] - want) > 1e-12
        n += 1
        tr.step(lib.tr_script_act(tr.h, 1, ctypes.byref(rest)))
    check("3 the light follows the calendar (5 -> 3 over the fade, 3 in winter, 5 otherwise)", bad == 0 and nf >= 100 and nw >= 50,
          f"{n} steps checked ({nf} in a fade, {nw} in winter), {bad} wrong")


def c4(steps):
    a = v235_run("FELT", steps)
    b = v235_run("FELT", steps, noise=True)
    check("4 the kind memory overwritten with noise changes nothing (the forecast holds no world truth)", same(a, b),
          f"{steps:,} steps")
    return a


def c5():
    v235.L_WINTER["L"] = 165
    out = {}
    for arm in ("FREE", "PREDICT", "FELT-BODY"):
        v235.configure(1, "W")
        mw = np.linspace(0.1, 1.0, 19)
        tr = v235.trainer(v235.clean_net(1, arm), arm, np.random.default_rng(1), 1, learn=False, mem_w=mw, vbar=0.0)
        pw = W.World(W.make_land(996002), R3.regrowth())
        tr.start(pw)
        o = np.zeros(4)
        lv4, hit = [], []
        for _ in range(300):
            tr.step(4)
            lib.tr_light(tr.h, o.ctypes.data)
            lv4.append(o[3]); hit.append(o[1])
        out[arm] = (float(np.max(np.abs(lv4))), float(np.mean(hit)))
    ok = out["FREE"][0] == 0.0 and out["PREDICT"][0] > 0.0
    check("5 PREDICT's fourth level is the forecast, FREE's is 0", ok, json.dumps(out))


def c6(steps, a):
    b = v235_run("FELT", steps)
    check("6 determinism: a V2-35 FELT training twice", same(a, b), f"{steps:,} steps")


if __name__ == "__main__":
    steps = int(sys.argv[1]) if len(sys.argv) > 1 else 30_000
    SCR.mkdir(parents=True, exist_ok=True)
    c1(steps)
    c2(steps)
    c3()
    a = c4(steps)
    c5()
    c6(steps, a)
    host = v235.host()
    print(f"{sum(RES)}/{len(RES)} checks pass on {host}")
    (HERE / f"checks_v235_{host}.log").write_text("\n".join(LOG + [f"{sum(RES)}/{len(RES)} pass"]) + "\n")
