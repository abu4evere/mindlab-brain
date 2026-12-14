"""V2-23 checks before data (scratch output).  python checks_v223.py"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
import v223  # noqa: E402
from v223 import v217, v215, v220, W, R3  # noqa: E402
from v217 import w3m  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def walk(seed, n, fn):
    """BEST lives one world W life (land 999101) for n steps, calling fn(w) before each step."""
    v215.configure(seed, "W")
    net = v215.load_best(seed)
    w = W.World(W.make_land(999101), R3.regrowth())
    rng, rfx = np.random.default_rng(1), w3m.Reflex()
    while not w.done() and w.t < n:
        fn(w)
        w.step(rfx.act(w, net.act(w.obs_map(), v215.levels(w), w.pos, rng)[0]))


def main():
    scr = HERE / "output_checks"
    shutil.rmtree(scr, ignore_errors=True)
    scr.mkdir()
    # 1. ONE's features = V2-17's features, step for step
    worst = []
    v223.set_arm("ONE")

    def f1(w):
        a = v223._orig_features(w, peek=True)
        b = v223.features(w, peek=True)
        worst.append(float(np.abs(a - b).max()) if a.shape == b.shape else 1e9)
        v223._orig_features(w)
        v223.features(w)
    walk(1, 800, f1)
    check("1 ONE's memory inputs = V2-17's, step for step (800 steps)", max(worst) < 1e-12, f"max diff {max(worst):.1e}")
    # 2. ONE's training = V2-17's ANTIC2R training, weight for weight (3,000 steps)
    v217.features = v223._orig_features
    keep = v217.OUT
    v217.OUT = scr / "v217"
    v217.OUT.mkdir()
    v217.train("ANTIC2R", 1, 3000)
    v217.OUT = keep
    v223.train("ONE", 1, 3000, out=scr / "v223")
    a, b = np.load(scr / "v217" / "net_ANTIC2R_1.npz"), np.load(scr / "v223" / "net_ONE_1.npz")
    same = all(np.array_equal(a[k], b[k]) for k in a.files)
    check("2 ONE's training = V2-17's ANTIC2R training, weight for weight (brain and memory, 3,000 steps)", same)
    # 3. MULTI and SLOW: 21 inputs, traces in [0, 1] (before scaling), the 25 trace moves fastest, scaling 1/sqrt(3)
    ok = True
    for arm in ("MULTI", "SLOW"):
        v223.set_arm(arm)
        rows = []
        walk(2, 1500, lambda w: rows.append(v223.features(w)))
        X = np.array(rows)
        tr = X[:, 6:] * np.sqrt(3)
        ok &= X.shape[1] == 21 and tr.min() >= -1e-12 and tr.max() <= 1 + 1e-12
        if arm == "MULTI":
            moves = [np.abs(np.diff(tr[:, 5 * i:5 * (i + 1)], axis=0)).mean() for i in range(3)]
            ok &= moves[0] > moves[1] > moves[2]
    check("3 MULTI/SLOW: 21 inputs, traces in [0, 1] before the 1/sqrt(3) scale, the 25 trace moves fastest", ok,
          f"MULTI step sizes by tau {[round(m, 5) for m in moves]}")
    # 4. clamps: zero removes one speed's weights; swap makes the 25 trace read the 100 trace
    tmp = scr / "clamp"
    tmp.mkdir()
    v223.set_arm("MULTI")
    net = v215.load_best(1)
    wv = np.arange(21, dtype=float) + 1
    np.savez(tmp / "net_MULTI_1.npz", **net.p, mem_w=wv, mem_vbar=np.array(0.0))
    _, m25 = v223.load("MULTI", 1, out=tmp, clamp="25")
    _, m400 = v223.load("MULTI", 1, out=tmp, clamp="400")
    zero_ok = (not m25.w[6:11].any()) and m25.w[11:].all() and (not m400.w[16:21].any()) and m400.w[6:16].all()
    _, msw = v223.load("MULTI", 1, out=tmp, clamp="swap")
    rows = []
    walk(3, 300, lambda w: rows.append(v223.features(w)))
    X = np.array(rows)
    swap_ok = v223.CFG["swap"] and np.array_equal(X[:, 6:11], X[:, 11:16])
    v223.load("MULTI", 1, out=tmp)
    rows = []
    walk(3, 300, lambda w: rows.append(v223.features(w)))
    off_ok = (not v223.CFG["swap"]) and not np.array_equal(np.array(rows)[:, 6:11], np.array(rows)[:, 11:16])
    check("4 clamps: a zero clamp removes exactly one speed's weights; the swap reads the 100 trace for the 25; off by default",
          zero_ok and swap_ok and off_ok)
    # 5. the test path reproduces V2-20: V2-17's saved ANTIC2R brain as ONE, SHORT, land 992001
    rep = scr / "rep"
    rep.mkdir()
    shutil.copy(v217.OUT / "net_ANTIC2R_1.npz", rep / "net_ONE_1.npz")
    v223.test("ONE", 1, "SHORT", out=rep, lands=range(992001, 992002))
    mine = json.loads(open(rep / "test" / "SHORT_ONE_1.jsonl").readline())
    saved = [json.loads(x) for x in open(v220.OUT / "test" / "SHORT_ANTIC2R_1.jsonl")]
    row = next(r for r in saved if r["land"] == 992001)
    check("5 the test path reproduces V2-20's saved life (V2-17's ANTIC2R, SHORT, land 992001)",
          mine["lifespan"] == row["lifespan"] and mine["onsetE"] == row["onsetE"],
          f"lifespan {mine['lifespan']} vs {row['lifespan']}")
    # 6. a tiny job trains, tests every condition and every clamp
    keep_lands = dict(v223.LANDS)
    for c in v223.LANDS:
        v223.LANDS[c] = range(list(keep_lands[c])[0], list(keep_lands[c])[0] + 1)
    v223.OUT = scr / "job"
    v223.train("MULTI", 2, 2000)
    v223.job("MULTI", 2)
    v223.LANDS.update(keep_lands)
    files = sorted(p.name for p in (scr / "job" / "test").glob("*.jsonl"))
    want = {f"{c}_MULTI_2.jsonl" for c in v223.CONDS} | {f"{c}_MULTI-{k}_2.jsonl" for c in v223.CLAMP_CONDS
                                                          for k in ("no25", "no100", "no400", "swap")}
    check("6 a tiny MULTI job trains, tests all four conditions and every clamp", want <= set(files), f"{len(files)} files")
    shutil.rmtree(scr, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
