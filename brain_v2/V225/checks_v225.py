"""V2-25 checks before data (questions.md: the sparse code exactly as specified, the cue only in the perceived map,
inactive units untouched by SGD, a tiny job end to end; amendment A1). Writes checks_v225_<host>.log.

  python checks_v225.py
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v225  # noqa: E402
from v225 import np, brain_mv, W, R3, w3k, w3m, w3p  # noqa: E402
import bobcore  # noqa: E402

LOG = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def result(name, ok, detail=""):
    say(("PASS " if ok else "FAIL ") + name + ("  (" + detail + ")" if detail else ""))
    return ok


def some_maps(arm, seed, n=40, dark=False):
    v225.configure(arm, seed, dark=dark, cost=6.0, bumps=False)
    w = W.World(W.make_land(910001), R3.regrowth())
    rng = np.random.default_rng(0)
    maps, levs = [], []
    for _ in range(n):
        maps.append(w.obs_map())
        levs.append(R3.levels(w, "D3"))
        w.step(int(rng.integers(5)))
    return np.asarray(maps), np.asarray(levs, float)


def ref_vi(r, pas, gam):
    """brain_mv.MoveVIN.plan's value iteration (numpy), from given r and passability."""
    T = r.shape[0]
    N = brain_mv.N
    pn = [brain_mv.shift_in(pas, dx, dy) for dx, dy in brain_mv.MOVES]
    qn = [1 - x for x in pn]
    v = r
    vp = np.zeros((T, N + 2, N + 2))
    for _ in range(brain_mv.K):
        vp[:, 1:-1, 1:-1] = v
        m = [pn[a] * vp[:, 1 + dy:1 + dy + N, 1 + dx:1 + dx + N] + qn[a] * v
             for a, (dx, dy) in enumerate(brain_mv.MOVES)] + [v]
        q = np.empty((5, T, N, N))
        for a in range(5):
            np.multiply(gam, m[a], out=q[a])
            q[a] += r
        am = q.argmax(0)
        v = np.take_along_axis(q, am[None], 0)[0]
    return q, v


def ref_fly(x46, pidx, pw, k=v225.K_ACT):
    act = np.array([sum(pw[u, j] * x46[pidx[u, j]] for j in range(v225.FAN)) for u in range(len(pidx))])
    order = sorted(range(len(act)), key=lambda u: (-act[u], u))[:k]
    return np.array(sorted(order))


def check1():
    """DENSE = BEST's MoveVIN (C++ planner) in the 46-input form: plan, gradients and bump lessons."""
    bobcore.install(brain_mv.MoveVIN)
    maps, levs = some_maps("DENSE", 1)
    d = v225.CodedVIN(1)
    mv = brain_mv.MoveVIN(1)
    ok = np.array_equal(d.p["W0"][:45], mv.p["W0"].ravel()) and np.array_equal(d.p["Wp"][:45], mv.p["Wp"].ravel())
    ok = ok and d.p["W0"][45] == mv.p["br"][0] and d.p["Wp"][45] == mv.p["bp"][0]
    rng = np.random.default_rng(1)
    for k in ("Ws", "Wf", "Wc"):
        d.p[k][:45] = rng.normal(0, .2, 45)
        mv.p[k][:] = d.p[k][:45].reshape(mv.p[k].shape)
    d.p["W0"][45] = mv.p["br"][0] = 0.3
    f1, f2 = d.plan(maps, levs), mv.plan(maps, levs)
    dp = max(float(np.abs(np.asarray(f1[i]) - np.asarray(f2[i])).max()) for i in (3, 4, 8, 9))
    rows = np.arange(len(maps)) * 225 + rng.integers(0, 225, len(maps))
    dl, dv = rng.normal(size=(len(maps), 5)), rng.normal(size=len(maps))
    g1, g2 = d.backprop(f1, rows, dl, dv), mv.backprop(f2, rows, dl, dv)
    pairs = [(g1["W0"][:45], g2["W0"].ravel()), (g1["W0"][45:], g2["br"]), (g1["Wp"][:45], g2["Wp"].ravel()),
             (g1["Wp"][45:], g2["bp"])] + [(g1[k][:45], g2[k].ravel()) for k in ("Ws", "Wf", "Wc")] + \
            [(g1[k], g2[k]) for k in ("g", "lb", "bo", "wv", "bv")]
    dg = max(float(np.abs(a - b).max()) for a, b in pairs)
    X = rng.random((64, 45))
    y = (rng.random(64) < 0.3).astype(float)
    d2, m2 = {k: x.copy() for k, x in d.p.items()}, {k: x.copy() for k, x in mv.p.items()}
    d.bump_update(X, y, True)
    v225._bump0(mv, X, y, True)
    db = max(float(np.abs(d.p["Wp"][:45] - mv.p["Wp"].ravel()).max()), abs(d.p["Wp"][45] - mv.p["bp"][0]))
    moved = not np.array_equal(d2["Wp"], d.p["Wp"]) and not np.array_equal(m2["Wp"], mv.p["Wp"])
    bobcore.uninstall()
    return result("1 DENSE equals BEST's MoveVIN in the 46-input form", ok and dp < 1e-9 and dg < 1e-9 and db < 1e-12
                  and moved, f"start identical {ok}; plan max diff {dp:.1e}; gradients {dg:.1e}; bump lesson {db:.1e}")


def check2():
    """FLY's code exactly as specified (numpy reference, ties to the lower unit), RTOPK's hash, the projection."""
    pidx, pw, hseed = v225.projection(3)
    p2 = v225.projection(4)
    okp = (pidx.shape == (1800, 6) and all(len(set(r)) == 6 for r in pidx) and np.all(np.diff(pidx, axis=1) > 0)
           and np.all(pw > 0) and np.allclose(pw.sum(1), 1.0) and not np.array_equal(pidx, p2[0]))
    v225.ARM["name"] = "FLY"
    fly = v225.CodedVIN(3)
    v225.ARM["name"] = "RTOPK"
    rt = v225.CodedVIN(3)
    same_proj = np.array_equal(fly.pidx, rt.pidx) and fly.hseed == rt.hseed
    rng = np.random.default_rng(2)
    X = np.vstack([rng.random((12, 45)), np.zeros((2, 45)), (rng.random((4, 45)) < 0.3).astype(float)])
    idx, val = fly.code_rows(X)
    bad = 0
    for i, x in enumerate(X):
        ref = ref_fly(np.append(x, 1.0), pidx, pw)
        bad += not np.array_equal(ref, idx[i])
    okv = np.all(val == 1.0) and idx.shape == (len(X), 45)
    maps, _ = some_maps("FLY", 3, n=3)
    im, _ = fly.codes(np.ascontiguousarray(maps, float))
    cols = np.pad(maps, ((0, 0), (0, 0), (1, 1), (1, 1)))
    rows = np.array([cols[0, :, y:y + 3, x:x + 3].reshape(-1) for y in range(15) for x in range(15)])
    ir, _ = fly.code_rows(rows)
    okm = np.array_equal(ir, im[0])
    a1, _ = rt.code_rows(X[:6])
    a2, _ = rt.code_rows(X[:6].copy())
    X3 = X[:6].copy()
    X3[:, 0] += 1e-12
    a3, _ = rt.code_rows(X3)
    det = np.array_equal(a1, a2) and all(len(set(r)) == 45 for r in a1)
    ov = np.mean([len(set(a1[i]) & set(a3[i])) for i in range(6)])
    return result("2 the sparse codes as specified", okp and same_proj and bad == 0 and okv and okm and det and ov <= 5,
                  f"projection ok {okp}, shared by FLY/RTOPK {same_proj}; FLY vs numpy reference: {bad} of {len(X)} "
                  f"differ; maps = rows {okm}; RTOPK deterministic {det}, overlap after a 1e-12 change {ov:.1f} of 45")


def check3():
    """The coded planner: r, p from the code (numpy), q and v by MoveVIN's own value iteration; gradients by
    finite differences."""
    maps, levs = some_maps("FLY", 5, n=6)
    v225.ARM["name"] = "FLY"
    f = v225.CodedVIN(5)
    rng = np.random.default_rng(3)
    for k in ("Ws", "Wf", "Wc"):
        f.p[k] = rng.normal(0, 0.05, f.M)
    fw = f.plan(maps, levs)
    idx, val = f.codes(np.ascontiguousarray(maps, float))
    T = len(maps)
    lev = np.concatenate([np.ones((T, 1)), levs], 1)
    r = np.zeros((T, 225))
    for j, k in enumerate(v225.LEV):
        r += (val * f.p[k][idx]).sum(2) * lev[:, j:j + 1]
    pas = brain_mv.sig((val * f.p["Wp"][idx]).sum(2))
    gam = float(brain_mv.sig(f.p["g"][0]))
    q, v = ref_vi(r.reshape(T, 15, 15), pas.reshape(T, 15, 15), gam)
    dp = max(float(np.abs(fw[3].reshape(T, -1) - r).max()), float(np.abs(fw[4].reshape(T, -1) - pas).max()),
             float(np.abs(fw[8] - q).max()), float(np.abs(fw[9] - v).max()))
    rows = np.arange(T) * 225 + rng.integers(0, 225, T)
    dl, dv = rng.normal(size=(T, 5)), rng.normal(size=T)

    def loss():
        fw2 = f.plan(maps, levs)
        z, vv = f.head(fw2, rows)
        return float((dl * z).sum() + (dv * vv).sum())
    g = f.backprop(fw, rows, dl, dv)
    worst = 0.0
    for k in ("W0", "Wc", "Wp", "g", "lb"):
        cand = np.flatnonzero(g[k]) if g[k].size > 1 else np.array([0])
        for u in rng.choice(cand, min(4, len(cand)), replace=False):
            eps = 1e-6
            f.p[k][u] += eps
            lp = loss()
            f.p[k][u] -= 2 * eps
            lm = loss()
            f.p[k][u] += eps
            num = (lp - lm) / (2 * eps)
            worst = max(worst, abs(num - g[k][u]) / max(1e-6, abs(num) + abs(g[k][u])))
    return result("3 the coded planner and its gradients", dp < 1e-10 and worst < 1e-4,
                  f"plan vs numpy {dp:.1e}; finite differences, worst relative error {worst:.1e}")


def check4():
    """Inactive units are untouched by SGD (an A2C update and a bump lesson); active ones move."""
    maps, levs = some_maps("FLY", 6, n=20)
    v225.ARM["name"] = "FLY"
    f = v225.CodedVIN(6)
    p0 = {k: x.copy() for k, x in f.p.items()}
    cells = [(int(c % 15), int(c // 15)) for c in np.random.default_rng(4).integers(0, 225, 20)]
    acts = list(np.random.default_rng(5).integers(0, 5, 20))
    f.update(list(maps), list(levs), cells, acts, list(np.random.default_rng(6).normal(size=20)))
    idx, _ = f.codes(np.ascontiguousarray(maps, float))
    active = np.zeros(f.M, bool)
    active[np.unique(idx)] = True
    moved = np.zeros(f.M, bool)
    for k in v225.LEV + ("Wp",):
        moved |= f.p[k] != p0[k]
    X = np.random.default_rng(7).random((64, 45))
    ib, _ = f.code_rows(X)
    p1 = f.p["Wp"].copy()
    f.bump_update(X, (np.random.default_rng(8).random(64) < 0.5).astype(float), True)
    act_b = np.zeros(f.M, bool)
    act_b[np.unique(ib)] = True
    mb = f.p["Wp"] != p1
    ok = not np.any(moved & ~active) and not np.any(mb & ~act_b) and moved.sum() > 0 and mb.sum() > 0
    return result("4 inactive units untouched by SGD", ok,
                  f"A2C: {int(active.sum())} units active in the segment, {int(moved.sum())} moved, "
                  f"{int((moved & ~active).sum())} inactive moved; bump: {int(act_b.sum())} active, {int(mb.sum())} "
                  f"moved, {int((mb & ~act_b).sum())} inactive moved")


def check5():
    """DARK: the cue only in the perceived map; the cost exactly on steps that bring never-seen ground into view;
    DARK off = the home world."""
    acts = list(np.random.default_rng(9).integers(0, 5, 300))
    worlds = {}
    for name, dark in (("home", False), ("dark", True)):
        v225.configure("DENSE", 1, dark=dark, cost=6.0, bumps=False)
        w = W.World(W.make_land(930001), R3.regrowth())
        rec = []
        for a in acts:
            if w.done():
                break
            unseen = ~w.m_seen
            m = w.obs_map()
            rec.append((m, w.uncertainty().copy(), w.curiosity_level(), w.E, unseen))
            cur, ate = w.step(int(a))
            x, y = w.pos
            rec[-1] += (cur, bool(unseen[max(0, y - 1):y + 2, max(0, x - 1):x + 2].any()), w.E, bool(ate))
        worlds[name] = (rec, getattr(w, "dark_paid", 0))
    h, d = worlds["home"][0], worlds["dark"][0]
    n = min(len(h), len(d))
    # the course is the same in both worlds (fixed actions); the meaning table may part after a meal that one world's
    # energy allowed and the other's did not, so the map channels are compared up to the first meal in either world
    first_meal = next((i for i in range(n) if h[i][8] or d[i][8]), n)
    other_same = all(np.array_equal(np.delete(h[i][0], 4, 0), np.delete(d[i][0], 4, 0)) for i in range(first_meal + 1))
    cue = all(np.array_equal(d[i][0][4], np.where(d[i][4], 0.0, h[i][0][4])) for i in range(n))
    true_same = all(np.array_equal(h[i][1], d[i][1]) and h[i][2] == d[i][2] and h[i][5] == d[i][5] for i in range(n))
    reveals = sum(d[i][6] for i in range(n))
    step_ok = all(abs((d[i][7] - d[i][3]) - (h[i][7] - h[i][3]) + 6.0 * d[i][6]) < 1e-9
                  for i in range(n) if not (h[i][8] or d[i][8]))
    gap = h[n - 1][7] - d[n - 1][7]
    cost_ok = worlds["dark"][1] == reveals and step_ok
    v225.configure("DENSE", 1, dark=False, cost=6.0, bumps=False)
    w = W.World(W.make_land(930001), R3.regrowth())
    off = all(np.array_equal(w.obs_map(), h[0][0]) for _ in range(1))
    return result("5 DARK: the cue only in the perceived map, the cost exactly as defined", other_same and cue and
                  true_same and cost_ok and off, f"{n} steps; other channels equal {other_same}; staleness 0 exactly at "
                  f"never-seen cells {cue}; true memory, curiosity and its reward equal {true_same}; {reveals} steps "
                  f"revealed new ground, paid {worlds['dark'][1]}, each such step 6 energy lower: {cost_ok} (gap at "
                  f"the end {gap:g}; meals cap at 200); map channels equal up to step {first_meal}")


def npz(path):
    with np.load(path) as z:
        return {k: z[k].copy() for k in z.files}


def check6():
    """A tiny job end to end (home 6,000 steps, DARK 3,000, tests of 2 lives); FLYFS's shared numbers frozen;
    determinism of DARK training."""
    tmp = Path(tempfile.mkdtemp())
    old = (v225.OUT, dict(w3k.RUNS.get("RM", {})), w3k.cy_step_for, v225.DARK_SNAPS, v225.HOME_TEST, v225.DARK_TEST)
    try:
        v225.OUT = tmp
        w3k.cy_step_for = lambda s, r=None: None
        v225.DARK_SNAPS, v225.HOME_TEST, v225.DARK_TEST = (1000, 2000), range(910001, 910003), range(930001, 930003)

        def small_home(arm, seed):
            out = tmp / "home"
            v225.set_out(out)
            v225.configure(arm, seed)
            w3k.RUNS["RM"] = {"steps": 6000, "fade": 3000}
            v225.configure(arm, seed)
            return w3m.train_staged("RM", seed, 1.0, name=arm, snapshot_at=())
        ok_home = small_home("FLY", 7)
        for arm in ("FLY", "FLYFS"):
            v225.dark(arm, 7, 6.0, steps=3000)
        v225.DARK_STEPS = 3000
        v225.tests("FLY", 7, 6.0)
        a = npz(tmp / "dark" / "FLY_c6_7_3k.npz")
        b = npz(tmp / "dark" / "FLYFS_c6_7_3k.npz")
        h = npz(tmp / "home" / "FLY_CS_7.npz")
        frozen = all(np.array_equal(b[k], h[k]) for k in v225.SHARED)
        fly_moved = any(not np.array_equal(a[k], h[k]) for k in v225.SHARED)
        filt_moved = not np.array_equal(b["W0"], h["W0"])
        shutil.copy(tmp / "dark" / "FLY_c6_7_3k.npz", tmp / "first.npz")
        (tmp / "dark" / "FLY_c6_7_3k.npz").unlink()
        v225.dark("FLY", 7, 6.0, steps=3000)
        c = npz(tmp / "dark" / "FLY_c6_7_3k.npz")
        f0 = npz(tmp / "first.npz")
        det = all(np.array_equal(c[k], f0[k]) for k in f0)
        nt = len(list((tmp / "test").glob("*.json")))
        return result("6 a tiny job end to end", ok_home and frozen and fly_moved and filt_moved and det and nt >= 8,
                      f"home trained {ok_home}; FLYFS shared numbers unchanged {frozen}, its filters moved {filt_moved}; "
                      f"FLY's shared moved {fly_moved}; DARK deterministic {det}; {nt} test files")
    finally:
        v225.OUT, w3k.cy_step_for = old[0], old[2]
        v225.DARK_SNAPS, v225.HOME_TEST, v225.DARK_TEST = old[3], old[4], old[5]
        v225.DARK_STEPS = 1_000_000
        if old[1]:
            w3k.RUNS["RM"] = old[1]
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    say("V2-25 checks on", v225.HOST, v225.machine()["platform"])
    res = [check1(), check2(), check3(), check4(), check5(), check6()]
    say(f"All: {'PASS' if all(res) else 'FAIL'} ({sum(res)}/{len(res)})")
    (HERE / f"checks_v225_{v225.HOST}.log").write_text("\n".join(LOG) + "\n")
