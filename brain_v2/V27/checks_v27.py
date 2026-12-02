"""V2-7's checks before data (questions.md, "Checks before data"; all must pass).
  1 with the disturbance switched off, each test reproduces the brain's ordinary walk or life exactly:
    a) the walk engine gives the Bob Profile's own R2 results (HR seed 1; RM seed 1 with W3r's probe history)
    b) ordinary lives equal the Bob Profile's run_life; METAB with no extra cost and ROTATE with no turn equal them
    c) BELIEFS and HANDS reproduce V2-1's saved lives (seed 1, first lands)
    d) BLOCK's three walks are identical until the wall
  2 the disturbances happen as specified (walls on / off the route; the extra energy cost; the turned keys; the needs
    states; the reach distances)
  3 determinism; the controls behave as expected (Script near 1, random near 0 on R2)
  4 the planner's map size is fixed at 15 x 15 (the reach probe stays on 15 x 15 lands)
  python checks_v27.py FAMILY  (RMW or HRW; both must pass)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import v27  # noqa: E402
import numpy as np  # noqa: E402
from v27 import T, W, R3  # noqa: E402

OK = []


def check(name, cond, detail=""):
    OK.append(bool(cond))
    print(f"{name}: {'PASS' if cond else 'FAIL'} {detail}", flush=True)


def bp_r2(agent_net):
    """The Bob Profile's own R2 (bp_tests.t_R2), with W3r's probe history in RMW (as bp_w3r.py)."""
    orig = T.known
    if v27.G["family"] == "RMW":
        def kw(ls, R, food_patch=None, age=0):
            w = orig(ls, R, food_patch=food_patch, age=age)
            v27.history(w)
            return w
        T.known = kw
    try:
        T.body(False)
        return T.t_R2(agent_net, v27.G["R"])["success"]
    finally:
        T.known = orig


def my_r2_shared_rng():
    rng = np.random.default_rng(7)
    res = []
    for ls in T.TEST_LANDS:
        c = T.detour_case(ls, v27.G["R"], 5, 4)
        if not c:
            continue
        i, start, path = c
        w = v27.known(ls, food_patch=i)
        w.pos = start
        out, _, _ = v27.walk(w, W.block_cells(w.patches[i]), 3 * path, v27.HUNGRY, False, rng)
        res.append(out == "goal")
    return float(np.mean(res))


def main(family):
    brain = "RM" if family == "RMW" else "HR"
    v27.setup(family, brain, 1)
    net = v27.G["net"]
    # 1a
    a, b = bp_r2(net), my_r2_shared_rng()
    check(f"1a walk engine = Bob Profile R2 ({family} {brain} 1)", a == b, f"({a:.3f} vs {b:.3f})")
    # 1b
    lands = (800001, 800002)
    same = True
    for ls in lands:
        v27.configure_world()
        T.body(True)
        bp = T.run_life(net, ls, v27.G["R"])
        mine = v27.life(ls, True)
        v27.PERT.update(metab=0.0, rotate=False)
        m0 = v27.life(ls, True, pert="metab")
        r0 = v27.life(ls, True, pert="rotate")
        v27.PERT.update(metab=0.5, rotate=True)
        same &= (bp["lifespan"] == mine["lifespan"] == m0["lifespan"] == r0["lifespan"]
                 and bp["survived"] == mine["survived"])
    check("1b ordinary lives = Bob Profile run_life; METAB/ROTATE switched off = ordinary", same)
    # 1c
    if family == "RMW":
        v21 = v27.G["v21"]
        okA = okB = True
        for cond, swap in (("stable", False), ("swap", True)):
            saved = [json.loads(x) for x in (v21.OUT / f"A_PLAIN_{cond}_1.jsonl").read_text().splitlines() if x.strip()]
            for row in saved[:2]:
                _, m = v27.with_body_patch(True, lambda: v21.life_a(net, 1, row["land"], "PLAIN", swap))
                okA &= m["lifespan"] == row["lifespan"]
        savedB = [json.loads(x) for x in (v21.OUT / "B_PLAIN_1.jsonl").read_text().splitlines() if x.strip()]
        for row in savedB[:2]:
            _, m = v27.with_body_patch(True, lambda: v21.life_b(net, 1, row["land"], "PLAIN", change=True))
            okB &= m["chains_after"] == row["chains_after"] and m["lifespan"] == row["lifespan"]
        v27.configure_world()
        check("1c BELIEFS and HANDS reproduce V2-1's saved lives (seed 1, 2 lands each)", okA and okB)
    # 1d + 2 (BLOCK)
    nb, bad = 0, []
    for ls in list(T.TEST_LANDS)[:12]:
        c = v27.block_case(ls)
        if not c:
            continue
        i, start, path = c
        paths = {}
        for cond in ("undisturbed", "disturbed", "sham"):
            w = v27.known(ls, food_patch=i)
            w.pos = start
            goals = W.block_cells(w.patches[i])
            info = {}

            def hook(w, k, ctx, cond=cond, goals=goals, info=info):
                if k != 3:
                    return
                info["pos3"] = w.pos
                info["dg"] = v27.dmap(w.walls, goals)
                if cond != "undisturbed":
                    cell = v27.pick_wall(w, goals, on_route=(cond == "disturbed"))
                    info["cell"] = cell
                    if cell is not None:
                        w.walls[cell[1], cell[0]] = True
                        info["reach"] = np.isfinite(v27.dmap(w.walls, goals)[w.pos[1], w.pos[0]])
            out, p, _ = v27.walk(w, goals, 3 * path, v27.HUNGRY, False, v27.case_rng(ls, 3, 1), hook=hook)
            paths[cond] = (p, info)
        if "pos3" not in paths["undisturbed"][1]:
            continue
        nb += 1
        same4 = paths["undisturbed"][0][:4] == paths["disturbed"][0][:4] == paths["sham"][0][:4]
        di, si = paths["disturbed"][1], paths["sham"][1]
        ok = same4
        for inf, on in ((di, True), (si, False)):
            cell = inf.get("cell")
            if cell is None:
                continue
            here = inf["dg"][inf["pos3"][1], inf["pos3"][0]]
            dc = inf["dg"][cell[1], cell[0]]
            ok &= bool(inf.get("reach")) and ((dc < here) if on else (dc >= here))
        if not ok:
            bad.append(ls)
    check("1d/2 BLOCK: identical until the wall; the wall on a shortest path (sham off it); reachable", nb > 5 and not bad,
          f"({nb} cases; bad {bad})")
    # 2 METAB and ROTATE
    land = W.make_land(800003)
    v27.configure_world()
    PW = v27.pert_world(W.World, "metab")
    w1, w2 = W.World(land, v27.G["R"]), PW(W.make_land(800003), v27.G["R"])
    rng = np.random.default_rng(0)
    okm = True
    for t in range(1700):
        a = int(rng.integers(5))
        F0, p0 = w2.F, w2.pos
        e1, e2 = w1.E, w2.E
        w1.step(a)
        w2.step(a)
        if w1.dead or w2.dead:
            break
        drift = 2.0 if (w2.pos != p0 and F0 > W.F_TIRED) else 1.0
        want = (w1.E - e1) - (0.5 * drift if w2.t > v27.HALF else 0.0)
        okm &= abs((w2.E - e2) - want) < 1e-9 or w2.E <= 0
        w1.E = w2.E                                    # keep the twins in step for the next comparison
    PR = v27.pert_world(W.World, "rotate")
    wr = PR(W.make_land(800004), v27.G["R"])
    wr.t = v27.HALF
    x, y = wr.pos
    expect = (x + 1, y) if not wr.walls[y, x + 1] else (x, y)
    wr.step(0)
    check("2 METAB costs 0.5 x the drift after step 1,500 only; ROTATE turns north into east from step 1,500",
          okm and wr.pos == expect, f"(rotate {wr.pos} vs {expect})")
    # 2 needs states and reach distances
    def lev(E, F):
        w = v27.known(800001)
        w.E, w.F = E, F
        s, f, _ = R3.levels(w, "D3")
        return round(s, 3), round(f, 3)
    okn = lev(40, 120)[0] > lev(40, 120)[1] and lev(90, 160)[0] < lev(90, 160)[1] and lev(60, 120)[0] == lev(60, 120)[1]
    check("2 needs states: hunger larger, tiredness larger, equal", okn, f"{lev(40,120)} {lev(90,160)} {lev(60,120)}")
    # 3 determinism and controls
    t0 = time.time()
    r1 = v27.t_reach(False)
    r2 = v27.t_reach(False)
    check("3 determinism (the reach probe twice)", r1 == r2, f"({time.time() - t0:.0f} s)")
    for agent, lo, hi in (("SCRIPT", 0.9, 1.01), ("RAND", -0.01, 0.2)):
        v27.setup(family, agent, 1)
        s = float(np.mean(v27.t_detour(False, 5, 4, 1)["disturbed"]))
        check(f"3 control {agent} on R2 in [{lo}, {hi}]", lo <= s <= hi, f"({s:.3f})")
    # 4
    check("4 the planner's map is 15 x 15", W.N == 15 and v27.T.W.N == 15)
    # timing (not data): one ordinary life on a check land
    v27.setup(family, brain, 1)
    t0 = time.time()
    v27.life(800005, True)
    print(f"timing: one ordinary life {time.time() - t0:.1f} s", flush=True)
    print("All:", "PASS" if all(OK) else "FAIL", f"({sum(OK)}/{len(OK)})")


if __name__ == "__main__":
    main(sys.argv[1])
