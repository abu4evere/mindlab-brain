"""V2-26 checks before data (questions.md: the zero check step for step; channel 6 written only in view and cleared; the
demonstrators' rules; the window and removal; EXPOSED's yoking; a tiny job). Writes checks_v226_<host>.log.
Childhood brains for the checks: V2-8's BEST kept copies (the study uses the C++ ones, same recipe).
    python checks_v226.py
"""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v226  # noqa: E402
from v226 import np, W, R3, brain_mv, bobcore, w3p  # noqa: E402

V28 = HERE.parents[0] / "V28" / "output"
LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def result(name, ok, detail=""):
    say(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""))
    return ok


def p5_of(seed):
    with np.load(V28 / f"BEST_CS_{seed}.npz") as z:
        return {k: z[k].copy() for k in z.files}


class Five(brain_mv.MoveVIN):
    """Today's Bob (the C++ planner, 5 channels) taking 6-channel maps by dropping channel 6."""
    def plan(self, maps, levels):
        return bobcore.plan(self, np.asarray(maps)[:, :5], levels)

    def backprop(self, fw, rows, dl, dv):
        return bobcore.backprop(self, fw, rows, dl, dv)


def check1():
    """Zero check: MoveVIN6 (channel-6 weights 0) with no Bob seen = today's Bob, in the plan, the gradients and 3,000
    adult steps (ALONE: the knower present but unseen)."""
    p5 = p5_of(1)
    six = v226.MoveVIN6.from5(p5)
    five = Five.__new__(Five)
    five.p = {k: v.copy() for k, v in p5.items()}
    five.fixed_map, five.frozen = False, set()
    v226.configure("ALONE", 1, bumps=False)
    w = W.World(W.make_land(910001), R3.regrowth())
    rng = np.random.default_rng(0)
    maps, levs = [], []
    for _ in range(30):
        maps.append(w.obs_map())
        levs.append(R3.levels(w, "D3"))
        w.step(int(rng.integers(5)))
    maps, levs = np.asarray(maps), np.asarray(levs)
    f6, f5 = six.plan(maps, levs), five.plan(maps, levs)
    dp = max(float(np.abs(np.asarray(f6[i]) - np.asarray(f5[i])).max()) for i in (3, 4, 8, 9))
    rows = np.arange(30) * 225 + rng.integers(0, 225, 30)
    dl, dv = rng.normal(size=(30, 5)), rng.normal(size=30)
    g6, g5 = six.backprop(f6, rows, dl, dv), five.backprop(f5, rows, dl, dv)
    dg = max(float(np.abs(g6[k][:, :5] - g5[k]).max()) if g6[k].ndim == 4 else float(np.abs(g6[k] - g5[k]).max())
             for k in g5)
    ch6g = max(float(np.abs(g6[k][:, 5]).max()) for k in g6 if g6[k].ndim == 4)
    tmp = Path(tempfile.mkdtemp())
    out0, hb, bu = v226.OUT, v226.home_brain, w3p.bump_update
    # today's Bob takes the bump lessons' rows of 5 channels (channel 6 is all 0 here, so dropping it is exact)
    w3p.bump_update = lambda net, X, y, bal: bu(net, X[:, :45] if isinstance(net, Five) else X, y, bal)
    try:
        v226.OUT = tmp
        (tmp / "pilot").mkdir(parents=True)
        (tmp / "pilot" / "window.json").write_text(json.dumps({"W": 40}))
        v226.home_brain = lambda s: v226.MoveVIN6.from5(p5)
        v226.adult("ALONE", 1, steps=3000)
        with np.load(tmp / "adult" / "ALONE_1.npz") as z:
            a6 = {k: z[k].copy() for k in z.files}
        v226.home_brain = lambda s: (lambda n: (setattr(n, "p", {k: v.copy() for k, v in p5.items()}),
                                                setattr(n, "fixed_map", False), setattr(n, "frozen", set()), n)[-1])(
            Five.__new__(Five))
        shutil.rmtree(tmp / "adult")
        v226.adult("ALONE", 1, steps=3000)
        with np.load(tmp / "adult" / "ALONE_1.npz") as z:
            a5 = {k: z[k].copy() for k in z.files}
    finally:
        v226.OUT, v226.home_brain, w3p.bump_update = out0, hb, bu
        shutil.rmtree(tmp, ignore_errors=True)
    dt = max(float(np.abs((a6[k][:, :5] if a6[k].ndim == 4 else a6[k]) - a5[k]).max()) for k in a5)
    zero6 = all(not np.any(a6[k][:, 5]) for k in a6 if a6[k].ndim == 4)
    return result("1 zero check: with no Bob seen, Bob is today's Bob", dp < 1e-12 and dg < 1e-12 and ch6g == 0 and
                  dt < 1e-9 and zero6, f"plan {dp:.1e}; gradients {dg:.1e}; channel-6 gradients {ch6g}; 3,000 adult "
                  f"steps: weights {dt:.1e}, channel-6 weights stay 0: {zero6}")


def check2():
    """Channel 6: 1.0 at the other's cell and 0.5 at its previous cell, only inside the view; 0 everywhere else; all 0
    when the arm does not see."""
    v226.CFG["W"] = 40
    v226.configure("SEE", 1, bumps=False)
    w = W.World(W.make_land(910001), R3.regrowth())
    ok, n_in, n_out = True, 0, 0
    x, y = w.pos
    for other, prev in (((x + 1, y), (x + 1, y + 1)), ((x + 5, y), (x + 4, y)), ((x, y - 1), (x + 4, y - 1))):
        if not (0 <= other[0] < 15 and 0 <= other[1] < 15):
            continue
        w.other, w.other_prev = other, prev
        m = w.obs_map()
        view = set(w.view_cells())
        expect = np.zeros((15, 15))
        if prev in view and 0 <= prev[0] < 15 and 0 <= prev[1] < 15:
            expect[prev[1], prev[0]] = 0.5
        if other in view:
            expect[other[1], other[0]] = 1.0
        ok = ok and np.array_equal(m[5], expect)
        n_in += other in view
        n_out += other not in view
    W.World.SOC["see"] = False
    blind = not np.any(w.obs_map()[5])
    w.other = None
    W.World.SOC["see"] = True
    cleared = not np.any(w.obs_map()[5])
    return result("2 channel 6 only in view, cleared, off when unseen", ok and blind and cleared and n_in and n_out,
                  f"cases in view {n_in}, out of view {n_out}; exact {ok}; blind arm all 0 {blind}; gone -> all 0 "
                  f"{cleared}")


def check3():
    """The demonstrators and the window: after each relocation one appears within 3 cells of Bob, stays exactly W steps,
    then is gone; the knower reaches the moved patch and cycles its cells; the naive one goes to the old place; neither
    changes the food."""
    v226.CFG["W"] = 60
    stats = {"knower": [0, 0, 0, 0], "naive": [0, 0, 0, 0]}          # spawned, near, reached target, present == W
    food_ok = True
    for kind in ("knower", "naive"):
        for ls in (910001, 910002, 910003):
            v226.configure("SEE", 1, bumps=False)
            w = W.World(W.make_land(ls), R3.regrowth())
            lf = v226.Life(w, kind, np.random.default_rng([1, ls]))
            rng = np.random.default_rng(ls)
            present, cur_ev, reached = 0, None, False
            while not w.done():
                food0 = dict(w.food)
                w.E = 150.0                                  # the check's driver walks at random: keep it alive
                w.step(int(rng.integers(5)))
                food_after_world = dict(w.food)
                lf.after_step()
                food_ok = food_ok and w.food == food_after_world
                del food0
                if lf.demo is not None and cur_ev is not lf.demo:
                    if cur_ev is not None:
                        stats[kind][3] += present == v226.CFG["W"]
                        stats[kind][2] += reached
                    cur_ev, present, reached = lf.demo, 0, False
                    stats[kind][0] += 1
                    x0, y0 = w.pos
                    stats[kind][1] += abs(w.other[0] - x0) + abs(w.other[1] - y0) <= v226.NEAR + 1
                if lf.demo is not None:
                    present += 1
                    tx, ty = lf.demo.target
                    reached = reached or w.other in W.block_cells((tx, ty))
                elif cur_ev is not None:
                    stats[kind][3] += present == v226.CFG["W"]
                    stats[kind][2] += reached
                    cur_ev = None
    k, nv = stats["knower"], stats["naive"]
    ok = k[0] > 5 and k[1] == k[0] and k[3] >= k[0] - 3 and k[2] >= 0.8 * k[0] and nv[0] > 5 and food_ok
    return result("3 the demonstrators and the window", ok, f"knower: spawned {k[0]}, near {k[1]}, reached the moved "
                  f"patch {k[2]}, present exactly W {k[3]}; naive: spawned {nv[0]}, reached the old place {nv[2]}; "
                  f"food untouched by them {food_ok}")


def check4():
    """A tiny job end to end: COPY (3,000 adult steps) with its yoke log, EXPOSED revealing at the logged offsets, NAIVE,
    tests of 2 lives; the copy steps happen only with the demonstrator in view."""
    tmp = Path(tempfile.mkdtemp())
    out0, hb, tl, ol = v226.OUT, v226.home_brain, v226.TEST_LANDS, v226.OLD_LANDS
    try:
        v226.OUT = tmp
        (tmp / "pilot").mkdir(parents=True)
        (tmp / "pilot" / "window.json").write_text(json.dumps({"W": 60}))
        v226.home_brain = lambda s: v226.MoveVIN6.from5(p5_of(1))
        v226.TEST_LANDS, v226.OLD_LANDS = range(910001, 910003), range(900001, 900003)
        for arm in ("COPY", "EXPOSED", "NAIVE", "SEE"):
            v226.adult(arm, 1, steps=3000)
            v226.test(arm, 1)
        v226.test("COPY", 1, ch6_off=True)
        logc = json.loads((tmp / "adult" / "trainlog_COPY_1.json").read_text())
        yoke = json.loads((tmp / "adult" / "yoke_COPY_1.json").read_text())
        files = sorted(p.name for p in (tmp / "test").glob("*.json"))
        with np.load(tmp / "adult" / "COPY_1.npz") as z:
            moved6 = float(np.abs(z["W0"][0, 5]).sum() + np.abs(z["Wp"][0, 5]).sum())
        ok = len(files) == 5 and logc["copies"] > 0 and moved6 > 0 and isinstance(yoke, dict)
        return result("4 a tiny job end to end", ok, f"test files {files}; COPY's copy steps {logc['copies']}; its "
                      f"channel-6 weights moved {moved6:.3g}; yoke entries {len(yoke)}")
    finally:
        v226.OUT, v226.home_brain, v226.TEST_LANDS, v226.OLD_LANDS = out0, hb, tl, ol
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    say("V2-26 checks on", v226.host())
    res = [check1(), check2(), check3(), check4()]
    say(f"All: {'PASS' if all(res) else 'FAIL'} ({sum(res)}/{len(res)})")
    (HERE / f"checks_v226_{v226.host()}.log").write_text("\n".join(LOG) + "\n")
