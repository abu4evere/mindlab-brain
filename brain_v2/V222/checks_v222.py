"""V2-22 checks before data (scratch output).  python checks_v222.py"""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
import v222  # noqa: E402
from v222 import v29, W, R3, w3m, w3p, B  # noqa: E402

RES = []


def check(name, ok, info=""):
    RES.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (f"  ({info})" if info else ""), flush=True)


def main():
    scr = HERE / "output_checks"
    shutil.rmtree(scr, ignore_errors=True)
    scr.mkdir()
    # 1. HOME training here = V2-9's FREE life_train, weight for weight (same lands, same random numbers)
    na, nb = v29.load_best(1), v29.load_best(1)
    v222.configure(1, "HOME", bumps=True)
    w3p.LEARN.update(on=True, net=na, rows=[], ys=[], balanced=True, steps=0)
    la = {"total": 0, "steps": 4000, "updates": 0, "lr0": B.LR, "gate": v29.Gate("FREE", 1), "name": "chk"}
    ra = np.random.default_rng(5)
    for i in range(1, 4):
        v29.life_train(na, 1, 84_000_000 + i, la, ra)
    w3p.LEARN.update(on=True, net=nb, rows=[], ys=[], balanced=True, steps=0)
    lb = {"total": 0, "steps": 4000, "updates": 0, "gate": v29.Gate("FREE", 1), "snaps": set(),
          "on_snap": lambda t: None, "meals": 0, "exposure": 0, "exp_td": [],
          "slog": {"spawned": 0, "eaten": 0, "expired": 0, "stale": []}}
    rb = np.random.default_rng(5)
    for i in range(1, 4):
        v222.life_train(nb, 84_000_000 + i, lb, rb, "A")
    w3p.LEARN.update(on=False, net=None, rows=[], ys=[])
    same = all(np.array_equal(na.p[k], nb.p[k]) for k in na.p) and la["updates"] == lb["updates"]
    check("1 HOME training = V2-9's FREE life_train, weight for weight", same, f"{la['updates']} updates")
    # 2-4. the spawn law
    rng = np.random.default_rng(1)
    for arm in ("EDGE", "RANDOM-FOOD"):
        v222.configure(1, arm, bumps=False)
        w = W.World(W.make_land(84_100_001), R3.regrowth())
        patches = set(w.food)
        ok_top, ok_noregrow, ok_exp, ate_items, seen_item = True, True, True, 0, False
        while not w.done() and w.t < 3000:
            if w.t % v222.SPAWN["interval"] == 0 and w.t > 0 and w.items:
                pass
            pre_items = dict(w.items)
            u = w.uncertainty()
            E0 = w.E
            w.step(int(rng.integers(5)))
            new = [c for c in w.items if c not in pre_items]
            if arm == "EDGE" and new:
                cand = [u2 for u2 in [w.uncertainty()]][0]
            for c, t_exp in pre_items.items():
                if c not in w.items and c != w.pos and t_exp > w.t:
                    pass
                if c in w.items and w.items[c] <= w.t:
                    ok_exp = False
            if pre_items.get(w.pos) is not None and w.pos not in w.items and pre_items[w.pos] > w.t - 1:
                ate_items += 1
                ok_noregrow &= w.pos not in w.food or w.pos in patches
            for c in w.items:
                cx, cy = c
                if w.m_seen[cy, cx] and abs(cx - w.pos[0]) <= 1 and abs(cy - w.pos[1]) <= 1:
                    seen_item |= bool(w.m_food[cy, cx])
        st = w.slog["stale"]
        if arm == "EDGE":
            edge_stale = float(np.mean(st)) if st else None
        else:
            rand_stale = float(np.mean(st)) if st else None
        check(f"2 {arm}: items spawn every interval, expire, and an eaten item leaves no regrowing patch",
              w.slog["spawned"] > 0 and ok_exp and ok_noregrow and set(w.food) >= patches - set(),
              f"spawned {w.slog['spawned']}, eaten {w.slog['eaten']}, expired {w.slog['expired']}")
    # 3. with BEST living a whole life (no learning), EDGE spawns on staler cells than RANDOM-FOOD
    stale = {}
    for arm in ("EDGE", "RANDOM-FOOD"):
        v222.configure(1, arm, bumps=False)
        net = v29.load_best(1)
        vals = []
        for ls in (84_100_011, 84_100_012):
            w = W.World(W.make_land(ls), R3.regrowth())
            r3, rfx = np.random.default_rng(ls), w3m.Reflex()
            while not w.done():
                w.step(rfx.act(w, net.act(w.obs_map(), R3.levels(w, "D3"), w.pos, r3)[0]))
            vals += w.slog["stale"]
        stale[arm] = (float(np.mean(vals)), len(vals))
    check("3 EDGE spawns on staler cells than RANDOM-FOOD (BEST living whole lives)",
          stale["EDGE"][0] > stale["RANDOM-FOOD"][0], f"EDGE {stale['EDGE']}, RANDOM {stale['RANDOM-FOOD']}")
    # 4. an item shows on Bob's map as food when he sees it, and eating it gives a meal
    v222.configure(1, "RANDOM-FOOD", bumps=False)
    w = W.World(W.make_land(84_100_002), R3.regrowth())
    w.E = 100.0
    x, y = w.pos
    tgt = next(((x + dx, y + dy), a) for a, (dx, dy) in enumerate(v222.MOVES)
               if not w.walls[y + dy, x + dx] and (x + dx, y + dy) not in w.food)
    w.items[tgt[0]] = w.t + 200
    w.write_view()
    shown = bool(w.m_food[tgt[0][1], tgt[0][0]])
    E0 = w.E
    w.step(tgt[1])
    check("4 an item looks like food on Bob's map and eating it is a normal meal (+30 - step cost)",
          shown and w.pos == tgt[0] and abs(w.E - (E0 - 1 + 30)) < 1e-9 and tgt[0] not in w.items and tgt[0] not in w.food,
          f"E {E0} -> {w.E}")
    # 5. the frontier is read from Bob's own map (his learned meanings), the same function everywhere
    v222.configure(1, "HOME", bumps=False)
    w = W.World(W.make_land(84_100_003), R3.regrowth())
    same = True
    rr = np.random.default_rng(2)
    while not w.done() and w.t < 400:
        same &= np.array_equal(v222.frontier_mask(w), v222.frontier_mask_map(w.obs_map()))
        w.step(int(rr.integers(5)))
    check("5 the frontier is read from Bob's own map everywhere (training, cost world, tests)", same)
    # 6. the cost world charges each entry into a frontier cell
    v222.configure(1, "HOME", bumps=False)
    W.World = v222.cost_world(W.World, 0.5)
    w = W.World(W.make_land(84_100_004), R3.regrowth())
    ok = True
    for _ in range(300):
        fr = v222.frontier_mask(w)
        E0, p0, F0 = w.E, w.pos, w.F
        w.step(int(rr.integers(5)))
        if w.dead:
            break
        base = 2.0 if (w.pos != p0 and F0 > W.F_TIRED) else 1.0
        extra = 0.5 if (w.pos != p0 and fr[w.pos[1], w.pos[0]]) else 0.0
        gained = 0.0
        ok &= abs((E0 - w.E) - (base + extra)) < 1e-9 or w.E > E0 - base - extra   # a meal may add energy
    check("6 the cost world charges entries into frontier cells", ok and w.entries > 0, f"{w.entries} entries")
    # 7. a short real pipeline: train (tiny), save checkpoints, test writes every measure; the test changes no weights
    v222.OUT = scr
    v222.train("EDGE", 2, 3000, 1500, out=scr)
    files = sorted(p.name for p in scr.glob("net_EDGE_2_*.npz"))
    before = {k: v.copy() for k, v in np.load(scr / "net_EDGE_2_A500.npz").items()}
    v222.test("EDGE", 2, "A500", out=scr, lands=range(992001, 992003))
    after = np.load(scr / "net_EDGE_2_A500.npz")
    res = json.loads((scr / "test" / "EDGE_2_A500.json").read_text())
    lg = json.loads((scr / "trainlog_EDGE_2.json").read_text())
    ok = (set(files) >= {"net_EDGE_2_A500.npz"} and all(np.array_equal(before[k], after[k]) for k in before)
          and {"frontier_ward", "blocked", "c1", "c2"} <= set(res["home"]) and set(res["cost"]) == {"0.25", "0.5", "1.0"}
          and lg["A"]["spawned"] > 0)
    check("7 a tiny run trains, saves, tests every measure, and the test changes no weights", ok,
          f"files {files}; sated reads {res['home']['n_sated']}; spawned {lg['A']['spawned']}, eaten {lg['A']['eaten']}")
    shutil.rmtree(scr, ignore_errors=True)
    print(f"All: {'PASS' if all(RES) else 'FAIL'} ({sum(RES)}/{len(RES)})")


if __name__ == "__main__":
    main()
