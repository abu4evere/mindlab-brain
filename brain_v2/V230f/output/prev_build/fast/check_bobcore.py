"""Step 1 checks: the C++ planner (bobcore) against the Python one (python check_bobcore.py).
1 plan: r, p, q, v and every round's argmax, on real maps from BEST's lives and on random maps, T = 1 and T = 64
2 backprop: every gradient, T = 64 with repeated rows (as the A2C update)
3 the whole V2-17 training (V2-23's ONE arm), 20,000 steps, Python vs C++: the same lives and the same weights
4 speed
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
MIND = HERE.parent
sys.path.insert(0, str(MIND / "brain_v2" / "V223"))
import v223  # noqa: E402
from v223 import v215, W, R3  # noqa: E402
from v217 import w3m  # noqa: E402
import bobcore  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def real_maps(seed, n):
    """Maps and levels BEST sees living whole lives in world W (land 999101 on)."""
    v215.configure(seed, "W")
    net = v215.load_best(seed)
    rng, rfx, out, land = np.random.default_rng(1), w3m.Reflex(), [], 999101
    while len(out) < n:
        w = W.World(W.make_land(land), R3.regrowth())
        while not w.done() and len(out) < n:
            m, lv = w.obs_map(), v215.levels(w)
            out.append((m, np.asarray(lv, float), w.pos))
            w.step(rfx.act(w, net.act(m, lv, w.pos, rng)[0]))
        land += 1
    return net, out


def both(net, maps, levels):
    bobcore.uninstall()
    a = net.plan(maps, levels)
    bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
    b = net.plan(maps, levels)
    return a, b


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    rng = np.random.default_rng(0)
    # 1. plan
    worst, am_bad, am_tot, am_gap, nets = {"r": 0, "pas": 0, "q": 0, "v": 0}, 0, 0, [], []
    for seed in (1, 2, 3):
        net, rows = real_maps(seed, 400)
        net.p["Wa"] = rng.normal(0, 0.3, net.p["Wa"].shape)          # exercise the season weight too
        nets.append((net, rows))
        batches = [(np.array([m]), np.array([lv])) for m, lv, _ in rows[:200]]
        batches += [(np.array([m for m, _, _ in rows[i:i + 64]]), np.array([lv for _, lv, _ in rows[i:i + 64]]))
                    for i in (200, 264, 336)]
        batches += [(rng.random((64, 5, 15, 15)), rng.random((64, 4)))]
        for maps, lv in batches:
            a, b = both(net, maps, lv)
            for k, i in (("r", 3), ("pas", 4), ("q", 8), ("v", 9)):
                worst[k] = max(worst[k], float(np.abs(np.asarray(a[i]) - np.asarray(b[i])).max()))
            for k, (vk, mk, amk) in enumerate(a[7]):
                qk = np.array([a[6] * x + a[3] for x in mk])            # Python's q in round k
                diff = amk != b[7][5][k]
                am_tot += amk.size
                am_bad += int(diff.sum())
                if diff.any():                                           # how far apart were the two choices?
                    qa = np.take_along_axis(qk, amk[None], 0)[0]
                    qb = np.take_along_axis(qk, b[7][5][k][None].astype(np.int64), 0)[0]
                    am_gap.append(float(np.abs(qa - qb)[diff].max()))
    tol = max(worst.values())
    gap = max(am_gap) if am_gap else 0.0
    check("1 plan: r, p, q, v agree to 1e-9; the chosen move differs only at ties (the two moves' values within 1e-9)",
          tol < 1e-9 and gap < 1e-9, f"max diffs { {k: f'{x:.1e}' for k, x in worst.items()} }; "
                                     f"choices differing {am_bad} of {am_tot}, largest value gap between them {gap:.1e}")
    # 2. backprop
    rel = 0.0
    for net, rows in nets:
        for i in (0, 100, 300):
            maps = np.array([m for m, _, _ in rows[i:i + 64]])
            lv = np.array([l for _, l, _ in rows[i:i + 64]])
            cells = np.array([t * 225 + pos[1] * 15 + pos[0] for t, (_, _, pos) in enumerate(rows[i:i + 64])])
            cells = np.concatenate([cells, cells[:8]])                  # repeated rows, as add.at must handle
            dl, dv = rng.normal(0, 1, (len(cells), 5)), rng.normal(0, 1, len(cells))
            bobcore.uninstall()
            ga = net.backprop(net.plan(maps, lv), cells, dl, dv)
            bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
            gb = net.backprop(net.plan(maps, lv), cells, dl, dv)
            for k in ga:
                scale = max(1.0, float(np.abs(ga[k]).max()))
                rel = max(rel, float(np.abs(ga[k] - gb[k]).max()) / scale)
    check("2 backprop: every gradient agrees to 1e-9 (relative), T=64 with repeated rows", rel < 1e-9, f"max {rel:.1e}")
    # 3. the whole training, 20,000 steps
    import tempfile
    tmp = Path(tempfile.mkdtemp(dir=str(HERE)))
    bobcore.uninstall()
    t0 = time.time()
    v223.train("ONE", 1, 20_000, out=tmp / "py")
    t_py = time.time() - t0
    bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
    t0 = time.time()
    v223.train("ONE", 1, 20_000, out=tmp / "cpp")
    t_cpp = time.time() - t0
    a, b = np.load(tmp / "py" / "net_ONE_1.npz"), np.load(tmp / "cpp" / "net_ONE_1.npz")
    wd = max(float(np.abs(a[k] - b[k]).max()) for k in a.files)
    import json
    la, lb = (json.loads((tmp / d / "trainlog_ONE_1.json").read_text())["lives"] for d in ("py", "cpp"))
    check("3 V2-17 training (ONE), 20,000 steps: the same number of lives and weights equal to 1e-6", la == lb and wd < 1e-6,
          f"lives {la} vs {lb}; max weight diff {wd:.1e}")
    print(f"   whole training: Python {t_py:.1f} s, with C++ planner {t_cpp:.1f} s ({t_py / t_cpp:.1f}x)")
    # 4. speed of the planner alone
    net, rows = nets[0]
    m1, l1 = np.array([rows[0][0]]), np.array([rows[0][1]])
    m64, l64 = np.array([m for m, _, _ in rows[:64]]), np.array([l for _, l, _ in rows[:64]])
    out = {}
    for name, inst in (("py", False), ("cpp", True)):
        bobcore.uninstall()
        if inst:
            bobcore.install(v215.MoveVINA, v215.brain_mv.MoveVIN)
        t0 = time.time()
        for _ in range(300):
            net.plan(m1, l1)
        t1 = (time.time() - t0) / 300
        t0 = time.time()
        for _ in range(10):
            fw = net.plan(m64, l64)
            net.backprop(fw, np.arange(64) * 225, np.ones((64, 5)), np.ones(64))
        out[name] = (t1, (time.time() - t0) / 10)
    print(f"   one plan (T=1): Python {out['py'][0] * 1e3:.3f} ms, C++ {out['cpp'][0] * 1e3:.3f} ms "
          f"({out['py'][0] / out['cpp'][0]:.0f}x); plan+backprop T=64: Python {out['py'][1] * 1e3:.1f} ms, "
          f"C++ {out['cpp'][1] * 1e3:.1f} ms ({out['py'][1] / out['cpp'][1]:.0f}x)")
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
