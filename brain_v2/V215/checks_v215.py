"""V2-15 checks (before any data). python checks_v215.py [quick] -> prints PASS/FAIL per check and 'All: PASS'."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v215  # noqa: E402
import numpy as np  # noqa: E402
from v215 import W, R3, w3r, w3m, B, brain_mv  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {info}", flush=True)


def home_states(seed, n=120):
    v215.configure(seed, "W")
    net = v215.load_best(seed)
    maps, levs, cells = [], [], []
    land, R = W.make_land(910001), R3.regrowth()
    w, rng, rfx = W.World(land, R), np.random.default_rng(5), w3m.Reflex()
    while len(cells) < n and not w.done():
        m, lev = w.obs_map(), v215.levels(w)
        maps.append(m)
        levs.append(lev)
        cells.append(w.pos)
        w.step(rfx.act(w, net.act(m, lev, w.pos, rng)[0]))
    return np.asarray(maps), np.asarray(levs, float), np.asarray(cells)


def c1_identity():
    """MoveVINA with Wa = 0 equals BEST (MoveVIN) exactly, whatever the season sense."""
    seed = 3
    maps, levs, cells = home_states(seed)
    best = v215.v29.load_best(seed)
    na = v215.load_best(seed)
    rows = np.arange(len(cells)) * W.N * W.N + cells[:, 1] * W.N + cells[:, 0]
    z0, v0 = best.head(best.plan(maps, levs[:, :3]), rows)
    worst = 0.0
    for a in (0.0, 0.37, 1.0):
        lv = levs.copy()
        lv[:, 3] = a
        z1, v1 = na.head(na.plan(maps, lv), rows)
        worst = max(worst, float(np.abs(z1 - z0).max()), float(np.abs(v1 - v0).max()))
    mv = v215.home_net(na)
    z2, v2 = mv.head(mv.plan(maps, levs[:, :3]), rows)
    worst = max(worst, float(np.abs(z2 - z0).max()), float(np.abs(v2 - v0).max()))
    check("C1 Wa = 0 reproduces BEST exactly (any a; home_net too)", worst == 0.0, f"max diff {worst}")


def c2_gradcheck():
    """Analytic gradients of MoveVINA (Wa included) against finite differences."""
    maps, levs, cells = home_states(5, n=8)
    levs[:, 3] = np.linspace(0.1, 0.9, len(levs))
    na = v215.load_best(5)
    r = np.random.default_rng(1)
    na.p["Wa"] = r.normal(0, 0.2, na.p["Wa"].shape)
    rows = np.arange(len(cells)) * W.N * W.N + cells[:, 1] * W.N + cells[:, 0]
    Rz, Rv = r.normal(size=(len(cells), 5)), r.normal(size=len(cells))

    def loss():
        z, v = na.head(na.plan(maps, levs), rows)
        return float((z * Rz).sum() + (v * Rv).sum())
    g = na.backprop(na.plan(maps, levs), rows, Rz, Rv)
    worst, eps = 0.0, 1e-6
    for k in ("Wa", "Ws", "W0", "Wp", "g", "br"):
        flat = na.p[k].reshape(-1)
        for i in r.choice(flat.size, size=min(6, flat.size), replace=False):
            old = flat[i]
            flat[i] = old + eps
            lp = loss()
            flat[i] = old - eps
            lm = loss()
            flat[i] = old
            num = (lp - lm) / (2 * eps)
            ana = g[k].reshape(-1)[i]
            worst = max(worst, abs(num - ana) / max(1e-6, abs(num) + abs(ana)))
    check("C2 gradients match finite differences (relative)", worst < 1e-4, f"worst {worst:.2e}")


def life_trace(world_cls, net, nlev, ls=910002, steps=600):
    land, R = W.make_land(ls), R3.regrowth()
    w, rng, rfx = world_cls(land, R), np.random.default_rng(ls), w3m.Reflex()
    h = hashlib.sha256()
    for _ in range(steps):
        if w.done():
            break
        lev = v215.levels(w) if nlev == 4 else R3.levels(w, "D3")
        w.step(rfx.act(w, net.act(w.obs_map(), lev, w.pos, rng)[0]))
        h.update(np.float64([w.E, w.F, w.pos[0], w.pos[1]]).tobytes())
    return h.hexdigest(), w.t


def c3_reproduce():
    """The season world with no seasons is BEST's home exactly (same life, step by step)."""
    seed = 2
    w3r.configure("RM", seed)
    plain = w3r.MeaningWorld
    ref = life_trace(plain, v215.v29.load_best(seed), 3)
    v215.configure(seed, "W")
    keep = v215.schedule
    v215.schedule = lambda *a, **k: ([], [])
    try:
        got = life_trace(W.World, v215.load_best(seed), 4)
    finally:
        v215.schedule = keep
    check("C3 season world without seasons = BEST's home, step by step", ref == got, f"{ref[1]} steps")


def c4_schedules():
    bad = []
    for L in v215.L_LIST:
        for ls in range(996001, 996201):
            a, w = v215.schedule(ls, "W", L)
            if not (len(w) == 2 and a == [x - 200 for x in w] and 300 <= w[0] <= 1300 and w[1] >= w[0] + L + 400
                    and w[1] + L <= W.LIFE - 50):
                bad.append(("W", L, ls))
            au, wu = v215.schedule(ls, "U", L)
            if wu != w or len(au) != 2:
                bad.append(("U", L, ls))
            for x in au:
                if any(x < y + L and y < x + 200 for y in wu) or any(x + 200 <= y < x + 500 for y in wu):
                    bad.append(("Ux", L, ls))
            if au[1] < au[0] + 200:
                bad.append(("Uo", L, ls))
            if v215.schedule(ls, "W", L, "AO") != (a, []) or v215.schedule(ls, "W", L, "WO") != ([], w):
                bad.append(("probe", L, ls))
    check("C4 schedules follow the plan (W, U, AO, WO; 5 L x 200 lands)", not bad, f"{len(bad)} bad {bad[:3]}")


def c5_life():
    """A real W life: the sense rises 0 -> 1 in autumn, no meal and no full food seen during winter."""
    v215.SEASON["L"] = 180
    v215.configure(4, "W")
    net = v215.load_best(4)
    land, R = W.make_land(996003), R3.regrowth()
    w, rng, rfx = W.World(land, R), np.random.default_rng(1), w3m.Reflex()
    ok_sense, winter_meals, winter_food_seen, aseen = True, 0, 0, []
    while not w.done():
        a = w.season()
        aseen.append(a)
        in_aut = any(a0 <= w.t < a0 + 200 for a0 in w.auts)
        if in_aut != (a > 0):
            ok_sense = False
        _, ate = w.step(rfx.act(w, net.act(w.obs_map(), v215.levels(w), w.pos, rng)[0]))
        if w.in_winter():
            winter_meals += ate
            winter_food_seen += int(any(w.food_full(c) for c in w.food))
    mx = max(aseen)
    check("C5 sense only in autumn, max 1; no meals, no full food in winter",
          ok_sense and abs(mx - 1.0) < 1e-12 and winter_meals == 0 and winter_food_seen == 0,
          f"max a {mx}, winter meals {winter_meals}, lived {w.t}")


def c6_lands():
    tr = {v215.TRAIN_LIVES + 1000 * s + life for s in range(1, 17) for life in range(1, 400)}
    sets = [set(v215.PILOT_LANDS), set(v215.TEST_W), set(v215.TEST_U), set(range(910001, 910051)), tr,
            set(range(997001, 997051)), set(range(999001, 999021))]
    ok = all(not (sets[i] & sets[j]) for i in range(len(sets)) for j in range(i + 1, len(sets)))
    check("C6 pilot, test, home, training and V2-9 lands are disjoint", ok)


def c7_smoke(tmp):
    v215.OUT = tmp
    v215.SEASON["L"] = 180
    g0 = B.GAMMA
    for arm in ("FREE", "LONG-U"):
        v215.train(arm, 1, steps=1500)
    with np.load(tmp / "net_FREE_1.npz") as z:
        wa = float(np.abs(z["Wa"]).sum())
    log = json.loads((tmp / "trainlog_LONG-U_1.json").read_text())
    check("C7 training runs (FREE, LONG-U), Wa learns, B.GAMMA untouched", wa > 0 and B.GAMMA == g0
          and log["gamma"] == 0.995 and log["world"] == "U", f"|Wa| {wa:.3g}")


def c8_tests(tmp):
    v215.OUT = tmp
    v215.TEST_W = range(996001, 996003)
    for arm, world in (("RULE", "W"), ("FREE", "AO"), ("FREE", "WO")):
        v215.test(arm, 1, world)
    v215.test("RULE", 1, "W")                                  # resumes: no duplicate lives
    rows = [json.loads(x) for x in (tmp / "test" / "W_RULE_1.jsonl").read_text().splitlines()]
    ao = [json.loads(x) for x in (tmp / "test" / "AO_FREE_1.jsonl").read_text().splitlines()]
    wo = [json.loads(x) for x in (tmp / "test" / "WO_FREE_1.jsonl").read_text().splitlines()]
    ok = len(rows) == 2 and all(not r["wins"] for r in ao) and all(not r["auts"] for r in wo)
    v215.PILOT_LANDS = range(999101, 999102)
    for who in ("O-FED", "O-FILL", "FROZEN-1"):
        v215.pilot(who, 180)
    pil = {who: json.loads((tmp / "pilot" / f"{who}_L180.jsonl").read_text().splitlines()[0])
           for who in ("O-FED", "O-FILL")}
    check("C8 tests, probes, resume and the pilot run", ok,
          f"RULE onsetE {rows[0]['onsetE']}; O-FED {pil['O-FED']['onsetE']} O-FILL {pil['O-FILL']['onsetE']}")


if __name__ == "__main__":
    tmp = HERE / "_checks_tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    try:
        c1_identity()
        c2_gradcheck()
        c3_reproduce()
        c4_schedules()
        c5_life()
        c6_lands()
        if "quick" not in sys.argv:
            c7_smoke(tmp)
            c8_tests(tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("All: PASS" if all(RES) else "All: FAIL", f"({sum(RES)}/{len(RES)})")
